import json,sys,math
from collections import Counter

import numpy as np
from paesaggio.esperimenti.esegui import carte_predefinite
C=carte_predefinite(); R=[json.loads(l) for l in open(sys.argv[1])]
nomi=sorted({n for r in R for m in r['mazzi'] for n in m if n!='Radura'}); ix={n:i for i,n in enumerate(nomi)}; K=len(nomi)
gr=sorted({g for r in R for g in r['gruppi']}); X=[];y=[];pres=Counter();vis=Counter();gio=Counter();W=Counter();T=Counter()
for r in R:
    for s in(0,1):
        for n in r['mani'][s]: vis[n]+=1
        for n in set(r['giocate'][s]): gio[n]+=1
        for n in set(r['mazzi'][s]): pres[n]+=1
    if r['vincitore'] is None: continue
    if r['gruppi'][0]!=r['gruppi'][1]:
        for s in(0,1): T[r['gruppi'][s]]+=1; W[r['gruppi'][s]]+=r['vincitore']==s
    x=np.zeros(K+len(gr)+1)
    for s,k in((0,1),(1,-1)):
        for n in r['mazzi'][s]:
            if n in ix: x[ix[n]]+=k
        x[K+gr.index(r['gruppi'][s])]+=k
    x[-1]=1 if r['primo']==0 else -1; X.append(x); y.append((r['vincitore']==0)-.5)
X=np.array(X);y=np.array(y);A=X.T@X+np.eye(X.shape[1])*2;I=np.linalg.inv(A);b=I@X.T@y;e=y-X@b;s2=e@e/(len(y)-K)
print(len(R),{g:round(100*W[g]/T[g],1) for g in gr})
def tipo(n): t=C[n].tipo; return 'Magia' if t.startswith('Magia') or t=='Incantesimo' else t
import re
S=set(re.findall(r'"([^"]+)"',re.search(r'BATCH_23 = \{(.*?)\}',open('tests/test_modifiche_approvate.py').read(),re.S).group(1)))|{"Cavaliere di Kryo","Singolo bestione frammentario","Babbo Natale Metallizzato","Bomba mentale","Nanoparticella involontaria","Necronegoziare","Mercato","Giardini superiori","Foresta degli spiriti animali","Carnificazione","Cava di cristalli","Giocattolo eterno","Kit di disassemblaggio","Addio!","Ascensore tubolare","Bulloni a sorpresa","Chiesa diroccata","Cattedrale di Golash","Vegefabbrica","VegeFabbrica"}
V0=json.load(open('rapporti/campagna-4/dati/valori-tutte.json')); OUT={}
for t in('Creatura','Struttura','Magia','Terreno'):
    L=[n for n in nomi if tipo(n)==t]; q=np.zeros(len(b)); tot=sum(pres[n] for n in L)
    for n in L: q[ix[n]]=pres[n]/tot
    o=[]
    for n in L: c=-q.copy(); c[ix[n]]+=1; o.append((100*c@b,196*math.sqrt(c@I@c*s2),n))
    o.sort(reverse=True)
    for i,(v,m,n) in enumerate(o):
        OUT[n]=[v,m,pres[n]]
        if n in S or i<6 or i>=len(o)-3: print('%s %d/%d %s %+.1f ±%.1f (prima %s) giocata %d%% %s'%(t,i+1,len(o),n,v,m,V0.get(n,['?'])[0],100*gio[n]/max(1,vis[n]),'*' if n in S else ''))

json.dump(OUT,open(sys.argv[1]+'.valori.json','w'),ensure_ascii=False)
import statistics as st; print('turni',st.median(r['turni'] for r in R),'pari',sum(r['vincitore'] is None for r in R),'conflitti',sum(r['conflitto'] for r in R))
