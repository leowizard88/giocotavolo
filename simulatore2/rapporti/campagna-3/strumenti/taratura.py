"""taratura.py OUT PARTITE SEME VECCHI.pkl NUOVI.pkl: quanto pesa il modo di costruire i mazzi di un colore.
Quattro tipi di mazzo dello stesso elemento o con quell'elemento: V = puro costruito come prima, N = puro costruito come i misti,
Q = mazzo di una coppia rimasto senza carte del secondo colore, D = due colori davvero misti. Se il confronto è pari, N contro Q fa 50."""
import sys,json,gzip,random,time,pickle,collections
from paesaggio.dati import ELEMENTI
from paesaggio.config import FormatoPartita
from paesaggio.ia.rapida import IARapida
from paesaggio.esperimenti.casuali import mazzo_casuale
from paesaggio.esperimenti.esegui import Compito,esegui,carte_predefinite
out,n,seme=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); A,B=(pickle.load(open(f,'rb')) for f in sys.argv[4:6]); C=carte_predefinite(); F=FormatoPartita(); K=[]
def fai(t,e,rng):
    if t=='V': return mazzo_casuale(e,C,rng,valori=A[e])
    if t=='N': return mazzo_casuale(e,C,rng,valori=B[e],minimo=1)
    f=rng.choice([x for x in ELEMENTI if x!=e]); g='+'.join(sorted((e,f),key=ELEMENTI.index))
    if t=='D': return mazzo_casuale(g,C,rng,valori=B[g],minimo=5)
    while True:
        m=mazzo_casuale(g,C,rng,valori=B[g])
        if not any(f in C[x].identita for x in m[0] if C[x].tipo!='Terreno') and any(e in C[x].identita for x in m[0] if C[x].tipo!='Terreno'): return m
for i in range(n):
    rng=random.Random(f'taratura {seme} {i}'); t=rng.sample('VNQD',2); e=[rng.choice(ELEMENTI)]*2 if 'D' not in t else rng.choices(ELEMENTI,k=2)
    K.append(Compito(F,tuple(fai(x,y,rng) for x,y in zip(t,e)),seme*1000003+i,IARapida,etichetta=(*t,*e)))
t0=time.time(); v=collections.Counter(); m=collections.Counter()
with gzip.open(out,'wt') as f:
    for c,r in zip(K,esegui(K,4)):
        a=c.etichetta; f.write(json.dumps({'tipi':a[:2],'elementi':a[2:],'vincitore':r.vincitore,'primo':r.primo},ensure_ascii=False)+'\n')
        if r.vincitore is None: continue
        for s in (0,1): m[a[s],a[1-s]]+=1; v[a[s],a[1-s]]+=r.vincitore==s
print(round(time.time()-t0),'s',{f'{x} contro {y}':(round(100*v[x,y]/m[x,y],1),round(98/m[x,y]**.5,1),m[x,y]) for x,y in sorted(m)})
