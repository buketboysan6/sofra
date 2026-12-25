import { useState } from "react";
import { Urun, Kategori, Masa, para } from "../tipler";
import { api } from "../api/istemci";
import { useVeri } from "../hooks/useVeri";
import { useIslem } from "../hooks/useIslem";
export function YonetimSayfasi() {
  const menu = useVeri<Kategori[]>("/menu"),
    masalar = useVeri<Masa[]>("/masalar"),
    islem = useIslem();
  const bosUrun = {
    id: 0,
    ad: "",
    aciklama: "",
    mevcut: true,
    fiyat: 0,
    kategoriId: 0,
    resim: "",
  };
  const [urun, urunAyarla] = useState<Urun>(bosUrun),
    [masaAdi, masaAdiAyarla] = useState(""),
    [kapasite, kapasiteAyarla] = useState(2),
    [kategoriAdi, kategoriAdiAyarla] = useState("");
  return (
    <>
      <h1>Yönetim</h1>
      {islem.hata}
      <form
        className="panel flex"
        onSubmit={(e) => {
          e.preventDefault();
          islem.calistir(async () => {
            await api("/masalar", "POST", { ad: masaAdi, kapasite: kapasite });
            masaAdiAyarla("");
            masalar.yenile();
          });
        }}
      >
        <label>
          Masa adı
          <input
            required
            value={masaAdi}
            onChange={(e) => masaAdiAyarla(e.target.value)}
          />
        </label>
        <label>
          Kapasite
          <input
            required
            type="number"
            min="1"
            value={kapasite || ""}
            onChange={(e) => kapasiteAyarla(+e.target.value)}
          />
        </label>
        <button>Masa ekle</button>
        <p>
          {masalar.durumMesaji ||
            masalar.veri?.map((m) => m.ad + " (" + m.kapasite + ")").join(", ")}
        </p>
      </form>
      <form
        className="panel flex"
        onSubmit={(e) => {
          e.preventDefault();
          islem.calistir(async () => {
            await api("/kategoriler", "POST", { ad: kategoriAdi });
            kategoriAdiAyarla("");
            menu.yenile();
          });
        }}
      >
        <label>
          Kategori adı
          <input
            required
            value={kategoriAdi}
            onChange={(e) => kategoriAdiAyarla(e.target.value)}
          />
        </label>
        <button>Kategori ekle</button>
      </form>
      <form
        id="edit"
        className="panel flex"
        onSubmit={(e) => {
          e.preventDefault();
          islem.calistir(async () => {
            await api(
              "/urunler" + (urun.id ? "/" + urun.id : ""),
              urun.id ? "PUT" : "POST",
              urun,
            );
            urunAyarla(bosUrun);
            menu.yenile();
          });
        }}
      >
        <label>
          Ürün
          <input
            required
            value={urun.ad}
            onChange={(e) => urunAyarla({ ...urun, ad: e.target.value })}
          />
        </label>
        <label>
          Açıklama
          <input
            required
            value={urun.aciklama}
            onChange={(e) => urunAyarla({ ...urun, aciklama: e.target.value })}
          />
        </label>
        <label>
          Fiyat (₺)
          <input
            required
            type="number"
            min=".01"
            step=".01"
            value={urun.fiyat / 100 || ""}
            onChange={(e) =>
              urunAyarla({ ...urun, fiyat: Math.round(+e.target.value * 100) })
            }
          />
        </label>
        <label>
          Kategori
          <select
            required
            value={urun.kategoriId || ""}
            onChange={(e) =>
              urunAyarla({ ...urun, kategoriId: +e.target.value })
            }
          >
            <option value="">Seçin</option>
            {menu.veri?.map((k) => (
              <option key={k.id} value={k.id}>
                {k.ad}
              </option>
            ))}
          </select>
        </label>
        <button>{urun.id ? "Kaydet" : "Ürün ekle"}</button>
      </form>
      {menu.durumMesaji}
      {menu.veri
        ?.flatMap((k) => k.urunler)
        .map((p) => (
          <div className="panel flex" key={p.id}>
            <b>
              {p.ad} · {para(p.fiyat)}
            </b>
            <button
              className="light"
              onClick={() => {
                urunAyarla(p);
                document.querySelector("#edit")?.scrollIntoView();
              }}
            >
              Düzenle
            </button>
            <button
              onClick={() =>
                islem.calistir(async () => {
                  await api("/urunler/" + p.id + "/mevcut", "PATCH", {
                    mevcut: !p.mevcut,
                  });
                  menu.yenile();
                })
              }
            >
              {p.mevcut ? "Tükendi işaretle" : "Satışa aç"}
            </button>
          </div>
        ))}
    </>
  );
}
