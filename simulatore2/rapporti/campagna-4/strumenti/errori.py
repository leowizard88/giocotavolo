"""errori.py: valore di ogni carta (punti di vittoria per copia, media delle carte = 0) con il margine al 95% e quante liste la contengono,
da tutte le partite di `dati`. Senza la correzione verso la media di valmisti.py: serve per i numeri da pubblicare. Da lanciare in simulatore2."""
import sys,os,re,json
src=open('rapporti/campagna-3/strumenti/valmisti.py').read().split("mis=[r for r in R")[0]
D='rapporti/campagna-4/dati/'; sys.argv=['x','/dev/null','-']+[D+f+'.jsonl.gz' for f in ('due-a','uno-a','uno-b','due-b')]; exec(src)
g=stima(R,np.array([r[4]+opp[r[3]] for r in R])); k=collections.Counter(); 
for r in R:
    for n in r[1]: k[n]+=1
O={n:[round(v,2),round(1.96*a**.5,2),k[n]] for n,(v,a) in g.items()}; json.dump(O,open(D+'valori-tutte.json','w'),ensure_ascii=False,indent=0)
N=json.load(open('rapporti/campagna-4/strumenti/carte-nuove.json')); l=sorted(O.items(),key=lambda x:-x[1][0]); pos={n:i+1 for i,(n,_) in enumerate(l)}; print(len(l))
for n in sorted(N,key=lambda n:-O[n][0]): print(pos[n],n,O[n])
print([ (n,*v) for n,v in l[:14]])
