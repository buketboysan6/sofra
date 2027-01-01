import { ReactNode } from "react";
import { Navigate } from "react-router";
import { useOturum } from "../context/OturumContext";
export function KorumaliRota({
  children,
  personel = false,
}: {
  children: ReactNode;
  personel?: boolean;
}) {
  const { kullanici } = useOturum();
  if (!kullanici) return <Navigate to="/giris" replace />;
  if ((kullanici.rol === "admin" || kullanici.rol === "personel") !== personel)
    return <h2>Bu sayfaya erişim yetkiniz yok.</h2>;
  return children;
}
