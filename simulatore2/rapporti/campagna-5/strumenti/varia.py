"""varia.py MAZZI.json SEME N VARIANTI.json : ogni variante contro gli altri cinque, stessi semi"""
import sys,json,collections
from paesaggio.esperimenti.esegui import esegui,Compito,carte_predefinite
from paesaggio.config import FormatoPartita
from paesaggio.ia.rapida import IARapida
from paesaggio.regole.preparazione import valida_mazzo
if __name__=='__main__':
    M=json.load(open(sys.argv[1])); s=int(sys.argv[2])*100000; N=int(sys.argv[3]); C=carte_predefinite(); F=FormatoPartita(); X=json.load(open(sys.argv[4])); K=[]
    for v,(e,cambi) in X.items():
        l=list(M[e]['carte'])
        for n,q in cambi.items():
            for _ in range(abs(q)): l.remove(n) if q<0 else l.append(n)
        assert len(l)==40,(v,len(l)); valida_mazzo(l,C,F); X[v].append(l)
        for j,a in enumerate(x for x in M if x!=e):
            for i in range(N): K.append(Compito(F,((l,'Radura'),(M[a]['carte'],'Radura')) if i%2 else ((M[a]['carte'],'Radura'),(l,'Radura')),s+j*1000+i,IARapida,etichetta=(v,1-i%2,a)))
    W=collections.defaultdict(lambda:[0,0])
    for c,r in zip(K,esegui(K,2)):
        v,io,a=c.etichetta
        if r.vincitore is not None:
            for k in((v,a),(v,'')): W[k][1]+=1; W[k][0]+=r.vincitore==io
    for v,(e,_,l) in X.items(): print(v,round(100*W[v,''][0]/W[v,''][1],1),' '.join('%s %d'%(a[:4],100*W[v,a][0]/W[v,a][1]) for a in M if a!=e),flush=True)
    json.dump({v:x[2] for v,x in X.items()},open(sys.argv[4]+'.liste','w'),ensure_ascii=False)
