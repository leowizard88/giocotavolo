"""varianti.py MAZZI.json NOME PARTITE SEME "TOGLI>METTI[;TOGLI>METTI]"...: quanto vince un mazzo pronto con uno scambio di carte, contro gli altri.
La variante "-" è il mazzo com'è. Stessi semi per tutte le varianti, così la differenza è più precisa del margine di ognuna."""
import sys,json,time,collections
from paesaggio.config import FormatoPartita
from paesaggio.ia.rapida import IARapida
from paesaggio.carte.registro import verifica_mazzo
from paesaggio.esperimenti.esegui import Compito,esegui,carte_predefinite
file,nome,n,seme=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); M=json.load(open(file)); C=carte_predefinite(); F=FormatoPartita(); K=[]
altri=[e for e in M if e!=nome]
for v in sys.argv[5:]:
    m=list(M[nome]['carte'])
    for x in (v.split(';') if v!='-' else []): a,b=x.split('>'); m[m.index(a)]=b
    verifica_mazzo(m,C)
    for j,e in enumerate(altri):
        for i in range(n):
            mio,suo=(m,M[nome]['terreno']),(M[e]['carte'],M[e]['terreno'])
            K.append(Compito(F,(mio,suo) if i%2 else (suo,mio),seme*100000+j*1000+i,IARapida,etichetta=(v,e,1-i%2)))
t=time.time(); V=collections.Counter(); T=collections.Counter(); esito=collections.defaultdict(dict)
for c,r in zip(K,esegui(K,4)):
    v,e,mio=c.etichetta
    if r.vincitore is None: continue
    T[v,e]+=1; V[v,e]+=r.vincitore==mio; esito[v][c.seme]=r.vincitore==mio
base=sys.argv[5]
for v in sys.argv[5:]:
    q=[100*V[v,e]/max(1,T[v,e]) for e in altri]; com=[k for k in esito[v] if k in esito[base]]; d=[esito[v][k]-esito[base][k] for k in com]; m=sum(d)/len(d); s=(sum((x-m)**2 for x in d)/len(d)/len(d))**.5
    print(f"{sum(q)/len(q):5.1f} ({100*m:+.1f} ±{196*s:.1f})  "+' '.join(f"{e[:4]} {x:.0f}" for e,x in zip(altri,q))+f"  {v}",flush=True)
print(round(time.time()-t),'s')
