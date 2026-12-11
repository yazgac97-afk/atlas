import sys,json,re,html,subprocess
sys.path.insert(0,'/home/claude/strategum')
import icerik; icerik._yukle()
E=[]
def clean(s):
    s=re.sub(r'<img[^>]*>',' ',s);s=re.sub(r'<[^>]+>',' ',s);return re.sub(r'\s+',' ',html.unescape(s)).strip()
mods={}
for m in icerik.MODULLER:
    if m['kitap'] not in ('beden','etkili'): continue
    kit='Pease' if m['kitap']=='beden' else 'Etkili'
    mods[m['id']]=f"{kit} · {m['baslik']}"
    for i,d in enumerate(m['dersler']):
        t=d.get('metin','')+(' • '+' • '.join(d.get('noktalar',[])) if d.get('noktalar') else '')
        E.append(['ders',f"{m['id']}:{i}",f"{kit} · {m['baslik']} › {d['baslik']}",t])
    if m.get('puf'): E.append(['puf',m['id'],f"{kit} · {m['baslik']} › püf noktaları",' • '.join(p if isinstance(p,str) else json.dumps(p,ensure_ascii=False) for p in m['puf'])])
    if m.get('kartlar'): E.append(['kart',m['id'],f"{kit} · {m['baslik']} › kartlar",' • '.join(c['on']+': '+c['arka'] for c in m['kartlar'])])
# Pease full text
b=json.load(open('/home/claude/strategum/kitap/beden.json'))
for t in b['toc']:
    txt=clean(b['parcalar'][t['id']])
    for j in range(0,len(txt),1600):
        E.append(['pease',t['id'],'Pease (orijinal metin) · '+t['baslik'],txt[j:j+1700]])
# Etkili pages
PDF='/mnt/user-data/uploads/Etkili_Beden_Dili_Kopyasi__1_.pdf'
for p in range(1,300):
    t=subprocess.run(['pdftotext','-f',str(p),'-l',str(p),PDF,'-'],capture_output=True,text=True).stdout
    t=re.sub(r'Etkili Beden Dili','',t);t=re.sub(r'-\n','',t);t=re.sub(r'\s+',' ',t).strip()
    if len(t)>60: E.append(['etkili',f's{p}',f'Etkili Beden Dili (kitap) · s. {p}',t])
# visual questions text
import glob
for f in glob.glob('out/data/*.js'):
    if f.endswith(('kartlar.js','metin.js')): continue
    r=f.split('/')[-1][:-3]
    d=json.loads(re.sub(r'^window\.BD=window\.BD\|\|\{\};BD\["[a-z]+"\]=','',open(f).read())[:-1])
    for q in d['q']:
        E.append(['soru',r,'Görsel soru · '+q['mod'],q['s']+' → '+q['o'][q['d']]+'. '+q['a']])
js='window.BDM='+json.dumps({'e':E,'m':mods},ensure_ascii=True).replace('</','<\\/')+';'
open('out/data/metin.js','w').write(js)
import collections;print(collections.Counter(x[0] for x in E),len(js)//1024,'KB')
