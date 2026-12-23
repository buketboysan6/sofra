from sqlalchemy import ForeignKey, Index, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session
from pydantic_settings import BaseSettings
from pydantic import Field
from datetime import datetime
from zoneinfo import ZoneInfo


class Settings(BaseSettings):
    secret_key: str = Field(min_length=32)
    db_url: str = "sqlite:///sofra.db"


settings = Settings(_env_file=".env")
engine = create_engine(settings.db_url, connect_args={"check_same_thread": False})


@event.listens_for(engine, "connect")
def connect(conn, _):
    conn.execute("PRAGMA foreign_keys=ON")


def now():
    return datetime.now(ZoneInfo("Europe/Istanbul")).replace(tzinfo=None)


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True)


class User(Base):
    __tablename__ = "kullanicilar"
    username: Mapped[str] = mapped_column(unique=True)
    password: Mapped[bytes]
    rol: Mapped[str] = mapped_column(default="musteri")


class Category(Base):
    __tablename__ = "kategoriler"
    ad: Mapped[str] = mapped_column(unique=True)
    urunler: Mapped[list["Product"]] = relationship(order_by="Product.id")


class Product(Base):
    __tablename__ = "urunler"
    kategori_id: Mapped[int] = mapped_column(ForeignKey("kategoriler.id"))
    ad: Mapped[str]
    aciklama: Mapped[str]
    fiyat: Mapped[int]
    mevcut: Mapped[bool] = mapped_column(default=True)
    resim: Mapped[str] = mapped_column(default="")


class Order(Base):
    __tablename__ = "siparisler"
    kullanici_id: Mapped[int] = mapped_column(ForeignKey("kullanicilar.id"))
    zaman: Mapped[datetime] = mapped_column(default=now)
    durum: Mapped[str] = mapped_column(default="taslak")
    toplam: Mapped[int] = mapped_column(default=0)
    kalemler: Mapped[list["Line"]] = relationship(cascade="all, delete-orphan")


class Line(Base):
    __tablename__ = "kalemler"
    siparis_id: Mapped[int] = mapped_column(ForeignKey("siparisler.id"))
    urun_id: Mapped[int] = mapped_column(ForeignKey("urunler.id"))
    adet: Mapped[int]
    ad: Mapped[str]
    birim_fiyat: Mapped[int] = mapped_column(default=0)


class Table(Base):
    __tablename__ = "masalar"
    ad: Mapped[str] = mapped_column(unique=True)
    kapasite: Mapped[int]


class Booking(Base):
    __tablename__ = "rezervasyonlar"
    kullanici_id: Mapped[int] = mapped_column(ForeignKey("kullanicilar.id"))
    masa_id: Mapped[int] = mapped_column(ForeignKey("masalar.id"))
    masa: Mapped[Table] = relationship()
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
