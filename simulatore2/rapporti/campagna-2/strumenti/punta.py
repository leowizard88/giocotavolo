"""punta.py NOME [PROPOSTA] : forza di un mazzo casuale e di punta per elemento, dai valori stimati"""
import sys,json,pickle,random,re,statistics as st
from paesaggio.esperimenti.casuali import *
from paesaggio.esperimenti.esegui import carte_predefinite
S='/tmp/claude-0/s/475558273037/scratchpad/'
def gruppi_di(f): 
    m=re.search(r"\{'Sangue.*?\}",open(f).readline()); return eval(m.group(0))
def somma(g,C,V,valori,n=400):
    out=[]
    for i in range(n):
        nomi,ini=mazzo_casuale(g,C,random.Random(f'{g}{i}'),valori=valori)
        out.append(sum(V.get(x,0) for x in nomi)+V.get('iniziale:'+ini,0))
    return st.mean(out)
if __name__=='__main__':
    n=sys.argv[1]; C=carte_predefinite()
    if len(sys.argv)>2:
        from paesaggio.esperimenti.proposta import applica_proposta
        C,_,_=applica_proposta(C,json.load(open(sys.argv[2])))
    V=pickle.load(open(S+n+'.jsonl.gz.val','rb')); W=gruppi_di(S+n+'.txt')
    r={}
    for g in GRUPPI:
        a=somma(g,C,V[g],None); b=somma(g,C,V[g],V[g]); r[g]=(a,b,W[g]-a+b)
    m=st.mean(x[2] for x in r.values())
    try: real=gruppi_di(S+n+'.comp.txt')
    except Exception: real={}
    for g in GRUPPI: print(f"{g:10s} casuale {W[g]:5.1f}  somma casuale {r[g][0]:+6.1f}  somma di punta {r[g][1]:+6.1f}  previsto {50+(r[g][2]-m)*0.5:5.1f} / {50+(r[g][2]-m):5.1f}  misurato {real.get(g)}")
