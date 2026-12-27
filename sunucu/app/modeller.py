from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class Model(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
        str_strip_whitespace=True,
    )


class KayitGirdi(Model):
    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=8, max_length=72)


class KullaniciCikti(Model):
    id: int
    username: str
    rol: str


class Belirtec(KullaniciCikti):
    access_token: str = Field(serialization_alias="access_token")
    token_type: str = Field(default="bearer", serialization_alias="token_type")


class AdGirdi(Model):
    ad: str = Field(min_length=2, max_length=60)


class StokGirdi(Model):
    mevcut: bool


class UrunGirdi(AdGirdi, StokGirdi):
    kategori_id: int = Field(gt=0)
    fiyat: int = Field(gt=0, le=1000000)
    aciklama: str = Field(min_length=2, max_length=240)
    resim: str = Field(default="", pattern=r"^[\w-]*$")


class UrunCikti(UrunGirdi):
    id: int


class Menu(AdGirdi):
    id: int
    urunler: list[UrunCikti]


class KalemGirdi(Model):
    urun_id: int = Field(gt=0)
    adet: int = Field(ge=1, le=99)


class SepetGirdi(Model):
    kalemler: list[KalemGirdi] = Field(min_length=1, max_length=30)


class KalemCikti(KalemGirdi):
    id: int
    ad: str
    birim_fiyat: int


class DurumGirdi(Model):
    durum: str


class SiparisCikti(DurumGirdi):
    id: int
    zaman: datetime
    toplam: int
    kalemler: list[KalemCikti]


class MasaGirdi(AdGirdi):
    kapasite: int = Field(ge=1, le=100)


class MasaCikti(MasaGirdi):
    id: int


SaatDilimi = Literal["12:00", "13:30", "19:00", "20:30"]


class RezervasyonGirdi(Model):
    tarih: date
    saat_dilimi: SaatDilimi
    kisi: int = Field(ge=1, le=100)
    masa_id: int = Field(gt=0)


class RezervasyonCikti(RezervasyonGirdi, DurumGirdi):
    id: int
    masa: MasaCikti


class SatisCikti(Model):
    ad: str
    adet: int


class GunlukRapor(Model):
    ciro: int
    sayi: int
    urunler: list[SatisCikti]
