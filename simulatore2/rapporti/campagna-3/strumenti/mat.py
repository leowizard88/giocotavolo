"""mat.py N SEME [mazzi.json]: matrice dei mazzi pronti, N partite per coppia, senza speculari"""
import sys,json,time
from paesaggio.config import FormatoPartita
from paesaggio.ia.rapida import IARapida
from paesaggio.esperimenti.mazzi import matrice_starter, STARTER_DECKS
n,seme=int(sys.argv[1]),int(sys.argv[2]); M=None
if len(sys.argv)>3: M={k:(v['carte'],v['terreno']) for k,v in json.load(open(sys.argv[3])).items()}
t=time.time(); r=matrice_starter(FormatoPartita(),IARapida,n,semi=range(seme*100000,seme*100000+n),mazzi=M,speculari=False)
E=list(STARTER_DECKS); W={e:[] for e in E}
for (a,b),c in r.coppie.items():
    p=100*c.vittorie_a/max(1,c.vittorie_a+c.vittorie_b); W[a].append((b,p)); W[b].append((a,100-p))
for e in E: print(f"{e:10s} {sum(x for _,x in W[e])/len(W[e]):5.1f}  ",' '.join(f"{b[:4]} {x:4.0f}" for b,x in W[e]))
print('margine per mazzo ±%.1f'%(98/(n*5)**.5),round(time.time()-t),'s')

import os; json.dump({e:sum(x for _,x in W[e])/len(W[e]) for e in E},open(os.environ.get('FORZE','forze.json'),'w'))
