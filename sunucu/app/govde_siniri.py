from starlette.responses import JSONResponse


class GovdeSiniriMiddleware:
    """İçerik uzunluğu belirtilmeyen isteklerde de gelen baytları say."""

    def __init__(self, app, sinir=65536):
        self.app = app
        self.sinir = sinir

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] not in {"POST", "PUT", "PATCH"}:
            return await self.app(scope, receive, send)
        govde = bytearray()
        while True:
            mesaj = await receive()
            if mesaj["type"] == "http.disconnect":
                return
            parca = mesaj.get("body", b"")
            if len(govde) + len(parca) > self.sinir:
                yanit = JSONResponse(
                    {"detail": "İstek gövdesi 64 KiB sınırını aşıyor."}, 413
                )
                return await yanit(scope, receive, send)
            govde.extend(parca)
            if not mesaj.get("more_body"):
                break
        # FastAPI'nin form ve JSON ayrıştırıcıları gövdeyi bir kez okuyabilmeli.
        okundu = False

        async def tekrar_oku():
            nonlocal okundu
            if okundu:
                return await receive()
            okundu = True
            return {"type": "http.request", "body": bytes(govde), "more_body": False}

        await self.app(scope, tekrar_oku, send)
