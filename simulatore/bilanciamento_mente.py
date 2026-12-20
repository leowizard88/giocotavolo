#!/usr/bin/env python3
"""Ablazioni piano bilanciamento Mente 2026-12-20.
Ogni scenario: mente vs botanico, posti scambiati, semi accoppiati.
Uso: python3 bilanciamento_mente.py [partite] [seme]
Scrive bilanciamento-mente-ablazioni.json
"""
import json, sys
import simulatore as S

OLD_BAL = dict(anziano_cap_turno=0, stregone_cap_turno=0, fantasma_cap=0,
               bisturi_sconto=2, bisturi_cumulabile=1,
               multa_mantenimento_vita=0, endo_paga_alla_pesca=0)
OLD_COSTS = {"Pietra di Howller": {"Mente": 1},
             "Legge imparziale": {"Generico": 4},
             "Manipolazione": {"Mente": 3},
             "Igiene mentale": {"Mente": 2},
             "Ansiolitico d'emergenza": {"Mente": 2},
             "Legge caldaica": {"Mente": 4, "Generico": 1},
             "Anziano": {"Mente": 1},
             "Stregone della solitudine": {"Mente": 2, "Generico": 1},
             "Fantasma della spazzatura": {"Mente": 2}}
OLD_BODY = {"Stregone della solitudine": (2, 2),
            "Fantasma della spazzatura": (2, 1)}
BASE_BAL = dict(S.BAL)
BASE_COSTS = {n: dict(S.CARDS[n][1]) for n in OLD_COSTS}
BASE_BODY = {n: (S.CARDS[n][2], S.CARDS[n][3]) for n in OLD_BODY}

def set_cost(name, cost):
    c = list(S.CARDS[name]); c[1] = dict(cost); S.CARDS[name] = tuple(c)
def set_body(name, atk, hp):
    c = list(S.CARDS[name]); c[2] = atk; c[3] = hp; S.CARDS[name] = tuple(c)
def reset_old():
    S.BAL.update(OLD_BAL)
    for n, c in OLD_COSTS.items(): set_cost(n, c)
    for n, (a, h) in OLD_BODY.items(): set_body(n, a, h)

# leve: nome -> funzione che applica SOLO quella leva sopra il vecchio
LEVERS = {
 "anziano_tetto": lambda: S.BAL.update(anziano_cap_turno=1),
 "stregone_tetto": lambda: S.BAL.update(stregone_cap_turno=1),
 "fantasma_tetto3": lambda: S.BAL.update(fantasma_cap=3),
 "pietra_costo": lambda: set_cost("Pietra di Howller", {"Mente":1,"Generico":1}),
 "bisturi_sconto1": lambda: S.BAL.update(bisturi_sconto=1, bisturi_cumulabile=0),
 "multa_mantenimento": lambda: S.BAL.update(multa_mantenimento_vita=1),
 "legge_costo": lambda: set_cost("Legge imparziale", {"Mente":2,"Generico":3}),
 "endo_alla_pesca": lambda: S.BAL.update(endo_paga_alla_pesca=1),
 "manipolazione_costo": lambda: set_cost("Manipolazione", {"Mente":3,"Generico":1}),
 "igiene_costo": lambda: set_cost("Igiene mentale", {"Mente":2,"Generico":1}),
 "ansiolitico_costo": lambda: set_cost("Ansiolitico d'emergenza", {"Mente":2,"Generico":1}),
 "caldaica_costo": lambda: set_cost("Legge caldaica", {"Mente":5,"Generico":1}),
 "anziano_costo": lambda: set_cost("Anziano", {"Mente":1,"Generico":1}),
 "stregone_corpo21": lambda: set_body("Stregone della solitudine", 2, 1),
 "fantasma_corpo11": lambda: set_body("Fantasma della spazzatura", 1, 1),
 "pietra_2mente": lambda: set_cost("Pietra di Howller", {"Mente":2}),
}
FASI = [
 ("vecchio", []),
 ("fase1_motori_pesca", ["anziano_tetto","stregone_tetto"]),
 ("fase2_fantasma", ["anziano_tetto","stregone_tetto","fantasma_tetto3"]),
 ("fase3_reliquie_tasse_endo", ["anziano_tetto","stregone_tetto","fantasma_tetto3",
   "pietra_costo","bisturi_sconto1","multa_mantenimento","legge_costo","endo_alla_pesca"]),
 ("fase4_priorita_media", ["anziano_tetto","stregone_tetto","fantasma_tetto3",
   "pietra_costo","bisturi_sconto1","multa_mantenimento","legge_costo","endo_alla_pesca",
   "manipolazione_costo","igiene_costo","ansiolitico_costo","caldaica_costo"]),
 ("extra_anziano_costo", None),   # fase4 + anziano_costo
 ("extra_stregone_corpo", None),  # + stregone 2/1
 ("extra_fantasma_corpo", None),  # + fantasma 1/1
 ("extra_pietra_2mente", None),   # + pietra 2 Mente
]
_extra = list(FASI[4][1])
for i, lev in enumerate(["anziano_costo","stregone_corpo21","fantasma_corpo11","pietra_2mente"]):
    _extra = _extra + [lev]
    FASI[5+i] = (FASI[5+i][0], list(_extra))

def run_scenario(name, levers, n, seed):
    reset_old()
    for lev in levers: LEVERS[lev]()
    r = S.run(n, seed, deck_a="mente", deck_b="botanico",
              swap_seats=True, paired_seeds=True, workers=4)
    eff = dict(r["effetti"])
    out = {"scenario": name, "leve": levers, "partite": n,
           "mente_vittorie": r["vittorie_per_mazzo"].get("mente", 0),
           "mente_su_100": round(100*r["vittorie_per_mazzo"].get("mente",0)/n),
           "timeout": r["timeout"], "turni_mediana": r["turni_mediana"],
           "primo_su_100": round(r["primo_vince_su_100"]),
           "contatori": {k: eff.get(k,0) for k in
             ["anziano_osserva","fantasma_spazzatura","multa_vita","multa_pagata",
              "multa_mantenimento","endocanalizzatore","endocanalizzatore_debito",
              "pietra_howller","bisturi_sconto","legge_imparziale_tassa"]}}
    print(f"{name:32s} mente {out['mente_su_100']:3d}/100  timeout {r['timeout']}  "
          f"mediana {r['turni_mediana']}", flush=True)
    return out

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 2026122000
    results = {"partite_per_scenario": n, "seme": seed, "ablazioni_singole": [], "fasi": []}
    for lev in LEVERS:
        results["ablazioni_singole"].append(run_scenario("solo_"+lev, [lev], n, seed))
    for name, levers in FASI:
        results["fasi"].append(run_scenario(name, levers, n, seed))
    # ripristina stato finale del modulo
    S.BAL.update(BASE_BAL)
    for nm, c in BASE_COSTS.items(): set_cost(nm, c)
    for nm, (a, h) in BASE_BODY.items(): set_body(nm, a, h)
    with open("bilanciamento-mente-ablazioni.json", "w") as f:
        json.dump(results, f, indent=1, ensure_ascii=False)
    print("scritto bilanciamento-mente-ablazioni.json")
