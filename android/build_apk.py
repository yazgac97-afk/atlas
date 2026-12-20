"""Beden Dili Atlası APK'sını web/ klasöründen üretir (Android SDK gerekmez).

Kullanım: python3 android/build_apk.py <versionCode> <cikti.apk>
Ortam:    KEYSTORE (varsayılan android/imza.jks), KS_PASS (anahtar deposu şifresi), KS_ALIAS (varsayılan eray)
Sürüm adı VERSION dosyasından okunur ve 3 karakter olmalıdır (ör. 1.0, 1.1, 2.0).

Hazır derlenmiş taban (android/taban) WebView açan küçük bir uygulamadır:
paket adı, etiket, sürüm ve yedekleme bayrağı ikili manifest içinde yerinde değiştirilir,
classes.dex dexyaz.py ile üretilir, web/ içeriği assets/www altına konur, jarsigner ile imzalanır.
"""
import os, re, shutil, struct, subprocess, sys, zipfile
from PIL import Image, ImageDraw

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(KOK, "android")
VC = int(sys.argv[1]); CIKTI = os.path.abspath(sys.argv[2])
VN = open(os.path.join(KOK, "VERSION")).read().strip()
assert len(VN) == 3, "VERSION 3 karakter olmalı (ör. 1.1)"
PKG = os.environ.get("APK_PKG", "com.eray.bedatlasi")      # yerel deneme için yan yana kurulan ayrı paket (18 karakter)
ETIKET = os.environ.get("APK_ETIKET", "BD Atlası")          # 9 karakter (manifestte yerinde değiştirilir)
assert len(PKG) == 18 and len(ETIKET) == 9, "APK_PKG 18, APK_ETIKET 9 karakter olmalı"
KS = os.environ.get("KEYSTORE", os.path.join(AN, "imza.jks"))
SIFRE = os.environ.get("KS_PASS", "")
ALIAS = os.environ.get("KS_ALIAS", "eray")
assert os.path.exists(KS) and SIFRE, "KEYSTORE ve KS_PASS gerekli"

O = os.path.join(KOK, "build")
shutil.rmtree(O, ignore_errors=True)
os.makedirs(O + "/taban"); os.makedirs(O + "/www/data")

# 1) www: yayınlanan sayfayı tam bir HTML belgesine sar, çevrimdışı çalışsın
h = open(os.path.join(KOK, "web", "index.html"), encoding="utf-8").read()
h = re.sub(r'<link rel="preconnect"[^>]*>\n?', "", h)
h = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>\n?', "", h)
bas = ('<!doctype html><html lang="tr"><head><meta charset="utf-8">'
       '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
       '<style>html,body{margin:0}img{max-width:100%}[hidden]{display:none!important}'
       'body{-webkit-tap-highlight-color:transparent;overscroll-behavior:none}'
       ':root{padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}</style>'
       '<script>window.ANDROID_APP=true</script></head><body>')
open(O + "/www/index.html", "w", encoding="utf-8").write(bas + h + "</body></html>")
for f in os.listdir(os.path.join(KOK, "web", "data")):
    shutil.copy(os.path.join(KOK, "web", "data", f), O + "/www/data/" + f)

# 2) classes.dex
subprocess.run([sys.executable, os.path.join(AN, "dexyaz.py"), PKG, O + "/classes.dex"], check=True)

# 3) manifest
sys.argv = ["x"]
exec(open(os.path.join(AN, "axml.py")).read().split("if __name__")[0])
b = bytearray(open(os.path.join(AN, "taban", "AndroidManifest.xml"), "rb").read())
d, oz = coz(b)  # noqa: F821
def degistir(eski, yeni):
    n = 0
    for s, p, ln, kod in d:
        if s == eski:
            assert len(yeni) == ln and kod == "u16", (eski, yeni)
            b[p:p + ln * 2] = yeni.encode("utf-16le"); n += 1
    assert n, eski
degistir("com.eray.bedendili", PKG); degistir("Strategum", ETIKET); degistir("1.5", VN)
for a in oz:
    if a["res"] == 0x0101021B: struct.pack_into("<I", b, a["off"] + 16, VC)
    if a["ad"] == "allowBackup": struct.pack_into("<I", b, a["off"] + 16, 0)  # API anahtarı yedeklere girmesin
open(O + "/taban/AndroidManifest.xml", "wb").write(b)

# 4) kaynaklar: pencere zemini siyah, vurgu teal
r = bytearray(open(os.path.join(AN, "taban", "resources.arsc"), "rb").read())
for eski, yeni in ((0xFF10242B, 0xFF000000), (0xFFF0B44C, 0xFF51DADC)):
    p, q = struct.pack("<I", eski), struct.pack("<I", yeni); assert r.count(p); r = r.replace(p, q)
open(O + "/taban/resources.arsc", "wb").write(r)

# 5) ikon
def ikon(n):
    S = n * 4; im = Image.new("RGB", (S, S), "#000000"); dr = ImageDraw.Draw(im); T = (81, 218, 220)
    dr.rectangle([0, S - S // 14, S // 2, S], fill=(29, 149, 210)); dr.rectangle([S // 2, S - S // 14, S, S], fill=(211, 53, 55))
    cx = S // 2; w = S // 22
    dr.ellipse([cx - S * .12, S * .13, cx + S * .12, S * .37], outline=T, width=w)
    dr.rounded_rectangle([cx - S * .2, S * .42, cx + S * .2, S * .74], radius=S * .07, outline=T, width=w)
    for x0, y0, x1, y1 in ((-.2, .47, -.33, .7), (.2, .47, .33, .7), (-.1, .74, -.12, .88), (.1, .74, .12, .88)):
        dr.line([cx + S * x0, S * y0, cx + S * x1, S * y1], fill=T, width=w)
    return im.resize((n, n), Image.LANCZOS)
for yo, n in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
    os.makedirs(f"{O}/taban/res/mipmap-{yo}-v4", exist_ok=True)
    ikon(n).save(f"{O}/taban/res/mipmap-{yo}-v4/ic_launcher.png")

# 6) birleştir, imzala, hizala
ham, imzali = CIKTI + ".ham.apk", CIKTI + ".imzali.apk"
with zipfile.ZipFile(ham, "w") as z:
    for k, _, fs in os.walk(O + "/taban"):
        for f in sorted(fs):
            y = os.path.join(k, f); a = os.path.relpath(y, O + "/taban")
            z.write(y, a, compress_type=zipfile.ZIP_STORED if a.endswith((".png", ".arsc")) else zipfile.ZIP_DEFLATED)
    z.write(O + "/classes.dex", "classes.dex", compress_type=zipfile.ZIP_DEFLATED)
    for k, _, fs in os.walk(O + "/www"):
        for f in sorted(fs):
            y = os.path.join(k, f)
            z.write(y, "assets/www/" + os.path.relpath(y, O + "/www").replace(os.sep, "/"), compress_type=zipfile.ZIP_DEFLATED)
subprocess.run(["jarsigner", "-keystore", KS, "-storepass", SIFRE, "-keypass", SIFRE, "-sigalg", "SHA256withRSA",
                "-digestalg", "SHA-256", "-signedjar", imzali, ham, ALIAS], check=True, capture_output=True)
with zipfile.ZipFile(imzali) as g, open(CIKTI, "wb") as fh:
    with zipfile.ZipFile(fh, "w") as z:
        for i in g.infolist():
            veri = g.read(i.filename)
            yeni = zipfile.ZipInfo(i.filename, i.date_time); yeni.compress_type = i.compress_type; yeni.external_attr = i.external_attr
            if i.compress_type == zipfile.ZIP_STORED:
                bas_ = fh.tell() + 30 + len(i.filename.encode("utf-8")); dolgu = (4 - bas_ % 4) % 4
                if dolgu:
                    dolgu += 4
                    yeni.extra = (0xD935).to_bytes(2, "little") + (dolgu - 4).to_bytes(2, "little") + b"\x00" * (dolgu - 4)
            z.writestr(yeni, veri)
os.remove(ham); os.remove(imzali)
dog = subprocess.run(["jarsigner", "-verify", CIKTI], capture_output=True, text=True)
assert "jar verified" in dog.stdout, dog.stdout
print("APK:", CIKTI, round(os.path.getsize(CIKTI) / 1e6, 1), "MB · sürüm", VN, "(", VC, ")")
