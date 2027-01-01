from fastapi import (
    Depends,
)
from fastapi.security import OAuth2PasswordBearer

from app.depo import Depo
from app.guvenlik import dogrula, kimlik_dogrula
from app.veritabani import oturum

DB = Depends(oturum)


def mevcut_kullanici(
    token=Depends(OAuth2PasswordBearer(tokenUrl="/auth/token")), db=DB
):
    return kimlik_dogrula(token, db)


def rol_gerekli(*roller):
    def require(kullanici=Depends(mevcut_kullanici)):
        dogrula(kullanici.rol in roller, 403, "Bu işlem için yetkiniz yok.")
        return kullanici

    return Depends(require)


admin = rol_gerekli("admin")
personel = rol_gerekli("personel", "admin")
musteri = rol_gerekli("musteri")


def depo_getir(db=DB):
    return Depo(db)


DEPO = Depends(depo_getir)
