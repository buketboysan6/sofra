from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel
from datetime import date, datetime
from typing import Literal


class Model(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
        str_strip_whitespace=True,
    )


class Account(Model):
    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=8, max_length=72)


class Public(Model):
    id: int
    username: str
    rol: str


class Token(Public):
    access_token: str = Field(serialization_alias="access_token")
    token_type: str = Field(default="bearer", serialization_alias="token_type")


class Name(Model):
    ad: str = Field(min_length=2, max_length=60)


class Stock(Model):
    mevcut: bool


class Food(Name, Stock):
    kategori_id: int = Field(gt=0)
    fiyat: int = Field(gt=0, le=1000000)
    aciklama: str = Field(min_length=2, max_length=240)
    resim: str = Field(default="", pattern=r"^[\w-]*$")


class FoodOut(Food):
    id: int


class Menu(Name):
    id: int
    urunler: list[FoodOut]


class Item(Model):
    urun_id: int = Field(gt=0)
    adet: int = Field(ge=1, le=99)


class Basket(Model):
    kalemler: list[Item] = Field(min_length=1, max_length=30)


class Detail(Item):
    id: int
    ad: str
    birim_fiyat: int


class State(Model):
    durum: str


class Receipt(State):
    id: int
    zaman: datetime
    toplam: int
    kalemler: list[Detail]


class Desk(Name):
    kapasite: int = Field(ge=1, le=100)


class DeskOut(Desk):
    id: int


Slot = Literal["12:00", "13:30", "19:00", "20:30"]


class Reservation(Model):
    tarih: date
    saat_dilimi: Slot
    kisi: int = Field(ge=1, le=100)
    masa_id: int = Field(gt=0)


class Confirmation(Reservation, State):
    id: int
    masa: DeskOut
