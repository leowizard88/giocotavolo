"""valmisti.py OUT.pkl MONO.pkl|- IN1.jsonl.gz [IN2.jsonl.gz[:righe] ...]: valori per mazzi di ogni gruppo, da più campagne.
Ogni campagna ha la sua intercetta per gruppo e il suo avversario medio: le carte scelte più spesso nei mazzi costruiti
incontrano anche avversari costruiti, e senza questa distinzione sembrano mediocri.
Mazzi misti: stima comune a tutti i mazzi con almeno due colori + scarto del gruppo, tutti e due ristretti (Bayes empirico).
Mazzi di un colore: con MONO, media fra i valori già noti e quelli misurati qui; con `-` si stimano come i misti, tutti insieme:
è l'unico modo di costruire i due tipi di mazzo con la stessa precisione."""
import sys,json,gzip,pickle,collections,numpy as np
from paesaggio.esperimenti.esegui import carte_predefinite
C=carte_predefinite(); RAD={c.nome for c in C.values() if c.iniziale}; MONO=None if sys.argv[2]=='-' else pickle.load(open(sys.argv[2],'rb')); R=[]; opp={}
for k,f in enumerate(sys.argv[3:]):
    f,_,q=f.partition(':'); P=[json.loads(l) for l in gzip.open(f,'rt')][:int(q) if q else None]; w=collections.defaultdict(list)
    R+=[(p['gruppi'][s],collections.Counter(n for n in p['mazzi'][s] if n not in RAD),1 if p['primo']==s else -1,(k,p['gruppi'][1-s]),float(p['vincitore']==s),k) for p in P if p['vincitore'] is not None for s in (0,1)]
    for r in R:
        if r[5]==k: w[r[3]].append(r[4])
    opp.update({g:np.mean(v)-0.5 for g,v in w.items()})
nc=lambda g:0 if g=='Generico' else len(g.split('+')); G=sorted({r[0] for r in R})
def stima(righe,y):
    nomi=sorted({n for r in righe for n in r[1]}); pos={n:i for i,n in enumerate(nomi)}; gg=sorted({(r[5],r[0]) for r in righe}); gp={g:len(nomi)+i for i,g in enumerate(gg)}; k=len(nomi)+len(gg)+1; X=np.zeros((len(righe),k))
    for i,r in enumerate(righe):
        for n,c in r[1].items(): X[i,pos[n]]=c
        X[i,gp[r[5],r[0]]]=1; X[i,-1]=r[2]
    A=X.T@X+np.eye(k)*1.0; inv=np.linalg.inv(A); b=inv@(X.T@y); s2=((y-X@b)**2).sum()/max(1,len(y)-k); cov=inv*s2
    q=X[:,:len(nomi)].sum(0); q=q/q.sum(); m=q@b[:len(nomi)]; cm=cov[:len(nomi),:len(nomi)]@q; vm=q@cm
    return {n:(100*(b[i]-m),1e4*max(cov[i,i]-2*cm[i]+vm,1e-12)) for n,i in pos.items()}
def restringi(v):
    p=np.array([x for x,_ in v.values()]); s=np.array([x for _,x in v.values()]); t=max(0,((p*p-s)/s).sum()/(1/s).sum()); return {n:float(x*t/(t+a)) for (n,(x,a)) in v.items()},t**.5
mis=[r for r in R if nc(r[0])>1 or MONO is None]; Vc,t=restringi(stima(mis,np.array([r[4]+opp[r[3]] for r in mis]))); print('misti',len(mis),'carte',len(Vc),'dev. vera',round(t,2)); O={}
for g in G:
    rr=[r for r in R if r[0]==g]
    if nc(g)>1 or MONO is None:
        d,t=restringi(stima(rr,np.array([r[4]+opp[r[3]]-sum(c*Vc[n] for n,c in r[1].items())/100 for r in rr]))); O[g]={n:float(Vc[n]+d.get(n,0)) for n in {n for r in rr for n in r[1]}}; print(g,len(rr),'scarto vero',round(t,2))
    else:
        v,t=restringi(stima(rr,np.array([r[4]+opp[r[3]] for r in rr]))); com=[n for n in v if n in MONO[g]]; print(g,len(rr),'correlazione con i valori noti',round(float(np.corrcoef([v[n] for n in com],[MONO[g][n] for n in com])[0,1]),2))
        O[g]={n:float((v.get(n,0)+MONO[g].get(n,v.get(n,0)))/2) for n in set(v)|{n for n in MONO[g] if not n.startswith('iniziale:') and n not in RAD}}
pickle.dump(O,open(sys.argv[1],'wb')); z=sorted(Vc.items(),key=lambda x:-x[1]); print('migliori nei misti',[(n,round(v,1)) for n,v in z[:12]]); print('peggiori',[(n,round(v,1)) for n,v in z[-12:]])
