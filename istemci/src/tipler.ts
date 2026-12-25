export type Kullanici = { username: string; rol: string; access_token: string };
export type Urun = {
  id: number;
  ad: string;
  fiyat: number;
  aciklama: string;
  kategoriId: number;
  mevcut: boolean;
  resim: string;
};
export type Kategori = { ad: string; id: number; urunler: Urun[] };
export type Masa = { ad: string; id: number; kapasite: number };
export type Rezervasyon = {
  id: number;
  masa: Masa;
  tarih: string;
  saatDilimi: string;
  kisi: number;
  durum: string;
};
export type Siparis = {
  id: number;
  zaman: string;
  durum: string;
  toplam: number;
  kalemler: { ad: string; adet: number; birimFiyat: number }[];
};
export const para = (n: number) =>
  (n / 100).toLocaleString("tr-TR", { maximumFractionDigits: 2 }) + " ₺";
export const bugun = () =>
  new Date().toLocaleDateString("sv-SE", { timeZone: "Europe/Istanbul" });
export const durumlar: Record<string, string> = {
  alindi: "Alındı",
  hazirlaniyor: "Hazırlanıyor",
  hazir: "Hazır",
  teslim: "Teslim edildi",
  iptal: "İptal edildi",
  aktif: "Aktif",
};
