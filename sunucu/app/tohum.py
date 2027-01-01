from app.ayarlar import ayarlar
import bcrypt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.orm_modeller import KategoriDB, KullaniciDB, MasaDB, UrunDB
from app.veritabani import Base, engine

Base.metadata.create_all(engine)
with Session(engine) as db:
    for name in ["personel", "musteri"]:
        if not db.scalar(select(KullaniciDB).where(KullaniciDB.username == name)):
            db.add(
                KullaniciDB(
                    username=name,
                    rol=name,
                    password=bcrypt.hashpw(b"Sofra123!", bcrypt.gensalt()),
                )
            )
    if not db.scalar(select(KategoriDB)):
        cats = [KategoriDB(ad=x) for x in ["Ana yemekler", "Salatalar", "Tatlılar"]]
        db.add_all(cats)
        db.flush()
        for i, c, a, d, f in [
            (
                4,
                0,
                "Fırın pizza",
                "Taş fırında ince hamur, mozzarella ve taze roka",
                285,
            ),
            (5, 0, "Sofra burger", "Izgara dana köfte, cheddar ve ev yapımı sos", 320),
            (0, 0, "Pestolu fusilli", "Fesleğen pesto, çeri domates ve parmesan", 245),
            (1, 1, "Somon kasesi", "Somon, avokado, salatalık ve susam", 310),
            (2, 1, "Tahıllı salata", "Mevsim sebzeleri, tahıl ve limon sos", 195),
            (6, 2, "Çikolatalı pasta", "Bitter ganaj ve kakaolu pandispanya", 165),
            (3, 2, "Sıcak brownie", "Vanilyalı dondurma ve karamel sos", 175),
        ]:
            db.add(
                UrunDB(
                    ad=a,
                    aciklama=d,
                    kategori_id=cats[c].id,
                    fiyat=f * 100,
                    resim=str(i),
                    mevcut=i != 2,
                )
            )
    if not db.scalar(select(MasaDB)):
        db.add_all(
            MasaDB(ad=a, kapasite=n)
            for a, n in [("Pencere", 2), ("Bahçe", 4), ("Teras", 6), ("Salon", 8)]
        )
    if ayarlar.admin_password:
        hesap = db.scalar(select(KullaniciDB).where(KullaniciDB.username == "admin"))
        if hesap and hesap.rol != "admin":
            raise ValueError("admin adı kullanımda. Mevcut hesaba yetki verilmedi.")
        if not hesap:
            hesap = KullaniciDB(username="admin", rol="admin")
            db.add(hesap)
        hesap.password = bcrypt.hashpw(ayarlar.admin_password.encode(), bcrypt.gensalt())
    db.commit()
