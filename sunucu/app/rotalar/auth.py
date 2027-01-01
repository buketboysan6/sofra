from datetime import timedelta, timezone

import bcrypt
import jwt
from fastapi import (
    APIRouter,
    Depends,
    Form,
    Request,
)
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.ayarlar import ayarlar
from app.bagimliliklar import DB
from app.depo import Depo
from app.guvenlik import dogrula
from app.hiz_siniri import giris_sinirini_denetle
from app.modeller import (
    Belirtec,
    KayitGirdi,
    KullaniciCikti,
    datetime,
)
from app.orm_modeller import (
    KullaniciDB,
)

router = APIRouter(tags=["auth"])


@router.post("/auth/kayit", response_model=KullaniciCikti, status_code=201)
def kayit(veri: KayitGirdi = Form(), db=DB):
    dogrula(veri.username.casefold() != "admin", 409, "Bu ad yöneticiye ayrılmıştır.")
    dogrula(len(veri.password.encode()) <= 72, 422, "Şifre en fazla 72 bayt olabilir.")
    return Depo(db).kaydet(
        KullaniciDB(
            username=veri.username,
            password=bcrypt.hashpw(veri.password.encode(), bcrypt.gensalt()),
        ),
    )


@router.post("/auth/token", response_model=Belirtec)
def giris(request: Request, veri: OAuth2PasswordRequestForm = Depends(), db=DB):
    giris_sinirini_denetle(request.client.host if request.client else "yerel")
    kullanici = db.scalar(
        select(KullaniciDB).where(KullaniciDB.username == veri.username)
    )
    dogrula(
        kullanici
        and len(veri.password.encode()) <= 72
        and bcrypt.checkpw(veri.password.encode(), kullanici.password),
        401,
        "Kullanıcı adı veya şifre yanlış.",
    )
    token = jwt.encode(
        {
            "sub": str(kullanici.id),
            "exp": datetime.now(timezone.utc) + timedelta(hours=4),
        },
        ayarlar.secret_key,
        algorithm="HS256",
    )
    return Belirtec(
        **KullaniciCikti.model_validate(kullanici).model_dump(), access_token=token
    )
