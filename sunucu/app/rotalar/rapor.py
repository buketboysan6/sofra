from fastapi import APIRouter

from app.bagimliliklar import DEPO, personel
from app.depo import Depo
from app.modeller import GunlukRapor

router = APIRouter(tags=["rapor"])


@router.get("/rapor", response_model=GunlukRapor)
def gunluk_rapor(kullanici=personel, depo: Depo = DEPO):
    return depo.gunluk_rapor()
