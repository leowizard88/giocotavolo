"""ritocco.py OUT PARTITE SEME VALORI.pkl COPPIA 'Carta=Generico+1' ...: rigioca le partite di jollycampo.py (stessi mazzi, stessi semi, solo coppie,
Radura jolly) in cui compare COPPIA, con il costo di alcune carte cambiato. Senza ritocchi ripete la campagna: serve per il confronto appaiato."""
import sys,json,gzip,itertools,pickle
from dataclasses import replace
from paesaggio.dati import ELEMENTI
from paesaggio.carte.registro import carta,EffettiCarta,effetti_di
from paesaggio.esperimenti.casuali import compiti_casuali
from paesaggio.esperimenti.esegui import carte_predefinite,esegui
out,n,seme=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); V=pickle.load(open(sys.argv[4],'rb')); chi=sys.argv[5]; C=carte_predefinite(); G=["+".join(x) for x in itertools.combinations(ELEMENTI,2)]
J=replace(next(c for c in C.values() if c.iniziale),nome='Radura jolly',produzione={'Generico':2},testo='Produce 2 mana di un elemento a tua scelta, scelto in fase Produzioni. Ospita creature di qualsiasi identità di mana.')
e_=effetti_di(next(c.nome for c in C.values() if c.tipo=='Terreno' and 'elemento a tua scelta, scelto in fase Produzioni' in c.testo),C); carta(J.nome)(lambda: EffettiCarta(inneschi=dict(e_.inneschi))); pool={**C,J.nome:J}
for r in sys.argv[6:]:
    nome,x=r.split('='); el,q=x.split('+'); assert nome in C; pool[nome]=replace(C[nome],costo={**C[nome].costo,el:C[nome].costo.get(el,0)+int(q)}); print(nome,C[nome].costo,'->',pool[nome].costo)
with gzip.open(out,'wt') as f:
    for b in range(0,n,2000):
        K=[replace(c,carte=pool,mazzi=tuple(([J.nome if x==i else x for x in m],J.nome) for m,i in c.mazzi)) for c in compiti_casuali(min(2000,n-b),seme=seme*1000+b//2000,gruppi=G,valori=V,minimo={1:1,2:5,3:4,4:3,5:3}) if chi in c.etichetta and c.etichetta[0]!=c.etichetta[1]]
        for c,e in zip(K,esegui(K,4)): f.write(json.dumps({'gruppi':list(c.etichetta),'vincitore':e.vincitore,'primo':e.primo})+'\n')
print('fine')
