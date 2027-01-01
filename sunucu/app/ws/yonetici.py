from fastapi import (
    WebSocketDisconnect,
)

baglantilar = {}


async def bildir(owner):
    for ws, (uid, r) in list(baglantilar.items()):
        if uid == owner or r in ("personel", "admin"):
            try:
                await ws.send_text("yenile")
            except (RuntimeError, OSError, WebSocketDisconnect):
                baglantilar.pop(ws, None)
