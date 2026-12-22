"""leggi2.py FILE...: gruppi, misure, valori di carte e Terreni iniziali; salva valori competitivi in FILE.val"""
import sys,json,gzip,collections,pickle
from multiprocessing import Pool
from leggi import carica
from paesaggio.esperimenti.casuali import *
from paesaggio.esperimenti.misure import aggrega
from paesaggio.esperimenti.esegui import carte_predefinite
def sommario(P,et=""):
    v=collections.Counter(); n=collections.Counter(); vp=dec=0
    for p in P:
        if p["vincitore"] is None: continue
        dec+=1; vp+=p["vincitore"]==p["primo"]; a,b=p["gruppi"]
        if a!=b:
            for s in (0,1): n[p["gruppi"][s]]+=1; v[p["gruppi"][s]]+=p["vincitore"]==s
    pg={g:round(100*v[g]/n[g],1) for g in GRUPPI if n[g]}
    el=[pg[g] for g in GRUPPI if g in pg and g!="Generico"]; me=sum(el)/len(el)
    m=aggrega([p["misure"] for p in P])
    print(et,len(P),pg,"distanza elementi %.1f"%(max(el)-min(el)),"dev.st %.1f"%((sum((x-me)**2 for x in el)/len(el))**.5),"| primo %.1f"%(100*vp/dec),"durata",m['durata_mediana'],"vuoto %.1f"%m['turni_a_vuoto_pct'],"manarov %.1f"%m['mana_rovinato_pct'],"rimonte %.1f"%m['rimonte_pct'],"inter %.2f"%m['interazione_media'],"stallo %.1f"%m['stallo_pct'],flush=True)
    return pg,m,100*vp/dec
def uno(a): return a[1],tutti_i_valori(a[0],a[1])
if __name__=="__main__":
    P=[p for f in sys.argv[1:] for p in carica(f)]; C=carte_predefinite()
    sommario(P)
    man=collections.Counter(); gio=collections.Counter()
    for p in P:
        for s in (0,1): man.update(p["mani"][s]); gio.update(p["giocate"][s])
    with Pool(4) as pool: R=dict(pool.map(uno,[([p for p in P if g in p["gruppi"]],g) for g in GRUPPI],chunksize=1))
    val={g:{v.nome:v.punti for v in restringi(R[g][0])}|{"iniziale:"+v.nome:v.punti for v in restringi(R[g][1])} for g in GRUPPI}
    pickle.dump(val,open(sys.argv[1]+".val","wb")); pickle.dump((R,man,gio),open(sys.argv[1]+".pkl","wb"))
    for g in GRUPPI:
        print("\n==",g)
        ini={v.nome:v for v in R[g][1]}
        for x in R[g][0]:
            if x.nome not in C: continue
            c=C[x.nome]; i=ini.get(x.nome)
            print(f"{x.punti:+6.2f} ±{x.margine:.2f} (ristretto {val[g][x.nome]:+.1f}) {x.nome[:34]:34s} {c.tipo[:12]:12s} c{c.costo_totale} p{sum(c.produzione.values())} s{c.slot} {c.attacco}/{c.vita} usata {100*gio[x.nome]/max(1,man[x.nome]):.0f}%"+(f" INIZIALE {i.punti:+.1f}±{i.margine:.1f}" if i else ""))
