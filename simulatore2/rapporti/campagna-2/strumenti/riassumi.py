# riassumi.py USCITA NOME=PROPOSTA|- ... : misure e valori per carta delle campagne in un solo JSON per il PDF
import sys,json,gzip,pickle,collections,math,statistics as st,os
from leggi import carica
from paesaggio.esperimenti.casuali import GRUPPI
from paesaggio.esperimenti.misure import aggrega
S='/tmp/claude-0/s/475558273037/scratchpad/'
def forze(P):
    d=collections.defaultdict(lambda:[0,0]); inc=collections.defaultdict(lambda:[0,0])
    for x in P:
        a,b=x['gruppi']
        if a==b or x['vincitore'] is None: continue
        for i in (0,1): d[x['gruppi'][i]][0]+=x['vincitore']==i; d[x['gruppi'][i]][1]+=1; inc[(x['gruppi'][i],x['gruppi'][1-i])][0]+=x['vincitore']==i; inc[(x['gruppi'][i],x['gruppi'][1-i])][1]+=1
    return ({g:[100*w/n,98/math.sqrt(n),n] for g,(w,n) in d.items()},{f'{a}|{b}':[100*w/n,98/math.sqrt(n),n] for (a,b),(w,n) in inc.items()})
def iniziali(P):
    d=collections.defaultdict(lambda:[0,0])
    for x in P:
        if x['gruppi'][0]==x['gruppi'][1] or x['vincitore'] is None: continue
        for i in (0,1): k=x['gruppi'][i]+'|'+x['iniziali'][i]; d[k][1]+=1; d[k][0]+=x['vincitore']==i
    return {k:[100*w/n,98/math.sqrt(n),n] for k,(w,n) in d.items() if n>=50}
if __name__=='__main__':
    out={}
    for nome in sys.argv[2:]:
        f=S+nome+'.jsonl.gz'; P=carica(f); F,I=forze(P); o=dict(partite=len(P),forze=F,incroci=I,misure=aggrega([p['misure'] for p in P]),iniziali=iniziali(P))
        if os.path.exists(f+'.pkl'):
            R,man,gio=pickle.load(open(f+'.pkl','rb')); V=pickle.load(open(f+'.val','rb')); c=collections.defaultdict(list); ini=collections.defaultdict(list)
            for g in GRUPPI:
                for v in R[g][0]: c[v.nome].append((g,v.punti,v.margine,V[g][v.nome]))
                for v in R[g][1]: ini[v.nome].append((g,v.punti,v.margine))
            o['carte']={n:x for n,x in c.items()}; o['iniz']={n:x for n,x in ini.items()}; o['uso']={n:100*gio[n]/man[n] for n in man if man[n]>=30}
        out[nome]=o; print(nome,{g:round(x[0],1) for g,x in F.items()},flush=True)
    json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False)
