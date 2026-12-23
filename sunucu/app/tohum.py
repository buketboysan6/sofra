import bcrypt
from sqlalchemy import select
from .models import Session, Base, engine, User, Category, Product, Table

Base.metadata.create_all(engine)
with Session(engine) as db:
    for name in ["personel", "musteri"]:
        if not db.scalar(select(User).where(User.username == name)):
            db.add(
                User(
                    username=name,
                    rol=name,
                    password=bcrypt.hashpw(b"Sofra123!", bcrypt.gensalt()),
                )
            )
    if not db.scalar(select(Category)):
        cats = [Category(ad=x) for x in ["Ana yemekler", "Salatalar", "Tatlılar"]]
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
                Product(
                    ad=a,
                    aciklama=d,
                    kategori_id=cats[c].id,
                    fiyat=f * 100,
                    resim=str(i),
                    mevcut=i != 2,
                )
            )
    if not db.scalar(select(Table)):
        db.add_all(
            Table(ad=a, kapasite=n)
            for a, n in [("Pencere", 2), ("Bahçe", 4), ("Teras", 6), ("Salon", 8)]
        )
    db.commit()
