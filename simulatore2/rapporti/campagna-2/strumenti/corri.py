"""corri.py OUT PARTITE SEME [PROPOSTA.json|-] [sonde] [valori=FILE.pkl]"""
import sys, json, gzip, time, pickle
from paesaggio.esperimenti.casuali import gioca_casuali
from paesaggio.esperimenti.esegui import carte_predefinite
out,n,seme=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
kw={}; pool=carte_predefinite()
if len(sys.argv)>4 and sys.argv[4]!="-":
    from paesaggio.esperimenti.proposta import applica_proposta
    pool,_,f=applica_proposta(pool, json.load(open(sys.argv[4])))
    kw=dict(carte=pool,formato=f)
if "sonde" in sys.argv[5:]:
    from paesaggio.esperimenti.sonde import pool_con_sonde
    kw["carte"]=pool_con_sonde(pool)
for a in sys.argv[5:]:
    if a.startswith("valori="): kw["valori"]=pickle.load(open(a[7:],"rb"))
t=time.time(); B=2000; import os
parti=[]
for k in range(0,n,B):                      # un file per blocco: dopo un'interruzione si riparte da dove si era
    q=f"{out}.p{k//B}"; parti.append(q)
    if not os.path.exists(q):
        with gzip.open(q+".tmp",'wt') as fo:
            for r in gioca_casuali(min(B,n-k),seme=seme*1000+k//B,**kw): fo.write(json.dumps(r,ensure_ascii=False)+"\n")
        os.replace(q+".tmp",q)
    print(k+B,round(time.time()-t),flush=True)
with open(out,'wb') as fo:
    for q in parti: fo.write(open(q,'rb').read())
for q in parti: os.remove(q)
