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


def test_tek_istek_atomik():
    from app.orm_modeller import SiparisDB, KalemDB
    from sqlalchemy import select

    sonuc = post(orders + "/tek", {"kalemler": [item, {"urunId": 2, "adet": 1}]})
    assert sonuc.status_code == 409
    with Session(engine) as db:
        assert db.scalar(select(SiparisDB)) is None
        assert db.scalar(select(KalemDB)) is None
    sonuc = post(orders + "/tek", {"kalemler": [dict(item, fiyat=1)] * 30})
    assert sonuc.status_code == 201
    assert sonuc.json()["toplam"] == 150000


def test_taslak_kalem_siniri():
    yol = draft() + "/kalemler"
    for _ in range(30):
        assert post(yol, item).status_code == 201
    assert post(yol, item).status_code == 422
    assert len(client.get(yol, headers=owner).json()) == 30


def test_kismi_indeks_dogrudan():
    from app.orm_modeller import RezervasyonDB
    from sqlalchemy.exc import IntegrityError

    assert post(book, reservation).status_code == 201
    # Uygulama denetiminden bağımsız olarak SQLite kısıtını doğrula.
    with Session(engine) as db:
        db.add(
            RezervasyonDB(
                kullanici_id=2,
                masa_id=1,
                tarih=reservation["tarih"],
                saat_dilimi="19:00",
                kisi=2,
            )
        )
        with pytest.raises(IntegrityError, match="UNIQUE constraint failed"):
            db.commit()
    assert post(book, dict(reservation, saatDilimi="20:30"), other).status_code == 201


def teslim_et(yol):
    for durum in ("hazirlaniyor", "hazir", "teslim"):
        assert move(yol, durum).status_code == 200


def test_rapor_urun_adi_degisse_de_birlestirir():
    teslim_et(order())
    with Session(engine) as db:
        db.get(Product, 1).ad = "Pizza yeni"
        db.commit()
    teslim_et(order())
    order()
    assert client.get("/rapor", headers=staff).json() == dict(
        ciro=10000, sayi=2, urunler=[dict(ad="Pizza yeni", adet=4)]
    )


def test_rapor_ilk_bes_ve_tarih():
    from datetime import timedelta
    from app.orm_modeller import SiparisDB
    from app.veritabani import now

    teslim_et(order())
    with Session(engine) as db:
        db.get(SiparisDB, 1).zaman = now() - timedelta(days=1)
        for i in range(3, 9):
            db.add(
                Product(
                    id=i, ad=f"Yemek {i}", kategori_id=1, fiyat=100, aciklama="Test"
                )
            )
        db.commit()
    cevap = post(
        orders + "/tek", {"kalemler": [dict(urunId=i, adet=i) for i in range(3, 9)]}
    )
    teslim_et(orders + "/" + str(cevap.json()["id"]))
    assert client.get("/rapor", headers=staff).json() == dict(
        ciro=3300,
        sayi=1,
        urunler=[dict(ad=f"Yemek {i}", adet=i) for i in (8, 7, 6, 5, 4)],
    )
    assert client.get("/rapor", headers=owner).status_code == 403


def test_stok_ve_fiyat_onay_aninda():
    yol = draft()
    post(yol + "/kalemler", item)
    urun = client.get("/menu").json()[0]["urunler"][0]
    assert (
        client.put("/urunler/1", headers=staff, json=dict(urun, fiyat=3500)).status_code
        == 200
    )
    assert post(yol + "/onayla").json()["toplam"] == 7000
    assert (
        client.patch(
            "/urunler/1/mevcut", headers=staff, json={"mevcut": False}
        ).status_code
        == 200
    )
    assert post(orders + "/tek", {"kalemler": [item]}).status_code == 409


def test_bildirim_yalniz_sahibi_ve_personel(monkeypatch):
    from app.ws import yonetici
    import asyncio
    from unittest.mock import AsyncMock

    sahip, personel, diger = AsyncMock(), AsyncMock(), AsyncMock()
    monkeypatch.setattr(
        yonetici,
        "baglantilar",
        {sahip: (1, "musteri"), personel: (3, "personel"), diger: (2, "musteri")},
    )
    asyncio.run(yonetici.bildir(1))
    sahip.send_text.assert_awaited_once_with("yenile")
    personel.send_text.assert_awaited_once_with("yenile")
    diger.send_text.assert_not_awaited()


def test_admin_logs():
    with Session(engine) as db:
        db.add(User(username="admin", password=password, rol="admin"))
        db.commit()
    admin = auth("admin")
    path = order()
    for h, code in [({}, 401), (staff, 403), (owner, 403)]:
        assert client.get("/admin/loglar", headers=h).status_code == code
    for status, code in [("hazir", 409), ("hazirlaniyor", 200)]:
        assert client.patch(path+"/durum", headers=admin, json={"durum":status}).status_code == code
    logs = client.get("/admin/loglar?siparis_id=1", headers=admin).json()
    assert [(x["username"], x["onceki"], x["durum"]) for x in logs] == [
        ("admin", "alindi", "hazirlaniyor"), ("deniz", "taslak", "alindi")
    ]


def test_public_plan():
    assert client.get("/masalar/plan").json() == [{"id":1, "ad":"Cam", "kapasite":2}]
