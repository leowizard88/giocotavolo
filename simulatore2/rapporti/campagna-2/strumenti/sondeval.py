"""Curva giusta dalle carte sonda. sondeval.py FILE [FILE...]"""
import sys,json,gzip,collections,pickle,numpy as np
from paesaggio.esperimenti.casuali import GRUPPI
from paesaggio.esperimenti.esegui import carte_predefinite
from paesaggio.esperimenti.sonde import pool_con_sonde
C=carte_predefinite(); S=pool_con_sonde(C)
from leggi import carica
def disegno(P):
    idx={}; rows=[]; y=[]
    def col(k): return idx.setdefault(k,len(idx))
    for p in P:
        if p["vincitore"] is None: continue
        for s in (0,1):
            g=p["gruppi"][s]; r=collections.Counter()
            for n in p["mazzi"][s]:
                if n in C: r[col((g,"c",n))]+=1
                else:
                    c=S[n]
                    if c.tipo=="Creatura": r[col(("*","c",n))]+=1
                    else: r[col((g if False else ("*"),"t",sum(c.produzione.values()),c.slot, "suo" if g in c.identita else "altro"))]+=1
            i=p["iniziali"][s]
            if i in C: r[col((g,"i",i))]+=1
            else: r[col(("*","i",sum(S[i].produzione.values()),S[i].slot,"suo" if g in S[i].identita else "altro"))]+=1
            r[col(("primo",))]+= 1 if p["primo"]==s else -1
            r[col((g,"contro",p["gruppi"][1-s]))]+=1
            rows.append(r); y.append(float(p["vincitore"]==s))
    n=len(idx); XX=np.zeros((n,n)); Xy=np.zeros(n); B=4000
    for k in range(0,len(rows),B):
        M=np.zeros((len(rows[k:k+B]),n))
        for a,r in enumerate(rows[k:k+B]):
            for j,v in r.items(): M[a,j]=v
        XX+=M.T@M; Xy+=M.T@np.array(y[k:k+B])
    inv=np.linalg.inv(XX+np.eye(n)); b=inv@Xy
    yy=float(np.sum(np.square(y))); sse=yy-2*b@Xy+b@XX@b; s2=sse/(len(y)-n)
    return idx,100*b,1e4*s2*inv,XX
if __name__=="__main__":
    P=[p for f in sys.argv[1:] for p in carica(f)]
    idx,b,cov,XX=disegno(P); print("righe",len(P)*2,"variabili",len(idx))
    pickle.dump((idx,b,cov),open(sys.argv[1]+".sonde.pkl","wb"))
    se=np.sqrt(np.diag(cov))
    # creature senza testo
    K=[(k,i) for k,i in idx.items() if k[0]=="*" and k[1]=="c" and not S[k[2]].testo]
    I=[i for _,i in K]; c=np.array([[S[k[2]].costo_totale,S[k[2]].attacco,S[k[2]].vita] for k,_ in K],float)
    y=b[I]; V=cov[np.ix_(I,I)]; W=np.linalg.inv(V)
    def gls(X,nomi):
        A=np.linalg.inv(X.T@W@X); be=A@X.T@W@y; r=y-X@be; chi=float(r@W@r)
        print("  ",{n:f"{v:+.2f}±{1.96*s:.2f}" for n,v,s in zip(nomi,be,np.sqrt(np.diag(A)))},f"chi2/gl {chi/(len(y)-len(be)):.2f}"); return be,A
    u=np.ones(len(y))
    print("lineare"); lin=gls(np.c_[u,c[:,0],c[:,1],c[:,2]],["base","costo","attacco","vita"])
    print("stat totali"); gls(np.c_[u,c[:,0],c[:,1]+c[:,2]],["base","costo","stat"])
    print("quadratica"); q=gls(np.c_[u,c[:,0],c[:,0]**2,c[:,1],c[:,2],c[:,1]**2,c[:,2]**2],["base","c","c2","a","v","a2","v2"])
    print("con prodotto"); gls(np.c_[u,c[:,0],c[:,1],c[:,2],c[:,1]*c[:,2]],["base","c","a","v","av"])
    print("con radice prodotto"); gls(np.c_[u,c[:,0],np.sqrt(c[:,1]*c[:,2])],["base","c","radice(av)"])
    for (k,i),x in sorted(zip(K,c),key=lambda z:tuple(z[1])): print(f"   {int(x[0])}: {int(x[1])}/{int(x[2])} {b[i]:+.1f} ±{1.96*se[i]:.1f}")
    print("keyword (contro il corpo uguale senza testo)")
    for kw in sorted({S[k[2]].testo for k in idx if k[0]=="*" and k[1]=="c" and S[k[2]].testo}):
        o=[]
        for cc,a,v in ((2,2,2),(3,3,3)):
            i=idx[("*","c",f"Sonda {cc} {a}/{v} {kw}")]; j=idx[("*","c",f"Sonda {cc} {a}/{v}")]
            d=b[i]-b[j]; o.append((d,1.96*np.sqrt(cov[i,i]+cov[j,j]-2*cov[i,j])))
        m=(o[0][0]+o[1][0])/2; print(f"   {kw:18s} 2/2: {o[0][0]:+.1f}±{o[0][1]:.1f}   3/3: {o[1][0]:+.1f}±{o[1][1]:.1f}   media {m:+.2f}±{np.hypot(o[0][1],o[1][1])/2:.1f}")
    print("Terreni sonda (nel mazzo / come iniziale)")
    for t in "ti":
        for k,i in sorted(((k,i) for k,i in idx.items() if k[0]=="*" and k[1]==t),key=lambda z:(z[0][4],z[0][3],z[0][2])): print(f"   {'mazzo' if t=='t' else 'iniziale'} mana {k[2]} slot {k[3]} {k[4]}: {b[i]:+.1f} ±{1.96*se[i]:.1f}")
    print("primo",b[idx[("primo",)]],se[idx[("primo",)]]*1.96)
