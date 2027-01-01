from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    Query,
)

from app.bagimliliklar import DEPO, admin, mevcut_kullanici, musteri, personel
from app.depo import Depo
from app.modeller import (
    DurumGirdi,
    KalemCikti,
    KalemGirdi,
    SepetGirdi,
    SiparisCikti,
)

router = APIRouter(tags=["siparisler"])


@router.post("/siparisler", response_model=SiparisCikti, status_code=201)
def taslak_ac(kullanici=musteri, depo: Depo = DEPO):
    return depo.taslak_ac(kullanici)


@router.post("/siparisler/tek", response_model=SiparisCikti, status_code=201)
def tek_istekte_siparis(
    veri: SepetGirdi, gorevler: BackgroundTasks, kullanici=musteri, depo: Depo = DEPO
):
    return depo.tek_istekte_siparis(veri, gorevler, kullanici)


@router.post("/siparisler/{id}/kalemler", response_model=KalemCikti, status_code=201)
def kalem_yaz(id: int, veri: KalemGirdi, kullanici=musteri, depo: Depo = DEPO):
    return depo.kalem_yaz(id, veri, kullanici)


@router.get("/siparisler/{id}/kalemler", response_model=list[KalemCikti])
def kalemler(id: int, kullanici=Depends(mevcut_kullanici), depo: Depo = DEPO):
    return depo.kalemler(id, kullanici)


@router.post("/siparisler/{id}/onayla", response_model=SiparisCikti)
def siparis_onayla(
    id: int, gorevler: BackgroundTasks, kullanici=musteri, depo: Depo = DEPO
):
    return depo.siparis_onayla(id, gorevler, kullanici)


@router.patch("/siparisler/{id}/durum", response_model=SiparisCikti)
def durum_degistir(
    id: int,
    veri: DurumGirdi,
    gorevler: BackgroundTasks,
    kullanici=Depends(mevcut_kullanici),
    depo: Depo = DEPO,
):
    return depo.durum_degistir(id, veri, gorevler, kullanici)


@router.get("/siparisler/aktif", response_model=list[SiparisCikti])
def aktif_siparisler(kullanici=personel, depo: Depo = DEPO):
    return depo.aktif_siparisler()


@router.get("/siparisler/benim", response_model=list[SiparisCikti])
def siparislerim(
    sayfa: int = Query(1, ge=1),
    boyut: int = Query(20, ge=1, le=100),
    kullanici=musteri,
    depo: Depo = DEPO,
):
    return depo.siparislerim(sayfa, boyut, kullanici)


@router.get("/admin/loglar")
def loglar(
    siparis_id: int | None = Query(None, ge=1),
    sayfa: int = Query(1, ge=1),
    kullanici=admin,
    depo: Depo = DEPO,
):
    return depo.loglar(siparis_id, sayfa)
