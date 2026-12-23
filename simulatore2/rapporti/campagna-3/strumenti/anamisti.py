"""anamisti.py IN.jsonl.gz OUT.json [veri]: numeri dell'analisi per numero di colori, gruppo, elemento, durata e mana.
Con `veri` restano le partite in cui ogni mazzo misto ha davvero il minimo di carte di ogni colore (5, 4, 3, 3)"""
import sys,json,gzip,collections,math,statistics as st
from paesaggio.dati import ELEMENTI
from paesaggio.esperimenti.misure import aggrega
from paesaggio.esperimenti.esegui import carte_predefinite
C=carte_predefinite(); P=[json.loads(l) for l in gzip.open(sys.argv[1],'rt')]; nc=lambda g:0 if g=='Generico' else len(g.split('+'))
M={2:5,3:4,4:3,5:3}; misto=lambda g,m:nc(g)<2 or min(sum(e in C[n].identita for n in m if C[n].tipo!='Terreno') for e in g.split('+'))>=M[nc(g)]
if 'veri' in sys.argv: P=[p for p in P if all(misto(g,m) for g,m in zip(p['gruppi'],p['mazzi']))]
m95=lambda n:196*math.sqrt(.25/n) if n else None
def tab(k,P=P,filtro=lambda a,b:True):
    v=collections.Counter(); n=collections.Counter()
    for p in P:
        if p['vincitore'] is None: continue
        a,b=p['gruppi']
        if k(a)==k(b) or not filtro(a,b): continue
        for s,g in enumerate((a,b)): n[k(g)]+=1; v[k(g)]+=p['vincitore']==s
    return {str(x):[round(100*v[x]/n[x],2),round(m95(n[x]),2),n[x]] for x in n}
R={'partite':len(P),'colori':tab(nc)}
v=collections.Counter(); n=collections.Counter()
for p in P:
    if p['vincitore'] is None: continue
    a,b=map(nc,p['gruppi'])
    for s,(x,y) in enumerate(((a,b),(b,a))): n[x,y]+=1; v[x,y]+=p['vincitore']==s
R['matrice']={f"{x},{y}":[round(100*v[x,y]/n[x,y],1),round(m95(n[x,y]),1),n[x,y]] for x,y in n}
R['gruppi']=tab(lambda g:g); R['entro']={k:tab(lambda g:g,filtro=lambda a,b,k=k:nc(a)==nc(b)==k) for k in range(1,5)}
# elementi: forza media dei gruppi dello stesso numero di colori che contengono l'elemento
R['elementi']={k:{e:round(st.mean(x[0] for g,x in R['gruppi'].items() if nc(g)==k and e in g.split('+')),1) for e in ELEMENTI} for k in (1,2,3,4) if any(nc(g)==k for g in R['gruppi'])}
R['misure']={}
for k in range(6):
    Q=[p for p in P if set(map(nc,p['gruppi']))=={k}]
    if len(Q)>=40:
        a=aggrega([p['misure'] for p in Q]); d=[p for p in Q if p['vincitore'] is not None]; R['misure'][k]={**{x:(round(y,2) if isinstance(y,(int,float)) else y) for x,y in a.items()},'n':len(Q),'primo':round(100*sum(p['vincitore']==p['primo'] for p in d)/len(d),1),'m_primo':round(m95(len(d)),1)}
b=collections.defaultdict(list)
for p in P:
    if p['vincitore'] is None: continue
    for s in (0,1): b[nc(p['gruppi'][s]),sum(C[x].tipo=='Terreno' for x in p['mazzi'][s])].append(p['vincitore']==s)
R['terreni']={f"{k},{t}":[round(100*st.mean(x),1),len(x)] for (k,t),x in sorted(b.items())}
json.dump(R,open(sys.argv[2],'w'),ensure_ascii=False,indent=1); print(R['colori']); print(R['elementi']); print({k:{x:m.get(x) for x in ('durata_mediana','turni_a_vuoto_pct','mana_rovinato_pct','rimonte_pct','interazione_media','stallo_pct','primo','n')} for k,m in R['misure'].items()})
