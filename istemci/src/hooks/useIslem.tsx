import { useState } from "react";
export function useIslem() {
  const [beklemede, beklemeAyarla] = useState(false),
    [hata, hataAyarla] = useState("");
  async function calistir(islem: () => Promise<void>) {
    if (beklemede) return;
    beklemeAyarla(true);
    hataAyarla("");
    try {
      await islem();
    } catch (x) {
      hataAyarla((x as Error).message);
    } finally {
      beklemeAyarla(false);
    }
  }
  return { calistir, beklemede, hata: <div role="alert">{hata}</div> };
}
