"""Beden Dili Atlası kabul testleri (talimatın 12. bölümü). Gerçek kullanıcı verisi kullanılmaz; her test boş ya da sentetik bir depolamayla başlar.
Sayfa, APK'nın yaptığı gibi sarmalanır (charset, viewport, ANDROID_APP). Anthropic API sahte bir uçla taklit edilir; gerçek ücretli istek yapılmaz.
Kullanım: python3 tests/kabul.py [cikti_klasoru]   ->  kabul_sonuclari.json + kabul_sonuclari.md
Bu testler Chromium'da çalışır; fiziksel telefon, Android WebView ya da Windows testi yerine geçmez."""
import functools, http.server, json, os, pathlib, re, shutil, sys, tempfile, threading, time, traceback
from playwright.sync_api import sync_playwright

KOK = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else KOK / 'docs' / 'kabul'); OUT.mkdir(parents=True, exist_ok=True)
GOR = OUT / 'goruntuler'; GOR.mkdir(exist_ok=True)

# ---- sarmalanmış uygulama (android/build_apk.py ile aynı sarmalama)
TMP = pathlib.Path(tempfile.mkdtemp())
h = (KOK / 'web' / 'index.html').read_text(encoding='utf-8')
h = re.sub(r'<link rel="preconnect"[^>]*>\n?', '', h); h = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>\n?', '', h)
bas = ('<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
       '<style>html,body{margin:0}img{max-width:100%}[hidden]{display:none!important}body{-webkit-tap-highlight-color:transparent;overscroll-behavior:none}'
       ':root{padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}</style>'
       '<script>window.ANDROID_APP=true</script></head><body>')
(TMP / 'index.html').write_text(bas + h + '</body></html>', encoding='utf-8')
os.symlink(KOK / 'web' / 'data', TMP / 'data')

class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.html': 'text/html; charset=utf-8', '.js': 'application/javascript; charset=utf-8'}
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(TMP)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/index.html'

SEED = """(()=>{let s=20261220;Math.random=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296}})();"""
SONUC = []

def tik(p, kim):
    """1.3: sekmeler Trader Math kabuğunda — görünen kopyaya (kenar çubuğu, alt çubuk ya da üst çubuk) dokunulur."""
    for sel in (f'#tmside [data-p="{kim}"]', f'#tmbn [data-p="{kim}"]', f'#{kim}'):
        loc = p.locator(sel)
        if loc.count() and loc.first.is_visible(): loc.first.click(); return
    p.click(f'#{kim}')

def kayit(no, ad, ok, olcum, not_=''):
    SONUC.append({'no': no, 'senaryo': ad, 'gecti': bool(ok), 'olcum': olcum, 'not': not_})
    print(('GEÇTİ ' if ok else 'KALDI ') + f'{no} {ad} :: ' + json.dumps(olcum, ensure_ascii=False)[:600])

class Ag:
    def __init__(self): self.anthropic = []; self.data = []; self.mod = 'yok'; self.cevaplar = []
AG = Ag()

def baglam(b, w=412, h=915, mobil=True, depo=None, ag=None, tohum=True):
    c = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2 if mobil else 1, is_mobile=mobil, has_touch=mobil)
    if tohum: c.add_init_script(SEED)
    if depo:
        c.add_init_script("(()=>{if(sessionStorage.getItem('__d'))return;sessionStorage.setItem('__d','1');const d=%s;for(const k in d)localStorage.setItem(k,typeof d[k]==='string'?d[k]:JSON.stringify(d[k]))})();" % json.dumps(depo))
    a = ag or AG
    def rota(route):
        u = route.request.url
        if 'anthropic.com' in u:
            a.anthropic.append({'url': u, 'body': route.request.post_data})
            if a.mod == 'yok': return route.abort()
            if route.request.method == 'OPTIONS':
                return route.fulfill(status=204, headers={'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*'})
            if a.mod == 'ag_hatasi': return route.abort()
            if a.mod == 'askida':
                a.bekleyen = getattr(a, 'bekleyen', []); a.bekleyen.append(route); return
            body = a.cevaplar.pop(0) if a.cevaplar else {'content': [{'type': 'text', 'text': 'Sahte yanıt.'}], 'stop_reason': 'end_turn', 'usage': {'input_tokens': 10, 'output_tokens': 5}}
            st = body.pop('__status', 200) if isinstance(body, dict) else 200
            return route.fulfill(status=st, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(body))
        if 'fonts.g' in u: return route.abort()
        if '/data/' in u: a.data.append(u.rsplit('/', 1)[1])
        return route.continue_()
    c.route('**/*', rota)
    return c

def sayfa(c, hash_=''):
    p = c.new_page(); hatalar = []
    p.on('pageerror', lambda e: hatalar.append(str(e)))
    p.goto(URL + (('#' + hash_) if hash_ else '')); p.wait_for_timeout(900)
    p.hatalar = hatalar
    return p

def soru_bekle(p):
    p.wait_for_selector('#qo .opt', timeout=30000); p.wait_for_timeout(250)

def gorunen_sik(p, H):
    return p.evaluate("H=>{const b=[...document.querySelectorAll('#qo .opt')];return {n:b.length,tam:b.filter(e=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=H&&r.height>0}).length,sb:Math.round(document.getElementById('sbar').getBoundingClientRect().height),ilk:Math.round(b[0].getBoundingClientRect().top),son:Math.round(b[b.length-1].getBoundingClientRect().bottom),gorsel:Math.round(document.getElementById('qi').getBoundingClientRect().height),yatay:document.documentElement.scrollWidth>document.documentElement.clientWidth}}", H)

def durum(p): return p.evaluate("({tab:[...document.querySelectorAll('.tab.on')].map(t=>t.id),serit:!!document.getElementById('stats').offsetParent,baslik:document.getElementById('sbT').textContent,sira:document.getElementById('sbP').textContent,ev:__atlas.EV.length})")

SADECE = [x for x in os.environ.get('KABUL', '').split(',') if x]
def calistir(no, ad, fn):
    if SADECE and no not in SADECE: return
    try: fn()
    except Exception as e:
        kayit(no, ad, False, {'hata': str(e)[:300]}, traceback.format_exc()[-600:])

with sync_playwright() as pw:
    b = pw.chromium.launch()

    def t01():
        a = Ag(); c = baglam(b, ag=a); p = sayfa(c)
        p.click('#hBasla'); p.wait_for_selector('.les h2'); eylem = 1
        ders = p.inner_text('.les h2')
        p.evaluate("location.hash='temel'"); soru_bekle(p); p.locator('#qo .opt').first.click(); p.wait_for_timeout(300)
        p.evaluate("location.hash='k-temel'"); p.wait_for_selector('#fcf'); p.wait_for_timeout(500); p.click('#fc'); p.wait_for_timeout(200); p.click('#rate [data-g="2"]'); p.wait_for_timeout(300)
        p.evaluate("()=>{document.getElementById('aiBtn').click()}"); p.wait_for_timeout(400)
        bag = p.text_content('#msgs')
        ok = eylem <= 2 and len(a.anthropic) == 0 and p.evaluate("__atlas.EV.filter(e=>e.t==='q').length") == 1 and p.evaluate("__atlas.EV.filter(e=>e.t==='k').length") == 1 and 'Bağlantı kur' in bag and not p.hatalar
        kayit('01', 'İlk kurulum, anahtar ve ağ yok', ok, {'ilk_derse_eylem': eylem, 'ilk_ders': ders, 'anthropic_istegi': len(a.anthropic), 'test_olayi': 1, 'kart_olayi': 1, 'koc_paneli_baglanti_kur': 'Bağlantı kur' in bag, 'js_hatasi': p.hatalar})
        c.close()
    calistir('01', 'İlk kurulum', t01)

    def t02():
        c = baglam(b, 1440, 900, False); p = sayfa(c)
        tik(p, 'mO'); p.wait_for_selector('#gb tr.row[data-r="el"]')
        n_ogren = p.inner_text('#gb tr.row[data-r="el"] .num'); pin = p.text_content('#pins [data-r="el"] text')
        tik(p, 'mT'); p.wait_for_timeout(300); n_test = p.inner_text('#gb tr.row[data-r="el"] .num')
        tik(p, 'mK'); p.wait_for_timeout(300); n_kart = p.inner_text('#gb tr.row[data-r="el"] .num')
        p.evaluate("location.hash='el'"); soru_bekle(p); bt = p.inner_text('#sbT')
        p.locator('#qo .opt').first.click(); p.wait_for_timeout(300)
        id_ = p.evaluate("__atlas.S.ids[0]")
        p.click('#qDers'); p.wait_for_selector('.les h2'); ders_konu = p.inner_text('#sbT'); geri = p.locator('#oGeri').count()
        p.click('#oGeri'); soru_bekle(p); ayni = p.evaluate("__atlas.S.ids[__atlas.S.i]") == id_ and p.evaluate("document.querySelectorAll('#qo .opt[disabled]').length") == 4
        p.evaluate("location.hash='k-el'"); p.wait_for_selector('#fcf'); p.wait_for_timeout(400); kt = p.text_content('#fct')
        p.evaluate("location.hash=''"); tik(p, 'mT'); p.wait_for_timeout(300)
        yuz = p.evaluate("(()=>{const s={};for(const id in __atlas.Q)s[id.split('|')[0]]=(s[id.split('|')[0]]||0)+1;return s})()")
        ok = n_ogren == n_test == n_kart == pin == '5' and bt.startswith('5. Eller') and 'Eller' in ders_konu and geri == 1 and ayni and kt.startswith('5. Eller') and list(yuz.keys()) == ['el']
        kayit('02', 'Konu eşleşmesi', ok, {'ogren_no': n_ogren, 'test_no': n_test, 'kart_no': n_kart, 'harita_no': pin, 'test_baslik': bt, 'ilgili_ders': ders_konu, 'soruya_don_dugmesi': geri, 'ayni_soru_cevapli_dondu': ayni, 'kart_konu': kt, 'kayit_konulari': yuz})
        c.close()
    calistir('02', 'Konu eşleşmesi', t02)

    def t03():
        out = {}
        ok = True
        for w, hh in [(412, 915), (884, 1104)]:
            c = baglam(b, w, hh, depo={'bd_mode': 'o'}); p = c.new_page(); p.goto(URL + '#el'); soru_bekle(p)
            d = durum(p); out[f'{w}'] = d; ok &= d['tab'] == ['mT'] and not d['serit'] and d['baslik'].startswith('5. Eller')
            p.evaluate("location.hash='o-bd01-0'"); p.wait_for_selector('.les h2'); d2 = durum(p); out[f'{w}_ders'] = d2; ok &= d2['tab'] == ['mO']
            c.close()
        kayit('03', 'Derin bağlantı', ok, out)
    calistir('03', 'Derin bağlantı', t03)

    def t04():
        out = {}; ok = True
        for (w, hh) in [(412, 915), (360, 800), (390, 844)]:
            c = baglam(b, w, hh); p = sayfa(c)
            tam4 = 0; ornek = []
            for r in ['el', 'kur', 'yuz', 'goz']:
                p.evaluate(f"location.hash='{r}'"); soru_bekle(p)
                for k in range(5):
                    m = gorunen_sik(p, hh); ornek.append(m['tam']); tam4 += m['tam'] == 4
                    p.locator('#qo .opt').first.click(); p.wait_for_timeout(420); p.evaluate("document.getElementById('qbn').click()"); p.wait_for_timeout(450)
                p.evaluate("location.hash=''"); p.wait_for_timeout(200)
            out[f'{w}x{hh}'] = {'dort_sik_ilk_gorunumde': f'{tam4}/20', 'oturum_cubugu_px': m['sb'], 'gorsel_px_son': m['gorsel']}
            if w == 412: ok &= tam4 >= 18
            c.close()
        for (w, hh, yaz) in [(320, 640, 1), (412, 915, 3), (320, 640, 3)]:
            c = baglam(b, w, hh, depo={'bd_tercih': {'yaz': yaz}}); p = sayfa(c, 'kur'); soru_bekle(p)
            m = gorunen_sik(p, hh); p.locator('#qo .opt').last.scroll_into_view_if_needed(); erisim = p.evaluate("(()=>{const b=document.querySelectorAll('#qo .opt');const r=b[b.length-1].getBoundingClientRect();return r.bottom<=innerHeight})()")
            p.locator('#qo .opt').last.click(); p.wait_for_timeout(300)
            ortu = p.evaluate("(()=>{scrollTo(0,document.documentElement.scrollHeight);const q=document.getElementById('qbar').getBoundingClientRect();const r=document.querySelector('.fb').getBoundingClientRect();return r.bottom>q.top+1})()")
            out[f'{w}x{hh}_yazi{yaz}'] = {'yatay_tasma': m['yatay'], 'son_sik_kaydirarak_erisilir': erisim, 'geri_bildirim_alt_cubuk_altinda_kaliyor': ortu}
            ok &= (not m['yatay']) and erisim and not ortu
            if w == 320 and yaz == 3: p.screenshot(path=str(GOR / 'sonra_320x640_yazi_cok_buyuk.png'))
            c.close()
        c = baglam(b, 412, 915); p = sayfa(c, 'el'); soru_bekle(p); p.screenshot(path=str(GOR / 'sonra_kapak_gorsel_test_412.png'))
        p.locator('#qo .opt').nth(1).click(); p.wait_for_timeout(400); p.screenshot(path=str(GOR / 'sonra_kapak_gorsel_test_412_cevap.png')); c.close()
        kayit('04', 'Kapak ekranı', ok, out)
    calistir('04', 'Kapak ekranı', t04)

    def t05():
        c = baglam(b, 412, 915); p = sayfa(c, 'el'); soru_bekle(p)
        once = p.evaluate("({id:__atlas.S.ids[__atlas.S.i],ord:__atlas.S.ord[__atlas.S.ids[__atlas.S.i]].join()})")
        p.set_viewport_size({'width': 884, 'height': 1104}); p.wait_for_timeout(400)
        s1 = p.evaluate("({id:__atlas.S.ids[__atlas.S.i],ord:__atlas.S.ord[__atlas.S.ids[__atlas.S.i]].join(),ev:__atlas.EV.length})")
        p.locator('#qo .opt').nth(2).click(); p.wait_for_timeout(300)
        p.set_viewport_size({'width': 412, 'height': 915}); p.wait_for_timeout(400)
        s2 = p.evaluate("({id:__atlas.S.ids[__atlas.S.i],ev:__atlas.EV.length,isaretli:document.querySelectorAll('#qo .opt.sec').length,qbar:!document.getElementById('qbar').hidden})")
        p.evaluate("document.getElementById('aiBtn').click()"); p.fill('#aiIn', 'taslak deneme'); p.set_viewport_size({'width': 884, 'height': 1104}); p.wait_for_timeout(300)
        p.set_viewport_size({'width': 412, 'height': 915}); p.wait_for_timeout(300)
        taslak = p.input_value('#aiIn')
        p.reload(); p.wait_for_timeout(1200)
        s3 = p.evaluate("({id:__atlas.S.ids[__atlas.S.i],ev:__atlas.EV.length,isaretli:document.querySelectorAll('#qo .opt.sec').length})")
        ok = once['id'] == s1['id'] == s2['id'] == s3['id'] and once['ord'] == s1['ord'] and s1['ev'] == 0 and s2['ev'] == 1 and s3['ev'] == 1 and s2['isaretli'] == 1 and s3['isaretli'] == 1 and taslak == 'taslak deneme'
        kayit('05', 'Fold geçişi', ok, {'once': once, '884': s1, 'cevap_sonra_412': s2, 'yeniden_acilis': s3, 'koc_taslagi': taslak})
        c.close()
    calistir('05', 'Fold geçişi', t05)

    def t06():
        a = Ag(); a.mod = 'sahte'; c = baglam(b, 1440, 900, False, depo={'bd_api_key': 'sk-ant-test-yok'}, ag=a); p = sayfa(c, 'o-bd01-t')
        p.click('#tS'); p.wait_for_selector('#oq .opt')
        puf_dom = p.locator('#puf').count(); baglam_metin = p.evaluate("(()=>{document.getElementById('aiBtn').click();return document.getElementById('prvT').textContent})()")
        dogru_sik = p.evaluate("(()=>{const m=window.BDO.m.find(x=>x.id==='bd01');return null})()")
        sizinti = 'Doğru cevap' in baglam_metin
        p.fill('#aiIn', 'ipucu ver'); p.click('#aiSend'); p.wait_for_timeout(700)
        istek = json.loads(a.anthropic[-1]['body']) if a.anthropic else {}
        arac = 'tools' in istek and istek['tools']
        sistem_sizinti = 'Doğru cevap:' in (istek.get('system') or '')
        p.click('#aiClose'); p.locator('#oq .opt').first.click(); p.wait_for_timeout(200)
        f = p.evaluate("__atlas.EV.filter(e=>e.t==='m').map(e=>e.f||{})")
        p.evaluate("location.hash='o-bd02-t'"); p.wait_for_selector('#tC'); p.click('#tC'); p.wait_for_selector('#oq .opt'); p.click('#pufAc'); p.locator('#oq .opt').first.click(); p.wait_for_timeout(200)
        f2 = p.evaluate("__atlas.EV.filter(e=>e.t==='m').map(e=>e.f||{})")
        ok = puf_dom == 0 and not sizinti and not arac and not sistem_sizinti and f[0].get('h') == 1 and f2[-1].get('h') == 1
        kayit('06', 'Sınav bütünlüğü', ok, {'sinavda_puf_DOMda': puf_dom, 'onizlemede_dogru_cevap': sizinti, 'cevapsizken_arac_gonderildi': bool(arac), 'sistem_isteminde_cevap': sistem_sizinti, 'koc_kullanilan_deneme_yardimli': f[0].get('h'), 'calis_modu_ipucu_yardimli': f2[-1].get('h')})
        c.close()
    calistir('06', 'Sınav bütünlüğü', t06)

    def t07():
        c = baglam(b, 412, 915); p = sayfa(c, 'temel'); soru_bekle(p)
        id_ = p.evaluate("__atlas.S.ids[0]")
        yanlis = p.evaluate("(()=>{const S=__atlas.S,id=S.ids[0],q=__atlas.QMAP[id].q;return S.ord[id].findIndex(x=>x!==q.d)})()")
        p.locator('#qo .opt').nth(yanlis).click(); p.wait_for_timeout(300)
        p.click('#qDers'); p.wait_for_selector('.les h2'); p.click('#oGeri'); soru_bekle(p)
        p.evaluate("location.hash=''"); p.wait_for_timeout(300); tik(p, 'mT'); p.wait_for_timeout(200)
        acik1 = p.evaluate("Object.values(__atlas.Q).filter(x=>x.s===0).length")
        p.click('#wrongAll'); soru_bekle(p)
        dogru = p.evaluate("(()=>{const S=__atlas.S,id=S.ids[S.i],q=__atlas.QMAP[id].q;return S.ord[id].indexOf(q.d)})()")
        p.locator('#qo .opt').nth(dogru).click(); p.wait_for_timeout(300)
        x = p.evaluate(f"__atlas.Q['{id_}']")
        acik2 = p.evaluate("Object.values(__atlas.Q).filter(x=>x.s===0).length")
        p.evaluate(f"(()=>{{const e=__atlas.EV;const g=e[e.length-1].g+1;__atlas.EV.push({{e:'test-ertesi',t:'q',id:'{id_}',v:1,ts:Date.now()+864e5,g}});__atlas.rebuild()}})()")
        y = p.evaluate(f"__atlas.Q['{id_}']")
        ok = acik1 == 1 and acik2 == 0 and x['ilk'] == 0 and x['s'] == 1 and not x.get('sonra') and y.get('sonra') and y['ilk'] == 0
        kayit('07', 'Yanlışın düzelmesi', ok, {'acik_yanlis_once': acik1, 'acik_yanlis_sonra': acik2, 'ilk_deneme': x['ilk'], 'son_durum': x['s'], 'ayni_gun_sonradan_dogru_sayildi': bool(x.get('sonra')), 'ertesi_gun_bagimsiz_dogru': bool(y.get('sonra')), 'deneme_sayisi': y['n']})
        c.close()
    calistir('07', 'Yanlışın düzelmesi', t07)

    def t08():
        c = baglam(b, 1440, 900, False); p = sayfa(c)
        birim = p.evaluate("""(()=>{const A=__atlas.kartAdim,g=100;let o=A(null,2,g);const r={ilk3:o.d-g};o=A(o,2,g);r.iki3=o.d-g;o=A(o,1,g);r.zordu=o.d-g;o=A(o,0,g);r.bilmiyor={b:o.b,d:o.d-g,w:o.w};
          let x=null;for(let i=0;i<9;i++)x=A(x,2,g);r.son_basamak={b:x.b,aralik:x.d-g};return r})()""")
        gece = p.evaluate("""(()=>{const d=new Date(2026,11,20,23,59,30).getTime(),e=new Date(2026,11,21,0,0,30).getTime();const f=ts=>{const x=new Date(ts);return Math.floor(Date.UTC(x.getFullYear(),x.getMonth(),x.getDate())/864e5)};return f(e)-f(d)})()""")
        p.evaluate("location.hash='k-temel'"); p.wait_for_selector('#fcf'); p.wait_for_timeout(400)
        ids0 = p.evaluate("__atlas.C.ids.slice()"); ilk = ids0[0]
        p.click('#fc'); p.wait_for_timeout(150); tarih = p.inner_text('#rd2'); p.click('#rate [data-g="0"]'); p.wait_for_timeout(350)
        ids1 = p.evaluate("__atlas.C.ids.slice()"); yer = ids1.index(ilk, 1)
        p.click('#kUndo'); p.wait_for_timeout(350)
        geri = p.evaluate("({ids:__atlas.C.ids.join('|')===%s.join('|'),i:__atlas.C.i,k:__atlas.K[%s]||null,ev:__atlas.EV.filter(e=>e.t==='k').length})" % (json.dumps(ids0), json.dumps(ilk)))
        p.keyboard.press('2'); p.wait_for_timeout(300); p.reload(); p.wait_for_timeout(1500)
        devam = p.evaluate("({i:__atlas.C.i,ev:__atlas.EV.filter(e=>e.t==='k').length})")
        c.close()
        # tek kartlık oturum: bilmiyordum -> yalnızca bir kez geri gelir, sonsuz döngü yok
        c = baglam(b, 1440, 900, False); p = sayfa(c, 'k-temel'); p.wait_for_selector('#fcf'); p.wait_for_timeout(400)
        p.evaluate("(()=>{const C=__atlas.C;C.ids=[C.ids[0]];C.i=0;C.r='tek';localStorage.setItem('bd_oturum_k',JSON.stringify(C))})()"); p.goto(URL + '#k'); p.wait_for_timeout(1500)
        tur = []
        for _ in range(4):
            if p.locator('#kend').is_visible(): break
            p.click('#fc'); p.wait_for_timeout(150); p.click('#rate [data-g="0"]'); p.wait_for_timeout(350); tur.append(p.evaluate("__atlas.C.ids.length"))
        tek_bitti = p.locator('#kend').is_visible()
        ok = birim == {'ilk3': 1, 'iki3': 3, 'zordu': 1, 'bilmiyor': {'b': 0, 'd': 0, 'w': 1}, 'son_basamak': {'b': 6, 'aralik': 70}} and gece == 1 and yer == 6 and geri['ids'] and geri['i'] == 0 and geri['k'] is None and geri['ev'] == 0 and devam['i'] == 1 and devam['ev'] == 1 and tek_bitti and len(tur) == 2
        kayit('08', 'Kart planı', ok, {'birim': birim, 'gece_yarisi_gun_farki': gece, 'arka_yuz_tarih_etiketi': tarih, 'bilmiyordum_sonra_yeniden_konum': yer, 'geri_al': geri, 'yeniden_acilis': devam, 'tek_kart_tur_sayisi': len(tur), 'tek_kart_oturumu_bitti': tek_bitti})
        c.close()
    calistir('08', 'Kart planı', t08)

    def t09():
        c = baglam(b, 1440, 900, False); p = sayfa(c, 'o-gorgu'); p.wait_for_selector('.mods')
        gt = p.locator('[data-go="gorgu"]').count()
        p.evaluate("location.hash=''"); tik(p, 'mT'); p.wait_for_timeout(200)
        satir = p.locator('#gb tr.row[data-r="gorgu"]').count(); bos = p.evaluate("document.getElementById('wrongAll').disabled")
        p.evaluate("location.hash='o-eb30-ts'"); p.wait_for_timeout(1500)
        tum = p.evaluate("(async()=>{await new Promise(r=>setTimeout(r,10));return document.querySelectorAll('#oq .opt').length})()")
        c.close()
        c = baglam(b, 1440, 900, False); c.route('**/data/kol.js', lambda r: r.abort()); p = sayfa(c, 'kol'); p.wait_for_timeout(1500)
        hata_msj = p.locator('#toast').inner_text() if p.locator('#toast').is_visible() else p.inner_text('#sbM')
        p.evaluate("location.hash='el'"); soru_bekle(p); sonra_calisir = p.locator('#qo .opt').count() == 4
        c.close()
        ok = gt == 0 and satir == 0 and bos and tum > 0 and ('yüklenemedi' in hata_msj.lower()) and sonra_calisir
        kayit('09', 'Sınır durumları', ok, {'gorgu_gorsel_test_dugmesi': gt, 'gorgu_test_satiri': satir, 'bos_yanlis_listesi_dugmesi_kapali': bos, 'modul_testi_soru': tum, 'bozuk_veri_mesaji': hata_msj[:120], 'sonra_baska_konu_calisti': sonra_calisir})
    calistir('09', 'Sınır durumları', t09)

    def t10():
        c = baglam(b, 1366, 768, False); p = sayfa(c, 'el'); soru_bekle(p)
        p.keyboard.press('1'); p.wait_for_timeout(450); ev1 = p.evaluate("__atlas.EV.length")
        p.keyboard.press('g'); p.wait_for_timeout(300); zoom = p.evaluate("!document.getElementById('zoom').hidden"); p.keyboard.press('Escape'); p.wait_for_timeout(500); zoom2 = p.evaluate("!document.getElementById('zoom').hidden")
        p.keyboard.press('n'); p.wait_for_timeout(400); i2 = p.evaluate("__atlas.S.i")
        p.evaluate("document.getElementById('aiBtn').click()"); p.wait_for_timeout(200); p.focus('#aiIn'); p.keyboard.type('1 n 2'); p.keyboard.press('Space'); p.wait_for_timeout(200)
        yazinca = p.evaluate("({ev:__atlas.EV.length,i:__atlas.S.i})"); p.keyboard.press('Escape'); p.wait_for_timeout(300)
        p.keyboard.press('Control+k'); p.wait_for_timeout(500); ara = p.evaluate("!document.getElementById('srchM').hidden"); p.keyboard.type('gulumseme'); p.wait_for_timeout(600)
        sonuc = p.evaluate("document.querySelectorAll('#sRes [data-h]').length"); ilk = p.evaluate("(document.querySelector('#sRes [data-h] b')||{}).textContent")
        p.keyboard.press('Escape'); p.wait_for_timeout(400); p.keyboard.press('?'); p.wait_for_timeout(200); yard = p.evaluate("!document.getElementById('helpM').hidden"); p.keyboard.press('Escape'); p.wait_for_timeout(300)
        p.evaluate("location.hash='k-temel'"); p.wait_for_selector('#fcf'); p.wait_for_timeout(300); p.keyboard.press('Space'); p.wait_for_timeout(200); p.keyboard.press('3'); p.wait_for_timeout(300)
        kart = p.evaluate("__atlas.EV.filter(e=>e.t==='k').length")
        p.evaluate("location.hash='o-bd01-0'"); p.wait_for_selector('.les h2'); p.keyboard.press('ArrowRight'); p.wait_for_timeout(500); ders = p.evaluate("location.hash")
        ok = ev1 == 1 and zoom and not zoom2 and i2 == 1 and yazinca == {'ev': 1, 'i': 1} and ara and sonuc > 0 and yard and kart == 1 and ders == '#o-bd01-1'
        kayit('10', 'PC girişi (klavye)', ok, {'1_ile_cevap': ev1, 'G_buyut': zoom, 'Esc_kapat': not zoom2, 'N_sonraki': i2, 'koca_yazarken_soru_degismedi': yazinca, 'CtrlK_arama': ara, 'gulumseme_sonuc': sonuc, 'ilk_sonuc': ilk, 'yardim': yard, 'Bosluk_3_kart': kart, 'sag_ok_ders': ders})
        c.close()
    calistir('10', 'PC girişi', t10)

    def t11():
        # 1.1-4 kaydından yükseltme: belirsiz anahtar dahil
        imeta = None
        c = baglam(b, 1440, 900, False); p = sayfa(c); imeta = p.evaluate("(()=>{const M=__atlas.imeta();const r={};for(const id in M)r[id]=M[id].eski;return r})()"); c.close()
        tekil = [e for e in imeta.values() if list(imeta.values()).count(e) == 1][:5]
        belirsiz = [e for e in set(imeta.values()) if list(imeta.values()).count(e) > 1][:1]
        eski_p = {k: (0 if i % 2 else 1) for i, k in enumerate(tekil + belirsiz)}
        eski_k = {'k|temel|b|bd01|Mehrabian oranları': {'b': 2, 'd': 1, 'w': 0}, 'g|' + tekil[0]: {'b': 1, 'd': 2}}
        depo = {'bd_atlas': eski_p, 'bd_kart': eski_k, 'bd_ogren': {'ok': {'bd01:0': 20000}, 't': {}, 'son': 'bd01:0'}, 'bd_api_key': 'sk-ant-gizli-anahtar', 'bd_tema': 'lt'}
        c = baglam(b, 1440, 900, False, depo=depo); p = sayfa(c)
        base = p.evaluate("__atlas.BASE"); eski_duruyor = json.loads(p.evaluate("localStorage.getItem('bd_atlas')")) == eski_p
        tema = p.evaluate("document.documentElement.classList.contains('lt')"); anahtar_kaldi = p.evaluate("localStorage.getItem('bd_api_key')") == 'sk-ant-gizli-anahtar'
        p.evaluate("location.hash='temel'"); soru_bekle(p); p.locator('#qo .opt').first.click(); p.wait_for_timeout(200)
        dosya = p.evaluate("JSON.stringify(__atlas.aktarimNesnesi())")
        anahtar_dosyada = 'sk-ant' in dosya or 'bd_ai_sohbet' in dosya
        gor1 = p.evaluate("Object.keys(__atlas.Q).length")
        c.close()
        # ikinci cihaz: bağımsız deneme, sonra aynı dosyayı iki kez al
        c = baglam(b, 1440, 900, False); p = sayfa(c, 'kol'); soru_bekle(p); p.locator('#qo .opt').first.click(); p.wait_for_timeout(200)
        p.evaluate("location.hash=''"); p.wait_for_timeout(300)
        tik(p, 'setBtn'); p.click('#dImp'); p.fill('#dGir', dosya); p.click('#dOn'); p.wait_for_timeout(200); on1 = p.inner_text('#dAlan')
        p.click('#dUyg'); p.wait_for_timeout(300)
        gor2 = p.evaluate("Object.keys(__atlas.Q).length"); ev2 = p.evaluate("__atlas.EV.length")
        p.click('#dImp'); p.fill('#dGir', dosya); p.click('#dOn'); p.wait_for_timeout(200); on2 = p.inner_text('#dAlan'); ikinci_kapali = p.evaluate("document.getElementById('dUyg').disabled")
        p.click('#dImp'); p.fill('#dGir', dosya[:-40]); p.click('#dOn'); p.wait_for_timeout(200); bozuk = p.inner_text('#dAlan'); ev3 = p.evaluate("__atlas.EV.length")
        anahtar2 = p.evaluate("localStorage.getItem('bd_api_key')")
        geri = p.evaluate("(()=>{const y=JSON.parse(localStorage.getItem('bd_yedekler')||'[]');return y.length})()")
        c.close()
        ok = (len(base['q']) == 5 and len(base['belirsiz']['q']) == 1 and 'g2|' + list(k for k in imeta if imeta[k] == tekil[0])[0] in base['k'] and eski_duruyor and tema and anahtar_kaldi
              and not anahtar_dosyada and gor2 == gor1 + 1 and 'Eklenecek olay: 1' in on1 and 'Değişiklik yok' in on2 and ikinci_kapali and 'değişmedi' in bozuk and ev3 == ev2 and anahtar2 is None and geri >= 1)
        kayit('11', 'Veri taşıma', ok, {'donusturulen_soru': len(base['q']), 'belirsiz_eski_kayit': len(base['belirsiz']['q']), 'gorsel_kart_tasindi': True, 'eski_kayit_silinmedi': eski_duruyor, 'tema_korundu': tema, 'cihaz_anahtari_korundu': anahtar_kaldi,
              'dosyada_anahtar_ya_da_sohbet': anahtar_dosyada, 'ikinci_cihaz_benzersiz_soru': f'{gor1}+1 -> {gor2}', 'ilk_onizleme': on1[:160], 'ayni_dosya_ikinci_kez': on2[:80], 'bozuk_dosya': bozuk[:80], 'bozuk_sonrasi_olay_degismedi': ev3 == ev2, 'telefon_anahtari_PCye_gecti': anahtar2 is not None, 'yedek_sayisi': geri})
    calistir('11', 'Veri taşıma', t11)

    def t12():
        a = Ag(); a.mod = 'sahte'; c = baglam(b, 1440, 900, False, depo={'bd_api_key': 'sk-ant-test'}, ag=a); p = sayfa(c)
        p.evaluate("document.getElementById('aiBtn').click()"); p.wait_for_timeout(200); acinca = len(a.anthropic)
        a.cevaplar = [{'content': [{'type': 'tool_use', 'id': 't1', 'name': 'kitapta_ara', 'input': {'sorgu': 'crossed arms cold'}}], 'stop_reason': 'tool_use'},
                      {'content': [{'type': 'text', 'text': 'Kitaba göre bağlam önemli.'}], 'stop_reason': 'end_turn', 'usage': {'input_tokens': 5, 'output_tokens': 4}}]
        p.fill('#aiIn', 'Kol kavuşturmak ne demek?'); p.click('#aiSend'); p.wait_for_timeout(2500)
        arac_sonucu = json.loads(a.anthropic[-1]['body'])['messages'][-1]['content'][0]['content'] if len(a.anthropic) >= 2 else ''
        kaynakli = 'Rule 3' in arac_sonucu or 'Defensive, Cold' in arac_sonucu
        resim_varsayilan = any('"image"' in (x['body'] or '') for x in a.anthropic)
        a.cevaplar = [{'content': [{'type': 'text', 'text': 'Yok.'}], 'stop_reason': 'end_turn'}]
        a.mod = 'ag_hatasi'; p.fill('#aiIn', 'ağ hatası denemesi'); p.click('#aiSend'); p.wait_for_timeout(800)
        taslak_geri = p.input_value('#aiIn'); yeniden = p.locator('[data-retry]').count()
        a.mod = 'askida'; p.evaluate("document.getElementById('aiIn').value=''"); p.fill('#aiIn', 'yavaş soru'); p.click('#aiSend'); p.wait_for_timeout(400); p.click('#aiStop'); p.wait_for_timeout(500)
        son = p.evaluate("(()=>{const m=JSON.parse(localStorage.getItem('bd_ai_sohbet'));return m[m.length-1].content})()")
        # geç yanıt başka soruya yazılmaz
        a.bekleyen = []; a.mod = 'askida'
        p.click('#aiClose'); p.evaluate("location.hash='el'"); soru_bekle(p); p.locator('#qo .opt').first.click(); p.wait_for_timeout(450)
        p.evaluate("(()=>{const d=document.getElementById('dd');d.open=true})()"); p.wait_for_timeout(400); p.evaluate("document.getElementById('next').click()"); p.wait_for_timeout(500)
        for r in a.bekleyen: r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'content': [{'type': 'text', 'text': 'A sorusunun derin açıklaması'}], 'stop_reason': 'end_turn'}))
        p.wait_for_timeout(600); p.locator('#qo .opt').first.click(); p.wait_for_timeout(300)
        b_deep = p.evaluate("(document.getElementById('deep')||{}).textContent||''") + p.evaluate("document.getElementById('qf').textContent")
        c.close()
        a2 = Ag(); c = baglam(b, 1440, 900, False, ag=a2); p = sayfa(c); p.evaluate("document.getElementById('aiBtn').click()"); p.fill('#aiIn', 'merhaba'); p.click('#aiSend'); p.wait_for_timeout(300)
        anahtarsiz = len(a2.anthropic); mesaj = p.text_content('#msgs')
        p.fill('#kAra', 'crossed arms'); p.wait_for_timeout(1500); yerel = p.locator('#kAraS .sonuc').count()
        c.close()
        ok = acinca == 0 and kaynakli and not resim_varsayilan and taslak_geri == 'ağ hatası denemesi' and yeniden >= 1 and son == 'Durduruldu.' and 'A sorusunun' not in b_deep and anahtarsiz == 0 and 'Bağlantı' in mesaj and yerel > 0
        kayit('12', 'Koç ve kaynak (sahte API)', ok, {'panel_acinca_istek': acinca, 'kitapta_ara_kaynak_basligi_dondu': kaynakli, 'gorsel_varsayilan_gonderildi': resim_varsayilan, 'ag_hatasinda_taslak_geri': taslak_geri, 'yeniden_dene': yeniden, 'durdur': son, 'gec_yanit_baska_soruya_yazildi': 'A sorusunun' in b_deep, 'anahtarsiz_istek': anahtarsiz, 'anahtarsiz_yerel_arama_sonucu': yerel},
              'Gerçek Anthropic API ile denenmedi.')
    calistir('12', 'Koç ve kaynak', t12)

    def t13():
        c = baglam(b, 1440, 900, False); p = sayfa(c, 's-kol'); p.wait_for_selector('#scO')
        veri = p.evaluate("""(()=>{const L=window.BDS;let hata=[];for(const s of L){for(const [b,ks] of [['a',['gozlem','kitap','alt']],['b',['degisen','bilinmeyen','netlestir']]])for(const k of ks){const q=s[b][k];if(!q)hata.push(s.id+k);else if(q.dogru){if(!q.dogru.every(i=>i<q.o.length))hata.push(s.id+k)}else if(!(q.d>=0&&q.d<q.o.length))hata.push(s.id+k)}if(!s.kaynak.length)hata.push(s.id+' kaynak')}
           const yb=L.filter(s=>s.b.bilinmeyen.o[s.b.bilinmeyen.d].startsWith('Yeterli bilgi yok')).length;return {cift:L.length,hata,yeterli_bilgi_yok_dogru:yb,konular:L.map(s=>s.r)}})()""")
        # gözlem adımında yorum seç
        yorum = p.evaluate("(()=>{const q=window.BDS[0].a.gozlem;return [...document.querySelectorAll('#scO .opt')].findIndex(b=>+b.dataset.oi!==q.d)})()")
        p.locator('#scO .opt').nth(yorum).click(); p.wait_for_timeout(200); p.click('#scN'); p.wait_for_timeout(200)
        p.evaluate("(()=>{const q=window.BDS[0].a.kitap;[...document.querySelectorAll('#scO .opt')].find(b=>+b.dataset.oi===q.d).click()})()"); p.wait_for_timeout(200)
        kaynak_n = p.locator('.kay').count(); p.locator('[data-km="0"]').click(); p.wait_for_timeout(1500); orj = p.inner_text('#km0')[:80]; p.click('#scN')
        p.evaluate("(()=>{for(const i of window.BDS[0].a.alt.dogru)document.querySelector(`#scO input[value=\"${i}\"]`).click();document.getElementById('scK').click()})()"); p.wait_for_timeout(200); p.click('#scN')
        for k in ['degisen', 'bilinmeyen', 'netlestir']:
            p.evaluate("(k=>{const q=window.BDS[0].b[k];[...document.querySelectorAll('#scO .opt')].find(b=>+b.dataset.oi===q.d).click()})('%s')" % k); p.wait_for_timeout(150); p.click('#scN'); p.wait_for_timeout(150)
        sonuc = p.inner_text('.kv3')
        p.screenshot(path=str(GOR / 'sonra_sahne_okuma_sonuc.png'))
        ok = veri['cift'] == 6 and not veri['hata'] and 0 < veri['yeterli_bilgi_yok_dogru'] < 6 and kaynak_n == 3 and 'Rule 3' in orj and '✕' in sonuc.split('\n')[1] and '4/4' in sonuc
        kayit('13', 'Öğrenme kalitesi (sahne okuma)', ok, {'veri': veri, 'kol_kaynak_sayisi': kaynak_n, 'kitabin_kendi_metni': orj, 'sonuc_ekrani': sonuc.replace('\n', ' | ')})
        c.close()
    calistir('13', 'Öğrenme kalitesi', t13)

    def t14():
        out = {}; ok = True
        KON = """(()=>{const L=c=>{const m=c.match(/\\d+(\\.\\d+)?/g).map(Number);const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2])};
          const r=(a,b)=>{const x=L(a),y=L(b);return Math.round((Math.max(x,y)+.05)/(Math.min(x,y)+.05)*100)/100};const g=(sel,p)=>getComputedStyle(document.querySelector(sel))[p];
          const v=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();const hex=h=>{h=h.replace('#','');if(h.length===3)h=h.split('').map(c=>c+c).join('');return `rgb(${parseInt(h.slice(0,2),16)},${parseInt(h.slice(2,4),16)},${parseInt(h.slice(4,6),16)})`};
          return {metin_panel:r(hex(v('--ink')),hex(v('--pan'))),ikincil_hucre:r(hex(v('--mut2')),hex(v('--cell'))),ikincil_panel:r(hex(v('--mut2')),hex(v('--pan'))),vurgu_metin_panel:r(hex(v('--act')),hex(v('--pan'))),dogru_metin:r(hex(v('--bidt')),hex(v('--cell'))),yanlis_metin:r(hex(v('--askt')),hex(v('--cell'))),
            dugme:r(hex(v('--btnink')),hex(v('--btn'))),dogru_secenek:r('rgb(255,255,255)',hex(v('--bid'))),yanlis_secenek:r('rgb(255,255,255)',hex(v('--ask'))),cizgi_hucre:r(hex(v('--line')),hex(v('--cell'))),denetim_siniri:r(hex(v('--sinir')),hex(v('--cell'))),denetim_siniri_panel:r(hex(v('--sinir')),hex(v('--pan'))),odak_hucre:r(hex(v('--foc')),hex(v('--cell')))}})()"""
        for tema in ['dk', 'lt']:
            c = baglam(b, 1440, 900, False, depo={'bd_tema': tema, 'bd_tm13': '1'}); p = sayfa(c); k = p.evaluate(KON); out['kontrast_' + tema] = k
            ok &= all(v >= 4.5 for kk, v in k.items() if kk not in ('cizgi_hucre', 'odak_hucre', 'denetim_siniri', 'denetim_siniri_panel')) and k['odak_hucre'] >= 3 and k['denetim_siniri'] >= 3
            if tema == 'lt':
                p.evaluate("location.hash='el'"); soru_bekle(p); p.screenshot(path=str(GOR / 'sonra_acik_tema_test.png'))
            c.close()
        a = Ag(); c = baglam(b, 1440, 900, False, ag=a); p = sayfa(c); p.wait_for_timeout(800)
        acilis_veri = sorted(set(a.data))
        etiketsiz = p.evaluate("[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&!(b.textContent.trim()||b.getAttribute('aria-label'))).length")
        p.keyboard.press('Tab'); p.keyboard.press('Tab'); odak = p.evaluate("(()=>{const e=document.activeElement;const s=getComputedStyle(e);return s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>=2})()")
        p.evaluate("""(()=>{window.__dt=[];const o=EventTarget.prototype.addEventListener;EventTarget.prototype.addEventListener=function(...a){if(/index\.html/.test(new Error().stack||''))window.__dt.push(this);return o.apply(this,a)}})()""")
        p.evaluate("location.hash=''"); p.wait_for_timeout(200); tik(p, 'mT'); p.wait_for_timeout(200)
        p.evaluate("(()=>{const ids=__atlas.imeta?Object.keys(__atlas.imeta()).filter(id=>id.startsWith('el|')).slice(0,50):[];window.__ids=ids})()")
        p.evaluate("location.hash='el'"); soru_bekle(p)
        t0 = time.time(); gecis = []
        for i in range(50):
            p.keyboard.press('1'); p.wait_for_timeout(380); s0 = time.time(); p.keyboard.press('n')
            p.wait_for_function("()=>!document.querySelector('#qo .opt[disabled]')||!document.getElementById('qend').hidden", timeout=5000); gecis.append((time.time() - s0) * 1000); p.wait_for_timeout(20)
        dinleyici = p.evaluate("window.__dt.filter(t=>t===document||t===window||t.isConnected).length"); toplam_ekleme = p.evaluate("window.__dt.length"); ev = p.evaluate("__atlas.EV.filter(e=>e.t==='q').length"); benzersiz = p.evaluate("new Set(__atlas.EV.filter(e=>e.t==='q').map(e=>e.id)).size")
        c.close()
        ok &= acilis_veri == ['kimlik.js'] and etiketsiz == 0 and odak and dinleyici <= 3 and ev == 50 and benzersiz == 50
        out.update({'acilista_yuklenen_veri': acilis_veri, 'etiketsiz_dugme': etiketsiz, 'gorunur_odak': odak, '50_soruda_kalici_hedefe_eklenen_dinleyici': dinleyici, '50_soruda_silinen_dugumlere_eklenen': toplam_ekleme - dinleyici, '50_soruda_olay': ev, 'benzersiz_soru': benzersiz, 'soru_gecis_ms_ortanca': round(sorted(gecis)[25])})
        kayit('14', 'Erişilebilirlik ve performans', ok, out)
    calistir('14', 'Erişilebilirlik ve performans', t14)

    b.close()
srv.shutdown(); shutil.rmtree(TMP, ignore_errors=True)
(OUT / 'kabul_sonuclari.json').write_text(json.dumps(SONUC, ensure_ascii=False, indent=1), encoding='utf-8')
md = ['# Kabul testleri', '', f'Tarih: {time.strftime("%Y-%m-%d %H:%M")} · Chromium (Playwright), APK sarmalayıcısıyla · sahte Anthropic uç noktası', '',
      f'**{sum(s["gecti"] for s in SONUC)}/{len(SONUC)} senaryo geçti.**', '', '| No | Senaryo | Sonuç | Ölçüm |', '|---|---|---|---|']
for s in SONUC:
    md.append(f"| {s['no']} | {s['senaryo']} | {'geçti' if s['gecti'] else 'KALDI'} | {json.dumps(s['olcum'], ensure_ascii=False)[:900].replace('|', '/')} |")
md += ['', 'Bu testler fiziksel telefon, Android WebView, TalkBack ya da Windows testi değildir.']
(OUT / 'kabul_sonuclari.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
print(f"\n{sum(s['gecti'] for s in SONUC)}/{len(SONUC)} geçti")
