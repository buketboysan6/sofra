import { useVeri } from "../hooks/useVeri";
import { useState } from "react";
import { useNavigate } from "react-router";
import { Masa, bugun } from "../tipler";
import { oturumOku, api } from "../api/istemci";
import { useIslem } from "../hooks/useIslem";
export function MasaAyirtSayfasi() {
  const { veri: plan, durumMesaji } = useVeri<Masa[]>("/masalar/plan");
  const [secim, sec] = useState<Masa>();
  const [tarih, tarihSec] = useState(bugun()),
    [saatDilimi, saatSec] = useState("19:00"),
    [kisi, kisiAyarla] = useState(2),
    [masalar, masalariAyarla] = useState<Masa[]>(),
    islem = useIslem(),
    yonlendir = useNavigate();
  return (
    <>
      <small>SOFRA · REZERVASYON</small>
      <h1>Masa ayırt</h1>
      <form
        className="panel flex"
        onChange={() => {
          sec(undefined);
          masalariAyarla(undefined);
        }}
        onSubmit={(e) => {
          e.preventDefault();
          sec(undefined);
          masalariAyarla(undefined);
          islem.calistir(async () =>
            masalariAyarla(
              await api<Masa[]>(
                "/masalar/musait?" +
                  new URLSearchParams({
                    tarih,
                    saatDilimi,
                    kisi: String(kisi),
                  }),
              ),
            ),
          );
        }}
      >
        <label>
          Tarih
          <input
            type="date"
            min={bugun()}
            required
            value={tarih}
            onChange={(e) => tarihSec(e.target.value)}
          />
        </label>
        <label>
          Saat
          <select value={saatDilimi} onChange={(e) => saatSec(e.target.value)}>
            {["12:00", "13:30", "19:00", "20:30"].map((h) => (
              <option key={h}>{h}</option>
            ))}
          </select>
        </label>
        <label>
          Kişi sayısı
          <input
            type="number"
            required
            min="1"
            max="100"
            value={kisi || ""}
            onChange={(e) => kisiAyarla(+e.target.value)}
          />
        </label>
        <button disabled={islem.beklemede}>Masa ara</button>
      </form>
      {islem.hata}
      {masalar?.length === 0 && "Uygun masa bulunamadı."}

      <div className="planLayout">
        <section className="panel">
          <div className="row">
            <h2>Restoran planı</h2>
            <span>
              {masalar ? masalar.length + " uygun masa" : "Ön izleme"}
            </span>
          </div>
          {durumMesaji}
          <div className="floor">
            <div className="wall">❧　 BAHÇE　 ❧</div>
            <div className="tables">
              {plan?.map((m) => {
                const uygun = masalar?.some((x) => x.id === m.id);
                return (
                  <button
                    type="button"
                    key={m.id}
                    aria-pressed={secim?.id === m.id}
                    disabled={!uygun || islem.beklemede}
                    onClick={() => sec(m)}
                  >
                    <strong>{m.ad}</strong>
                    <span>{m.kapasite} kişilik</span>
                    <span>
                      {!masalar
                        ? ""
                        : !uygun
                          ? m.kapasite < kisi
                            ? "Küçük"
                            : "Dolu"
                          : secim?.id === m.id
                            ? "✓ Seçildi"
                            : "Müsait"}
                    </span>
                  </button>
                );
              })}
            </div>
            <div className="wall">MUTFAK　　 ↑ GİRİŞ　　 BAR</div>
          </div>
        </section>
        <aside className="panel">
          <small>REZERVASYON ÖZETİ</small>
          <h2>{secim?.ad || "Masa seçimi"}</h2>
          <p>
            {tarih.split("-").reverse().join(".")} · {saatDilimi} · {kisi} kişi
          </p>
          {!masalar ? (
            <p>Tarih, saat ve kişi sayısını belirleyip “Masa ara”ya basın.</p>
          ) : !secim ? (
            <p>Plandan müsait bir masa seçin.</p>
          ) : (
            <>
              <p>{secim.kapasite} kişilik masa</p>
              <button
                disabled={islem.beklemede}
                onClick={() =>
                  islem.calistir(async () => {
                    if (!oturumOku()) {
                      yonlendir("/giris");
                      return;
                    }
                    await api("/rezervasyonlar", "POST", {
                      tarih,
                      saatDilimi,
                      kisi,
                      masaId: secim.id,
                    });
                    yonlendir("/rezervasyonlarim");
                  })
                }
              >
                Masayı ayırt
              </button>
            </>
          )}
        </aside>
      </div>
    </>
  );
}
