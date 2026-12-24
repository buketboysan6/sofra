import time
from collections import defaultdict, deque
from threading import Lock

from app.guvenlik import dogrula

denemeler = defaultdict(deque)
kilit = Lock()


def giris_sinirini_denetle(adres):
    # Aynı adresten eşzamanlı gelen girişler aynı sayacı kullanır.
    with kilit:
        zamanlar = denemeler[adres]
        while zamanlar and time.monotonic() - zamanlar[0] > 60:
            zamanlar.popleft()
        dogrula(len(zamanlar) < 15, 429, "Bir dakika sonra tekrar deneyin.")
        zamanlar.append(time.monotonic())
