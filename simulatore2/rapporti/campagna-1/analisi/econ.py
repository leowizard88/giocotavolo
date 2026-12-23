import sys, collections, statistics
sys.path[:0]=['.','tests']
from multiprocessing import Pool
from aiuti import CARTE
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.mazzi import mazzo_starter, STARTER_DECKS
from paesaggio.esperimenti.partita import gioca_partita
from paesaggio.ia.rapida import IARapida
E=list(STARTER_DECKS)
def una(args):
    i,a,b=args
    mazzi=(mazzo_starter(E[a]),mazzo_starter(E[b])) if i%2==0 else (mazzo_starter(E[b]),mazzo_starter(E[a]))
    seat={E[a]:0 if i%2==0 else 1, E[b]:1 if i%2==0 else 0}
    dati={0:{},1:{}}; cont=[0,0]
    def chk(p):
        if p.fase=="principale" and p.ultimi_eventi and p.ultimi_eventi[-1]=="inizio_fase":
            g=p.giocatore_di_turno; k=p.turno
            if k not in dati[g]:
                gio=p.giocatori[g]
                inc=sum(sum(ln.terreno.carta.produzione.values()) for ln in gio.lane if ln.terreno)
                nter=sum(1 for ln in gio.lane if ln.terreno)
                dati[g][k]=(inc,nter,len(gio.mano),sum(1 for c in p.creature(g)))
    e=gioca_partita(FormatoPartita(),CARTE,mazzi,5000+i,ia=IARapida,controlla=chk)
    return a,b,i%2,e.vincitore,e.turni,dati
if __name__=="__main__":
    n=int(sys.argv[1])
    lav=[(i,a,b) for a in range(6) for b in range(6) if a!=b for i in range(n)]
    with Pool(4) as p: r=p.map(una,lav,chunksize=8)
    # per starter: reddito e creature al k-esimo turno del giocatore
    acc={e:collections.defaultdict(list) for e in E}; vit={e:[0,0] for e in E}; tw={e:[] for e in E}
    for a,b,par,vinc,turni,dati in r:
        seat_a = 0 if par==0 else 1
        for e,seat in ((E[a],seat_a),(E[b],1-seat_a)):
            for idx,(k,(inc,nt,mano,cr)) in enumerate(sorted(dati[seat].items())):
                acc[e][idx+1].append((inc,nt,mano,cr))
            if vinc is not None:
                vit[e][1]+=1
                if vinc==seat: vit[e][0]+=1; tw[e].append(turni)
    print("starter | vittorie | turno medio vittoria | reddito di mana al 2o,3o,4o,5o turno proprio | terreni | creature in campo al 3o e 5o turno")
    for e in E:
        row=lambda i,j: statistics.mean(x[j] for x in acc[e][i]) if acc[e][i] else 0
        print(f"{e:10s} {100*vit[e][0]/vit[e][1]:.0f}% | t.vitt {statistics.mean(tw[e]):.1f} | reddito "+" ".join(f"{row(i,0):.1f}" for i in (2,3,4,5))+f" | terreni "+" ".join(f"{row(i,1):.1f}" for i in (2,3,4,5))+f" | creature t3 {row(3,3):.1f} t5 {row(5,3):.1f} | mano t3 {row(3,2):.1f}")
