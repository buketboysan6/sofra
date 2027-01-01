import { Loglar } from "./sayfalar/Loglar";
import { ReactNode } from "react";
import { Routes, Route, Navigate, NavLink as Link } from "react-router";
import { CookingPot, CalendarDays, LogOut, UserRound } from "lucide-react";
import { useOturum } from "./context/OturumContext";
import { KorumaliRota } from "./bilesenler/KorumaliRota";
import { SepetOzeti } from "./bilesenler/SepetOzeti";
import { GirisSayfasi } from "./sayfalar/GirisSayfasi";
import { MenuSayfasi } from "./sayfalar/MenuSayfasi";
import { SiparislerSayfasi } from "./sayfalar/SiparislerSayfasi";
import { MasaAyirtSayfasi } from "./sayfalar/MasaAyirtSayfasi";
import { RezervasyonlarSayfasi } from "./sayfalar/RezervasyonlarSayfasi";
import { GunlukRaporSayfasi } from "./sayfalar/GunlukRaporSayfasi";
import { YonetimSayfasi } from "./sayfalar/YonetimSayfasi";
export function App() {
  const { kullanici, oturumDegistir } = useOturum();
  const admin = kullanici?.rol === "admin";
  const personel = admin || kullanici?.rol === "personel";
  function koru(node: ReactNode, calisan = false) {
    return <KorumaliRota personel={calisan}>{node}</KorumaliRota>;
  }
  return (
    <>
      <header>
        <nav>
          <Link className="logo" to="/">
            <CookingPot size={33} />
            Sofra
          </Link>
          <Link to="/">Menü</Link>
          {personel ? (
            <>
              <Link to="/mutfak">Mutfak</Link>
              <Link to="/yonetim">Yönetim</Link>
              <Link to="/gun">Günlük rapor</Link>
              {admin && <Link to="/loglar">Sipariş kayıtları</Link>}
            </>
          ) : (
            <>
              <Link to="/rezervasyon">
                <CalendarDays />
                Masa ayırt
              </Link>
              {kullanici && (
                <>
                  <Link to="/siparislerim">Siparişlerim</Link>
                  <Link to="/rezervasyonlarim">Rezervasyonlarım</Link>
                </>
              )}
            </>
          )}
          {kullanici ? (
            <button className="end light" onClick={() => oturumDegistir(null)}>
              {kullanici.username}
              <LogOut />
            </button>
          ) : (
            <Link className="end login" to="/giris">
              <UserRound />
              Giriş yap
            </Link>
          )}
        </nav>
      </header>
      <main>
        <Routes>
          <Route
            path="/loglar"
            element={admin ? <Loglar /> : <Navigate to="/" replace />}
          />
          <Route path="/" element={<MenuSayfasi personel={personel} />} />
          <Route
            path="/giris"
            element={<GirisSayfasi oturumDegistir={oturumDegistir} />}
          />
          <Route path="/sepet" element={<SepetOzeti />} />
          <Route
            path="/hesabim"
            element={koru(
              <>
                <SiparislerSayfasi />
                <RezervasyonlarSayfasi />
              </>,
            )}
          />
          <Route
            path="/yonetim/menu"
            element={koru(<YonetimSayfasi />, true)}
          />
          <Route path="/rezervasyon" element={<MasaAyirtSayfasi />} />
          <Route path="/siparislerim" element={koru(<SiparislerSayfasi />)} />
          <Route
            path="/rezervasyonlarim"
            element={koru(<RezervasyonlarSayfasi />)}
          />
          <Route
            path="/mutfak"
            element={koru(<SiparislerSayfasi personel />, true)}
          />
          <Route path="/yonetim" element={koru(<YonetimSayfasi />, true)} />
          <Route path="/gun" element={koru(<GunlukRaporSayfasi />, true)} />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </main>
    </>
  );
}
