"""tara.py MAZZI.json|- FORZE.json OUT.json: avvicina i mazzi pronti al 50% scambiando poche carte dello stesso tipo e di costo simile, secondo i valori misurati"""
import sys,json,pickle,collections
from paesaggio.esperimenti.esegui import carte_predefinite
from paesaggio.esperimenti.formato import _massimo_copie
from paesaggio.esperimenti.mazzi import mazzo_starter,STARTER_DECKS
from paesaggio.dati import ELEMENTI
import os; S=os.environ.get('DATI','.')+'/'; C=carte_predefinite(); V=pickle.load(open(S+'primo-giro.valori.pkl','rb'))
M={e:dict(zip(('carte','terreno'),mazzo_starter(e))) for e in STARTER_DECKS} if sys.argv[1]=='-' else json.load(open(sys.argv[1]))
F=json.load(open(sys.argv[2])); FISSE={'Mecenate erbivoro','Omino vampiro','Guerriero disonesto','Anziano','G.R. Perfect Machine','Re omino','G.R. Imperfect Machine','Ominopoli'}
for e,m in M.items():
    k=collections.Counter(m['carte']); col={x for n in k for x in C[n].identita if not C[n].iniziale and C[n].tipo!='Terreno'}|{x for n in k if C[n].iniziale for x in C[n].produzione}
    g='+'.join(x for x in ELEMENTI if x in col); v=V.get(g) or V['Sangue+Luce+Meccanico+Mente+Botanico']; manca=0.6*(50-F[e]); fatti=[]
    toccate=set()
    while abs(manca)>1.2 and len(fatti)<3:
        op=[]
        for x in k:
            if C[x].iniziale or x in FISSE or x in toccate or (e=='Omini' and 'Omino' in C[x].sottotipi) : continue
            for y in v:
                c=C[y]
                if (e!='Omini' and 'omin' in y.lower() and y not in k) or (c.tipo=='Terreno' and e!='Omini' and col!=c.identita and not c.identita<=col) or y==x or y in toccate or c.iniziale or c.fuori_mazzo or c.tipo!=C[x].tipo or abs(c.costo_totale-C[x].costo_totale)>1 or k[y]>=_massimo_copie(c) or not c.identita<=col|(set() if c.tipo!='Terreno' else set(ELEMENTI)): continue
                if c.tipo=='Terreno' and not (c.identita&col or not c.identita): continue
                d=v[y]-v.get(x,0)
                if abs(d)<=6: op.append((abs(manca-d),-k[x],x,y,d))
        if not op: break
        _,_,x,y,d=min(op); k[x]-=1; k+=collections.Counter(); k[y]+=1; toccate|={x,y}; manca-=d; fatti.append(f"{x} -> {y} ({d:+.1f})")
    print(f"{e} [{g}] {F[e]:.1f}: "+('; '.join(fatti) or 'invariato')); m['carte']=[n for n,c in k.items() for _ in range(c)]; assert len(m['carte'])==30
json.dump(M,open(sys.argv[3],'w'),ensure_ascii=False,indent=1)
