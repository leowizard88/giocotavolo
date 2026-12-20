#!/usr/bin/env python3
"""Matchup 16 carte nuove Leonardo 2026-12-20 sera: mazzi aggiornati
Sangue/Luce/Mente/Meccanico/Botanico contro il riferimento (mazzo
Botanico aggiornato, nome botanico-bis per distinguerlo nel mirror),
2000 partite ciascuno, posti scambiati, semi accoppiati (base 20261221).
Grafici 28/29/30 in grafici-combinazioni/."""
import json, os
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from simulatore import run

MATCHUPS=[("sangue","botanico-bis"),("luce","botanico-bis"),
          ("mente","botanico-bis"),("meccanico","botanico-bis"),
          ("botanico","botanico-bis")]
NUOVE=["Severance","Amuleto spinato","Statua di sangue","Villa Morte",
 "Castello soffrire","Prigioni di Saegan","Fumatore incallito","Necropoli",
 "Rubino dell'immortalità","Paladino di Combrance","Urlatore onesto",
 "Cataclisma divino","Tempesta mentale","Terremoto meccanico",
 "Valanga di sangue","Ritorno all'humus"]
COLORI={"sangue":"#8b1a1a","luce":"#c9a227","mente":"#555577",
        "meccanico":"#777777","botanico":"#2e6b30"}

def main():
    import sys
    here=os.path.dirname(os.path.abspath(__file__))
    if "--solo-grafici" in sys.argv:
        out=json.load(open(os.path.join(
            here,"risultati-carte-nuove-sera-2000.json")))
        grafici(out); return
    out={}
    for a,b in MATCHUPS:
        r=run(2000,20261221,deck_a=a,deck_b=b,swap_seats=True,
              paired_seeds=True,workers=4)
        out[f"{a} vs riferimento"]=r
        print(a,r["vittorie_per_mazzo"],"mediana",r["turni_mediana"],
              "timeout",r["timeout"],flush=True)
    with open(os.path.join(here,"risultati-carte-nuove-sera-2000.json"),"w") as f:
        json.dump(out,f,ensure_ascii=False,indent=1)
    grafici(out)

def grafici(out):
    d=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "grafici-combinazioni")
    os.makedirs(d,exist_ok=True)
    # 28: matchup contro riferimento
    labels=[]; vals=[]; cols=[]
    for a,_ in MATCHUPS:
        r=out[f"{a} vs riferimento"]
        labels.append(f"{a} vs riferimento Botanico")
        vals.append(round(100*r["vittorie_per_mazzo"].get(a,0)/2000))
        cols.append(COLORI[a])
    fig,ax=plt.subplots(figsize=(10,5))
    ax.barh(labels[::-1],vals[::-1],color=cols[::-1])
    ax.axvline(50,color="black",linewidth=1)
    for i,v in enumerate(vals[::-1]): ax.text(v+1,i,str(v),va="center")
    ax.set_xlim(0,100)
    ax.set_xlabel("Vittorie su 100 (2000 partite, posti scambiati)")
    ax.set_title("Carte nuove 2026-12-20 sera — matchup vs riferimento")
    fig.tight_layout()
    fig.savefig(os.path.join(d,"28-matchup-carte-nuove-sera.png"),dpi=150)
    plt.close(fig)
    # 29: giocate carte nuove (somma 5 matchup, entrambi i lati)
    played=Counter()
    for r in out.values(): played.update(dict(r["giocate_totali"]))
    items=sorted(((c,played.get(c,0)) for c in NUOVE),key=lambda x:x[1])
    fig,ax=plt.subplots(figsize=(10,8))
    ax.barh([c for c,_ in items],[n for _,n in items],color="#555577")
    for i,(_,n) in enumerate(items): ax.text(n+40,i,str(n),va="center")
    ax.set_xlabel("Volte giocata nei 5 matchup (10000 partite, entrambi i lati)")
    ax.set_title("Carte nuove 2026-12-20 sera — giocate")
    fig.tight_layout()
    fig.savefig(os.path.join(d,"29-giocate-carte-nuove-sera.png"),dpi=150)
    plt.close(fig)
    # 30: vittorie su 100 quando giocata (aggregato pesato, min 30 partite)
    games=Counter(); wins=Counter()
    for r in out.values():
        for e in r["carta_vittorie_quando_giocata"]:
            if e["carta"] in NUOVE:
                games[e["carta"]]+=e["partite_giocata"]
                wins[e["carta"]]+=e["partite_giocata"]*e["vittorie_su_100"]/100
    items=[(c,round(100*wins[c]/games[c]),games[c]) for c in NUOVE
           if games[c]>=30]
    items.sort(key=lambda x:x[1])
    fig,ax=plt.subplots(figsize=(10,8))
    ax.barh([f"{c} ({g} partite)" for c,_,g in items],
            [v for _,v,_ in items],color="#8b1a1a")
    ax.axvline(50,color="black",linewidth=1)
    for i,(_,v,_) in enumerate(items): ax.text(v+1,i,str(v),va="center")
    ax.set_xlim(0,100)
    ax.set_xlabel("Vittorie su 100 quando giocata (correlazione, non causa)")
    ax.set_title("Carte nuove 2026-12-20 sera — vittorie quando giocata")
    fig.tight_layout()
    fig.savefig(os.path.join(d,"30-vittorie-carte-nuove-sera.png"),dpi=150)
    plt.close(fig)

if __name__=="__main__":
    main()
