# correlazione fra valori di due campagne sulle stesse carte e movimenti medi per elemento
import pickle,sys,statistics as st,json
S='/tmp/claude-0/s/475558273037/scratchpad/'
a,b=[pickle.load(open(S+n+'.jsonl.gz.val','rb')) for n in sys.argv[1:3]]
P=json.load(open(S+'prop/r1.json'))['carte'] if len(sys.argv)>3 else {}
for g in a:
    k=[x for x in a[g] if x in b[g]]; x=[a[g][n] for n in k]; y=[b[g][n] for n in k]
    fermi=[n for n in k if n not in P]
    r=st.correlation(x,y); rf=st.correlation([a[g][n] for n in fermi],[b[g][n] for n in fermi])
    d=[b[g][n]-a[g][n] for n in fermi]
    print(g,'n',len(k),'r',round(r,2),'r fermi',round(rf,2),'sd a',round(st.pstdev(x),2),'sd b',round(st.pstdev(y),2),'sd diff fermi',round(st.pstdev(d),2))
