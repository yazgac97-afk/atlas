# Beden Dili Atlası

Pease'in *Beden Dili* ve *Etkili Beden Dili* kitaplarından bölge bölge **Öğren** dersleri (71 modül, 663 ders, kitabın kendi metniyle), görselli test, aralıklı tekrarlı bilgi kartları ve iki kitabı bilen bir AI koç. Arayüz işlem terminali (Spreader) görünümünde; koyu ve açık tema.

## Telefona kurmak
Repo sayfasında sağdaki **Releases** bölümüne gir, en üstteki sürümden `BedenDiliAtlasi.apk` dosyasını indirip aç. Her güncelleme aynı imzayla yapıldığı için eski sürümün üstüne kurulur; ilerlemen, yanlış listelerin ve API anahtarın telefonda kalır.

AI koç uygulamada kendi Anthropic API anahtarınla çalışır (Ayarlar). Claude.ai'deki sayfa sürümünde anahtar gerekmez.

## Yapı
- `web/index.html` – uygulamanın tamamı (Claude.ai'de yayınlanan sayfa ile aynı)
- `web/data/` – bölge bölge görsel sorular (görseller içinde), `kartlar.js`, AI arama dizini `metin.js`, Öğren dersleri `ogren.js` + `ogren_gorsel.js`
- `android/build_apk.py` – Android SDK olmadan APK üretir ve imzalar
- `tools/` – verileri kitaplardan üreten betikler (kaynak kitaplar repoda değil); `build_ogren.py` dersleri Strategum içeriğinden üretir
- `.github/workflows/apk.yml` – `main`'e her gönderimde APK üretip Release olarak yayınlar

## Sürüm
Sürüm adı `VERSION` dosyasındadır (3 karakter, ör. `1.1`). Sürüm kodu her derlemede otomatik artar.

Gerekli secrets: `ANDROID_KEYSTORE_B64` (anahtar deposunun base64 hali) ve `KS_PASS`.

Kitapların içeriği kişisel çalışma içindir; repo gizli tutulmalıdır.
