import { useState } from "react";
import { useNavigate } from "react-router";
import { ShoppingBag, Plus, Minus, ArrowRight, Trash2 } from "lucide-react";
import { Siparis, para } from "../tipler";
import { oturumOku, api } from "../api/istemci";
import { useSepet } from "../context/SepetContext";
import { useIslem } from "../hooks/useIslem";
export function SepetOzeti() {
  const { kalemler, toplam, adetDegistir, temizle, adetToplami } = useSepet(),
    islem = useIslem(),
    yonlendir = useNavigate();
  const [tekIstek, tekIstekSec] = useState(false);
  async function onayla() {
    if (!oturumOku()) {
      yonlendir("/giris");
      return;
    }
    const girdiler = kalemler.map(({ urun, adet }) => ({
      urunId: urun.id,
      adet,
    }));
    if (tekIstek) {
      await api<Siparis>("/siparisler/tek", "POST", { kalemler: girdiler });
    } else {
      const taslak = await api<Siparis>("/siparisler", "POST");
      for (const girdi of girdiler) {
        await api("/siparisler/" + taslak.id + "/kalemler", "POST", girdi);
      }
      await api("/siparisler/" + taslak.id + "/onayla", "POST");
    }
    temizle();
    yonlendir("/siparislerim");
  }
  return (
    <aside id="sepet" className="panel">
      <h2>
        <ShoppingBag />
        Sepetim <em>{adetToplami}</em>
      </h2>
      {!adetToplami ? (
        <div className="empty">
          <ShoppingBag size={46} />
          <h3>Sepetin boş</h3>
          <p>
            Menüden seçtiğin lezzetler
            <br /> burada görünecek.
          </p>
        </div>
      ) : (
        kalemler.map(({ urun: p, adet }) => (
          <div className="line" key={p.id}>
            <div className="row">
              <b>{p.ad}</b>
              {para(p.fiyat * adet)}
            </div>
            <div className="step">
              <button
                disabled={islem.beklemede}
                aria-label="Azalt"
                onClick={() => adetDegistir(p, -1)}
              >
                {adet === 1 ? <Trash2 /> : <Minus />}
              </button>
              {adet}
              <button
                disabled={islem.beklemede}
                aria-label="Artır"
                onClick={() => adetDegistir(p, 1)}
              >
                <Plus />
              </button>
            </div>
          </div>
        ))
      )}
      <div className="row total">
        Toplam <strong>{para(toplam)}</strong>
      </div>
      {adetToplami > 0 && (
        <label className="tek-istek">
          <input
            type="checkbox"
            checked={tekIstek}
            disabled={islem.beklemede}
            onChange={(e) => tekIstekSec(e.target.checked)}
          />
          Tek istekte gönder
        </label>
      )}
      {islem.hata}
      <button
        disabled={!adetToplami || islem.beklemede || kalemler.length > 30}
        onClick={() => islem.calistir(onayla)}
      >
        Siparişi onayla <ArrowRight />
      </button>
      {kalemler.length > 30 && "En fazla 30 çeşit seçin."}
    </aside>
  );
}
