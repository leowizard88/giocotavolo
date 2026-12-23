"""doppia.py OUT PARTITE SEME VALORI.pkl: gli stessi mazzi e gli stessi semi con tre Radure per i mazzi misti: 0 quella di oggi,
1 la doppia (1 mana di un elemento e 1 di un altro, 2 slot, nessun testo), 2 la jolly (2 mana di un elemento scelto ogni turno,
ospita ogni creatura). Ogni riga del file è una partita, tre righe di seguito per ogni coppia di mazzi."""
import sys,json,gzip,random,itertools,pickle,time,collections
from dataclasses import replace
from paesaggio.dati import ELEMENTI
from paesaggio.config import FormatoPartita
from paesaggio.ia.rapida import IARapida
from paesaggio.esperimenti.casuali import mazzo_casuale,richiesta_di_mana
from paesaggio.esperimenti.esegui import Compito,esegui,carte_predefinite
out,n,seme=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); V=pickle.load(open(sys.argv[4],'rb')); C=carte_predefinite(); F=FormatoPartita()
base=next(c for c in C.values() if c.iniziale); D={f:replace(base,nome='Radura '+'+'.join(f),produzione={f[0]:1,f[1]:1}) for f in itertools.combinations(ELEMENTI,2)}; pool={**C,**{c.nome:c for c in D.values()}}
from paesaggio.carte.registro import carta,EffettiCarta
for c in D.values(): carta(c.nome)(EffettiCarta)
from paesaggio.carte.registro import effetti_di
J=replace(base,nome='Radura jolly',produzione={'Generico':2},testo='Produce 2 mana di un elemento a tua scelta, scelto in fase Produzioni. Ospita creature di qualsiasi identità di mana.')
pool[J.nome]=J; e_=effetti_di(next(c.nome for c in C.values() if c.tipo=='Terreno' and 'elemento a tua scelta, scelto in fase Produzioni' in c.testo),C); carta(J.nome)(lambda: EffettiCarta(inneschi=dict(e_.inneschi)))
def cambia(m,v):
    nomi,ini=m
    if v==2: return [J.nome if x==ini else x for x in nomi],J.nome
    q=richiesta_di_mana(nomi,C); due=tuple(sorted(sorted(q,key=lambda e:-q[e])[:2],key=ELEMENTI.index)); r=D[due].nome; return [r if x==ini else x for x in nomi],r
K=[]
for i in range(n):
    rng=random.Random(f'doppia {seme} {i}'); k=rng.sample((1,2,3),2); g=['+'.join(rng.choice(list(itertools.combinations(ELEMENTI,x)))) for x in k]; m=[mazzo_casuale(x,C,rng,valori=V[x],minimo={1:1,2:5,3:4}.get(x.count('+')+1,0)) for x in g]
    for v in (0,1,2): K.append(Compito(F,tuple(cambia(a,v) if v and '+' in x else a for a,x in zip(m,g)),seme*1000003+i,IARapida,carte=pool,etichetta=(v,*g)))
t=time.time(); v=collections.Counter(); m=collections.Counter()
with gzip.open(out,'wt') as f:
    for c,e in zip(K,esegui(K,4)):
        w,*g=c.etichetta; f.write(json.dumps({'variante':w,'gruppi':g,'vincitore':e.vincitore,'primo':e.primo},ensure_ascii=False)+'\n')
        if e.vincitore is None: continue
        a=[x.count('+')+1 for x in g]
        for s in (0,1): m[w,a[s],a[1-s]]+=1; v[w,a[s],a[1-s]]+=e.vincitore==s
print(round(time.time()-t),'s')
for w in (0,1,2): print(['Radura di oggi','Radura doppia','Radura jolly'][w],{f'{x} contro {y}':(round(100*v[w,x,y]/m[w,x,y],1),round(98/m[w,x,y]**.5,1),m[w,x,y]) for _,x,y in sorted(m) if _==w and x>y})
