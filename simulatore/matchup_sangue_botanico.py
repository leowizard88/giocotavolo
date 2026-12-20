#!/usr/bin/env python3
"""Matchup carte Sangue/Botanico 2026-12-20: 2000 partite ciascuno,
posti scambiati, semi accoppiati (base 20261220). Grafici 14/15."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from simulatore import run

MATCHUPS=[("sangue","botanico"),("sangue","mente"),("sangue","luce"),
          ("sangue","meccanico"),("botanico","mente"),("botanico","luce"),
          ("botanico","meccanico")]
# Fiume di sangue escluso: terreno iniziale, non contato come giocata
NUOVE=["Caveau sinistro","Pianura lancinante",
 "Festa delle baccanti","Landa Laida","Sacrificio del sangue","Muro di carne",
 "Vortice del terrore","Rianimare","Zombo","Emomagia","Emorragia","Pira di Zusan",
 "Paura","Campi di fango","Necrosi","Boschi di sempricerna","Clessidra vegetale",
 "Crescita disumana","Pietra di Shekara","Spinomostro","Fontana della beatitudine",
 "Taglio viperico","Blob di liane","Fantasma silvestre"]

def main():
    import sys
    if "--solo-grafici" in sys.argv:
        out=json.load(open(os.path.join(os.path.dirname(__file__),
                          "risultati-sangue-botanico-2000.json")))
        grafici(out); return
    out={}
    for a,b in MATCHUPS:
        r=run(2000,20261220,deck_a=a,deck_b=b,swap_seats=True,
              paired_seeds=True,workers=2)
        out[f"{a} vs {b}"]=r
        print(a,b,r["vittorie_per_mazzo"],"mediana",r["turni_mediana"],
              "timeout",r["timeout"],flush=True)
    with open(os.path.join(os.path.dirname(__file__),
              "risultati-sangue-botanico-2000.json"),"w") as f:
        json.dump(out,f,ensure_ascii=False,indent=1)
    grafici(out)

def grafici(out):
    # Grafico 14: matchup
    labels=[]; vals=[]
    for a,b in MATCHUPS:
        r=out[f"{a} vs {b}"]
        labels.append(f"{a} vs {b}"+(" (proxy)" if b in ("luce","meccanico") else ""))
        vals.append(round(100*r["vittorie_per_mazzo"].get(a,0)/2000))
    fig,ax=plt.subplots(figsize=(10,5))
    ax.barh(labels[::-1],vals[::-1],color=["#8b1a1a" if l.startswith("sangue") else "#2e6b30" for l in labels[::-1]])
    ax.axvline(50,color="black",linewidth=1)
    for i,v in enumerate(vals[::-1]): ax.text(v+1,i,str(v),va="center")
    ax.set_xlim(0,100); ax.set_xlabel("Vittorie primo mazzo su 100 (2000 partite, posti scambiati)")
    ax.set_title("Carte Sangue/Botanico 2026-12-20 — matchup")
    fig.tight_layout()
    d=os.path.join(os.path.dirname(__file__),"grafici-combinazioni")
    os.makedirs(d,exist_ok=True)
    fig.savefig(os.path.join(d,"14-matchup-sangue-botanico.png"),dpi=150)
    plt.close(fig)
    # Grafico 15: giocate carte nuove (somma 7 matchup)
    from collections import Counter
    played=Counter()
    for r in out.values(): played.update(dict(r["giocate_totali"]))
    items=[(c,played.get(c,0)) for c in NUOVE]
    items.sort(key=lambda x:x[1])
    fig,ax=plt.subplots(figsize=(10,8))
    ax.barh([c for c,_ in items],[n for _,n in items],color="#555577")
    for i,(_,n) in enumerate(items): ax.text(n+30,i,str(n),va="center")
    ax.set_xlabel("Volte giocata nei 7 matchup (14000 partite)")
    ax.set_title("Carte nuove Sangue/Botanico — giocate")
    fig.tight_layout()
    fig.savefig(os.path.join(d,"15-giocate-sangue-botanico.png"),dpi=150)
    plt.close(fig)

if __name__=="__main__":
    main()
