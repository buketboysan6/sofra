from fastapi import (
    FastAPI,
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.govde_siniri import GovdeSiniriMiddleware
from app.guvenlik_basliklari import baslik_ekle
from app.rotalar import auth, menu, rapor, rezervasyonlar, siparisler
from app.veritabani import Base, engine
from app.ws import rotalar

app = FastAPI(title="Sofra")
Base.metadata.create_all(engine)


app.add_middleware(GovdeSiniriMiddleware)
app.middleware("http")(baslik_ekle)
for modul in (auth, menu, siparisler, rezervasyonlar, rapor, rotalar):
    app.include_router(modul.router)


@app.exception_handler(RequestValidationError)
async def gecersiz_veri(_, exc):
    return JSONResponse(
        {
            "detail": "Alanları kontrol edin: "
            + ", ".join(str(e["loc"][-1]) for e in exc.errors())
        },
        422,
    )


@app.exception_handler(IntegrityError)
async def cakisma(_, exc):
    return JSONResponse({"detail": "Bu kayıt zaten mevcut."}, 409)
