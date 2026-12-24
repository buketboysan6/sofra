from fastapi import APIRouter

from app.bagimliliklar import DEPO, personel
from app.depo import Depo

router = APIRouter(tags=["rapor"])


@router.get("/rapor")
def gunluk_rapor(kullanici=personel, depo: Depo = DEPO):
    return depo.gunluk_rapor()
