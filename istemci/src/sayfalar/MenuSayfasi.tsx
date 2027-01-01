import { useState } from "react";
import { NavLink as Link } from "react-router";
import { Plus, Utensils, Search, ChefHat } from "lucide-react";
import { Kategori, para } from "../tipler";
import { useSepet } from "../context/SepetContext";
import { useVeri } from "../hooks/useVeri";
import { SepetOzeti } from "../bilesenler/SepetOzeti";
export function MenuSayfasi({ personel }: { personel: boolean }) {
  const { veri, durumMesaji } = useVeri<Kategori[]>("/menu"),
    [kategoriId, kategoriSec] = useState(0),
    [arama, aramaAyarla] = useState(""),
    sepet = useSepet();
  const urunler = veri
    ?.filter((k) => !kategoriId || kategoriId === k.id)
    .flatMap((k) => k.urunler)
    .filter((p) =>
      p.ad.toLocaleLowerCase("tr").includes(arama.toLocaleLowerCase("tr")),
    );
  return (
    <>
      <div className="title banner">
        <div>
          <small>SOFRA MUTFAĞI</small>
          <h1>Menü</h1>
        </div>
        <label className="search">
          <Search />
          <input
            placeholder="Menüde ara…"
            value={arama}
            onChange={(e) => aramaAyarla(e.target.value)}
          />
        </label>
      </div>
      <div className="layout">
        <section>
          <div className="tabs">
            {[{ id: 0, ad: "Tümü" }, ...(veri || [])].map((k) => (
              <button
                key={k.id}
                className={kategoriId === k.id ? "" : "light"}
                onClick={() => kategoriSec(k.id)}
              >
                {!k.id && <Utensils />}
                {k.ad}
              </button>
            ))}
          </div>
          {durumMesaji || (!urunler?.length && "Ürün bulunamadı.")}
          <div className="grid">
            {urunler?.map((p) => (
              <article
                key={p.id}
                className={"panel food " + (!p.mevcut ? "out" : "")}
              >
                {p.resim ? (
                  <img alt={p.ad} src={"/" + p.resim + ".jpg"} />
                ) : (
                  <ChefHat size={80} />
                )}
                <div>
                  <h3>{p.ad}</h3>
                  <p>{p.aciklama}</p>
                  <div className="row">
                    <strong>{para(p.fiyat)}</strong>
                    {!p.mevcut ? (
                      <b>Tükendi</b>
                    ) : (
                      !personel && (
                        <button
                          aria-label={p.ad + " ekle"}
                          className="plus"
                          onClick={() => sepet.adetDegistir(p, 1)}
                        >
                          <Plus />
                        </button>
                      )
                    )}
                  </div>
                </div>
              </article>
            ))}
          </div>
        </section>
        {personel ? <Link to="/yonetim">Menüyü yönet →</Link> : <SepetOzeti />}
      </div>
      {!!sepet.adetToplami && !personel && (
        <a className="mobile" href="#sepet">
          Sepet ({sepet.adetToplami}) · {para(sepet.toplam)}
        </a>
      )}
    </>
  );
}
