#!/usr/bin/env python3
"""Validazione bilanciamento Mente: matchup principali, semi freschi."""
import json, simulatore as S
MATCHUPS=[("mente","botanico"),("mente","luce"),("mente","meccanico"),
 ("mente-aggro","mente-controllo"),("mente-aggro","botanico-aggro"),
 ("mente","botanico-aggro"),("mente","botanico-controllo"),
 ("mente-controllo","botanico-controllo")]
if __name__=="__main__":
    out={"partite_per_matchup":2000,"seme":2026122100,"matchup":[]}
    for i,(a,b) in enumerate(MATCHUPS):
        r=S.run(2000,2026122100+i*10000,deck_a=a,deck_b=b,swap_seats=True,paired_seeds=True,workers=4)
        w=r["vittorie_per_mazzo"].get(a,0)
        row={"mazzo_a":a,"mazzo_b":b,"vittorie_a":w,"a_su_100":round(100*w/2000),
             "timeout":r["timeout"],"turni_mediana":r["turni_mediana"],
             "primo_su_100":round(r["primo_vince_su_100"])}
        out["matchup"].append(row);print(a,"vs",b,row["a_su_100"],"/100 timeout",r["timeout"],"mediana",r["turni_mediana"],flush=True)
    json.dump(out,open("bilanciamento-mente-validazione.json","w"),indent=1,ensure_ascii=False)
