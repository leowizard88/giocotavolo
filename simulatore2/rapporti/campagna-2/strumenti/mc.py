"""mc.py OUT N SEME PROPOSTA|- VALORI : mazzi competitivi giocati dall'IA Monte Carlo da entrambe le parti"""
import sys,json,gzip,pickle,time,functools
from paesaggio.esperimenti.casuali import gioca_casuali
from paesaggio.esperimenti.esegui import carte_predefinite
from paesaggio.ia.montecarlo import IAMonteCarlo
out,n,seme,prop,val=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5]; kw={}; pool=carte_predefinite()
if prop!='-':
    from paesaggio.esperimenti.proposta import applica_proposta
    pool,_,f=applica_proposta(pool,json.load(open(prop))); kw=dict(carte=pool,formato=f)
ia=functools.partial(IAMonteCarlo,continuazioni=4,candidati=6); t=time.time(); B=40
import os
parti=[]
for k in range(0,n,B):
    q=f"{out}.p{k//B}"; parti.append(q)
    if not os.path.exists(q):
        with gzip.open(q+".tmp",'wt') as fo:
            for r in gioca_casuali(min(B,n-k),seme=seme*1000+k//B,ia=ia,valori=pickle.load(open(val,'rb')),**kw): fo.write(json.dumps(r,ensure_ascii=False)+'\n')
        os.replace(q+".tmp",q)
    print(k+B,round(time.time()-t),flush=True)
with open(out,'wb') as fo:
    for q in parti: fo.write(open(q,'rb').read())
for q in parti: os.remove(q)
