from fastapi import (
    APIRouter,
    HTTPException,
    WebSocket,
    WebSocketDisconnect,
)
from sqlalchemy.orm import Session

from app.guvenlik import kimlik_dogrula
from app.veritabani import engine
from app.ws.yonetici import baglantilar

router = APIRouter()


@router.websocket("/canli")
async def canli(ws: WebSocket):
    import asyncio

    await ws.accept()
    try:
        token = await asyncio.wait_for(ws.receive_text(), timeout=10)
        with Session(engine) as db:
            kullanici = kimlik_dogrula(token, db)
            baglantilar[ws] = (kullanici.id, kullanici.rol)
        while True:
            await ws.receive_text()
    except (HTTPException, TimeoutError):
        await ws.close(1008)
    except WebSocketDisconnect:
        pass
    finally:
        baglantilar.pop(ws, None)
