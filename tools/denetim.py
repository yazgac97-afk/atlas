"""İçerik envanteri ve denetimi. Kullanım: python3 tools/denetim.py  ->  docs/denetim/rapor.md, inceleme_kuyrugu.csv, sayim.json
Otomatik kontroller hata (düzeltilmeli) ve inceleme (editoryal karar ister) olarak ayrılır. Hiçbir veriyi değiştirmez."""
import csv, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from veri_oku import BOLGELER, KOK, js_oku, soru_kimligi, eski_anahtar, soru_turu, fnv

OUT = os.path.join(KOK, 'docs', 'denetim'); os.makedirs(OUT, exist_ok=True)
hata, inceleme = [], []
def H(tur, yer, ayr): hata.append((tur, yer, ayr))
def I(tur, yer, ayr): inceleme.append((tur, yer, ayr))

KESIN = re.compile(r"\b(kesin(likle)?|mutlaka|her zaman|asla|hiçbir zaman|kanıtı(dır)?|kesin işaret|yalan söylüyor|yalan söylediği(ni)?)\b", re.I)
HASSAS = {'elyuz', 'goz', 'kur', 'yuz'}
say = {}

# ---- görsel sorular
gq = collections.OrderedDict(); tur_say = collections.Counter(); eski = collections.Counter()
for r in BOLGELER:
    d = js_oku(r + '.js'); gq[r] = len(d['q'])
    kok_gorsel = collections.defaultdict(list)
    for j, q in enumerate(d['q']):
        yer = f"{r}#{j + 1} {q['i']}"
        eski[eski_anahtar(r, q)] += 1
        tur_say[soru_turu(q)] += 1
        if q['i'] not in d['img']: H('bozuk medya yolu', yer, q['i'])
        if not (isinstance(q['d'], int) and 0 <= q['d'] < len(q['o'])): H('doğru şık geçersiz', yer, str(q['d']))
        if len(set(q['o'])) != len(q['o']): H('aynı şık tekrar', yer, ' | '.join(q['o']))
        if len(q['o']) != 4: I('şık sayısı 4 değil', yer, str(len(q['o'])))
        if not q.get('a', '').strip(): H('boş açıklama', yer, q['s'])
        kok_gorsel[(q['s'], q['i'])].append(j)
        dogru = q['o'][q['d']]; digerleri = [len(o) for k, o in enumerate(q['o']) if k != q['d']]
        if len(dogru) > 1.6 * max(digerleri) and len(dogru) - max(digerleri) > 15:
            I('doğru şık belirgin uzun (ipucu)', yer, f"{len(dogru)} / {max(digerleri)} karakter")
        if any(w for w in re.findall(r"\w{6,}", dogru.lower()) if w in q['s'].lower()):
            I('doğru şıktaki kelime kökte geçiyor (ipucu)', yer, q['s'] + ' → ' + dogru)
        if r in HASSAS and (KESIN.search(q['s']) or KESIN.search(dogru)):
            I('hassas başlıkta kesinlik bildiren ifade', yer, q['s'] + ' → ' + dogru)
        if re.search(r"\b(soldaki|sağdaki|ortadaki|üstteki|alttaki)\b", q['s'], re.I) is None and re.search(r"foto|görsel|resim", q['s'], re.I) and soru_turu(q) == 'gozlem':
            pass
    for (s, i), js in kok_gorsel.items():
        if len(js) > 1: H('birbirinin kopyası soru (aynı kök + aynı görsel)', f"{r} {i}", f"{len(js)} kez: {s}")
belirsiz = {k: n for k, n in eski.items() if n > 1}
for k, n in belirsiz.items(): H('eski ilerleme anahtarı çakışıyor (1.1-4)', k, f"{n} farklı soru aynı anahtarı paylaşıyor")
say['gorsel_soru'] = {'toplam': sum(gq.values()), 'bolge': len(gq), 'bolge_bazinda': gq, 'tur': dict(tur_say)}

# ---- Öğren
O = js_oku('ogren.js')['m']; ids = collections.Counter(m['id'] for m in O)
for k, n in ids.items():
    if n > 1: H('yinelenen modül kimliği', k, str(n))
OG = js_oku('ogren_gorsel.js'); bolge_img = {r: set(js_oku(r + '.js')['img'].keys()) for r in BOLGELER}
mod_say = collections.Counter(m['k'] for m in O); ders = 0; msoru = 0; bolge_o = collections.defaultdict(lambda: {'modul': 0, 'ders': 0, 'soru': 0})
for m in O:
    b = bolge_o[m['r']]; b['modul'] += 1; b['ders'] += len(m['d']); b['soru'] += len(m['sn']) + len(m['q'])
    ders += len(m['d']); msoru += len(m['sn']) + len(m['q'])
    if m['r'] not in BOLGELER + ['gorgu']: H('yanlış bölge', m['id'], m['r'])
    if m['k'] not in ('b', 'e'): H('yanlış kitap', m['id'], m['k'])
    for i, d in enumerate(m['d']):
        yer = f"{m['id']}:{i} {d['t']}"
        if not d['m'].strip(): H('boş ders metni', yer, '')
        for g in d['g']:
            if g[0] == 'x':
                if g[1] not in OG: H('bozuk ders görseli', yer, str(g[:2]))
            elif g[0] not in bolge_img or g[1] not in bolge_img[g[0]]: H('bozuk ders görseli', yer, str(g[:2]))
        if d['n'] and all(n.strip() in d['m'] for n in d['n']): I('ana noktalar anlatımı aynen tekrarlıyor', yer, '')
    gorulen = set()
    for tur, liste in (('s', m['sn']), ('q', m['q'])):
        for x in liste:
            kok, sik, dg = (x[1], x[2], x[3]) if tur == 's' else (x[0], x[1], x[2])
            yer = f"{m['id']} {tur} {kok[:60]}"
            if not (0 <= dg < len(sik)): H('doğru şık geçersiz', yer, str(dg)); continue
            if len(set(sik)) != len(sik): H('aynı şık tekrar', yer, ' | '.join(sik))
            kid = f"{m['id']}|{tur}|{fnv(kok + chr(10) + sik[dg])}"
            if kid in gorulen: H('birbirinin kopyası modül sorusu', yer, '')
            gorulen.add(kid)
            puf = ' '.join(m['p']).lower()
            if len(sik[dg]) > 12 and sik[dg].lower()[:40] in puf: I('püf noktası cevabı aynen içeriyor (sınavda gizlenmeli)', yer, sik[dg])
say['ogren'] = {'modul': len(O), 'pease_modul': mod_say['b'], 'etkili_modul': mod_say['e'], 'ders': ders, 'modul_sonu_soru': msoru, 'bolge': len(bolge_o), 'bolge_bazinda': bolge_o}

# ---- kartlar
K = js_oku('kartlar.js'); kb = collections.Counter(); onlar = collections.Counter()
for c in K['c']:
    kb[c[1]] += 1; onlar[(c[1], c[3])] += 1
    if not c[4].strip(): H('boş kart arka yüzü', f"{c[1]} {c[3]}", '')
    if len(c[3]) < 25: I('kart ön yüzü tek başına bir ad (hatırlama hedefi belirsiz)', f"{c[1]} {c[2]}", c[3])
for (r, f), n in onlar.items():
    if n > 1: I('aynı bölgede aynı ön yüz', r, f"{n} kez: {f}")
say['kart'] = {'toplam': len(K['c']), 'bolge_bazinda': dict(kb), 'gorsel_kart_kaynak': 'görsel kartlar 838 görsel sorunun kart biçimidir; ayrı içerik değildir'}
say['gorgu'] = {'modul': bolge_o['gorgu']['modul'], 'ders': bolge_o['gorgu']['ders'], 'modul_sorusu': bolge_o['gorgu']['soru'], 'kart': kb['gorgu'], 'gorsel_soru': gq.get('gorgu', 0)}

GY = os.path.join(OUT, 'gorsel_yazi.csv')
if os.path.exists(GY):
    elle = json.load(open(os.path.join(OUT, 'gorsel_yazi_elle.json'), encoding='utf-8')) if os.path.exists(os.path.join(OUT, 'gorsel_yazi_elle.json')) else {}
    for r in csv.DictReader(open(GY, encoding='utf-8')):
        n = len(re.findall(r'[A-Za-zÇĞİÖŞÜçğıöşü]{4,}', r['ocr_metni']))
        if r['cevabi_verebilir'] or r['soru'] in elle:
            H('görseldeki yazı cevabı veriyor (uygulamada puan dışı)', r['soru'], elle.get(r['soru'], 'ortak kelimeler: ' + r['ortak_kelimeler']))
        elif n >= 3:
            I('görselde yazı var; cevabı ele verip vermediği gözle kontrol edilmeli', r['soru'], r['ocr_metni'][:160])
json.dump(say, open(os.path.join(OUT, 'sayim.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with open(os.path.join(OUT, 'inceleme_kuyrugu.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['sinif', 'tur', 'yer', 'ayrinti'])
    for t in hata: w.writerow(['hata'] + list(t))
    for t in inceleme: w.writerow(['inceleme'] + list(t))
ht, it = collections.Counter(t[0] for t in hata), collections.Counter(t[0] for t in inceleme)
md = ['# İçerik denetimi', '', '## Sayım (veri dosyalarından)', '',
      f"- Görsel soru: {say['gorsel_soru']['toplam']} ({say['gorsel_soru']['bolge']} bölge); kitap bilgisi soran {tur_say['kitap']}, görselden gözlem isteyen {tur_say['gozlem']}",
      f"- Öğren: {len(O)} modül (Pease {mod_say['b']} + Etkili Beden Dili {mod_say['e']}), {ders} ders, {msoru} modül sonu sorusu, {len(bolge_o)} konu",
      f"- Bilgi kartı: {len(K['c'])}. Görsel kartlar ayrı içerik değil, 838 görsel sorunun kart biçimi.",
      f"- Görgü ve imaj: {say['gorgu']['modul']} modül, {say['gorgu']['ders']} ders, {say['gorgu']['modul_sorusu']} modül sorusu, {say['gorgu']['kart']} kart, görsel soru {say['gorgu']['gorsel_soru']}",
      '', '## Hatalar', ''] + [f"- {k}: {n}" for k, n in ht.most_common()] + ['', '## Editoryal inceleme kuyruğu', ''] + [f"- {k}: {n}" for k, n in it.most_common()] + \
     ['', 'Ayrıntı: inceleme_kuyrugu.csv. Görsellerdeki yazı Tesseract OCR ile tarandı (tools/gorsel_yazi_denetimi.py); anlamca cevabı veren yazılar OCR metni ve şıklar karşılaştırılarak elle işaretlendi (gorsel_yazi_elle.json).']
open(os.path.join(OUT, 'rapor.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\n'.join(md))
