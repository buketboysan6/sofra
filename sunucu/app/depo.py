from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.guvenlik import dogrula
from app.orm_modeller import (
    KalemDB,
    KategoriDB,
    MasaDB,
    RezervasyonDB,
    SiparisDB,
    SiparisLogDB,
    KullaniciDB,
    UrunDB,
)
from app.veritabani import now
from app.ws.yonetici import bildir

GECISLER = {
    "alindi": ["hazirlaniyor", "iptal"],
    "hazirlaniyor": ["hazir"],
    "hazir": ["teslim"],
}


class Depo:
    """Bir HTTP isteği boyunca aynı SQLAlchemy oturumunu kullanır."""

    def __init__(self, db: Session):
        self.db = db

    def getir(self, model, id):
        kayit = self.db.get(model, id)
        dogrula(kayit, 404, "Kayıt bulunamadı.")
        return kayit

    def kaydet(self, kayit):
        self.db.add(kayit)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise
        return kayit

    def menu_getir(self):
        return self.db.scalars(select(KategoriDB).order_by(KategoriDB.id)).all()

    def kategori_ekle(self, veri):
        return self.kaydet(KategoriDB(ad=veri.ad))

    def urun_ekle(self, veri):
        self.getir(KategoriDB, veri.kategori_id)
        return self.kaydet(UrunDB(**veri.model_dump()))

    def urun_guncelle(self, id, veri):
        self.getir(KategoriDB, veri.kategori_id)
        urun = self.getir(UrunDB, id)
        for k, v in veri.model_dump().items():
            setattr(urun, k, v)
        return self.kaydet(urun)

    def stok_degistir(self, id, veri):
        urun = self.getir(UrunDB, id)
        urun.mevcut = veri.mevcut
        return self.kaydet(urun)

    def siparis_getir(self, id, kullanici):
        siparis = self.getir(SiparisDB, id)
        dogrula(
            siparis.kullanici_id == kullanici.id or kullanici.rol in ("personel", "admin"),
            403,
            "Sipariş size ait değil.",
        )
        return siparis

    def kalem_ekle(self, siparis, girdi):
        dogrula(siparis.durum == "taslak")
        dogrula(len(siparis.kalemler) < 30, 422, "En fazla 30 kalem eklenebilir.")
        urun = self.getir(UrunDB, girdi.urun_id)
        kalem = KalemDB(**girdi.model_dump(), ad=urun.ad)
        siparis.kalemler.append(kalem)
        return kalem

    def onayla(self, siparis, gorevler):
        # Tüm fiyatlar sunucudan alınır. Son kalem de doğrulanmadan commit yapılmaz.
        dogrula(siparis.durum == "taslak" and siparis.kalemler)
        for kalem in siparis.kalemler:
            urun = self.getir(UrunDB, kalem.urun_id)
            dogrula(urun.mevcut, 409, urun.ad + " tükendi.")
            kalem.ad = urun.ad
            kalem.birim_fiyat = urun.fiyat
            siparis.toplam += urun.fiyat * kalem.adet
        self.logla(siparis, "alindi", siparis.kullanici_id)
        siparis.zaman = now()
        self.kaydet(siparis)
        gorevler.add_task(bildir, siparis.kullanici_id)
        return siparis

    def taslak_ac(self, kullanici):
        return self.kaydet(SiparisDB(kullanici_id=kullanici.id))

    def tek_istekte_siparis(self, veri, gorevler, kullanici):
        siparis = SiparisDB(kullanici_id=kullanici.id, durum="taslak", toplam=0)
        for girdi in veri.kalemler:
            self.kalem_ekle(siparis, girdi)
        return self.onayla(siparis, gorevler)

    def kalem_yaz(self, id, veri, kullanici):
        return self.kaydet(self.kalem_ekle(self.siparis_getir(id, kullanici), veri))

    def kalemler(self, id, kullanici):
        return self.siparis_getir(id, kullanici).kalemler

    def siparis_onayla(self, id, gorevler, kullanici):
        return self.onayla(self.siparis_getir(id, kullanici), gorevler)

    def durum_degistir(self, id, veri, gorevler, kullanici):
        siparis = self.siparis_getir(id, kullanici)
        dogrula(
            kullanici.rol in ("personel", "admin") or veri.durum == "iptal",
            403,
            "Yalnızca iptal edebilirsiniz.",
        )
        dogrula(veri.durum in GECISLER.get(siparis.durum, []))
        self.logla(siparis, veri.durum, kullanici.id)
        self.kaydet(siparis)
        gorevler.add_task(bildir, siparis.kullanici_id)
        return siparis

    def aktif_siparisler(self):
        return self.db.scalars(
            select(SiparisDB)
            .where(SiparisDB.durum.in_(list(GECISLER)))
            .order_by(SiparisDB.zaman, SiparisDB.id)
        ).all()

    def siparislerim(self, sayfa, boyut, kullanici):
        return self.db.scalars(
            select(SiparisDB)
            .where(SiparisDB.kullanici_id == kullanici.id, SiparisDB.durum != "taslak")
            .order_by(SiparisDB.zaman.desc())
            .offset((sayfa - 1) * boyut)
            .limit(boyut)
        ).all()

    def masalar(self):
        return self.db.scalars(select(MasaDB)).all()

    def masa_ekle(self, veri):
        return self.kaydet(MasaDB(**veri.model_dump()))

    def musait_masalar(self, tarih, dilim, n):
        dogrula(tarih >= now().date(), 422, "Geçmiş tarih seçilemez.")
        dolu = select(RezervasyonDB.masa_id).where(
            RezervasyonDB.tarih == str(tarih),
            RezervasyonDB.saat_dilimi == dilim,
            RezervasyonDB.durum == "aktif",
        )
        return self.db.scalars(
            select(MasaDB)
            .where(MasaDB.kapasite >= n, MasaDB.id.not_in(dolu))
            .order_by(MasaDB.kapasite)
        ).all()

    def masa_ara(self, tarih, saatDilimi, kisi):
        return self.musait_masalar(tarih, saatDilimi, kisi)

    def rezervasyon_yap(self, veri, kullanici):
        # Aramadan sonra masa dolmuş olabilir. Yazma kilidi altında tekrar kontrol et.
        masa = self.getir(MasaDB, veri.masa_id)
        dogrula(
            masa in self.musait_masalar(veri.tarih, veri.saat_dilimi, veri.kisi),
            409,
            "Masa dolu veya kapasitesi yetersiz.",
        )
        return self.kaydet(
            RezervasyonDB(**veri.model_dump(mode="json"), kullanici_id=kullanici.id)
        )

    def rezervasyonlarim(self, kullanici):
        return self.db.scalars(
            select(RezervasyonDB)
            .where(RezervasyonDB.kullanici_id == kullanici.id)
            .order_by(RezervasyonDB.id.desc())
        ).all()

    def gunun_rezervasyonlari(self, tarih):
        return self.db.scalars(
            select(RezervasyonDB)
            .where(RezervasyonDB.tarih == str(tarih))
            .order_by(RezervasyonDB.saat_dilimi)
        ).all()

    def rezervasyon_iptal(self, id, kullanici):
        rezervasyon = self.getir(RezervasyonDB, id)
        dogrula(
            rezervasyon.kullanici_id == kullanici.id, 403, "Rezervasyon size ait değil."
        )
        dogrula(rezervasyon.durum == "aktif")
        rezervasyon.durum = "iptal"
        self.db.commit()

    def gunluk_rapor(self):
        kosullar = [
            func.date(SiparisDB.zaman) == str(now().date()),
            SiparisDB.durum == "teslim",
        ]
        sayi, ciro = self.db.execute(
            select(func.count(SiparisDB.id), func.sum(SiparisDB.toplam)).where(
                *kosullar
            )
        ).one()
        adet_toplami = func.sum(KalemDB.adet)
        ilk_bes = self.db.execute(
            # Ürün adı değişse bile aynı kimliğin satışları birlikte sayılır.
            select(UrunDB.ad, adet_toplami)
            .select_from(KalemDB)
            .join(SiparisDB)
            .join(UrunDB)
            .where(*kosullar)
            .group_by(UrunDB.id, UrunDB.ad)
            .order_by(adet_toplami.desc(), UrunDB.id)
            .limit(5)
        )
        return {
            "ciro": ciro or 0,
            "sayi": sayi,
            "urunler": [dict(ad=a, adet=n) for a, n in ilk_bes],
        }

    def logla(self, siparis, durum, yapan_id):
        # Tek istekte oluşturulan sipariş için de kimlik üret. Commit çağırana ait.
        self.db.add(siparis)
        self.db.flush()
        self.db.add(SiparisLogDB(
            siparis_id=siparis.id, yapan_id=yapan_id,
            onceki=siparis.durum, durum=durum,
        ))
        siparis.durum = durum

    def loglar(self, siparis_id, sayfa):
        log = SiparisLogDB
        sorgu = select(
            log.id, log.siparis_id.label("siparisId"), log.zaman, log.onceki,
            log.durum, KullaniciDB.username, SiparisDB.toplam,
        ).join(KullaniciDB, log.yapan_id == KullaniciDB.id).join(
            SiparisDB, log.siparis_id == SiparisDB.id
        )
        if siparis_id:
            sorgu = sorgu.where(log.siparis_id == siparis_id)
        return self.db.execute(
            sorgu.order_by(log.id.desc()).offset((sayfa - 1) * 20).limit(20)
        ).mappings().all()
