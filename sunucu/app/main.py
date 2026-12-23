import bcrypt, jwt, time
from collections import defaultdict, deque
from threading import Lock
from datetime import timedelta, timezone
from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Query,
    Request,
    WebSocket,
    WebSocketDisconnect,
    BackgroundTasks,
    Form,
)
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy import select, text, func
from sqlalchemy.exc import IntegrityError
from .models import (
    Base,
    engine,
    Session,
    User,
    Product,
    Category,
    Order,
    Line,
    Booking,
    Table,
    settings,
    now,
)
from .schemas import (
    Account,
    Public,
    Token,
    Menu,
    Food,
    FoodOut,
    Stock,
    Item,
    Detail,
    Basket,
    State,
    Receipt,
    Desk,
    DeskOut,
    Reservation,
    Confirmation,
    Slot,
    Name,
    date,
    datetime,
)

app = FastAPI(title="Sofra")
Base.metadata.create_all(engine)


@app.middleware("http")
async def security(request: Request, call_next):
    response = await call_next(request)
    response.headers.update(
        {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "no-referrer",
            "Cache-Control": "no-store",
        }
    )
    return response


@app.exception_handler(RequestValidationError)
async def invalid(_, exc):
    return JSONResponse(
        {
            "detail": "Alanları kontrol edin: "
            + ", ".join(str(e["loc"][-1]) for e in exc.errors())
        },
        422,
    )


@app.exception_handler(IntegrityError)
async def duplicate(_, exc):
    return JSONResponse({"detail": "Bu kayıt zaten mevcut."}, 409)


def check(ok, code=409, msg="Bu işlem mevcut durumda yapılamaz."):
    if not ok:
        raise HTTPException(code, msg)


def session(request: Request):
    with Session(engine, expire_on_commit=False) as db:
        # SQLite yazıcı kilidini ilk okumadan önce al.
        if request.method not in ("GET", "HEAD") and request.url.path != "/auth/token":
            db.execute(text("BEGIN IMMEDIATE"))
        yield db


DB = Depends(session)


def get(db, model, id):
    obj = db.get(model, id)
    check(obj, 404, "Kayıt bulunamadı.")
    return obj


def save(db, obj):
    db.add(obj)
    db.commit()
    return obj


@app.post("/auth/kayit", response_model=Public, status_code=201)
def register(data: Account = Form(), db=DB):
    check(len(data.password.encode()) <= 72, 422, "Şifre en fazla 72 bayt olabilir.")
    return save(
        db,
        User(
            username=data.username,
            password=bcrypt.hashpw(data.password.encode(), bcrypt.gensalt()),
        ),
    )


attempts = defaultdict(deque)
lock = Lock()


@app.post("/auth/token", response_model=Token)
def login(request: Request, data: OAuth2PasswordRequestForm = Depends(), db=DB):
    with lock:
        q = attempts[request.client.host]
        while q and time.monotonic() - q[0] > 60:
            q.popleft()
        check(len(q) < 15, 429, "Bir dakika sonra tekrar deneyin.")
        q.append(time.monotonic())
    u = db.scalar(select(User).where(User.username == data.username))
    check(
        u
        and len(data.password.encode()) <= 72
        and bcrypt.checkpw(data.password.encode(), u.password),
        401,
        "Kullanıcı adı veya şifre yanlış.",
    )
    token = jwt.encode(
        {"sub": str(u.id), "exp": datetime.now(timezone.utc) + timedelta(hours=4)},
        settings.secret_key,
        algorithm="HS256",
    )
    return Token(**Public.model_validate(u).model_dump(), access_token=token)


def identify(token, db):
    try:
        u = db.get(
            User,
            int(jwt.decode(token, settings.secret_key, algorithms=["HS256"])["sub"]),
        )
    except (jwt.InvalidTokenError, ValueError, KeyError):
        u = None
    check(u, 401, "Yeniden giriş yapın.")
    return u


def current(token=Depends(OAuth2PasswordBearer(tokenUrl="/auth/token")), db=DB):
    return identify(token, db)


def role(name):
    def require(u=Depends(current)):
        check(u.rol == name, 403, "Bu işlem için yetkiniz yok.")
        return u

    return Depends(require)


staff = role("personel")
customer = role("musteri")


@app.get("/menu", response_model=list[Menu])
def menu(db=DB):
    return db.scalars(select(Category).order_by(Category.id)).all()


@app.post("/kategoriler", response_model=Menu, status_code=201)
def category(data: Name, u=staff, db=DB):
    return save(db, Category(ad=data.ad))


@app.post("/urunler", response_model=FoodOut, status_code=201)
def add(data: Food, u=staff, db=DB):
    get(db, Category, data.kategori_id)
    return save(db, Product(**data.model_dump()))


@app.put("/urunler/{id}", response_model=FoodOut)
def edit(id: int, data: Food, u=staff, db=DB):
    get(db, Category, data.kategori_id)
    p = get(db, Product, id)
    for k, v in data.model_dump().items():
        setattr(p, k, v)
    return save(db, p)


@app.patch("/urunler/{id}/mevcut", response_model=FoodOut)
def toggle(id: int, data: Stock, u=staff, db=DB):
    p = get(db, Product, id)
    p.mevcut = data.mevcut
    return save(db, p)


clients = {}


@app.websocket("/canli")
async def live(ws: WebSocket):
    await ws.accept()
    try:
        token = await ws.receive_text()
        with Session(engine) as db:
            u = identify(token, db)
            clients[ws] = (u.id, u.rol)
        while True:
            await ws.receive_text()
    except HTTPException:
        await ws.close(1008)
    except WebSocketDisconnect:
        pass
    finally:
        clients.pop(ws, None)


async def notify(owner):
    for ws, (uid, r) in list(clients.items()):
        if uid == owner or r == "personel":
            try:
                await ws.send_text("yenile")
            except (RuntimeError, OSError, WebSocketDisconnect):
                clients.pop(ws, None)


def owned(db, id, u):
    o = get(db, Order, id)
    check(o.kullanici_id == u.id or u.rol == "personel", 403, "Sipariş size ait değil.")
    return o


def append(db, o, item):
    check(o.durum == "taslak")
    check(len(o.kalemler) < 30, 422, "En fazla 30 kalem eklenebilir.")
    p = get(db, Product, item.urun_id)
    line = Line(**item.model_dump(), ad=p.ad)
    o.kalemler.append(line)
    return line


def confirm(db, o, tasks):
    check(o.durum == "taslak" and o.kalemler)
    for line in o.kalemler:
        p = get(db, Product, line.urun_id)
        check(p.mevcut, 409, p.ad + " tükendi.")
        line.ad = p.ad
        line.birim_fiyat = p.fiyat
        o.toplam += p.fiyat * line.adet
    o.durum = "alindi"
    o.zaman = now()
    save(db, o)
    tasks.add_task(notify, o.kullanici_id)
    return o


@app.post("/siparisler", response_model=Receipt, status_code=201)
def draft(u=customer, db=DB):
    return save(db, Order(kullanici_id=u.id))


@app.post("/siparisler/tek", response_model=Receipt, status_code=201)
def single(data: Basket, tasks: BackgroundTasks, u=customer, db=DB):
    o = Order(kullanici_id=u.id, durum="taslak", toplam=0)
    for item in data.kalemler:
        append(db, o, item)
    return confirm(db, o, tasks)


@app.post("/siparisler/{id}/kalemler", response_model=Detail, status_code=201)
def insert(id: int, data: Item, u=customer, db=DB):
    return save(db, append(db, owned(db, id, u), data))


@app.get("/siparisler/{id}/kalemler", response_model=list[Detail])
def lines(id: int, u=Depends(current), db=DB):
    return owned(db, id, u).kalemler


@app.post("/siparisler/{id}/onayla", response_model=Receipt)
def approve(id: int, tasks: BackgroundTasks, u=customer, db=DB):
    return confirm(db, owned(db, id, u), tasks)


moves = {
    "alindi": ["hazirlaniyor", "iptal"],
    "hazirlaniyor": ["hazir"],
    "hazir": ["teslim"],
}


@app.patch("/siparisler/{id}/durum", response_model=Receipt)
def change(id: int, data: State, tasks: BackgroundTasks, u=Depends(current), db=DB):
    o = owned(db, id, u)
    check(
        u.rol == "personel" or data.durum == "iptal",
        403,
        "Yalnızca iptal edebilirsiniz.",
    )
    check(data.durum in moves.get(o.durum, []))
    o.durum = data.durum
    save(db, o)
    tasks.add_task(notify, o.kullanici_id)
    return o


@app.get("/siparisler/aktif", response_model=list[Receipt])
def active(u=staff, db=DB):
    return db.scalars(
        select(Order)
        .where(Order.durum.in_(list(moves)))
        .order_by(Order.zaman, Order.id)
    ).all()


@app.get("/siparisler/benim", response_model=list[Receipt])
def mine(
    sayfa: int = Query(1, ge=1), boyut: int = Query(20, ge=1, le=100), u=customer, db=DB
):
    return db.scalars(
        select(Order)
        .where(Order.kullanici_id == u.id, Order.durum != "taslak")
        .order_by(Order.zaman.desc())
        .offset((sayfa - 1) * boyut)
        .limit(boyut)
    ).all()


@app.get("/masalar", response_model=list[DeskOut])
def desks(u=staff, db=DB):
    return db.scalars(select(Table)).all()


@app.post("/masalar", response_model=DeskOut, status_code=201)
def desk(data: Desk, u=staff, db=DB):
    return save(db, Table(**data.model_dump()))


def free(db, day, slot, n):
    check(day >= now().date(), 422, "Geçmiş tarih seçilemez.")
    busy = select(Booking.masa_id).where(
        Booking.tarih == str(day), Booking.saat_dilimi == slot, Booking.durum == "aktif"
    )
    return db.scalars(
        select(Table)
        .where(Table.kapasite >= n, Table.id.not_in(busy))
        .order_by(Table.kapasite)
    ).all()


@app.get("/masalar/musait", response_model=list[DeskOut])
def search(tarih: date, saatDilimi: Slot, kisi: int = Query(ge=1, le=100), db=DB):
    return free(db, tarih, saatDilimi, kisi)


@app.post("/rezervasyonlar", response_model=Confirmation, status_code=201)
def book(data: Reservation, u=customer, db=DB):
    t = get(db, Table, data.masa_id)
    check(
        t in free(db, data.tarih, data.saat_dilimi, data.kisi),
        409,
        "Masa dolu veya kapasitesi yetersiz.",
    )
    return save(db, Booking(**data.model_dump(mode="json"), kullanici_id=u.id))


@app.get("/rezervasyonlar/benim", response_model=list[Confirmation])
def bookings(u=customer, db=DB):
    return db.scalars(
        select(Booking).where(Booking.kullanici_id == u.id).order_by(Booking.id.desc())
    ).all()


@app.get("/rezervasyonlar", response_model=list[Confirmation])
def daily(tarih: date, u=staff, db=DB):
    return db.scalars(
        select(Booking).where(Booking.tarih == str(tarih)).order_by(Booking.saat_dilimi)
    ).all()


@app.delete("/rezervasyonlar/{id}", status_code=204)
def cancel(id: int, u=customer, db=DB):
    b = get(db, Booking, id)
    check(b.kullanici_id == u.id, 403, "Rezervasyon size ait değil.")
    check(b.durum == "aktif")
    b.durum = "iptal"
    db.commit()


@app.get("/rapor")
def report(u=staff, db=DB):
    cond = [func.date(Order.zaman) == str(now().date()), Order.durum == "teslim"]
    count, total = db.execute(
        select(func.count(Order.id), func.sum(Order.toplam)).where(*cond)
    ).one()
    amount = func.sum(Line.adet)
    top = db.execute(
        select(Line.ad, amount)
        .join(Order)
        .where(*cond)
        .group_by(Line.urun_id, Line.ad)
        .order_by(amount.desc())
        .limit(5)
    )
    return {
        "ciro": total or 0,
        "sayi": count,
        "urunler": [dict(ad=a, adet=n) for a, n in top],
    }
