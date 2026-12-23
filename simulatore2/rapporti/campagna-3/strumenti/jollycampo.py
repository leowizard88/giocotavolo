"""jollycampo.py OUT PARTITE SEME PESI VALORI.pkl [liberi]: la campagna dei mazzi davvero misti con la Radura jolly in ogni mazzo di due o più colori
(2 mana di un elemento scelto ogni turno, 2 slot, ospita ogni creatura). Stesso formato di misti.py.
Con `liberi` i mazzi misti possono avere anche pochissime carte del secondo colore: è il modo di approfittarne."""
import sys,json,gzip,itertools,pickle,time
from dataclasses import replace
from paesaggio.dati import ELEMENTI
from paesaggio.carte.registro import carta,EffettiCarta,effetti_di
from paesaggio.esperimenti.casuali import compiti_casuali,GRUPPI
from paesaggio.esperimenti.esegui import carte_predefinite,esegui
out,n,seme=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); w=[int(x) for x in sys.argv[4].split(',')]; V=pickle.load(open(sys.argv[5],'rb')); C=carte_predefinite(); G=list(GRUPPI)*w[0]
for k in (2,3,4,5): G+=["+".join(x) for x in itertools.combinations(ELEMENTI,k)]*w[k-1]
J=replace(next(c for c in C.values() if c.iniziale),nome='Radura jolly',produzione={'Generico':2},testo='Produce 2 mana di un elemento a tua scelta, scelto in fase Produzioni. Ospita creature di qualsiasi identità di mana.')
e_=effetti_di(next(c.nome for c in C.values() if c.tipo=='Terreno' and 'elemento a tua scelta, scelto in fase Produzioni' in c.testo),C); carta(J.nome)(lambda: EffettiCarta(inneschi=dict(e_.inneschi))); pool={**C,J.nome:J}; t=time.time()
with gzip.open(out,'wt') as f:
    for b in range(0,n,2000):
        K=[replace(c,carte=pool,mazzi=tuple(([J.nome if x==i else x for x in m],J.nome) if '+' in g else (m,i) for (m,i),g in zip(c.mazzi,c.etichetta))) for c in compiti_casuali(min(2000,n-b),seme=seme*1000+b//2000,gruppi=G,valori=V,minimo={1:1} if 'liberi' in sys.argv else {1:1,2:5,3:4,4:3,5:3})]
        for c,e in zip(K,esegui(K,4)): f.write(json.dumps({'gruppi':list(c.etichetta),'mazzi':[[x for x in m if x!=J.nome] for m,_ in c.mazzi],'vincitore':e.vincitore,'primo':e.primo,'misure':e.misure},ensure_ascii=False)+'\n')
        print(b+2000,round(time.time()-t),flush=True)
print('fine')
