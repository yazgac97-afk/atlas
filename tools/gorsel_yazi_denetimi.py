"""Görsel soruların görsellerinde cevabı veren yazı var mı? (Tesseract OCR, tur+eng)
Kullanım: python3 tools/gorsel_yazi_denetimi.py  ->  docs/denetim/gorsel_yazi.csv ve gorsel_yazi.json
Bir soru, görseldeki yazı doğru şıkla en az iki anlamlı kelimeyi (5+ harf, Türkçe harfler sadeleştirilmiş) ya da
doğru şıkkın tamamını paylaşıyorsa işaretlenir. Bu otomatik bir ön elemedir; işaretli soruların her biri gözle doğrulanmalıdır."""
import base64, csv, json, os, re, subprocess, sys, tempfile, unicodedata
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from veri_oku import BOLGELER, KOK, js_oku, soru_kimligi

OUT = os.path.join(KOK, 'docs', 'denetim'); os.makedirs(OUT, exist_ok=True)
DUR = set('acaba ancak arada artik bazen belki biraz bunun bunlar burada daha diger gibi hangi hepsi icin ile ise kadar kendi olan olarak olur onun sonra sadece seyler ustelik veya yani yine zaten'.split())

def sade(s):
    s = s.replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    s = unicodedata.normalize('NFD', s)
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')

def kelimeler(s):
    return {w for w in re.findall(r'[a-z]{5,}', sade(s)) if w not in DUR}

def ocr(is_):
    anahtar, veri = is_
    b = base64.b64decode(veri.split(',', 1)[1])
    with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
        f.write(b); yol = f.name
    try:
        r = subprocess.run(['tesseract', yol, '-', '-l', 'tur+eng', '--psm', '11'], capture_output=True, text=True, timeout=120)
        return anahtar, r.stdout
    finally:
        os.unlink(yol)

if __name__ == '__main__':
    isler, sorular = [], []
    for r in BOLGELER:
        d = js_oku(r + '.js')
        for k, v in d['img'].items():
            isler.append(((r, k), v))
        for q in d['q']:
            sorular.append((r, q))
    with Pool(2) as p:
        metin = dict(p.map(ocr, isler, chunksize=8))
    satir, isaret = [], {}
    for r, q in sorular:
        t = metin.get((r, q['i']), '')
        tk = kelimeler(t)
        dogru = q['o'][q['d']]
        ortak = sorted(tk & kelimeler(dogru))
        tum = sade(dogru).strip() in sade(t)
        yanlis_ortak = max((len(tk & kelimeler(o)) for k, o in enumerate(q['o']) if k != q['d']), default=0)
        flag = (len(ortak) >= 2 or tum or (len(ortak) >= 1 and yanlis_ortak == 0 and len(kelimeler(dogru)) <= 2))
        yazi = len(re.findall(r'[A-Za-zÇĞİÖŞÜçğıöşü]{4,}', t))
        if flag:
            isaret[soru_kimligi(r, q)] = ' '.join(ortak) or 'tam eşleşme'
        satir.append([soru_kimligi(r, q), r, q['i'], yazi, 'evet' if flag else '', ' '.join(ortak), dogru, re.sub(r'\s+', ' ', t)[:240]])
    with open(os.path.join(OUT, 'gorsel_yazi.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['soru', 'bolge', 'gorsel', 'gorseldeki_kelime_sayisi', 'cevabi_verebilir', 'ortak_kelimeler', 'dogru_sik', 'ocr_metni'])
        w.writerows(satir)
    json.dump(isaret, open(os.path.join(OUT, 'gorsel_yazi.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    yazili = sum(1 for s in satir if s[3] >= 3)
    print(f"{len(isler)} görsel tarandı; {yazili} soruda görselde yazı var (3+ kelime); {len(isaret)} soru cevabı verebilecek yazı nedeniyle işaretlendi")
