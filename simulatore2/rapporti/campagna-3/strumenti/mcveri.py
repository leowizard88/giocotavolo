"""mcveri.py OUT PARTITE SEME VALORI.pkl [jolly]: mazzi costruiti da 1, 2 e 3 colori davvero misti, giocati dall'IA Monte Carlo; ogni partita oppone numeri di colori diversi.
Con `jolly` i mazzi misti partono dalla Radura jolly: stessi mazzi e stessi semi"""
import sys,json,gzip,random,itertools,pickle,time,functools,collections
from paesaggio.dati import ELEMENTI
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.casuali import mazzo_casuale
from paesaggio.esperimenti.esegui import Compito,esegui,carte_predefinite
from paesaggio.ia.montecarlo import IAMonteCarlo
out,n,seme=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); V=pickle.load(open(sys.argv[4],'rb')); C=carte_predefinite(); F=FormatoPartita(); ia=functools.partial(IAMonteCarlo,continuazioni=4,candidati=6); K=[]; pool=None
if 'jolly' in sys.argv:
    from dataclasses import replace
    from paesaggio.carte.registro import carta,EffettiCarta,effetti_di
    J=replace(next(c for c in C.values() if c.iniziale),nome='Radura jolly',produzione={'Generico':2},testo='Produce 2 mana di un elemento a tua scelta, scelto in fase Produzioni. Ospita creature di qualsiasi identità di mana.')
    e_=effetti_di(next(c.nome for c in C.values() if c.tipo=='Terreno' and 'elemento a tua scelta, scelto in fase Produzioni' in c.testo),C); carta(J.nome)(lambda: EffettiCarta(inneschi=dict(e_.inneschi))); pool={**C,J.nome:J}
def radura(m,g): return ([J.nome if x==m[1] else x for x in m[0]],J.nome) if pool and '+' in g else m
for i in range(n):
    rng=random.Random(f'mcveri {seme} {i}'); k=rng.sample((1,2,3),2); g=['+'.join(rng.choice(list(itertools.combinations(ELEMENTI,x)))) for x in k]
    K.append(Compito(F,tuple(radura(mazzo_casuale(x,C,rng,valori=V[x],minimo={1:1,2:5,3:4}.get(x.count('+')+1,0)),x) for x in g),seme*1000003+i,ia,carte=pool,etichetta=tuple(g)))
t=time.time(); v=collections.Counter(); m=collections.Counter()
with gzip.open(out,'wt') as f:
    for c,e in zip(K,esegui(K,4)):
        f.write(json.dumps({'gruppi':list(c.etichetta),'vincitore':e.vincitore,'primo':e.primo,'mazzi':[list(x[0]) for x in c.mazzi]},ensure_ascii=False)+'\n')
        if e.vincitore is None: continue
        a=[g.count('+')+1 for g in c.etichetta]
        for s in (0,1): m[a[s],a[1-s]]+=1; v[a[s],a[1-s]]+=e.vincitore==s
print(round(time.time()-t),'s',{f'{x} contro {y}':(round(100*v[x,y]/m[x,y],1),round(98/m[x,y]**.5,1),m[x,y]) for x,y in sorted(m) if x>y})
