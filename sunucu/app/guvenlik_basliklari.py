from fastapi import (
    Request,
)


async def baslik_ekle(request: Request, call_next):
    response = await call_next(request)
    response.headers.update(
        {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "no-referrer",
            "Cache-Control": "no-store",
        }
    )
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    return response
