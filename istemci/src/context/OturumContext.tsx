import { useState, useContext, createContext, ReactNode } from "react";
import { useNavigate } from "react-router";
import { Kullanici } from "../tipler";
import { oturumOku } from "../api/istemci";
const OturumContext = createContext<{
  kullanici: Kullanici | null;
  oturumDegistir: (u: Kullanici | null) => void;
} | null>(null);
export function OturumProvider({ children }: { children: ReactNode }) {
  const [kullanici, kullaniciAyarla] = useState(oturumOku),
    yonlendir = useNavigate();
  function oturumDegistir(u: Kullanici | null) {
    sessionStorage.user = JSON.stringify(u);
    if (!u) {
      location.replace("/");
      return;
    }
    kullaniciAyarla(u);
    yonlendir(
      u.rol === "admin" ? "/loglar" : u?.rol === "personel" ? "/mutfak" : "/",
    );
  }
  return (
    <OturumContext.Provider value={{ kullanici, oturumDegistir }}>
      {children}
    </OturumContext.Provider>
  );
}
export function useOturum() {
  const deger = useContext(OturumContext);
  if (!deger) throw Error("OturumProvider bulunamadı");
  return deger;
}
