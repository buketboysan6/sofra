from fastapi import (
    APIRouter,
    Query,
)

from app.bagimliliklar import DEPO, musteri, personel
from app.depo import Depo
from app.modeller import (
    MasaCikti,
    MasaGirdi,
    RezervasyonCikti,
    RezervasyonGirdi,
    SaatDilimi,
    date,
)

router = APIRouter(tags=["rezervasyonlar"])


@router.get("/masalar", response_model=list[MasaCikti])
def masalar(kullanici=personel, depo: Depo = DEPO):
    return depo.masalar()


@router.post("/masalar", response_model=MasaCikti, status_code=201)
def masa_ekle(veri: MasaGirdi, kullanici=personel, depo: Depo = DEPO):
    return depo.masa_ekle(veri)


@router.get("/masalar/musait", response_model=list[MasaCikti])
def masa_ara(
    tarih: date,
    saatDilimi: SaatDilimi,
    kisi: int = Query(ge=1, le=100),
    depo: Depo = DEPO,
):
    return depo.masa_ara(tarih, saatDilimi, kisi)


@router.post("/rezervasyonlar", response_model=RezervasyonCikti, status_code=201)
def rezervasyon_yap(veri: RezervasyonGirdi, kullanici=musteri, depo: Depo = DEPO):
    return depo.rezervasyon_yap(veri, kullanici)


@router.get("/rezervasyonlar/benim", response_model=list[RezervasyonCikti])
def rezervasyonlarim(kullanici=musteri, depo: Depo = DEPO):
    return depo.rezervasyonlarim(kullanici)


@router.get("/rezervasyonlar", response_model=list[RezervasyonCikti])
def gunun_rezervasyonlari(tarih: date, kullanici=personel, depo: Depo = DEPO):
    return depo.gunun_rezervasyonlari(tarih)


@router.delete("/rezervasyonlar/{id}", status_code=204)
def rezervasyon_iptal(id: int, kullanici=musteri, depo: Depo = DEPO):
    return depo.rezervasyon_iptal(id, kullanici)


@router.get("/masalar/plan", response_model=list[MasaCikti])
def plan(depo: Depo = DEPO):
    return depo.masalar()
