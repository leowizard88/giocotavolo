"""raccogli.py CARTELLA: scrive controprove.json (quanto pesa il secondo colore, due Radure provate, Monte Carlo, Radura generica).
Si lancia da simulatore2."""
import sys,json,gzip,collections,math
from paesaggio.esperimenti.esegui import carte_predefinite
D=sys.argv[1]; L=lambda f:[json.loads(l) for l in gzip.open(f'{D}/{f}','rt')]; C=carte_predefinite(); nc=lambda g:0 if g=='Generico' else g.count('+')+1
pct=lambda v,n:[round(100*v/n,2),round(98/math.sqrt(n),2),n]
R={}; cas=L('casuali.jsonl.gz')
# quante carte del secondo colore: mazzi casuali a due colori contro mazzi di un elemento
F=[(0,0),(1,2),(3,4),(5,7),(8,30)]
def peso(P):
  b=collections.defaultdict(list)
  for p in P:
    if p['vincitore'] is None: continue
    for s in (0,1):
        g,h=p['gruppi'][s],p['gruppi'][1-s]
        if nc(g)==2 and nc(h)<2: k=min(sum(e in C[n].identita for n in p['mazzi'][s] if C[n].tipo!='Terreno') for e in g.split('+')); b[next(i for i,(a,z) in enumerate(F) if a<=k<=z)].append(p['vincitore']==s)
  return [[*F[i],*pct(sum(b[i]),len(b[i]))] for i in range(5)]
R['secondo_colore']=peso(cas)
def sfide(P):
    v=collections.Counter(); n=collections.Counter()
    for p in P:
        if p['vincitore'] is None: continue
        a=[nc(g) for g in p['gruppi']]
        for s in (0,1): n[a[s],a[1-s]]+=1; v[a[s],a[1-s]]+=p['vincitore']==s
    return {f'{x},{y}':pct(v[x,y],n[x,y]) for x,y in n if x>y}
dop,jol=L('radura-doppia.jsonl.gz'),L('radura-jolly.jsonl.gz'); base,due=dop[::2],dop[1::2]; assert all(p['variante']==0 for p in base) and all(p['variante']==1 for p in due+jol) and len(base)==len(jol)
def coppie(B):
    d=collections.defaultdict(list)
    for a,c in zip(base,B):
        assert a['gruppi']==c['gruppi']
        if None in (a['vincitore'],c['vincitore']): continue
        k=[nc(g) for g in a['gruppi']]; s=0 if k[0]>k[1] else 1; d[f'{k[s]},{k[1-s]}'].append((c['vincitore']==s)-(a['vincitore']==s))
    o={}
    for k,x in d.items(): m=sum(x)/len(x); o[k]=[round(100*m,2),round(196*(sum((y-m)**2 for y in x)/len(x))**.5/len(x)**.5,2),len(x)]
    return o
R['radura']={'oggi':sfide(base),'doppia':sfide(due),'jolly':sfide(jol),'guadagno_doppia':coppie(due),'guadagno_jolly':coppie(jol)}
mc=L('controprova-mc.jsonl.gz'); R['mc']=sfide(mc); mcj=L('controprova-mc-jolly.jsonl.gz'); R['mc_jolly']=sfide(mcj)
campo,liberi=L('jolly-campo.jsonl.gz'),L('jolly-quasi-un-colore.jsonl.gz'); R['jolly_campo']=sfide(campo); R['jolly_liberi']=peso(liberi)
def soli(P):
    v=collections.Counter(); n=collections.Counter()
    for p in P:
        if p['vincitore'] is None or any('+' in g for g in p['gruppi']) or p['gruppi'][0]==p['gruppi'][1]: continue
        for s in (0,1): n[p['gruppi'][s]]+=1; v[p['gruppi'][s]]+=p['vincitore']==s
    return {g:pct(v[g],n[g]) for g in n}
gen=L('radura-generica.jsonl.gz'); cos,sec=L('costruiti.jsonl.gz'),L('secondo-giro.jsonl.gz'); R['un_colore']=soli(gen); R['un_colore_nuovi']=soli(cos+sec); R['sfide_insieme']=sfide(cos+sec)
def fra(P):
    v=collections.Counter(); n=collections.Counter()
    for p in P:
        g=p['gruppi']
        if p['vincitore'] is None or not all(nc(x)==2 for x in g) or g[0]==g[1]: continue
        for s in (0,1): n[g[s]]+=1; v[g[s]]+=p['vincitore']==s
    return {x:pct(v[x],n[x]) for x in n}
R['fra_coppie']=fra(cos+sec); R['jolly_coppie']=fra(campo); R['partite']={'casuali':len(cas),'costruiti':len(cos),'secondo':len(sec),'radura':len(dop)+len(jol)+len(campo)+len(liberi),'campo':len(campo),'mc_oggi':len(mc),'mc':len(mc)+len(mcj),'generica':len(gen),'valori':len(L('valori-a.jsonl.gz'))+len(L('valori-b.jsonl.gz'))}
json.dump(R,open(f'{D}/controprove.json','w'),ensure_ascii=False,indent=1)
for k,x in R.items(): print(k,x)
