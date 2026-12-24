from fastapi import APIRouter

from app.bagimliliklar import DEPO, personel
from app.depo import Depo
from app.modeller import (
    AdGirdi,
    Menu,
    StokGirdi,
    UrunCikti,
    UrunGirdi,
)

router = APIRouter(tags=["menu_getir"])


@router.get("/menu", response_model=list[Menu])
def menu_getir(depo: Depo = DEPO):
    return depo.menu_getir()


@router.post("/kategoriler", response_model=Menu, status_code=201)
def kategori_ekle(veri: AdGirdi, kullanici=personel, depo: Depo = DEPO):
    return depo.kategori_ekle(veri)


@router.post("/urunler", response_model=UrunCikti, status_code=201)
def urun_ekle(veri: UrunGirdi, kullanici=personel, depo: Depo = DEPO):
    return depo.urun_ekle(veri)


@router.put("/urunler/{id}", response_model=UrunCikti)
def urun_guncelle(id: int, veri: UrunGirdi, kullanici=personel, depo: Depo = DEPO):
    return depo.urun_guncelle(id, veri)


@router.patch("/urunler/{id}/mevcut", response_model=UrunCikti)
def stok_degistir(id: int, veri: StokGirdi, kullanici=personel, depo: Depo = DEPO):
    return depo.stok_degistir(id, veri)
