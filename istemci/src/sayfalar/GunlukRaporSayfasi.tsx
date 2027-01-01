import {
  Wallet,
  ReceiptText,
  ShoppingBasket,
  CalendarDays,
  ChartNoAxesColumn,
} from "lucide-react";
import { para, bugun } from "../tipler";
import { useVeri } from "../hooks/useVeri";
import { RezervasyonlarSayfasi } from "./RezervasyonlarSayfasi";
export function GunlukRaporSayfasi() {
  const { veri, durumMesaji } = useVeri<{
    ciro: number;
    sayi: number;
    urunler: { ad: string; adet: number }[];
  }>("/rapor", true);
  const enYuksek = Math.max(1, ...(veri?.urunler.map((u) => u.adet) ?? []));
  return (
    <>
      <div className="title">
        <div>
          <small>SOFRA · İŞLETME</small>
          <h1>Günlük rapor</h1>
        </div>
        <span className="flex">
          <CalendarDays />
          {new Date().toLocaleDateString("tr-TR", {
            dateStyle: "full",
            timeZone: "Europe/Istanbul",
          })}
        </span>
      </div>
      {durumMesaji}
      {veri && (
        <>
          <div className="ozetler">
            <div className="panel">
              <Wallet />
              Günlük ciro<b>{para(veri.ciro)}</b>
            </div>
            <div className="panel">
              <ReceiptText />
              Teslim edilen sipariş<b>{veri.sayi}</b>
            </div>
            <div className="panel">
              <ShoppingBasket />
              Ortalama sepet
              <b>{veri.sayi ? para(Math.round(veri.ciro / veri.sayi)) : "—"}</b>
            </div>
          </div>
          <p className="raporNot">
            Bugün onaylanan ve teslim edilen siparişler hesaba katılır.
          </p>
        </>
      )}
      <div className="raporAlan">
        <section className="panel">
          <h2>
            <ChartNoAxesColumn />
            En çok satanlar
          </h2>
          {veri && !veri.urunler.length && (
            <p>
              İlk sipariş teslim edildiğinde ürün sıralaması burada görünecek.
            </p>
          )}
          {veri?.urunler.map((x, i) => (
            <div key={x.ad + i} className="siralama">
              <span>{i + 1}</span>
              <div>
                <div className="row">
                  <b>{x.ad}</b>
                  <span>{x.adet} adet</span>
                </div>
                <div className="satisCubuk">
                  <div style={{ width: (x.adet / enYuksek) * 100 + "%" }} />
                </div>
              </div>
            </div>
          ))}
        </section>
        <section className="panel">
          <RezervasyonlarSayfasi gun={bugun()} />
        </section>
      </div>
    </>
  );
}
