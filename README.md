# Sofra · IST4017 Proje 3

Restoranın menüsünü, siparişlerini ve masa rezervasyonlarını yönetir. Arayüz Türkçe. Örnek hesaplar yalnızca yerel tanıtım içindir.

## Kurulum

Python 3.12, Node.js 24 LTS, npm ve iki terminal kullanın. Komutlar proje kökünden başlar. Linux/macOS örneği aşağıdadır. Windows PowerShell üzerinde etkinleştirme komutu `.venv\Scripts\Activate.ps1` olur.

~~~sh
cd sunucu
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -c "import secrets;open('.env','x').write('SECRET_KEY='+secrets.token_hex(32)+'\nADMIN_PASSWORD='+secrets.token_urlsafe(18)+'\nDB_URL=sqlite:///sofra.db\n')"
python -m app.tohum
uvicorn app.main:app --reload
~~~

Anahtar komutu yalnızca ilk kurulumda çalıştırılır. .env.example alan adını gösterir. SQLite dosyası otomatik oluşur. İkinci terminalde çalıştırın.

~~~sh
cd istemci
npm install
npm run dev
~~~

http://localhost:5173 üzerinden uygulamayı, http://127.0.0.1:8000/docs üzerinden OpenAPI ekranını açın. Vite /api önekini kaldırarak HTTP ve WebSocket isteklerini sunucuya iletir.

| Rol | Kullanıcı | Şifre |
|---|---|---|
| Müşteri | musteri | Sofra123! |
| Personel | personel | Sofra123! |
| Yönetici | admin | .env oluşturma komutunun ürettiği sunucu/.env içindeki ADMIN_PASSWORD değeri |

Yönetici personel yetkilerini devralır. Üç hesabı da hazırlamak için ilk kurulumda yukarıdaki anahtar komutunu tohumdan önce çalıştırın. .env zaten varsa komut üzerine yazmaz. Eksikse ADMIN_PASSWORD alanına en az 12 karakterlik yerel parola ekleyin ve tohum komutunu yeniden çalıştırın. Gizli değerleri paylaşmayın.

## Denetimler

Sunucu klasöründe sanal ortam etkinken `python -m pytest -q` çalıştırın. Testler geçici SQLite dosyası kullanır. İstemci klasöründe `npx tsc --noEmit` ve `npm run build` çalıştırın.

## API ve roller

| Yöntem ve yol | Yetki ve işlev |
|---|---|
| POST /auth/kayit, /auth/token | Herkes, form içinde username ve password. OAuth2 yanıtı access_token ve token_type içerir. |
| GET /menu, /masalar/plan, /masalar/musait | Herkes. Arama parametreleri tarih (YYYY-MM-DD), saatDilimi ve kisi |
| POST /kategoriler, /urunler, /masalar · GET /masalar | Personel tanımları |
| PUT /urunler/{id} · PATCH /urunler/{id}/mevcut | Personel, fiyat kuruş cinsinden tam sayı |
| POST /siparisler · POST /siparisler/{id}/kalemler ve /onayla | Müşteri taslak açar, her kalemi ekler ve onaylar |
| GET /siparisler/{id}/kalemler | Sahibi veya personel |
| GET /siparisler/benim?sayfa=1&boyut=20 · GET /siparisler/aktif | Sırasıyla müşteri ve mutfak |
| PATCH /siparisler/{id}/durum | Personel ilerletir, sahibi alındı aşamasında iptal eder |
| POST /rezervasyonlar · GET /rezervasyonlar/benim · DELETE /rezervasyonlar/{id} | Müşteri, kendi kayıtları |
| GET /rezervasyonlar?tarih=YYYY-MM-DD · GET /rapor | Personel |
| GET /admin/loglar?sayfa=1&siparis_id=1 | Yalnız yönetici. Sipariş numarası isteğe bağlıdır. |
| POST /siparisler/tek | Müşteri, kalemlerle birlikte onay |
| WS /canli | JWT ile kimliği doğrulanmış kullanıcılar |

## Ek özellikleri deneme

1. **E1** İki ayrı tarayıcıda müşteri ve personel oturumu açın. Siparişi onaylayıp mutfağı izleyin. /canli bağlantısının ilk mesajı JWT’dir. Durum değişikliği yenileme sinyali gönderir. Bağlantı yokken 15 saniyelik sorgu sürer.
2. **E2** sunucu/.env oluşturduktan sonra kökte `docker compose up --build` çalıştırın. Arayüz http://localhost:15174 ve API http://localhost:18081/docs adresindedir. Veriler db biriminde korunur. Durdurmak için `docker compose down` kullanın.
3. **E3** Bir siparişte 31. kalem 422 döndürür. Aynı istemci adresinden bir dakika içinde 16. giriş isteği 429 döndürür. Ağ panelinde X-Frame-Options ve X-Content-Type-Options başlıklarını inceleyin.
4. **E4** Sepete ürün ekleyip **Tek istekte gönder** kutusunu işaretleyin ve siparişi onaylayın. Ağ sekmesinde tek bir POST /api/siparisler/tek görünür. Kutu kapalıyken standart üç adım çalışır. Alternatif olarak Swagger Authorize ile müşteri girişi yapın. POST /siparisler/tek için `{"kalemler":[{"urunId":1,"adet":2}]}` gönderin. Bu alternatif tek işlemde onaylar.
5. **E5** İki müşteriden aynı masa, tarih ve saati ayırtın. İkinci kayıt 409 döner. İptal sonrası aynı masa tekrar seçilebilir. test_race bunu eşzamanlı sınar.
6. **E6** Mutfakta teslimi tamamlayın. Günlük rapor İstanbul tarihine göre o gün onaylanmış ve teslim edilmiş siparişlerin cirosunu, sayısını ve adede göre ilk beş ürünü gösterir. Satışlar ürün kimliğine göre gruplanır. Ad değişirse raporda güncel ad, sipariş geçmişinde satın alma anındaki ad gösterilir.

## Bilinen eksikler ve sınırlar

Tek API süreci hedeflenir. Canlı bağlantılar ve giriş sayacı bellektedir. Ters vekilin arkasında istemciler aynı hız kotasını paylaşabilir. Sepet cihazda kalır. Onay öncesi değişen fiyat için güncel sunucu tutarı geçerlidir. Yarım kalan taslaklar otomatik silinmez. Örnek hesaplarla internete açmayın. Fotoğraf kaynakları fotograflar.txt içindedir. Geliştirme ve belgelerde OpenAI Codex kullanıldı. Ayrıntılar rapordadır.

### Kurumsal ağlarda Docker

Standart kurulum için ek ayar gerekmez. TLS trafiğini kurumsal sertifikayla yöneten ağlarda derleme sırasında güvenilen CA demetini iki servise de Docker BuildKit ile `ca` adlı derleme sırrı olarak bağlayabilirsiniz.  Sertifika imaja kopyalanmaz.

## Hafta 14 düzeni

Örnek olarak bir rezervasyonun izlediği yolu inceleyebilirsiniz.

1. `istemci/src/sayfalar/MasaAyirtSayfasi.tsx` kapasite ve tarih bilgisini alır. `api/istemci.ts` üzerinden müsait masaları sorgular.
2. `sunucu/app/rotalar/rezervasyonlar.py` gövdeyi `modeller.py` içindeki Pydantic şemasıyla doğrular. `bagimliliklar.py` müşteri rolünü ve istek için kullanılacak Depo nesnesini sağlar.
3. `veritabani.py` yazma işlemini BEGIN IMMEDIATE ile başlatır. `depo.py` aynı işlemde uygunluğu yeniden denetler ve kayıt sahibini oturumdan alır. `orm_modeller.py` içindeki kısmi indeks aynı masa ve saatte ikinci aktif kaydı engeller.
4. `RezervasyonlarSayfasi.tsx` kayıtları `hooks/useVeri.ts` aracılığıyla yeniler.

OturumContext sekmeye özel sessionStorage kullanır. SepetContext sayfa yenilemesinde ürünleri localStorage üzerinden geri alır. KorumaliRota görünümü denetler. Yetkilendirme her istekte sunucuda tekrar yapılır.

Canlı sipariş takibi için `ws/rotalar.py` ilk mesajda on saniye içinde belirteç bekler. `ws/yonetici.py` yalnızca ilgili kullanıcıya ve personele yenileme bildirimi gönderir. `hooks/useWebSocket.ts` beklenmeyen kopmalarda bir saniyeden başlayıp en fazla otuz saniyeye ulaşan aralıklarla tekrar bağlanır. Geçersiz kimlik nedeniyle 1008 ile kapanırsa tekrar denemez.

`govde_siniri.py` POST, PUT ve PATCH isteklerini 64 KiB ile sınırlar. Büyük gövdeler 413 döndürür. Bu kontrol siparişin 30 kalem sınırından bağımsızdır. `hiz_siniri.py` giriş kotasını, `guvenlik_basliklari.py` HTTP güvenlik başlıklarını uygular. 36 test için sunucu klasöründe `python -m pytest -q` çalıştırın.

## Yönetici ve masa planı

Admin hesabıyla Sipariş kayıtları ekranına girin. Sipariş numarasına tıklayarak işlemleri süzün. Her satır işlem yapan hesabı, zamanı ve değişen durumu gösterir. Şematik masa planında önce arama yapın. Seçimden sonra sunucu uygunluğu tekrar kontrol eder.

## Teslim belgeleri

[Sofra raporu](Sofra-Rapor.pdf) ve [test çıktısı](TESTLER.txt). Proje 3 zorunlu akışlarının kontrolü için müşteriyle iki ürün seçin, sayfayı yenileyip sepeti doğrulayın. Siparişi onaylayın ve personelle sırayla hazırlama, hazır ve teslim adımlarını uygulayın. Müşteri hesabıyla kendi geçmişini ve rezervasyonlarını inceleyin. İkinci hesabın başka müşterinin siparişine erişemediğini test_foreign_item ve test_foreign_cancel testleri denetler.
