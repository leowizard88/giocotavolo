"""raccogli.py CARTELLA: scrive controprove.json da m3 (coppie, secondo giro), leggero, leggero mc, competitivo con la Radura generica"""
import sys,json,gzip,collections,math
D=sys.argv[1]; L=lambda f:[json.loads(l) for l in gzip.open(f'{D}/{f}','rt')]
def tab(P,chi=lambda g:g):
    v=collections.Counter(); n=collections.Counter(); vv=collections.Counter(); nn=collections.Counter()
    for p in P:
        if p['vincitore'] is None: continue
        a,b=map(chi,p['gruppi'])
        if a==b: continue
        for s,(x,y) in enumerate(((a,b),(b,a))): n[x]+=1; v[x]+=p['vincitore']==s; nn[x,y]+=1; vv[x,y]+=p['vincitore']==s
    f=lambda v,n:[round(100*v/n,2),round(98/math.sqrt(n),2),n]
    return {x:f(v[x],n[x]) for x in n},{f'{x},{y}':f(vv[x,y],nn[x,y]) for x,y in nn}
m3,leg,mc,gen=L('secondo-giro.jsonl.gz'),L('terzo-leggero.jsonl.gz'),L('controprova-mc.jsonl.gz'),L('radura-generica.jsonl.gz')
t,_=tab(m3); k,kk=tab(m3,lambda g:'0' if g=='Generico' else str(g.count('+')+1)); l,ll=tab(leg); m,mm=tab(mc); g,_=tab(gen)
json.dump({'partite':len(m3)+len(leg)+len(mc)+len(gen),'coppie':t,'secondo_colori':k,'secondo_sfide':kk,'leggero':l,'leggero_sfide':ll,'mc':m,'mc_sfide':mm,'generica':g,'quante':{'secondo':len(m3),'leggero':len(leg),'mc':len(mc),'generica':len(gen)}},open(f'{D}/controprove.json','w'),ensure_ascii=False,indent=1)
print(k,l,ll,m,g,sorted(((v[0],x) for x,v in t.items()),reverse=True),sep='\n')
