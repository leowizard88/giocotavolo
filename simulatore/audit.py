#!/usr/bin/env python3
"""Audit/controlli/griglia del simulatore. Semi freschi (mai usati nel tuning
precedente, che usava seme 1..10000): base 100000. Uso:
  python3 audit.py controlli   # test sbilanciamento obbligatori + ablazioni
  python3 audit.py griglia     # matchup principali 2000/cella + varianti
Scrive audit-controlli.json / griglia-audit.json (sovrascrive: salvare prima
una copia se serve il confronto prima/dopo bilanciamento)."""
import json, sys
from collections import Counter
from simulatore import run, DECKS

SEED = 100000
W = 4

def compact(r, chiave_a):
    eff = dict(r["effetti"])
    out = {"partite": r["partite"], "vittorie_per_mazzo": r["vittorie_per_mazzo"],
           "primo_su_100": r["primo_vince_su_100"], "ic95_primo": r["intervallo_confidenza_95_su_100"],
           "mediana_turni": r["turni_mediana"], "timeout": r["timeout"],
           "da_primo": r["vittorie_mazzo_da_primo"], "da_secondo": r["vittorie_mazzo_da_secondo"],
           "attacchi_dichiarati": eff.get("attacchi_dichiarati", 0),
           "attacchi_rifiutati_scambio": eff.get("attacchi_rifiutati_scambio", 0),
           "fossa_aberrante": eff.get("fossa_aberrante", 0),
           "max_conoscenza_media": r["max_conoscenza_media"],
           "max_conoscenza_p90": r["max_conoscenza_p90"],
           "max_conoscenza_massimo": r["max_conoscenza_massimo"]}
    if chiave_a and f"{chiave_a}_vince_su_100" in r:
        out[f"{chiave_a}_su_100"] = r[f"{chiave_a}_vince_su_100"]
        out[f"ic95_{chiave_a}"] = r[f"intervallo_95_{chiave_a}"]
    return out

def controlli():
    cells = {}
    def cell(nome, **kw):
        a = kw.pop("deck_a", "botanico"); b = kw.pop("deck_b", "botanico-bis")
        n = kw.pop("n", 2000)
        r = run(n, SEED, deck_a=a, deck_b=b, workers=W, **kw)
        cells[nome] = compact(r, a if a != b else None)
        print(nome, cells[nome]["vittorie_per_mazzo"], "primo%", cells[nome]["primo_su_100"],
              "med", cells[nome]["mediana_turni"], flush=True)
    # 1) mazzo forte vs debole intenzionale (posti scambiati, semi accoppiati)
    cell("forte_vs_debole", deck_a="controllo-forte", deck_b="controllo-debole",
         swap_seats=True, paired_seeds=True)
    cell("debole_vs_botanico", deck_a="controllo-debole", deck_b="botanico",
         swap_seats=True, paired_seeds=True)
    cell("forte_vs_botanico", deck_a="controllo-forte", deck_b="botanico",
         swap_seats=True, paired_seeds=True)
    # 2) asimmetrie pure su mirror identico (l'asimmetria segue il mazzo A)
    cell("vita_22_vs_10", life_a=22, life_b=10, swap_seats=True, paired_seeds=True)
    cell("vita_22_vs_16", life_a=22, life_b=16, swap_seats=True, paired_seeds=True)
    cell("mano_5_vs_3", hand_a=5, hand_b=3, swap_seats=True, paired_seeds=True)
    cell("mano_6_vs_5", hand_a=6, hand_b=5, swap_seats=True, paired_seeds=True)
    # 3) abilita' IA: stessa lista, IA forte vs IA debole
    cell("ia_forte_vs_debole", ia_a="forte", ia_b="debole",
         swap_seats=True, paired_seeds=True)
    # 4) mirror baseline semi freschi + ablazioni compensazioni (primo %)
    cell("mirror_base", deck_b="botanico", n=10000)
    cell("mirror_senza_extra_secondo", deck_b="botanico", secondo_extra=False)
    cell("mirror_primo_non_pesca", deck_b="botanico", first_draws=False)
    cell("mirror_nessuna_compensazione", deck_b="botanico",
         secondo_extra=False, first_draws=False)
    cell("mirror_senza_terreno_garantito", deck_b="botanico", terreno_garantito=False)
    # 5) ablazione counter gratis (pool istantaneo) su Mente
    cell("mente_vs_botanico_counter_gratis", deck_a="mente", deck_b="botanico",
         swap_seats=True, paired_seeds=True)
    cell("mente_vs_botanico_senza_counter_gratis", deck_a="mente", deck_b="botanico",
         swap_seats=True, paired_seeds=True, counter_gratis=False)
    # sovrapposizione mazzi proxy (copie condivise su 30)
    overlap = {}
    names = ["botanico", "luce", "meccanico", "mente"]
    for i, x in enumerate(names):
        for y in names[i+1:]:
            cx, cy = Counter(DECKS[x]["carte"]), Counter(DECKS[y]["carte"])
            overlap[f"{x}-{y}"] = sum((cx & cy).values())
    out = {"seme_base": SEED, "celle": cells, "copie_condivise_su_30": overlap}
    json.dump(out, open("audit-controlli.json", "w"), indent=2, ensure_ascii=False)
    print("overlap", overlap)

def griglia():
    decks = ["botanico", "mente", "luce", "meccanico",
             "botanico-aggro", "botanico-controllo", "mente-aggro", "mente-controllo",
             "luce-aggro", "luce-controllo", "meccanico-aggro", "meccanico-controllo"]
    main = ["botanico", "mente", "luce", "meccanico"]
    cells = {}
    pairs = [(a, b) for i, a in enumerate(main) for b in main[i+1:]]
    # varianti contro i 4 mazzi principali e contro la variante sorella
    for v in decks[4:]:
        for b in main:
            if not v.startswith(b):
                pairs.append((v, b))
    pairs += [("botanico-aggro", "botanico-controllo"), ("mente-aggro", "mente-controllo"),
              ("luce-aggro", "luce-controllo"), ("meccanico-aggro", "meccanico-controllo"),
              ("botanico-aggro", "botanico"), ("botanico-controllo", "botanico"),
              ("mente-aggro", "mente"), ("mente-controllo", "mente"),
              ("luce-aggro", "luce"), ("luce-controllo", "luce"),
              ("meccanico-aggro", "meccanico"), ("meccanico-controllo", "meccanico")]
    seen = set(); uniq = []
    for a, b in pairs:
        k = tuple(sorted((a, b)))
        if k not in seen:
            seen.add(k); uniq.append((a, b))
    card_agg = {}
    for a, b in uniq:
        r = run(2000, SEED, deck_a=a, deck_b=b, swap_seats=True,
                paired_seeds=True, workers=W, controlli=False)
        cells[f"{a}_vs_{b}"] = compact(r, a)
        for d in r["carta_vittorie_quando_giocata"]:
            k = (d["mazzo"], d["carta"])
            g, w = card_agg.get(k, (0, 0))
            card_agg[k] = (g + d["partite_giocata"],
                           w + round(d["partite_giocata"] * d["vittorie_su_100"] / 100))
        print(a, "vs", b, cells[f"{a}_vs_{b}"]["vittorie_per_mazzo"],
              "med", r["turni_mediana"], "fossa", dict(r["effetti"]).get("fossa_aberrante", 0),
              flush=True)
    # valori vita/mazzo/mano: mirror botanico, 2000/cella
    valori = {}
    for vita in (18, 20, 22, 24, 26):
        r = run(2000, SEED, life=vita, workers=W, controlli=False)
        valori[f"vita{vita}"] = compact(r, None)
    for mazzo in (26, 28, 30, 32, 36):
        r = run(2000, SEED, deck_size=mazzo, workers=W, controlli=False)
        valori[f"mazzo{mazzo}"] = compact(r, None)
    for mano in (4, 5, 6, 7):
        r = run(2000, SEED, hand_size=mano, workers=W, controlli=False)
        valori[f"mano{mano}"] = compact(r, None)
    for k, v in valori.items():
        print(k, "primo%", v["primo_su_100"], "med", v["mediana_turni"], flush=True)
    carte = [{"mazzo": m, "carta": c, "partite_giocata": g,
              "vittorie_su_100": round(100 * w / g, 1)}
             for (m, c), (g, w) in card_agg.items() if g >= 200]
    carte.sort(key=lambda d: -d["vittorie_su_100"])
    out = {"seme_base": SEED, "partite_per_cella": 2000, "matchup": cells,
           "valori_mirror_botanico": valori, "carta_vittorie_quando_giocata": carte}
    json.dump(out, open("griglia-audit.json", "w"), indent=2, ensure_ascii=False)
    print("carte top", carte[:10]); print("carte bottom", carte[-10:])

if __name__ == "__main__":
    {"controlli": controlli, "griglia": griglia}[sys.argv[1]]()
