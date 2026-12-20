#!/usr/bin/env python3
"""Attribuzione squilibri: applica UNA modifica alla volta (monkeypatch CARDS
in questo processo, niente cambi permanenti) e misura mente-aggro /
botanico-aggro contro il campo. Serve a decidere le proposte di bilanciamento
con dati, carta per carta."""
import json, sys
import simulatore as S

def patch(name, prod=None, slot=None, cost=None, atk=None, hp=None):
    t = list(S.CARDS[name])
    if cost is not None: t[1] = cost
    if atk is not None: t[2] = atk
    if hp is not None: t[3] = hp
    if prod is not None: t[4] = prod
    if slot is not None: t[5] = slot
    S.CARDS[name] = tuple(t)

def measure(deck, n=600, seed=500000):
    tot_w = tot = 0; det = {}
    for opp in ("botanico", "luce", "meccanico"):
        r = S.run(n, seed, deck_a=deck, deck_b=opp, swap_seats=True,
                  paired_seeds=True, workers=4, controlli=False)
        w = r["vittorie_per_mazzo"].get(deck, 0)
        det[opp] = round(100*w/n, 1); tot_w += w; tot += n
    return round(100*tot_w/tot, 1), det

SCENARI = {
 "base": lambda: None,
 "viadotto_slot2": lambda: patch("Viadotto qualunque", slot=2),
 "lago_3mana": lambda: patch("Lago di ghiacciavite", prod={"Mente": 3}),
 "lago_2mana": lambda: patch("Lago di ghiacciavite", prod={"Mente": 2}),
 "citta_1mana": lambda: patch("Città del risentimento", prod={"Mente": 1}),
 "cava_1mana": lambda: patch("Cava di cristalloidi", prod={"Mente": 1}),
 "neroinina_2mana": lambda: patch("Neroinina di Gulliver", prod={"Mente": 2}),
 "terreni_mente_budget": lambda: (patch("Viadotto qualunque", slot=2),
    patch("Lago di ghiacciavite", prod={"Mente": 3}),
    patch("Città del risentimento", prod={"Mente": 1}),
    patch("Cava di cristalloidi", prod={"Mente": 1}),
    patch("Neroinina di Gulliver", prod={"Mente": 2})),
 "golem_3_4": lambda: patch("Golem schizofrenico", hp=4),
 "golem_costo5": lambda: patch("Golem schizofrenico", cost={"Mente": 3, "Generico": 2}),
 "torturatore_4_3": lambda: patch("Torturatore di Valdiria", atk=4),
 "torturatore_costo5": lambda: patch("Torturatore di Valdiria", cost={"Mente": 5}),
 "drago_3_2": lambda: patch("Drago marino", atk=3),
 "studioso_costo2": lambda: patch("Studioso generico", cost={"Mente": 1, "Generico": 1}),
 "sentinella_costo2": lambda: patch("Sentinella metaforica", cost={"Mente": 2}),
 "inciampare_costo4": lambda: patch("Inciampare", cost={"Mente": 2, "Generico": 2}),
 "bomba_costo3": lambda: patch("Bomba mentale", cost={"Mente": 3}),
 "creature_mente_nerf": lambda: (patch("Golem schizofrenico", hp=4),
    patch("Torturatore di Valdiria", atk=4), patch("Drago marino", atk=3)),
 "pacchetto_mente": lambda: (patch("Viadotto qualunque", slot=2),
    patch("Lago di ghiacciavite", prod={"Mente": 3}),
    patch("Città del risentimento", prod={"Mente": 1}),
    patch("Golem schizofrenico", hp=4),
    patch("Torturatore di Valdiria", atk=4)),
}

if __name__ == "__main__":
    deck = sys.argv[1] if len(sys.argv) > 1 else "mente-aggro"
    names = sys.argv[2].split(",") if len(sys.argv) > 2 else list(SCENARI)
    out = {}
    orig = dict(S.CARDS)
    for name in names:
        S.CARDS.clear(); S.CARDS.update(orig)
        SCENARI[name]()
        score, det = measure(deck)
        out[name] = {"su_100_campo": score, "dettaglio": det}
        print(deck, name, score, det, flush=True)
    json.dump(out, open(f"ablazioni-{deck}.json", "w"), indent=2, ensure_ascii=False)
