import json,pickle,sys

from paesaggio.esperimenti.esegui import carte_predefinite
from paesaggio.esperimenti.casuali import candidati
C=carte_predefinite(); O=json.load(open('rapporti/campagna-5/dati/valori-40.json')); V={}
for e in('Botanico','Mente','Sangue','Luce','Meccanico'):
    T,A=candidati(e,C); V[e]={}
    for c in [*T,*A]:
        if c.nome in O: v,m,_=O[c.nome]; se=m/1.96; V[e][c.nome]=v*4/(4+se*se)        # i valori incerti contano meno
    print(e,len(V[e]),[ (n,round(x,1)) for n,x in sorted(V[e].items(),key=lambda t:-t[1])[:12]],len([c for c in [*T,*A] if c.nome not in O]))
pickle.dump(V,open('rapporti/campagna-5/dati/valori.pkl','wb'))
