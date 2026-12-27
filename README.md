# Beden Dili Atlası

Pease'in *Beden Dili* ve *Etkili Beden Dili* kitaplarından bölge bölge **Öğren** dersleri (71 modül, 663 ders, kitabın kendi metniyle; 2.110 modül sonu sorusu), 838 görsel test sorusu, 1.681 aralıklı tekrarlı bilgi kartı, sahne okuma alıştırmaları ve iki kitabı bilen bir AI koç. Arayüz Trader Math Course düzeninde (koyu kenar çubuğu, koyu üst çubuk, açık içerik; telefonda 5 sekmeli alt çubuk); koyu ve açık tema, istenirse Ayarlar'dan eski Spreader görünümü.

## Telefona kurmak
Repo sayfasında sağdaki **Releases** bölümüne gir, en üstteki sürümden `BedenDiliAtlasi-<sürüm>.apk` dosyasını indirip aç. Her güncelleme aynı imzayla yapıldığı için eski sürümün üstüne kurulur; ilerlemen, yanlış listelerin ve API anahtarın telefonda kalır.

AI koç uygulamada kendi Anthropic API anahtarınla çalışır (Ayarlar). Claude.ai'deki sayfa sürümünde anahtar gerekmez.

## PC'de kullanmak
`python3 pc/build_pc.py` → `dist/BedenDiliAtlasi-PC-<sürüm>.zip`. Bu bir kurulum paketi değil, yerel web sürümü: klasörü çıkar, `Atlas-Baslat.bat` (Edge uygulama penceresi) ya da `index.html` ile aç. İnternet gerekmez; ilerleme o tarayıcının yerel deposunda durur.

## Cihazlar arası devam
Hesap ve eşitleme yok. Ayarlar → **İlerlemeyi dışa aktar** (telefonda kopyalanabilir metin) → diğer cihazda **Dosyadan devam et**. Önizleme eklenecek, var olan ve çakışan kayıtları gösterir; aynı dosya iki kez alınınca değişiklik olmaz; önce yedek alınır. API anahtarı, AI sohbeti ve kitap içeriği aktarıma girmez.

## Yapı
- `web/index.html` – uygulamanın tamamı (Claude.ai'de yayınlanan sayfa ile aynı)
- `web/data/` – bölge bölge görsel sorular (görseller içinde), `kartlar.js`, AI arama dizini `metin.js`, Öğren dersleri `ogren.js` + `ogren_gorsel.js`, kalıcı soru kimlikleri `kimlik.js` (`tools/build_kimlik.py` üretir), sahne okuma alıştırmaları `sahneler.js`
- Kayıt (sürüm 2): `bd_taban2` (1.1-4'ten dönüştürülen taban) + `bd_olay` (her deneme bir olay). Eski `bd_atlas`, `bd_kart`, `bd_ogren` anahtarları silinmez.
- `tools/denetim.py` – içerik envanteri ve denetim raporu (`docs/denetim/`); `tools/gorsel_yazi_denetimi.py` – görsellerdeki yazının OCR denetimi
- `tests/kabul.py` – kabul testleri (Chromium, sahte API) → `docs/kabul/`
- `pc/build_pc.py` – PC için yerel web paketi
- `android/build_apk.py` – Android SDK olmadan APK üretir ve imzalar
- `tools/` – verileri kitaplardan üreten betikler (kaynak kitaplar repoda değil); `build_ogren.py` dersleri Strategum içeriğinden üretir
- `.github/workflows/apk.yml` – `main`'e her gönderimde APK üretip Release olarak yayınlar

## Sürüm
Sürüm adı `VERSION` dosyasındadır (3 karakter, ör. `1.1`). Sürüm kodu her derlemede otomatik artar.

Gerekli secrets: `ANDROID_KEYSTORE_B64` (anahtar deposunun base64 hali) ve `KS_PASS`.

Yerel deneme APK'sı (yayın anahtarı olmadan, kurulu uygulamanın yanına ayrı paket olarak kurulur):
`KEYSTORE=deneme.jks KS_PASS=... KS_ALIAS=... APK_PKG=com.eray.bedatltst APK_ETIKET="BD Deneme" python3 android/build_apk.py 1 dist/deneme.apk`

Kitapların içeriği kişisel çalışma içindir; repo gizli tutulmalıdır.
