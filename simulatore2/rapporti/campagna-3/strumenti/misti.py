"""misti.py OUT PARTITE SEME PESI [VALORI.pkl|-] [veri]: partite fra mazzi di uno, due, tre, quattro e cinque colori. PESI es. 2,3,1,1,2; con `veri` ogni colore ha un minimo di carte (5, 4, 3, 3 per mazzi da 2, 3, 4, 5 colori)
e anche i mazzi di un colore scelgono i Terreni come i misti; con `liberi` manca il minimo ai misti, che possono avere pochissime carte del secondo colore"""
import sys, json, gzip, os, time, pickle, itertools
from paesaggio.dati import ELEMENTI
from paesaggio.esperimenti.casuali import gioca_casuali, GRUPPI
out,n,seme=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); w=[int(x) for x in sys.argv[4].split(',')]
G=list(GRUPPI)*w[0]
for k in (2,3,4,5): G+=["+".join(x) for x in itertools.combinations(ELEMENTI,k)]*w[k-1]
V=pickle.load(open(sys.argv[5],'rb')) if len(sys.argv)>5 and sys.argv[5]!='-' else None; M={1:1,2:5,3:4,4:3,5:3} if 'veri' in sys.argv else {1:1} if 'liberi' in sys.argv else None
B=2000; parti=[]; t=time.time()
for k in range(0,n,B):
    q=f"{out}.p{k//B}"; parti.append(q)
    if not os.path.exists(q):
        with gzip.open(q+'.tmp','wt') as f:
            for r in gioca_casuali(min(B,n-k),seme=seme*1000+k//B,gruppi=G,valori=V,minimo=M): f.write(json.dumps(r,ensure_ascii=False)+"\n")
        os.replace(q+'.tmp',q)
    print(k+B,round(time.time()-t),flush=True)
with open(out,'wb') as f:
    for q in parti: f.write(open(q,'rb').read())
for q in parti: os.remove(q)
print('fine')
