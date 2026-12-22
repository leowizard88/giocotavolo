# iniziali.py FILE... : vittorie per elemento e Terreno iniziale (escluse le partite fra lo stesso elemento)
import gzip,json,collections,sys,math
S='/tmp/claude-0/s/475558273037/scratchpad/'
for f in sys.argv[1:]:
    d=collections.defaultdict(lambda:[0,0])
    for r in gzip.open(S+f,'rt'):
        x=json.loads(r)
        if x['gruppi'][0]==x['gruppi'][1]: continue
        for i in (0,1):
            k=(x['gruppi'][i],x['iniziali'][i]); d[k][1]+=1; d[k][0]+=0.5 if x['vincitore'] is None else (x['vincitore']==i)
    print('==',f)
    for (g,t),(w,m) in sorted(d.items(),key=lambda y:(y[0][0],-y[1][1])):
        if m>=60: print(f"  {g:10s} {t[:28]:28s} {m:5d}  {100*w/m:5.1f}% ±{98/math.sqrt(m):.1f}")
