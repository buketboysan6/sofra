import {
  useState,
  useContext,
  createContext,
  useEffect,
  ReactNode,
} from "react";
import { Urun } from "../tipler";
// Sepet tarayıcıda saklanır. Kesin tutarı onay sırasında sunucu belirler.
type SepetKalemi = { urun: Urun; adet: number };
function useSepetDurumu() {
  const [kalemler, kalemleriAyarla] = useState<SepetKalemi[]>(() =>
    JSON.parse(localStorage.sepet || "[]"),
  );
  useEffect(() => {
    localStorage.sepet = JSON.stringify(kalemler);
  }, [kalemler]);
  function adetDegistir(urun: Urun, fark: number) {
    kalemleriAyarla((onceki) => {
      const bulunan = onceki.find((x) => x.urun.id === urun.id);
      return bulunan
        ? onceki
            .map((x) =>
              x === bulunan ? { urun, adet: Math.min(99, x.adet + fark) } : x,
            )
            .filter((x) => x.adet > 0)
        : [...onceki, { urun, adet: 1 }];
    });
  }
  return {
    kalemler,
    adetDegistir,
    temizle: () => kalemleriAyarla([]),
    adetToplami: kalemler.reduce((n, x) => n + x.adet, 0),
    toplam: kalemler.reduce((n, x) => n + x.urun.fiyat * x.adet, 0),
  };
}
const SepetContext = createContext<ReturnType<typeof useSepetDurumu> | null>(
  null,
);
export const useSepet = () => useContext(SepetContext)!;
export function SepetProvider({ children }: { children: ReactNode }) {
  return (
    <SepetContext.Provider value={useSepetDurumu()}>
      {children}
    </SepetContext.Provider>
  );
}
