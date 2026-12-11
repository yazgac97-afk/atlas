import sys,os,re,json,random,base64,io,subprocess,collections
sys.path.insert(0,'/home/claude/strategum')
import icerik; icerik._yukle()
from PIL import Image
Q='/tmp/claude-0/-home-claude/e9a96a5c-0ebf-5957-bdc4-970ba4c1a648/scratchpad/quiz'
exec(open(Q+'/yeni_sorular.py').read()); exec(open(Q+'/kisalt.py').read())
K['p052_1']="Gergin ya da hayal kırıklığı dolu tavır"
MODR={'bd01':'temel','bd02':'temel','bd03':'el','bd04':'tokalasma','bd05':'tokalasma','bd21':'yuz','bd22':'yuz','bd23':'yuz',
'bd24':'kol','bd25':'kol','bd26':'kultur','bd27':'kultur','bd28':'el','bd29':'el','bd41':'elyuz','bd42':'elyuz','bd43':'goz','bd44':'goz',
'bd45':'alan','bd46':'alan','bd47':'bacak','bd48':'bacak','bd49':'bas','bd50':'govde','bd51':'aynalama','bd71':'nesne','bd72':'nesne',
'bd73':'bacak','bd74':'kur','bd75':'kur','bd76':'kur','bd77':'alan','bd78':'oturma','bd79':'oturma','bd80':'oturma','bd81':'sahne','bd82':'kur',
'eb01':'el','eb02':'tokalasma','eb03':'yuz','eb04':'kol','eb05':'el','eb06':'elyuz','eb07':'goz','eb08':'bacak','eb09':'*govde','eb10':'aynalama',
'eb11':'nesne','eb12':'bacak','eb13':'kur','eb14':'sahne','eb15':'oturma','eb16':'yuz','eb17':'*govde','eb18':'*govde','eb19':'govde','eb20':'kur',
'eb21':'kur','eb22':'kur','eb25':'kur','eb26':'kur','eb27':'kur','eb29':'elyuz'}
def kw(t,default):
    t=t.lower()
    rules=[('omuz','govde'),('gövde','govde'),('göğüs','govde'),('bacak','bacak'),('ayak','bacak'),('diz','bacak'),
           ('kol','kol'),('göz','goz'),('dudak','yuz'),('kaş','yuz'),('başparmak','el'),('baş parmak','el'),('parmak','el'),('avuç','el'),(' el','el'),('eller','el'),
           ('boyun','bas'),('baş ','bas'),('başını','bas'),('kaş','yuz'),('dudak','yuz'),('göz','goz'),('ağız','yuz'),('burun','elyuz'),('alın','yuz'),('çene','yuz'),('yüz','yuz')]
    for k,r in rules:
        if k in t: return r
    return default
# kaynak metinleri
bj=json.load(open('/home/claude/strategum/kitap/beden.json'))
bfull=' '.join(bj['parcalar'][t['id']] for t in bj['toc'])
def clean(s):
    s=re.sub(r'<img[^>]*>',' ',s);s=re.sub(r'<[^>]+>',' ',s)
    import html; s=html.unescape(s); return re.sub(r'\s+',' ',s).strip()
def pease_src(g):
    m=re.search(r'<img[^>]*data-g="%s"[^>]*>'%g,bfull)
    if not m: return ''
    before=clean(bfull[max(0,m.start()-900):m.start()])
    after=clean(bfull[m.end():m.end()+700])
    # before: last ~2 sentences ; after: caption + next sentence
    bs=re.split(r'(?<=[.!?”])\s+',before)
    b=' '.join(bs[-3:])[-420:]
    a=' '.join(re.split(r'(?<=[.!?”])\s+',after)[:3])[:420]
    return (b+' [görsel] '+a).strip()
PDF='/mnt/user-data/uploads/Etkili_Beden_Dili_Kopyasi__1_.pdf'
_pc={}
def etk_src(g):
    p=int(g[1:4])
    if p not in _pc:
        t=subprocess.run(['pdftotext','-f',str(p),'-l',str(p),PDF,'-'],capture_output=True,text=True).stdout
        t=re.sub(r'Etkili Beden Dili','',t); t=re.sub(r'-\n','',t); t=re.sub(r'\s+',' ',t).strip()
        _pc[p]=t
    t=_pc[p]
    if len(t)<80: return ''
    if len(t)>760:
        t=t[:760]; t=t[:t.rfind('.')+1] or t
    return t
items=[]
for m in icerik.MODULLER:
    if m['kitap'] not in ('beden','etkili'): continue
    r=MODR.get(m['id'])
    for i,g in enumerate(m.get('gorsel_sorular',[])):
        rr=r
        if r is None: rr='sahne'
        if rr.startswith('*'): rr=kw(g['soru']+' '+g['aciklama'],rr[1:])
        items.append(dict(k=m['kitap'],g=g['gorsel'],c=g.get('kirp',[0,0,1,1]),s=g['soru'],o=g['secenekler'],d=g['dogru'],a=g['aciklama'],r=rr,mod=m['id']+' · '+m['baslik']))
rnd=random.Random(1210)
for (k,g,r,c,s,o,a) in YENI:
    o=list(o)
    if g in K: o[0]=K[g]
    corr=o[0]; rnd.shuffle(o)
    items.append(dict(k=k,g=g,c=c,s=s,o=o,d=o.index(corr),a=a,r=r,mod='Yeni soru'))
print(len(items), collections.Counter(x['r'] for x in items))
# images
def imgkey(x): return x['k'][0]+x['g']+'_'+'_'.join(str(round(v*1000)) for v in x['c'])
cache={}
def enc(x):
    key=imgkey(x)
    if key in cache: return key
    im=Image.open(f"/home/claude/strategum/gorseller/{x['k']}/{x['g']}.jpg").convert('RGB')
    W,H=im.size; c=x['c']
    box=(int(c[0]*W),int(c[1]*H),int(c[2]*W),int(c[3]*H))
    if box[2]-box[0]>10 and box[3]-box[1]>10: im=im.crop(box)
    from PIL import ImageFilter
    w,h=im.size
    if x['k']=='beden':
        f=min(3.0,max(1.0,760/max(w,h)))
        if f>1.05: im=im.resize((round(w*f),round(h*f)),Image.LANCZOS)
        im=im.filter(ImageFilter.UnsharpMask(radius=1.2,percent=70,threshold=2))
        q=86
    else:
        f=min(2.0,900/max(w,h))
        if f>1.05: im=im.resize((round(w*f),round(h*f)),Image.LANCZOS)
        im.thumbnail((1000,1000));im=im.filter(ImageFilter.UnsharpMask(radius=0.9,percent=50,threshold=2));q=80
    b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=6)
    cache[key]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
    return key
srcc={}
for x in items:
    x['i']=enc(x)
    sk=x['k']+x['g']
    if sk not in srcc: srcc[sk]=pease_src(x['g']) if x['k']=='beden' else etk_src(x['g'])
    x['src']=srcc[sk]
os.makedirs('out/data',exist_ok=True)
by=collections.defaultdict(list)
for x in items: by[x['r']].append(x)
summary={}
for r,lst in by.items():
    imgs={x['i']:cache[x['i']] for x in lst}
    qs=[dict(k=x['k'],s=x['s'],o=x['o'],d=x['d'],a=x['a'],i=x['i'],src=x['src'],mod=x['mod'],g=x['g']) for x in lst]
    js='window.BD=window.BD||{};BD['+json.dumps(r)+']='+json.dumps({'q':qs,'img':imgs},ensure_ascii=True).replace('</','<\\/')+';'
    open(f'out/data/{r}.js','w').write(js)
    summary[r]=dict(n=len(qs),beden=sum(q['k']=='beden' for q in qs),etkili=sum(q['k']=='etkili' for q in qs),kb=len(js)//1024)
json.dump(summary,open('out/summary.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(summary,ensure_ascii=False))
print('total MB',sum(v['kb'] for v in summary.values())/1024)
