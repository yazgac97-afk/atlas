# Değişiklikler

## 1.3 — Trader Math görünümü (1.2'nin tüm yeniliklerini de içerir)
- Arayüz Trader Math Course düzenine geçti: koyu kenar çubuğu (logo, "Ara veya git… Ctrl K", Öğren · Görsel test · Kartlar · Sahne okuma · Açık yanlışlarım, numaralı Bölgeler listesi, altta Ayarlar ve koyu/açık tema), koyu üst çubuk (konum izi, Aa yazı boyutu, turuncu AI koç düğmesi), açık içerik, Roboto Flex (uygulamaya gömülü, internet gerekmez).
- Fold / tablet: simge rayı. Telefon: koyu üst çubuk (başlık, ara, Aa, ayarlar) ve 5 sekmeli alt çubuk (Öğren, Test, ortada turuncu AI, Kartlar, Sahne); oturumlarda alt çubuk gizlenir, soru alanı küçülmez.
- İlk açılışta bir kez açık Trader Math görünümü; koyu tema kenar çubuğundaki düğmeden. Eski Spreader görünümü Ayarlar > Görünüm'den geri açılabilir. İlerleme, yanlışlar, kartlar ve API anahtarı değişmez.
- PC paketi release sayfasında APK'nın yanında.

## 1.2 (yerel, yayımlanmadı)

**Doğru ilerleme**
- Görsel soruların ilerlemesi artık kalıcı kimlikle tutuluyor. 1.1-4'te 6 eski anahtarı 19 soru paylaşıyordu. Eski kayıtlar bir kez dönüştürülüyor, silinmiyor ve yedekleniyor; birden çok soruya düşen eski kayıtlar hiçbir soruya yazılmıyor.
- Her deneme olay günlüğüne yazılıyor. İlk deneme, yardımlı deneme, tekrar ve sonraki günde bağımsız doğru ayrı tutuluyor. Aynı soruyu tekrar çözmek ilk sonucu değiştirmiyor.
- Görseli cevabı yazıyla veren 2 soru ilk deneme ölçümünden çıkarıldı (OCR denetimi).

**Telefon, Fold, PC**
- Oturumlarda tek oturum çubuğu: ← · konu · 7/12 · duraklat · menü. Telefonda uygulama başlığı ve şerit gizleniyor; 412×915'te dört şık ilk görünümde.
- Sekme, şerit ve sayaç tek görünüm durumundan türüyor (doğrudan bağlantıdaki yanlış sekme hatası giderildi).
- Büyüteç: yakınlaştır, uzaklaştır, sığdır, kapat; Android geri tuşu açık pencereyi kapatıyor.
- Fold ve PC'de ders ile koç yan yana. Koç genişliği ve odak görünümü ayarlanabiliyor.
- Klavye kısayolları ve yardım (?), Ctrl+K ile arama.

**Öğrenme**
- Açılışta tek ana eylem, kısa oturumlar (3/10/20 dk) ve özet.
- Modül sonu: “Kendini sına” (ipuçları cevaptan sonra) ve “Çalış” (ipucu açılırsa yardımlı).
- Yanlış cevaptan ilgili derse tek dokunuş ve aynı soruya dönüş; “Benzerini dene”; “Sonraya ekle”.
- Sahne okuma: aynı hareketi farklı bağlamda okuyan 6 çift özgün sahne.
- Kartlarda her notun yanında gerçek sonraki tarih ve son notu geri alma.

**Koç**
- Anahtarsız durumda bağlantı kurulumu ve cihazda kitapta arama.
- Bağlam başlığı, gönderilecek metnin önizlemesi, görsel varsayılan kapalı.
- Cevapsız soruda yalnızca ipucu; arama aracı kapalı ve deneme yardımlı sayılıyor.
- Durdur, yeniden dene, zaman aşımı ve hata türleri; geç gelen cevap başka soruya yazılmıyor.

**Veri**
- Hesapsız cihazlar arası devam: dışa aktar ve dosyadan devam et (önizleme, çakışma seçimi, yedek ve geri alma). Anahtar ve sohbet aktarıma girmiyor.
- Sıfırlama Ayarlar'da, kapsamlı ve geri alınabilir.

**Araçlar**
- `tools/build_kimlik.py`, `tools/denetim.py`, `tools/gorsel_yazi_denetimi.py`, `tests/kabul.py`, `pc/build_pc.py`.
