import { para, bugun } from "../tipler";
import { useVeri } from "../hooks/useVeri";
import { RezervasyonlarSayfasi } from "../sayfalar/RezervasyonlarSayfasi";
export function GunlukRaporSayfasi() {
  const { veri, durumMesaji } = useVeri<{
    ciro: number;
    sayi: number;
    urunler: { ad: string; adet: number }[];
  }>("/rapor", true);
  return (
    <>
      <h1>Günlük rapor</h1>
      {durumMesaji}
      {veri && (
        <section className="panel">
          <h2>
            {para(veri.ciro)} · {veri.sayi} teslim
          </h2>
          <p>En çok satanlar</p>
          {veri.urunler.map((x, i) => (
            <div className="line" key={i}>
              {x.ad} × {x.adet}
            </div>
          ))}
        </section>
      )}
      <RezervasyonlarSayfasi gun={bugun()} />
    </>
  );
}
