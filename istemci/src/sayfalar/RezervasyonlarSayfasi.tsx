import { Rezervasyon, durumlar } from "../tipler";
import { api } from "../api/istemci";
import { useVeri } from "../hooks/useVeri";
import { useIslem } from "../hooks/useIslem";
export function RezervasyonlarSayfasi({ gun }: { gun?: string }) {
  const { veri, durumMesaji, yenile } = useVeri<Rezervasyon[]>(
      "/rezervasyonlar" + (gun ? "?tarih=" + gun : "/benim"),
      !!gun,
    ),
    islem = useIslem();
  return (
    <>
      <h2>{gun ? "Günün rezervasyonları" : "Rezervasyonlarım"}</h2>
      {durumMesaji}
      {islem.hata}
      {veri?.map((b) => (
        <section className="panel row" key={b.id}>
          <div>
            <h3>
              #{b.id} · {b.masa.ad}
            </h3>
            {b.tarih} · {b.saatDilimi} · {b.kisi} kişi
          </div>
          <mark>{durumlar[b.durum]}</mark>
          {!gun && b.durum === "aktif" && (
            <button
              disabled={islem.beklemede}
              onClick={() =>
                islem.calistir(async () => {
                  await api("/rezervasyonlar/" + b.id, "DELETE");
                  yenile();
                })
              }
            >
              İptal et
            </button>
          )}
        </section>
      ))}
    </>
  );
}
