"""leggi.py FILE: tabella gruppi, valori carta, Terreni."""
import sys, json, gzip, collections, statistics, pickle
from paesaggio.esperimenti.casuali import *
from paesaggio.esperimenti.misure import aggrega, margine95
from paesaggio.esperimenti.esegui import carte_predefinite
def carica(f):
    out=[]
    try:
        with gzip.open(f,'rt') as fo:
            for l in fo: out.append(json.loads(l))
    except EOFError: pass
    return out
if __name__=="__main__":
    P=carica(sys.argv[1]); C=carte_predefinite()
    print("partite",len(P))
    v=collections.Counter(); n=collections.Counter(); vp=0; dec=0
    for p in P:
        if p["vincitore"] is None: continue
        dec+=1; vp+=p["vincitore"]==p["primo"]
        a,b=p["gruppi"]
        if a!=b:
            for s in (0,1): n[p["gruppi"][s]]+=1; v[p["gruppi"][s]]+=p["vincitore"]==s
    print("primo vince",100*vp/dec, {g:round(100*v[g]/n[g],1) for g in GRUPPI})
    m=aggrega([p["misure"] for p in P]); print({k:(round(x,2) if isinstance(x,float) else x) for k,x in m.items()})
    man=collections.Counter(); gio=collections.Counter()
    for p in P:
        for s in (0,1):
            for c in p["mani"][s]: man[c]+=1
            for c in p["giocate"][s]: gio[c]+=1
    V={g:valori_carte(P,g) for g in GRUPPI}
    pickle.dump((V,man,gio),open(sys.argv[1]+".pkl","wb"))
    # numero di Terreni
    for g in GRUPPI:
        t=collections.defaultdict(lambda:[0,0])
        for p in P:
            for s in (0,1):
                if p["gruppi"][s]==g and p["vincitore"] is not None:
                    k=sum(C[x].tipo=="Terreno" for x in p["mazzi"][s]); t[k][1]+=1; t[k][0]+=p["vincitore"]==s
        print(g,{k:round(100*a/b,1) for k,(a,b) in sorted(t.items())})
    for g in GRUPPI:
        print("\n==",g)
        for x in V[g]:
            c=C[x.nome]; print(f"{x.punti:+6.2f} ±{x.margine:.2f} {x.nome[:34]:34s} {c.tipo[:12]:12s} c{c.costo_totale} p{sum(c.produzione.values())} s{c.slot} {c.attacco}/{c.vita} usata {100*gio[x.nome]/max(1,man[x.nome]):.0f}%")
