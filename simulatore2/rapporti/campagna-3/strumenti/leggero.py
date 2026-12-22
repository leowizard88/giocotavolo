"""leggero.py OUT PARTITE SEME [mc]: mazzi costruiti bene; tre tipi: "1" mono, "2" due colori, "3" tre colori pari, "2+1" due colori più un terzo leggero (3 o 4 carte, 1 o 2 Terreni suoi), "1+1" un colore più uno leggero"""
import sys,json,gzip,random,itertools,pickle,time,collections
from paesaggio.dati import ELEMENTI
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.casuali import *
from paesaggio.esperimenti.casuali import _estrai
from paesaggio.esperimenti.esegui import Compito,esegui,carte_predefinite
from paesaggio.esperimenti.formato import _massimo_copie
import os; S=os.environ.get('DATI','.')+'/'; C=carte_predefinite(); V=pickle.load(open(S+'secondo-giro.valori.pkl','rb')); chi=lambda c:'+'.join(e for e in ELEMENTI if e in c) or 'Generico'
def leggero(base,extra,rng):
    """mazzo di `base` in cui poche carte e Terreni diventano di `extra`: escono le peggiori, entrano le migliori dell'altro colore (con anche i bicolori)"""
    g=chi(set(base)|({extra} if extra else set())); v=V[g]; nomi,ini=mazzo_casuale(chi(base),C,rng,valori=V[chi(base)]); nomi=list(nomi)
    nuove=[c for c in candidati(g,C)[1] if (extra in c.identita and c.costo.get(extra,0)<=1 if extra else True)]; nuove=_estrai(rng,nuove,{n:2*x for n,x in v.items()}); q=rng.randint(3,4); entra=[]
    for c in nuove:
        k=min(rng.randint(2,4),_massimo_copie(c)-nomi.count(c.nome),q-len(entra)); entra+=[c.nome]*max(0,k)
        if len(entra)>=q: break
        
    via=sorted((n for n in nomi if C[n].tipo!='Terreno'),key=lambda n:v.get(n,V[chi(base)].get(n,0)))[:len(entra)]
    for a,b in zip(via,entra): nomi[nomi.index(a)]=b
    terre=[c for c in candidati(g,C)[0] if c.nome not in nomi and (extra in c.identita and extra in c.produzione if extra else True)]; terre=_estrai(rng,terre,v)[:rng.randint(1,2)]
    fuori=sorted((n for n in nomi if C[n].tipo=='Terreno' and not C[n].iniziale),key=lambda n:v.get(n,0))[:len(terre)]
    for a,b in zip(fuori,terre): nomi[nomi.index(a)]=b.nome
    return nomi,ini
def fai(t,rng):
    e=rng.sample(ELEMENTI,3)
    if t in '123': return leggero(e[:int(t)],None,rng)          # stessa rifinitura per tutti: escono le carte peggiori
    return leggero(e[:int(t[0])],e[2],rng)
if __name__=='__main__':
    out,n,seme=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ia=IARapida; F=FormatoPartita(); T=('1','2','3','2+1','1+1'); K=[]
    if 'mc' in sys.argv:
        import functools; from paesaggio.ia.montecarlo import IAMonteCarlo; ia=functools.partial(IAMonteCarlo,continuazioni=4,candidati=6)
        T=('1','2','3')
    for i in range(n):
        rng=random.Random(f'leggero {seme} {i}'); a,b=rng.sample(T,2) if 'mc' in sys.argv else (rng.choice(T),rng.choice(T)); K.append(Compito(F,(fai(a,rng),fai(b,rng)),seme*1000003+i,ia,etichetta=(a,b)))
    t=time.time(); v=collections.Counter(); m=collections.Counter()
    with gzip.open(out,'wt') as f:
        for c,e in zip(K,esegui(K,4)):
            f.write(json.dumps({'gruppi':list(c.etichetta),'vincitore':e.vincitore,'primo':e.primo,'mazzi':[list(x[0]) for x in c.mazzi]},ensure_ascii=False)+'\n')
            if e.vincitore is None or c.etichetta[0]==c.etichetta[1]: continue
            for s in (0,1): x,y=c.etichetta[s],c.etichetta[1-s]; m[x]+=1; v[x]+=e.vincitore==s; m[x,y]+=1; v[x,y]+=e.vincitore==s
    print(round(time.time()-t),'s'); 
    for x in T: print(f"{x:4s} {100*v[x]/max(1,m[x]):5.1f} ±{98/max(1,m[x])**.5:.1f}  ",' '.join(f"{y}:{100*v[x,y]/m[x,y]:.0f}" for y in T if m[x,y]))
