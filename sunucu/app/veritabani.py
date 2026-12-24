from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import Request
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from app.ayarlar import ayarlar

engine = create_engine(ayarlar.db_url, connect_args={"check_same_thread": False})


@event.listens_for(engine, "connect")
def connect(conn, _):
    conn.execute("PRAGMA foreign_keys=ON")


def now():
    return datetime.now(ZoneInfo("Europe/Istanbul")).replace(tzinfo=None)


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True)


def oturum(request: Request):
    with Session(engine, expire_on_commit=False) as db:
        # SQLite yazıcı kilidini ilk okumadan önce al.
        if request.method not in ("GET", "HEAD") and request.url.path != "/auth/token":
            db.execute(text("BEGIN IMMEDIATE"))
        yield db
