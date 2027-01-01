import { useState } from "react";
import { ArrowRight, ChefHat } from "lucide-react";
import { Kullanici } from "../tipler";
import { api } from "../api/istemci";
import { useIslem } from "../hooks/useIslem";
export function GirisSayfasi({
  oturumDegistir,
}: {
  oturumDegistir: (u: Kullanici) => void;
}) {
  const [kayitModu, kayitModuAyarla] = useState(false),
    [kullaniciAdi, adAyarla] = useState(""),
    [sifre, sifreAyarla] = useState(""),
    [bilgi, bilgiAyarla] = useState(""),
    islem = useIslem();
  return (
    <form
      className="panel auth"
      onSubmit={(e) => {
        e.preventDefault();
        islem.calistir(async () => {
          const body = new URLSearchParams({
            username: kullaniciAdi.trim(),
            password: sifre,
          });
          if (kayitModu) {
            await api("/auth/kayit", "POST", body);
            kayitModuAyarla(false);
            bilgiAyarla("Hesap oluşturuldu. Giriş yapabilirsiniz.");
          } else
            oturumDegistir(await api<Kullanici>("/auth/token", "POST", body));
        });
      }}
    >
      <ChefHat size={42} />
      <small>SOFRA</small>
      {!kayitModu && (
        <p>Müşteri, personel ve yönetici hesapları için ortak giriş.</p>
      )}
      <h1>{kayitModu ? "Kayıt ol" : "Giriş yap"}</h1>
      {bilgi}
      <label>
        Kullanıcı adı
        <input
          required
          minLength={3}
          value={kullaniciAdi}
          onChange={(e) => adAyarla(e.target.value)}
        />
      </label>
      <label>
        Şifre
        <input
          type="password"
          required
          minLength={8}
          placeholder="En az 8 karakter"
          value={sifre}
          onChange={(e) => sifreAyarla(e.target.value)}
        />
      </label>
      {islem.hata}
      <button disabled={islem.beklemede}>
        {kayitModu ? "Hesap oluştur" : "Giriş yap"}
        <ArrowRight />
      </button>
      <button
        type="button"
        className="light"
        onClick={() => {
          kayitModuAyarla(!kayitModu);
          bilgiAyarla("");
        }}
      >
        {kayitModu ? "Girişe dön" : "Kayıt ol"}
      </button>
    </form>
  );
}
