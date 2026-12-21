import sys, dataclasses, json, math
sys.path[:0]=['.','tests']
from aiuti import CARTE
from paesaggio.carte.registro import carta as reg, EffettiCarta
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.esegui import Compito, esegui
from paesaggio.esperimenti.misure import margine95, aggrega
from paesaggio.ia.rapida import IARapida

POOL=dict(CARTE)
def crea(nome, **kw):
    base=CARTE["Maiale"] if kw.get("tipo","Creatura")=="Creatura" else CARTE["Praterie"]
    c=dataclasses.replace(base, nome=nome, testo="", alias=(), **kw)
    POOL[nome]=c
    reg(nome)(lambda: EffettiCarta())
    return c

def deck(tag, terreni, prod, curva, molt=1.0, mano_cost=None):
    """terreni: numero; prod: produzione per terreno (float: alterna floor/ceil); curva: lista dei costi delle 30-terreni creature."""
    nomi=[]; 
    for i in range(terreni):
        p=int(prod)+(1 if (i+1)<=round((prod-int(prod))*terreni) else 0)
        n=f"T{tag}{i}p{p}"
        if n not in POOL: crea(n, tipo="Terreno", produzione={"Generico":p}, costo={}, slot=2, attacco=0, vita=0)
        nomi.append(n)
    for i,c in enumerate(curva):
        tot=max(2,round(2*molt*c)); a=(tot+1)//2; v=tot//2
        n=f"V{tag}{i}c{c}a{a}v{v}"
        if n not in POOL: crea(n, tipo="Creatura", costo={"Generico":c}, attacco=a, vita=v, slot=0)
        nomi.append(n)
    return nomi, nomi[0]

CURVA=[1]*3+[2]*6+[3]*6+[4]*5+[3]*1   # 21 creature? completata sotto
def curva_per(nc, media):
    base=[1]*3+[2]*6+[3]*6+[4]*5+[5]*3   # 23, media ~2.9
    out=base[:]
    while len(out)<nc: out.append(2)
    return out[:nc]
RIF=lambda: deck("R", 7, 2, curva_per(23, 0))
def partite(a, b, n, formato=None):
    f=formato or FormatoPartita()
    comp=[Compito(f,(a,b) if k%2==0 else (b,a),500+k,IARapida,carte=POOL,etichetta=k%2) for k in range(n)]
    es=esegui(comp,4)
    va=sum(1 for e in es if e.vincitore==e.etichetta); dec=sum(1 for e in es if e.vincitore is not None)
    m=aggrega([e.misure for e in es])
    return 100*va/dec, margine95(va,dec), m

if __name__=="__main__":
    N=int(sys.argv[1]); out={}
    r=partite(RIF(),RIF(),N); out["speculare"]=(r[0],r[1],r[2]); m=r[2]
    print("SPECULARE vaniglia (7 terreni x2 mana, 23 creature c/c):", {k:(round(v,1) if isinstance(v,float) else v) for k,v in m.items() if k!='fine'}, flush=True)
    def run(nome, a):
        r=partite(a,RIF(),N); out[nome]=(r[0],r[1]); print(f"{nome}: {r[0]:.1f}% (±{r[1]:.1f})  durata {r[2]['durata_mediana']} vuoto {r[2]['turni_a_vuoto_pct']:.1f}% mana {r[2]['mana_rovinato_pct']:.1f}%", flush=True)
    for t in (4,5,6,8,9): run(f"terreni={t} (resto creature, prod 2)", deck("A",t,2,curva_per(30-t,0)))
    for p in (1,1.5,2.5,3): run(f"produzione per terreno={p} (7 terreni)", deck("B",7,p,curva_per(23,0)))
    for m_ in (0.7,0.85,1.15,1.3): run(f"statistiche x{m_}", deck("C",7,2,curva_per(23,0),molt=m_))
    bassa=[1]*6+[2]*9+[3]*6+[4]*2; alta=[2]*2+[3]*5+[4]*8+[5]*5+[6]*3
    run("curva bassa (media %.1f)"%(sum(bassa)/23), deck("D",7,2,bassa))
    run("curva alta (media %.1f)"%(sum(alta)/23), deck("E",7,2,alta))
    json.dump({k:v[:2] if len(v)>2 else v for k,v in out.items() if k!="speculare"}, open("/tmp/claude-0/s/475558273037/scratchpad/sens.json","w"))
