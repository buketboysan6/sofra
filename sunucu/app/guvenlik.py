import jwt
from fastapi import (
    HTTPException,
)

from app.ayarlar import ayarlar
from app.orm_modeller import (
    KullaniciDB,
)


def dogrula(ok, code=409, msg="Bu işlem mevcut durumda yapılamaz."):
    if not ok:
        raise HTTPException(code, msg)


def kimlik_dogrula(token, db):
    try:
        kullanici = db.get(
            KullaniciDB,
            int(
                jwt.decode(
                    token,
                    ayarlar.secret_key,
                    algorithms=["HS256"],
                    options={"require": ["exp", "sub"]},
                )["sub"]
            ),
        )
    except (jwt.InvalidTokenError, ValueError, KeyError):
        kullanici = None
    dogrula(kullanici, 401, "Yeniden giriş yapın.")
    return kullanici
