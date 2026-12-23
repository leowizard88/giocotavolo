"""prevedi.py PARTITE.gz DA VALORI.pkl...: quanto i valori prevedono il vincitore in partite mai usate per stimarli (area sotto la curva; 0,5 = a caso)"""
import sys,json,gzip,pickle,numpy as np
P=[json.loads(l) for l in gzip.open(sys.argv[1],'rt')][int(sys.argv[2]):]; nc=lambda g:0 if g=='Generico' else len(g.split('+'))
def auc(s,y):
    o=np.argsort(np.argsort(s))+1; n=y.sum(); return (o[y==1].sum()-n*(n+1)/2)/(n*(len(y)-n))
for f in sys.argv[3:]:
    V=pickle.load(open(f,'rb')); f_=lambda g,m:sum(V[g].get(n,0) for n in m); out=[]
    for k in (1,2,3):
        Q=[p for p in P if p['vincitore'] is not None and nc(p['gruppi'][0])==nc(p['gruppi'][1])==k]
        out.append(f"{k} colori {auc(np.array([f_(p['gruppi'][0],p['mazzi'][0])-f_(p['gruppi'][1],p['mazzi'][1]) for p in Q]),np.array([p['vincitore']==0 for p in Q])*1):.3f} ({len(Q)})")
    print(f.split('/')[-1],*out)
