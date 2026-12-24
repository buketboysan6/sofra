import os, secrets, tempfile
from concurrent.futures import ThreadPoolExecutor
import pytest
from fastapi.testclient import TestClient

tmp = tempfile.TemporaryDirectory()
os.environ.update(
    SECRET_KEY=secrets.token_hex(32), DB_URL=f"sqlite:///{tmp.name}/test.db"
)
from app.main import app
from app.hiz_siniri import denemeler as attempts
from app.veritabani import Base, engine
from sqlalchemy.orm import Session
from app.orm_modeller import (
    KullaniciDB as User,
    UrunDB as Product,
    KategoriDB as Category,
    MasaDB as Table,
)
import bcrypt

client = TestClient(app)
credentials = dict(username="deniz", password="Parola123")
password = bcrypt.hashpw(b"Parola123", bcrypt.gensalt(4))
item = dict(urunId=1, adet=2)
reservation = dict(masaId=1, tarih="2099-05-15", saatDilimi="19:00", kisi=2)
orders = "/siparisler"
book = "/rezervasyonlar"


def auth(name):
    token = client.post("/auth/token", data={**credentials, "username": name}).json()[
        "access_token"
    ]
    return {"Authorization": "Bearer " + token}


@pytest.fixture(autouse=True)
def setup():
    global owner, other, staff
    attempts.clear()
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add_all(
            [
                User(
                    username=n,
                    password=password,
                    rol="personel" if n == "usta" else "musteri",
                )
                for n in ["deniz", "ali", "usta"]
            ]
        )
        db.add(
            Category(
                ad="Ana",
                urunler=[
                    Product(ad="Pizza", aciklama="Test", fiyat=2500),
                    Product(ad="Kek", aciklama="Test", fiyat=100, mevcut=False),
                ],
            )
        )
        db.add(Table(ad="Cam", kapasite=2))
        db.commit()
    owner, other, staff = map(auth, ["deniz", "ali", "usta"])


def post(path, data=None, h=None):
    return client.post(path, json=data, headers=owner if h is None else h)


def draft():
    return orders + "/" + str(post(orders).json()["id"])


def order():
    return orders + "/" + str(post(orders + "/tek", {"kalemler": [item]}).json()["id"])


def move(path, status, h=None):
    return client.patch(path + "/durum", json={"durum": status}, headers=h or staff)


def test_register():
    data = {**credentials, "username": "yeni", "rol": "personel"}
    r = client.post("/auth/kayit", data=data)
    assert (
        r.status_code == 201
        and set(r.json()) == {"id", "username", "rol"}
        and r.json()["rol"] == "musteri"
    )
    assert client.post("/auth/kayit", data=data).status_code == 409


def test_login_error():
    assert (
        client.post(
            "/auth/token", data={**credentials, "password": "wrong"}
        ).status_code
        == 401
    )


def test_anonymous():
    assert post(orders, h={}).status_code == 401


def test_invalid_token():
    assert post(orders, h={"Authorization": "Bearer fake"}).status_code == 401


def test_kitchen():
    assert client.get(orders + "/aktif", headers=owner).status_code == 403


def test_staff_order():
    assert post(orders, h=staff).status_code == 403


def test_foreign_item():
    assert post(draft() + "/kalemler", item, other).status_code == 403


def test_foreign_confirm():
    assert post(draft() + "/onayla", h=other).status_code == 403


def test_foreign_cancel():
    assert move(order(), "iptal", other).status_code == 403


def test_role():
    assert move(order(), "hazirlaniyor", owner).status_code == 403


def test_history():
    order()
    assert client.get(orders + "/benim", headers=other).json() == []


def test_price():
    p = draft()
    post(p + "/kalemler", {**item, "fiyat": 1})
    assert post(p + "/onayla").json()["toplam"] == 5000
    assert post(p + "/onayla").status_code == 409


def test_rollback():
    p = draft()
    for i in (1, 2):
        post(p + "/kalemler", {**item, "urunId": i})
    assert post(p + "/onayla").status_code == 409
    assert client.get(p + "/kalemler", headers=owner).json()[0]["birimFiyat"] == 0


def test_empty():
    assert post(draft() + "/onayla").status_code == 409


def test_limit():
    assert post(orders + "/tek", {"kalemler": [item] * 31}).status_code == 422


def test_not_found():
    assert post("/siparisler/999/onayla").status_code == 404


def test_progress():
    p = order()
    assert move(p, "hazir").status_code == 409
    assert move(p, "hazirlaniyor").status_code == 200
    assert move(p, "iptal", owner).status_code == 409
    assert move(p, "hazir").status_code == 200
    assert move(p, "alindi").status_code == 409
    assert move(p, "teslim").status_code == 200
    assert client.get("/rapor", headers=staff).json() == dict(
        ciro=5000, sayi=1, urunler=[dict(ad="Pizza", adet=2)]
    )


def test_cancel():
    assert move(order(), "iptal", owner).status_code == 200


def test_past():
    assert post(book, {**reservation, "tarih": "2000-01-01"}).status_code == 422


def test_capacity():
    assert post(book, {**reservation, "kisi": 3}).status_code == 409


def test_race():
    with ThreadPoolExecutor(2) as pool:
        assert sorted(
            pool.map(lambda h: post(book, reservation, h).status_code, [owner, other])
        ) == [201, 409]


def test_rebook():
    post(book, reservation)
    assert client.delete(book + "/1", headers=other).status_code == 403
    assert client.delete(book + "/1", headers=owner).status_code == 204
    assert post(book, reservation, other).status_code == 201


def test_rate():
    for i in range(12):
        auth("ali")
    assert client.post("/auth/token", data=credentials).status_code == 429


def test_menu_ve_guvenlik_basliklari():
    yanit = client.get("/menu")
    assert yanit.json()[0]["urunler"][0]["ad"] == "Pizza"
    assert yanit.headers["X-Frame-Options"] == "DENY"


def test_govde_siniri():
    yanit = client.post("/siparisler/tek", content=b"x" * 65537, headers=owner)
    assert yanit.status_code == 413


def test_gecersiz_soket():
    from starlette.websockets import WebSocketDisconnect

    with client.websocket_connect("/canli") as ws:
        ws.send_text("gecersiz")
        with pytest.raises(WebSocketDisconnect) as hata:
            ws.receive_text()
        assert hata.value.code == 1008


def test_masa_arama():
    sorgu = {k: v for k, v in reservation.items() if k != "masaId"}
    assert len(client.get("/masalar/musait", params=sorgu).json()) == 1
    post(book, reservation)
    assert client.get("/masalar/musait", params=sorgu).json() == []
