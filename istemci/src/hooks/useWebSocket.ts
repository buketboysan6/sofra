import { useEffect } from "react";
import { oturumOku } from "../api/istemci";
export function useWebSocket(canli: boolean, yenile: () => void) {
  useEffect(() => {
    if (!canli) return;
    let kapandi = false,
      deneme = 0,
      soket: WebSocket | undefined,
      zamanlayici: number | undefined;
    // Aynı anda tek yeniden bağlanma denemesi tut. Sayfa değişince beklemeyi iptal et.
    function baglan() {
      const token = oturumOku()?.access_token;
      if (kapandi || !token) return;
      const ws = new WebSocket(
        (location.protocol === "https:" ? "wss" : "ws") +
          "://" +
          location.host +
          "/api/canli",
      );
      soket = ws;
      ws.onopen = () => {
        ws.send(token);
        if (deneme) yenile();
        deneme = 0;
      };
      ws.onmessage = () => yenile();
      ws.onclose = (olay) => {
        if (!kapandi && olay.code !== 1008)
          zamanlayici = window.setTimeout(
            baglan,
            Math.min(30000, 1000 * 2 ** deneme++),
          );
      };
    }
    baglan();
    return () => {
      kapandi = true;
      window.clearTimeout(zamanlayici);
      soket?.close();
    };
  }, [canli, yenile]);
}
