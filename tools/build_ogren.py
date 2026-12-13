"""Öğren modülü verisi: Strategum'daki Pease (bd*) ve Etkili Beden Dili (eb*) modüllerini bölge bölge
web/data/ogren.js'e yazar. Ders görselleri mümkünse görsel testteki aynı resme (bölge dosyası + kimlik) bağlanır;
testte olmayanlar küçültülüp web/data/ogren_gorsel.js'e konur.
Kullanım: python tools/build_ogren.py /yol/strategum
"""
import sys, os, re, json, io, base64, glob
from PIL import Image

STR = sys.argv[1]
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(KOK, "web", "data")
sys.path.insert(0, STR)
os.chdir(STR)
import icerik  # noqa: E402

M = {m["id"]: m for m in icerik.paket()["moduller"]}
MODS = sorted([m for m in M if re.match(r"(bd|eb)\d+$", m)], key=lambda x: (x[:2] != "bd", int(x[2:])))

# modül -> bölge: kartlardaki baskın bölge (kartlar.js ile aynı eşleme)
kart = open(os.path.join(DATA, "kartlar.js"), encoding="utf-8").read()
kart = json.loads(kart[kart.index("=") + 1:].rstrip().rstrip(";"))
say = {}
for c in kart["c"]:
    say.setdefault(c[2], {}).setdefault(c[1], 0)
    say[c[2]][c[1]] += 1
bolge = {m: max(v.items(), key=lambda kv: kv[1])[0] for m, v in say.items()}
eksik = [m for m in MODS if m not in bolge]
assert not eksik, eksik

# görsel testteki resimler: taban ad -> (bölge dosyası, kimlik, anlamı)
yer = {}
for f in sorted(glob.glob(os.path.join(DATA, "*.js"))):
    r = os.path.basename(f)[:-3]
    if r in ("kartlar", "metin", "ogren", "ogren_gorsel"):
        continue
    t = open(f, encoding="utf-8").read()
    d = json.loads(t[t.index("=", t.index("BD[")) + 1:].rstrip().rstrip(";"))
    anlam = {}
    for q in d["q"]:
        anlam.setdefault(q["i"], q["a"])
    for k in d["img"]:
        taban = re.sub(r"(_\d+){4}$", "", k)
        tam = k.endswith("_0_0_1000_1000")
        eski = yer.get(taban)
        if not eski or (tam and not eski[3]):
            yer[taban] = (r, k, anlam.get(k, ""), tam)

ek = {}
def gorsel(yol):
    taban = ("b" if "/beden/" in yol else "e") + os.path.basename(yol)[:-4]
    if taban in yer:
        r, k, a, _ = yer[taban]
        return [r, k, a]
    if taban not in ek:
        im = Image.open(yol)
        im = im.convert("L") if im.mode in ("L", "1", "LA") else im.convert("RGB")
        if im.mode == "RGB":   # neredeyse gri tonlu taramalar tek kanala indirilir
            from PIL import ImageStat
            hsv = im.convert("HSV"); doyg = ImageStat.Stat(hsv.split()[1]).mean[0]
            if doyg < 18: im = im.convert("L")
        o = min(1, 760 / max(im.size))
        if o < 1:
            im = im.resize((round(im.width * o), round(im.height * o)), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "JPEG", quality=72, optimize=True)
        ek[taban] = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    return ["x", taban, ""]

out = []
for mid in MODS:
    m = M[mid]
    out.append({
        "id": mid, "r": bolge[mid], "k": "b" if mid.startswith("bd") else "e",
        "bl": m.get("bolum", ""), "t": m["baslik"], "alt": m.get("alt", ""), "oz": m.get("ozet", ""),
        "d": [{"t": d["baslik"], "m": d["metin"], "n": d.get("noktalar", []),
               "g": [gorsel(g) for g in d.get("gorseller", [])],
               "kp": d.get("kaynak", []), "s": d.get("sayfalar", [])} for d in m["dersler"]],
        "p": m.get("puf", []),
        "sn": [[s["durum"], s["soru"], s["secenekler"], s["dogru"], s.get("aciklama", "")] for s in m.get("senaryolar", [])],
        "q": [[s["soru"], s["secenekler"], s["dogru"], s.get("aciklama", "")] for s in m.get("sorular", [])],
    })

with open(os.path.join(DATA, "ogren.js"), "w", encoding="utf-8") as f:
    f.write("window.BDO=" + json.dumps({"m": out}, ensure_ascii=False, separators=(",", ":")) + ";")
with open(os.path.join(DATA, "ogren_gorsel.js"), "w", encoding="utf-8") as f:
    f.write("window.BDOG=" + json.dumps(ek, separators=(",", ":")) + ";")
print(len(out), "modül", sum(len(x["d"]) for x in out), "ders", len(ek), "ek görsel",
      round(os.path.getsize(os.path.join(DATA, "ogren.js")) / 1e6, 2), "MB metin",
      round(os.path.getsize(os.path.join(DATA, "ogren_gorsel.js")) / 1e6, 2), "MB görsel")
