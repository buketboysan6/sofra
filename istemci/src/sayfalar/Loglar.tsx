import { useState } from "react";
import { useVeri } from "../hooks/useVeri";
import { durumlar, para } from "../tipler";
type Kayit = {
  id: number;
  siparisId: number;
  username: string;
  onceki: string;
  durum: string;
  zaman: string;
  toplam: number;
};
export function Loglar() {
  const [no, sec] = useState(""),
    [sayfa, git] = useState(1);
  const { veri, durumMesaji, yenile } = useVeri<Kayit[]>(
    "/admin/loglar?sayfa=" + sayfa + (no ? "&siparis_id=" + no : ""),
    true,
  );
  return (
    <>
      <small>SOFRA · YÖNETİCİ</small>
      <h1>Sipariş kayıtları</h1>
      <div className="panel row">
        <label>
          Sipariş numarası
          <input
            placeholder="Tüm siparişler"
            inputMode="numeric"
            value={no}
            onChange={(e) => {
              sec(
                e.target.value
                  .replace(/\D/g, "")
                  .replace(/^0+/, "")
                  .slice(0, 12),
              );
              git(1);
            }}
          />
        </label>
        <span>En yeni işlem üstte · İstanbul saati</span>
        <button onClick={yenile}>Yenile</button>
      </div>
      <section className="panel">
        {durumMesaji}
        {veri?.map((k) => (
          <div className="log" key={k.id}>
            <button
              className="light"
              onClick={() => {
                sec(String(k.siparisId));
                git(1);
              }}
            >
              #{k.siparisId}
            </button>
            <time>
              {k.zaman.slice(0, 10).split("-").reverse().join(".")} ·{" "}
              {k.zaman.slice(11, 19)}
            </time>
            <strong>{k.username}</strong>
            <span>
              {durumlar[k.onceki] || "Taslak"} → <b>{durumlar[k.durum]}</b>
            </span>
            <strong>{para(k.toplam)}</strong>
          </div>
        ))}
      </section>
      <div className="row">
        <button disabled={sayfa === 1} onClick={() => git(sayfa - 1)}>
          Önceki
        </button>
        {sayfa}. sayfa
        <button disabled={veri?.length !== 20} onClick={() => git(sayfa + 1)}>
          Sonraki
        </button>
      </div>
    </>
  );
}
