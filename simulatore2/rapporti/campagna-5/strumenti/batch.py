import sys,json,time
D,OUT,S0,NB=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
sys.path.insert(0,D+'/simulatore2')
from paesaggio.esperimenti.casuali import compiti_casuali
from paesaggio.esperimenti.esegui import esegui
G=('Botanico','Mente','Sangue','Luce','Meccanico','Luce+Meccanico','Sangue+Luce','Sangue+Meccanico')
if __name__=='__main__':
    t=time.time(); f=open(OUT,'w')
    for b in range(NB):
        K=compiti_casuali(1000,S0+b,gruppi=G,minimo={2:8}); assert len(K[0].mazzi[0][0])==40
        for c,e in zip(K,esegui(K,2)):
            f.write(json.dumps({'gruppi':list(c.etichetta),'mazzi':[list(m[0]) for m in c.mazzi],'vincitore':e.vincitore,'primo':e.primo,'turni':e.turni,'conflitto':bool(e.conflitto),'mani':[sorted(set(m)) for m in e.dati_carte.get('mani',((),()))],'giocate':[sorted(set(m)) for m in e.dati_carte.get('giocate',((),()))]},ensure_ascii=False)+'\n')
        f.flush(); print(b,round(time.time()-t),'s',flush=True)
    print('FINE',flush=True)
