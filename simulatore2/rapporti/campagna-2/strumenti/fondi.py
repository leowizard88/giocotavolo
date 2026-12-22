# fondi.py A PROPA B PROPB OUT : valori di B mediati con quelli di A portati a B con le pendenze
import pickle,json,sys,statistics as st,shutil
from paesaggio.esperimenti.esegui import carte_predefinite
from paesaggio.esperimenti.proposta import applica_proposta
S='/tmp/claude-0/s/475558273037/scratchpad/'; A,pa,B,pb,out=sys.argv[1:6]
PEND=json.load(open(S+'pendenze.json')); f=lambda x,k:PEND[k]*x+PEND[k+'2']*x*x
C0=carte_predefinite(); CA=applica_proposta(C0,json.load(open(S+'prop/'+pa)))[0]; CB=applica_proposta(C0,json.load(open(S+'prop/'+pb)))[0]
VA,VB=[pickle.load(open(S+x+'.jsonl.gz.val','rb')) for x in (A,B)]
def d(n):
    if n.startswith('iniziale:') or CA[n].tipo=='Terreno': return 0
    a,b=CA[n],CB[n]; return f(b.costo_totale,'c')-f(a.costo_totale,'c')+f(b.attacco,'a')-f(a.attacco,'a')+f(b.vita,'v')-f(a.vita,'v')
O={}
for g in VB:
    x={n:VA[g][n]+d(n) for n in VB[g] if n in VA[g]}; s=st.mean(VB[g][n]-x[n] for n in x)
    O[g]={n:(0.5*(VB[g][n]+x[n]+s) if n in x else VB[g][n]) for n in VB[g]}
    r=st.correlation([x[n] for n in x],[VB[g][n] for n in x]); print(g,'correlazione previsto/misurato',round(r,2))
pickle.dump(O,open(S+out+'.jsonl.gz.val','wb')); shutil.copy(S+B+'.txt',S+out+'.txt'); shutil.copy(S+B+'.comp.txt',S+out+'.comp.txt')
