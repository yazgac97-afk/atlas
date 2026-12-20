"""web/data/*.js dosyalarını Python'da okumak ve kalıcı kimlikleri üretmek için ortak yardımcılar.

Kimlik kuralları (web/index.html içindeki JS ile birebir aynı olmalı):
  fnv(metin)   = FNV-1a 32 bit, UTF-8 baytları üzerinde, 36 tabanında
  görsel soru  = bölge|görsel_kimliği|fnv(soru + "\n" + doğru_şık)
  eski anahtar = bölge|kitap|grup|len(soru)   (1.1-4 ve öncesi; çakışabiliyor)
  modül sorusu = modül|s veya q|fnv(soru + "\n" + doğru_şık)
"""
import json, os, re

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERI = os.path.join(KOK, "web", "data")
BOLGELER = ['temel', 'el', 'tokalasma', 'yuz', 'kol', 'kultur', 'elyuz', 'goz', 'alan', 'bacak', 'bas', 'govde',
            'aynalama', 'nesne', 'kur', 'oturma', 'sahne']


def js_oku(ad):
    t = open(os.path.join(VERI, ad), encoding='utf-8').read().strip()
    i = t.index('=', t.index('=') + 1) if t.startswith('window.BD=') else t.index('=')
    t = t[i + 1:].strip()
    if t.endswith(';'):
        t = t[:-1]
    return json.loads(t)


def fnv(s):
    h = 0x811c9dc5
    for b in s.encode('utf-8'):
        h ^= b
        h = (h * 0x01000193) & 0xffffffff
    d, out = '0123456789abcdefghijklmnopqrstuvwxyz', ''
    if h == 0:
        return '0'
    while h:
        h, r = divmod(h, 36)
        out = d[r] + out
    return out


def soru_kimligi(r, q):
    return f"{r}|{q['i']}|{fnv(q['s'] + chr(10) + q['o'][q['d']])}"


def utf16_uzunluk(s):
    return len(s.encode('utf-16-le')) // 2


def eski_anahtar(r, q):
    return f"{r}|{q['k']}|{q['g']}|{utf16_uzunluk(q['s'])}"


# soru kökünün neyi ölçtüğü: kitap bilgisi mi, görselden gözlem mi
KITAP_IZI = re.compile(r"kitab|kitap|yazar|pease|bu bölümde|metne göre|araştırma", re.I)


def soru_turu(q):
    return 'kitap' if KITAP_IZI.search(q['s']) else 'gozlem'
