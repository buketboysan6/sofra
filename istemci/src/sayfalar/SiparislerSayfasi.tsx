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
      <h1>{personel ? "Mutfak" : "Siparişlerim"}</h1>
      {durumMesaji}
      {islem.hata}
      {veri?.map((o) => (
        <section key={o.id} className="panel">
          <div className="row">
            <h2>
              #{o.id} · {para(o.toplam)}
            </h2>
            <mark>{durumlar[o.durum]}</mark>
          </div>
          <p>{new Date(o.zaman).toLocaleString("tr-TR")}</p>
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
                      hazirlaniyor: "Hazır",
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
