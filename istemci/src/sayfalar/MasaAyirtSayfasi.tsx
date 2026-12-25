import { useState } from "react";
import { useNavigate } from "react-router";
import { Masa, bugun } from "../tipler";
import { oturumOku, api } from "../api/istemci";
import { useIslem } from "../hooks/useIslem";
export function MasaAyirtSayfasi() {
  const [tarih, tarihSec] = useState(bugun()),
    [saatDilimi, saatSec] = useState("19:00"),
    [kisi, kisiAyarla] = useState(2),
    [masalar, masalariAyarla] = useState<Masa[]>(),
    islem = useIslem(),
    yonlendir = useNavigate();
  return (
    <>
      <h1>Masa ayırt</h1>
      <form
        className="panel flex"
        onChange={() => masalariAyarla(undefined)}
        onSubmit={(e) => {
          e.preventDefault();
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
      {masalar?.map((m) => (
        <div className="panel row" key={m.id}>
          <h3>
            {m.ad} · {m.kapasite} kişilik
          </h3>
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
                  masaId: m.id,
                });
                yonlendir("/rezervasyonlarim");
              })
            }
          >
            Ayırt
          </button>
        </div>
      ))}
    </>
  );
}
