"""raccogli.py CARTELLA: legge le partite della campagna e scrive controprove.json, con i confronti che il documento usa oltre a
costruiti.json e casuali.json (quelli li scrive anamisti.py). Si lancia da simulatore2."""
import sys,json,gzip,collections,math
from paesaggio.esperimenti.esegui import carte_predefinite
D=sys.argv[1]; C=carte_predefinite(); nc=lambda g:0 if g=='Generico' else g.count('+')+1
L=lambda f:[json.loads(l) for l in gzip.open(f'{D}/{f}.jsonl.gz','rt')]
pct=lambda v,n:[round(100*v/n,2),round(98/math.sqrt(n),2),n]
def sfide(P):
    """Vittorie di x colori contro y colori."""
    v=collections.Counter(); n=collections.Counter()
    for p in P:
        if p['vincitore'] is None: continue
        a=[nc(g) for g in p['gruppi']]
        for s in (0,1): n[a[s],a[1-s]]+=1; v[a[s],a[1-s]]+=p['vincitore']==s
    return {f'{x},{y}':pct(v[x,y],n[x,y]) for x,y in sorted(n) if x>y}
def coppie(A,B):
    """Differenza, partita per partita, fra due prove con gli stessi mazzi e gli stessi semi."""
    assert len(A)==len(B); d=collections.defaultdict(list)
    for a,b in zip(A,B):
        assert a['gruppi']==b['gruppi'] and a['primo']==b['primo']
        if None in (a['vincitore'],b['vincitore']): continue
        k=[nc(g) for g in a['gruppi']]
        if k[0]==k[1]: continue
        s=0 if k[0]>k[1] else 1; d[f'{k[s]},{k[1-s]}'].append((b['vincitore']==s)-(a['vincitore']==s))
    o={}
    for k,x in sorted(d.items()): m=sum(x)/len(x); o[k]=[round(100*m,2),round(196*(sum((y-m)**2 for y in x)/len(x))**.5/len(x)**.5,2),len(x)]
    return o
FASCE=[(0,0),(1,2),(3,4),(5,7),(8,30)]; carte=lambda m,e:sum(e in C[n].identita for n in m if C[n].tipo!='Terreno')
def peso(P):
    """Mazzi a due colori contro mazzi di un elemento, secondo le carte del colore meno presente."""
    b=collections.defaultdict(list)
    for p in P:
        if p['vincitore'] is None: continue
        for s in (0,1):
            if nc(p['gruppi'][s])==2 and nc(p['gruppi'][1-s])==1:
                k=min(carte(p['mazzi'][s],e) for e in p['gruppi'][s].split('+')); b[next(i for i,(a,z) in enumerate(FASCE) if a<=k<=z)].append(p['vincitore']==s)
    return [[*FASCE[i],*pct(sum(b[i]),len(b[i]))] for i in range(5)]
def fra(P,quanti):
    """Ogni gruppo con `quanti` colori contro gli altri gruppi con lo stesso numero (1: elementi e Generico)."""
    v=collections.Counter(); n=collections.Counter(); ok=lambda g:nc(g) in ((0,1) if quanti==1 else (quanti,))
    for p in P:
        g=p['gruppi']
        if p['vincitore'] is None or not all(map(ok,g)) or g[0]==g[1]: continue
        for s in (0,1): n[g[s]]+=1; v[g[s]]+=p['vincitore']==s
    return {x:pct(v[x],n[x]) for x in sorted(n)}
def parita(P):
    """Mazzi di coppia rimasti senza carte del secondo colore contro un elemento, e i puri con gli stessi colori contro un elemento:
    se i due tipi sono costruiti con la stessa cura i numeri coincidono."""
    z=collections.defaultdict(list); m=collections.defaultdict(list)
    for p in P:
        if p['vincitore'] is None: continue
        for s in (0,1):
            g=p['gruppi'][s]
            if nc(p['gruppi'][1-s])!=1: continue
            if nc(g)==1: m[g].append(p['vincitore']==s)
            if nc(g)==2:
                q={e:carte(p['mazzi'][s],e) for e in g.split('+')}
                if min(q.values())==0: z[max(q,key=q.get)].append(p['vincitore']==s)
    n=sum(map(len,z.values())); return {'quasi_puri':pct(sum(map(sum,z.values())),n),'puri_stessi_colori':round(sum(100*sum(m[e])/len(m[e])*len(z[e]) for e in z)/n,2)}
F=('costruiti','casuali-veri','quasi-oggi','quasi-jolly','radure','jolly-campo','mc-oggi','mc-jolly','radura-generica','valori-c','valori-d','taratura','jolly-coppie','ritocco-sangue-mente')
P={f:L(f) for f in F}; r=P['radure']; tre=[r[i::3] for i in (0,1,2)]; assert all(p['variante']==i for i in (0,1,2) for p in tre[i])
def ritocco(A,B,chi='Sangue+Mente'):
    """Quanto cambia la coppia `chi` se la sua carta più usata costa 1 in più: stesse partite, confronto appaiato."""
    A=[p for p in A if chi in p['gruppi'] and p['gruppi'][0]!=p['gruppi'][1]]; assert [p['gruppi'] for p in A]==[p['gruppi'] for p in B]
    w=lambda p:p['gruppi'].index(chi)==p['vincitore']; d=[w(b)-w(a) for a,b in zip(A,B) if None not in (a['vincitore'],b['vincitore'])]; m=sum(d)/len(d)
    return [round(100*m,2),round(196*(sum((x-m)**2 for x in d)/len(d))**.5/len(d)**.5,2),len(d)]
def contro_uno(P):
    """Ogni coppia contro i mazzi di un elemento."""
    v=collections.Counter(); n=collections.Counter()
    for p in P:
        if p['vincitore'] is None: continue
        for s in (0,1):
            if nc(p['gruppi'][s])==2 and nc(p['gruppi'][1-s])==1: n[p['gruppi'][s]]+=1; v[p['gruppi'][s]]+=p['vincitore']==s
    return {x:pct(v[x],n[x]) for x in sorted(n)}
R={'peso_oggi':peso(P['quasi-oggi']),'peso_jolly':peso(P['quasi-jolly']),'parita_oggi':parita(P['quasi-oggi']),
   'radura':{'oggi':sfide(tre[0]),'doppia':sfide(tre[1]),'jolly':sfide(tre[2]),'guadagno_doppia':coppie(tre[0],tre[1]),'guadagno_jolly':coppie(tre[0],tre[2])},
   'jolly_campo':sfide(P['jolly-campo']),'jolly_coppie':fra(P['jolly-campo']+P['jolly-coppie'],2),'ritocco':ritocco(P['jolly-coppie'],P['ritocco-sangue-mente']),'jolly_coppie_contro_uno':contro_uno(P['jolly-campo']),'jolly_terzetti':fra(P['jolly-campo'],3),
   'mc':sfide(P['mc-oggi']),'mc_jolly':sfide(P['mc-jolly']),'guadagno_mc':coppie(P['mc-oggi'],P['mc-jolly']),
   'un_colore':fra(P['radura-generica'],1),'un_colore_nuovi':fra(P['costruiti']+P['quasi-oggi']+P['jolly-campo'],1),
   'fra_coppie':fra(P['costruiti']+P['valori-c']+P['valori-d'],2),'oggi_insieme':sfide(P['costruiti']+tre[0]),'partite':{f:len(P[f]) for f in F}}
json.dump(R,open(f'{D}/controprove.json','w'),ensure_ascii=False,indent=1)
for k,x in R.items(): print(k,x)
