import { useState, useEffect, useCallback } from "react";
import { api } from "../api/istemci";
import { useWebSocket } from "../hooks/useWebSocket";
export function useVeri<T>(yol: string, canli = false) {
  const [veri, veriAyarla] = useState<T>(),
    [hata, hataAyarla] = useState(""),
    [sayac, sayaciAyarla] = useState(0);
  useEffect(() => {
    veriAyarla(undefined);
  }, [yol]);
  useEffect(() => {
    const c = new AbortController();
    api<T>(yol, "GET", undefined, c.signal)
      .then((x) => {
        veriAyarla(x);
        hataAyarla("");
      })
      .catch((e) => {
        if (!c.signal.aborted) hataAyarla(e.message);
      });
    return () => c.abort();
  }, [yol, sayac]);
  const yenile = useCallback(() => sayaciAyarla((n) => n + 1), []);
  useWebSocket(canli, yenile);
  // Canlı bağlantı yokken de liste güncel kalır.
  useEffect(() => {
    if (canli) {
      const sure = window.setInterval(yenile, 15000);
      return () => window.clearInterval(sure);
    }
  }, [canli, yenile]);
  return {
    veri,
    durumMesaji:
      hata ||
      (!veri
        ? "Yükleniyor…"
        : Array.isArray(veri) && !veri.length
          ? "Henüz kayıt yok."
          : ""),
    yenile: yenile,
  };
}
