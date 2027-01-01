from datetime import datetime

from sqlalchemy import ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani import Base, now


class KullaniciDB(Base):
    __tablename__ = "kullanicilar"
    username: Mapped[str] = mapped_column(unique=True)
    password: Mapped[bytes]
    rol: Mapped[str] = mapped_column(default="musteri")


class KategoriDB(Base):
    __tablename__ = "kategoriler"
    ad: Mapped[str] = mapped_column(unique=True)
    urunler: Mapped[list["UrunDB"]] = relationship(order_by="UrunDB.id")


class UrunDB(Base):
    __tablename__ = "urunler"
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategoriler.id"))
    ad: Mapped[str]
    aciklama: Mapped[str]
    fiyat: Mapped[int]
    mevcut: Mapped[bool] = mapped_column(default=True)
    resim: Mapped[str] = mapped_column(default="")


class SiparisDB(Base):
    __tablename__ = "siparisler"
    kullanici_id: Mapped[int] = mapped_column(ForeignKey("kullanicilar.id"))
    zaman: Mapped[datetime] = mapped_column(default=now)
    durum: Mapped[str] = mapped_column(default="taslak")
    toplam: Mapped[int] = mapped_column(default=0)
    kalemler: Mapped[list["KalemDB"]] = relationship(cascade="all, delete-orphan")


class KalemDB(Base):
    __tablename__ = "kalemler"
    siparis_id: Mapped[int] = mapped_column(ForeignKey("siparisler.id"))
    urun_id: Mapped[int] = mapped_column(ForeignKey("urunler.id"))
    adet: Mapped[int]
    ad: Mapped[str]
    birim_fiyat: Mapped[int] = mapped_column(default=0)


class MasaDB(Base):
    __tablename__ = "masalar"
    ad: Mapped[str] = mapped_column(unique=True)
    kapasite: Mapped[int]


class RezervasyonDB(Base):
    __tablename__ = "rezervasyonlar"
    kullanici_id: Mapped[int] = mapped_column(ForeignKey("kullanicilar.id"))
    masa_id: Mapped[int] = mapped_column(ForeignKey("masalar.id"))
    masa: Mapped[MasaDB] = relationship()
    tarih: Mapped[str]
    saat_dilimi: Mapped[str]
    kisi: Mapped[int]
    durum: Mapped[str] = mapped_column(default="aktif")
    __table_args__ = (
        Index(
            "tek_aktif",
            "masa_id",
            "tarih",
            "saat_dilimi",
            unique=True,
            sqlite_where=durum == "aktif",
        ),
    )


class SiparisLogDB(Base):
    __tablename__ = "siparis_loglari"
    siparis_id: Mapped[int] = mapped_column(ForeignKey("siparisler.id"), index=True)
    yapan_id: Mapped[int] = mapped_column(ForeignKey("kullanicilar.id"))
    onceki: Mapped[str]
    durum: Mapped[str]
    zaman: Mapped[datetime] = mapped_column(default=now)
