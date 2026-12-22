"""quantomisto.py IN.jsonl.gz [...]: vittorie contro mazzi di un colore, secondo quante carte (Terreni esclusi) ha il colore meno presente"""
import sys,json,gzip,collections,math
from paesaggio.esperimenti.esegui import carte_predefinite
C=carte_predefinite()
def minore(g,m): return min(sum(x in C[n].identita for n in m if C[n].tipo!='Terreno') for x in g.split('+'))
def terra(g,m): return min(sum(x in C[n].produzione for n in m) for x in g.split('+'))
F=[(0,0),(1,2),(3,4),(5,7),(8,30)]
for f in sys.argv[1:]:
    b=collections.defaultdict(list); t=collections.defaultdict(list)
    for l in gzip.open(f,'rt'):
        p=json.loads(l)
        if p['vincitore'] is None: continue
        for s in (0,1):
            g,h=p['gruppi'][s],p['gruppi'][1-s]; k=g.count('+')+1
            if k in(2,3) and '+' not in h: q=next(i for i,(a,z) in enumerate(F) if a<=minore(g,p['mazzi'][s])<=z); b[k,q].append(p['vincitore']==s); t[k,q].append(terra(g,p['mazzi'][s]))
    print(f.split('/')[-1])
    for k in (2,3): print('  ',k,'colori contro 1:',{f"{F[q][0]}-{F[q][1]}":(round(100*sum(v)/len(v),1),round(98/math.sqrt(len(v)),1),len(v),'fonti',round(sum(t[k,q])/len(v),1)) for q in range(5) if (v:=b[k,q])})
