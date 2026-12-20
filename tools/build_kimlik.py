"""web/data/kimlik.js üretir (puan dışı işareti docs/denetim/gorsel_yazi*.json dosyalarından): her görsel sorunun kalıcı kimliği, eski (1.1-4) anahtarı, soru türü, modülü ve kısa kökü.
Uygulama bunu eski ilerlemeyi dönüştürmek, aramak ve karışık testi yalnızca gereken bölgeleri yükleyerek kurmak için kullanır.
Kullanım: python3 tools/build_kimlik.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from veri_oku import BOLGELER, VERI, js_oku, soru_kimligi, eski_anahtar, soru_turu

DEN = os.path.join(os.path.dirname(VERI), '..', 'docs', 'denetim')
pd = {}
for ad in ('gorsel_yazi.json', 'gorsel_yazi_elle.json'):
    yol = os.path.join(DEN, ad)
    if os.path.exists(yol):
        pd.update(json.load(open(yol, encoding='utf-8')))
q, eski, gorulen = {}, {}, set()
for r in BOLGELER:
    d = js_oku(r + '.js')
    satir = []
    for x in d['q']:
        k = soru_kimligi(r, x)
        assert k not in gorulen, 'kimlik çakışması: ' + k
        gorulen.add(k)
        e = eski_anahtar(r, x)
        eski[e] = eski.get(e, 0) + 1
        satir.append([k, e, soru_turu(x), x['k'][0], x['mod'], x['s'], x['i']] + ([1] if k in pd else []))
    q[r] = satir
belirsiz = {e: n for e, n in eski.items() if n > 1}
cikti = {'v': 2, 'q': q, 'belirsiz': belirsiz}
open(os.path.join(VERI, 'kimlik.js'), 'w', encoding='utf-8').write('window.BDI=' + json.dumps(cikti, ensure_ascii=False, separators=(',', ':')) + ';')
print(f"{sum(len(v) for v in q.values())} soru, {len(belirsiz)} belirsiz eski anahtar ({sum(belirsiz.values())} soruyu kapsıyor), puan dışı {sum(1 for v in q.values() for x in v if len(x) > 7)}")
