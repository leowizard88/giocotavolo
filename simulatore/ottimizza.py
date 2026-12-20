#!/usr/bin/env python3
"""Ricerca attiva combinazioni potenti: mazzi teoria per sinergia, screening
contro il campo (botanico/mente/luce/meccanico), hill-climbing a swap singoli
sui migliori, validazione su semi freschi mai usati in selezione.
  python3 ottimizza.py screen     # teoria, 400/matchup, seme 300000
  python3 ottimizza.py climb      # swap casuali sui top-2, 100/matchup
  python3 ottimizza.py validate   # top finali, 2000/matchup, seme 400000
"""
import json, random, sys
from collections import Counter
from simulatore import run, register_deck, DECKS, CARDS, ctype, identity, validate_deck, cextra

FIELD = ["botanico", "mente", "luce", "meccanico"]
MENTE_T = ["Città del risentimento", "Cava di cristalloidi", "Neroinina di Gulliver",
           "Lago di ghiacciavite", "Viadotto qualunque", "Sentiero dei miracoli",
           "Monti dei miracoli"]
BOT_T = ["Campo agricolo", "Praterie", "Campi giurati", "Serra di Yuva", "Mercato",
         "Foresta degli spiriti animali", "Promontorio Fatato"]
MEC_T = ["Yorkweather City", "Centrale di produzione R-13", "Big EB 7600",
         "Praterie", "Campo agricolo", "Foresta degli spiriti animali", "Campi giurati"]

THEORY = {
 "opt-mente-counter": ("Mente", "Città del risentimento", MENTE_T
   + ["Sala studi", "Biblioliblioteca"]
   + ["Studioso generico"]*3 + ["Sentinella metaforica"]*2 + ["Golem schizofrenico"]*2
   + ["Drago marino", "Torturatore di Valdiria"]
   + ["Obliterare"]*3 + ["Necronegoziare"]*3 + ["Inciampare"]*3
   + ["Decafantasia del prodotto mentale"]*2 + ["Periodo"]),
 "opt-mente-pesca": ("Mente", "Città del risentimento", MENTE_T
   + ["Sala studi"]
   + ["Studioso generico"]*3 + ["Sentinella metaforica"]*2 + ["Golem schizofrenico"]*2
   + ["Drago marino"]
   + ["Periodo"]*4 + ["Rimorso"]*4 + ["Microrivelazione"]*3
   + ["Mangiapietrame"]*2 + ["Pietra di legno"]),
 "opt-botanico-falciatore": ("Botanico", "Campo agricolo", BOT_T
   + ["Sede del seme", "Falciatore per disabilitazioni", "Casa fungo",
      "Treno dei tulipani", "Frassino dell'impiccato"]
   + ["Agricoltore solitario"]*4 + ["Piccolo uomo verdura"]*4 + ["Negania dei Fiori"]*3
   + ["Grande uomo verdura"]*2 + ["Maiale"]*2 + ["Bombospino"]
   + ["Lillà oscuro", "Semitrappola"]),
 "opt-botanico-clone": ("Botanico", "Campo agricolo", BOT_T
   + ["Sede del seme", "Falciatore per disabilitazioni", "Casa fungo", "Granaio"]
   + ["Grande uomo verdura"]*4 + ["Negania dei Fiori"]*4 + ["Cavalier Arbusto"]*2
   + ["Agricoltore solitario"]*3 + ["Piccolo uomo verdura"]*3 + ["Maiale"]*2
   + ["Lillà oscuro"]),
 "opt-meccanico-rush": ("Meccanico", "Yorkweather City", MEC_T
   + ["Fonderia BioTech"]
   + ["G.R. Imperfect Machine"]*4 + ["Ingegnere"]*4 + ["V.C. 34 Il Vagabondo"]*4
   + ["Maiale"]*3 + ["Negania dei Fiori"]*2 + ["Piccolo uomo verdura"]*2
   + ["Olio per guarnizioni meccaniche"]*3),
 "opt-meccanico-upgrade": ("Meccanico", "Yorkweather City", MEC_T
   + ["Fonderia BioTech", "Raffinamento BioTech", "Granaio", "Caverna",
      "Sede del seme", "Falciatore per disabilitazioni"]
   + ["G.R. Imperfect Machine"]*4 + ["Ingegnere"]*4 + ["V.C. 34 Il Vagabondo"]*2
   + ["Agricoltore solitario"]*2 + ["Piccolo uomo verdura"]*2
   + ["Olio per guarnizioni meccaniche"]*3),
 "opt-splash-viadotto": ("Mente", "Città del risentimento",
   ["Città del risentimento", "Viadotto qualunque", "Sentiero dei miracoli",
    "Foresta degli spiriti animali", "Serra di Yuva", "Neroinina di Gulliver",
    "Lago di ghiacciavite"]
   + ["Sala studi"]
   + ["Negania dei Fiori"]*3 + ["Grande uomo verdura"]*2 + ["Golem schizofrenico"]*2
   + ["Torturatore di Valdiria", "Drago marino"] + ["Studioso generico"]*2
   + ["Sentinella metaforica"] + ["Maiale"]*2
   + ["Inciampare"]*2 + ["Obliterare"]*2 + ["Periodo"]*2 + ["Lillà oscuro", "Bomba mentale"]),
 "opt-splash-botanico-mente": ("Botanico", "Campo agricolo",
   ["Campo agricolo", "Praterie", "Serra di Yuva", "Foresta degli spiriti animali",
    "Monti dei miracoli", "Viadotto qualunque", "Sentiero dei miracoli"]
   + ["Sede del seme", "Falciatore per disabilitazioni", "Sala studi"]
   + ["Negania dei Fiori"]*3 + ["Grande uomo verdura"]*2 + ["Maiale"]*3
   + ["Agricoltore solitario"]*2 + ["Piccolo uomo verdura"]*2 + ["Cavalier Arbusto"]*2
   + ["Studioso generico"]
   + ["Inciampare"]*2 + ["Obliterare", "Lillà oscuro", "Semitrappola"]),
 "opt-mente-golem-bomba": ("Mente", "Città del risentimento", MENTE_T
   + ["Sala studi"]
   + ["Golem schizofrenico"]*4 + ["Studioso generico"]*3 + ["Sentinella metaforica"]*2
   + ["Drago marino"]*2 + ["Torturatore di Valdiria"]*2
   + ["Bomba mentale"]*4 + ["Periodo"]*2 + ["Inciampare"]*2 + ["Pietra di legno"]),
 "opt-meccanico-vc-olio": ("Meccanico", "Yorkweather City", MEC_T
   + ["Fonderia BioTech", "Raffinamento BioTech"]
   + ["V.C. 34 Il Vagabondo"]*4 + ["G.R. Imperfect Machine"]*4 + ["Ingegnere"]*3
   + ["Maiale"]*2 + ["Piccolo uomo verdura"]*2
   + ["Olio per guarnizioni meccaniche"]*4 + ["Semitrappola", "Aggrovigliare"]),
 "opt-mente-studia": ("Mente", "Città del risentimento", MENTE_T
   + ["Sala studi", "Biblioliblioteca", "Macchina per le macchine"]
   + ["Studioso generico"]*4 + ["Sentinella metaforica"]*2 + ["Golem schizofrenico"]*2
   + ["Periodo"]*3 + ["Microrivelazione"]*2 + ["Inciampare"]*2
   + ["Obliterare"]*2 + ["Necronegoziare", "Congegno per malati", "Pietra di legno"]),
 "opt-botanico-bonosma": ("Botanico", "Campo agricolo",
   ["Campo agricolo", "Praterie", "Campi giurati", "Serra di Yuva", "Mercato",
    "Foresta degli spiriti animali", "Giardini superiori"]
   + ["Sede del seme", "Falciatore per disabilitazioni", "Casa fungo",
      "Frassino dell'impiccato", "Tempio del sacrificio del girasole",
      "Vegefabbrica di vegetorture", "Treno dei tulipani"]
   + ["Agricoltore solitario"]*4 + ["Piccolo uomo verdura"]*4 + ["Bombospino"]*2
   + ["Negania dei Fiori"]*2 + ["Bonosmaitropekia", "Florastasia Papvonka",
      "Grande uomo verdura", "Lillà oscuro"]),
}
for name, (el, start, cards) in THEORY.items():
    register_deck(name, cards, el, start)

def evaluate(name, n_per, seed):
    tot_w = tot = 0; detail = {}
    for opp in FIELD:
        if opp == name:
            continue
        r = run(n_per, seed, deck_a=name, deck_b=opp, swap_seats=True,
                paired_seeds=True, workers=4, controlli=False)
        w = r["vittorie_per_mazzo"].get(name, 0)
        detail[opp] = {"vittorie": w, "partite": n_per,
                       "su_100": round(100*w/n_per, 1), "mediana": r["turni_mediana"]}
        tot_w += w; tot += n_per
    return {"mazzo": name, "vittorie": tot_w, "partite": tot,
            "su_100": round(100*tot_w/tot, 1), "dettaglio": detail,
            "lista": Counter(DECKS[name]["carte"]).most_common()}

def screen():
    names = list(THEORY) + ["botanico", "mente", "luce", "meccanico",
                            "botanico-aggro", "mente-controllo", "controllo-forte"]
    res = []
    for name in names:
        r = evaluate(name, 400, 300000); res.append(r)
        print(name, r["su_100"], {k: v["su_100"] for k, v in r["dettaglio"].items()}, flush=True)
    res.sort(key=lambda d: -d["su_100"])
    json.dump(res, open("ottimizza-screen.json", "w"), indent=2, ensure_ascii=False)
    print("TOP", [(r["mazzo"], r["su_100"]) for r in res[:6]])

def climb():
    screen_res = json.load(open("ottimizza-screen.json"))
    tops = [r for r in screen_res if r["mazzo"].startswith("opt-")][:2]
    rng = random.Random(7)
    out = []
    for top in tops:
        base = top["mazzo"]; el = DECKS[base]["elemento"]; start = DECKS[base]["inizio"]
        cards = list(DECKS[base]["carte"])
        pool = [c for c in CARDS if ctype(c) != "Terreno" and not cextra(c).get("token") and not cextra(c).get("solo_upgrade") and not cextra(c).get("solo_speciale") and not cextra(c).get("solo_trasformazione")
                and not identity(c) - {el, "Sangue"}
                and c not in ("G.R. Evolving Machine 0.1", "G.R. Evolving Machine 0.2",
                              "G.R. Perfect Machine", "Ingegnere Mk II", "Rottami",
                              "Bollicine d'erba", "Aberrazione filiforme", "Fiore di pietra",
                              "Fossa Aberrante", "Angelus Novus")]
        seen = set(); cands = []
        while len(cands) < 48:
            out_card = rng.choice([c for c in set(cards) if c != start
                                   and ctype(c) != "Terreno"])
            in_card = rng.choice(pool)
            if in_card == out_card or (out_card, in_card) in seen:
                continue
            seen.add((out_card, in_card))
            new = list(cards); new.remove(out_card); new.append(in_card)
            if validate_deck(new):
                continue
            cands.append((out_card, in_card, new))
        for i, (o, inn, new) in enumerate(cands):
            name = f"climb-{base}-{i}"
            register_deck(name, new, el, start)
            r = evaluate(name, 100, 310000)
            r["swap"] = [o, inn]; r["base"] = base; out.append(r)
            print(base, o, "->", inn, r["su_100"], flush=True)
    out.sort(key=lambda d: -d["su_100"])
    json.dump(out, open("ottimizza-climb.json", "w"), indent=2, ensure_ascii=False)
    print("TOP climb", [(r["mazzo"], r["swap"], r["su_100"]) for r in out[:8]])

def validate():
    screen_res = json.load(open("ottimizza-screen.json"))
    names = [r["mazzo"] for r in screen_res[:4]]
    try:
        climb_res = json.load(open("ottimizza-climb.json"))
        # ricostruisci i migliori climb dalla lista salvata
        for r in climb_res[:3]:
            base = r["base"]; el = DECKS[base]["elemento"]; start = DECKS[base]["inizio"]
            cards = [c for c, n in r["lista"] for _ in range(n)]
            register_deck(r["mazzo"], cards, el, start)
            names.append(r["mazzo"])
    except FileNotFoundError:
        pass
    res = []
    for name in names:
        r = evaluate(name, 2000, 400000); res.append(r)
        print("VALIDATE", name, r["su_100"],
              {k: v["su_100"] for k, v in r["dettaglio"].items()}, flush=True)
    res.sort(key=lambda d: -d["su_100"])
    json.dump(res, open("ottimizza-validate.json", "w"), indent=2, ensure_ascii=False)

if __name__ == "__main__":
    {"screen": screen, "climb": climb, "validate": validate}[sys.argv[1]]()
