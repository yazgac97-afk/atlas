import sys,json,re,collections
sys.path.insert(0,'/home/claude/strategum')
import icerik; icerik._yukle()
exec(open('build.py').read().split('# kaynak metinleri')[0].split("K['p052_1']")[1].split('\n',1)[1])  # MODR, kw
MODR.update({'eb23':'govde','eb24':'kur','eb28':'yuz','eb30':'gorgu','eb31':'gorgu','eb32':'gorgu','eb33':'gorgu','eb34':'gorgu'})
cards=[];seen=set();mods=[]
for m in icerik.MODULLER:
    if m['kitap'] not in ('beden','etkili'): continue
    r=MODR.get(m['id'],'sahne')
    mods.append([m['id'],m['baslik'],m['kitap']])
    for c in m.get('kartlar',[]):
        key=(c['on'].strip().lower(),c['arka'].strip().lower())
        if key in seen: continue
        seen.add(key)
        rr=kw(c['on']+' '+c['arka'],r[1:]) if r.startswith('*') else r
        cards.append([m['kitap'][0],rr,m['id'],c['on'],c['arka']])
print(len(cards),collections.Counter(c[1] for c in cards))
js='window.BDK='+json.dumps({'c':cards,'m':{x[0]:x[1] for x in mods}},ensure_ascii=True).replace('</','<\\/')+';'
open('out/data/kartlar.js','w').write(js); print(len(js)//1024,'KB')
