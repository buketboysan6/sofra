import { ReceiptText, ChefHat, Utensils, Check, CircleX } from "lucide-react";
import { useState } from "react";
import { Siparis, para, durumlar } from "../tipler";
import { api } from "../api/istemci";
import { useVeri } from "../hooks/useVeri";
import { useIslem } from "../hooks/useIslem";
const sonraki: Record<string, string> = {
  alindi: "hazirlaniyor",
  hazirlaniyor: "hazir",
  hazir: "teslim",
};
export function SiparislerSayfasi({ personel = false }) {
  const [sayfa, sayfaSec] = useState(1),
    { veri, durumMesaji, yenile } = useVeri<Siparis[]>(
      "/siparisler/" + (personel ? "aktif" : "benim?sayfa=" + sayfa),
      true,
    ),
    islem = useIslem();
  return (
    <>
      <small>SOFRA · SİPARİŞ TAKİBİ</small>
      <h1>{personel ? "Mutfak" : "Siparişlerim"}</h1>
      {durumMesaji}
      {islem.hata}
      {veri?.map((o) => (
        <section key={o.id} className="panel sipKart">
          <div className="row">
            <h2>
              #{o.id} · {para(o.toplam)}
            </h2>
            <mark aria-live="polite" className={o.durum}>
              {durumlar[o.durum]}
            </mark>
          </div>
          <p>{new Date(o.zaman).toLocaleString("tr-TR")}</p>
          <Takip durum={o.durum} />
          {o.kalemler.map((x, i) => (
            <div className="row line" key={i}>
              {x.adet} × {x.ad}
              <b>{para(x.adet * x.birimFiyat)}</b>
            </div>
          ))}
          {(personel || o.durum === "alindi") && (
            <button
              disabled={islem.beklemede}
              onClick={() =>
                islem.calistir(async () => {
                  await api("/siparisler/" + o.id + "/durum", "PATCH", {
                    durum: personel ? sonraki[o.durum] : "iptal",
                  });
                  yenile();
                })
              }
            >
              {personel
                ? (
                    {
                      alindi: "Hazırlamaya başla",
                      hazirlaniyor: "Hazır olarak işaretle",
                      hazir: "Teslim et",
                    } as Record<string, string>
                  )[o.durum]
                : "İptal et"}
            </button>
          )}
        </section>
      ))}
      {sayfa > 1 && <button onClick={() => sayfaSec(sayfa - 1)}>Önceki</button>}
      {!personel && veri?.length === 20 && (
        <button onClick={() => sayfaSec(sayfa + 1)}>Sonraki</button>
      )}
    </>
  );
}
const adimlar = [
  { kod: "alindi", Simge: ReceiptText },
  { kod: "hazirlaniyor", Simge: ChefHat },
  { kod: "hazir", Simge: Utensils },
  { kod: "teslim", Simge: Check },
];
function Takip({ durum }: { durum: string }) {
  if (durum === "iptal")
    return (
      <p className="flex iptal">
        <CircleX />
        Bu sipariş iptal edildi.
      </p>
    );
  const aktif = adimlar.findIndex((a) => a.kod === durum);
  if (aktif < 0) return null;
  return (
    <ol className="takip" aria-label="Sipariş aşamaları">
      {adimlar.map(({ kod, Simge }, i) => (
        <li
          key={kod}
          aria-current={i === aktif ? "step" : undefined}
          className={i <= aktif ? "gecti" : ""}
        >
          <span>{i < aktif ? <Check /> : <Simge />}</span>
          {durumlar[kod]}
        </li>
      ))}
    </ol>
  );
}
