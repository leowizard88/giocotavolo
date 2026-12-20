#!/usr/bin/env python3
"""Bilanciamento iterativo 2026-12-20 (approvato Leonardo: «Vai bilancia»).

Griglia ampia di mazzi ottimizzati per elemento/combinazione (aggro,
controllo, teoria ottimizza.py, splash, strutture, Mente-Luce), posti
scambiati e semi accoppiati. Tuning su seme 800000; validazione finale su
semi freschi 900000+ mai usati nel tuning (>=2000/matchup principale) +
controllo forte/debole. Solo simulatore: non tocca Godot/testi/PDF.

  python3 bilanciamento.py griglia 400 800000 bilanciamento-baseline.json
  python3 bilanciamento.py finale   # 2000/cella, seme 900000
"""
import json, sys
from collections import Counter
import simulatore as S
from ottimizza import THEORY, BOT_T, MEC_T, MENTE_T  # registra i mazzi teoria

EXTRA = {
 # Botanico strutture: 7 strutture, motore vegetali completo
 "bil-botanico-strutture": ("Botanico", "Campo agricolo", BOT_T
   + ["Sede del seme", "Falciatore per disabilitazioni", "Casa fungo",
      "Treno dei tulipani", "Frassino dell'impiccato", "Granaio", "Caverna"]
   + ["Agricoltore solitario"]*3 + ["Piccolo uomo verdura"]*3 + ["Maiale"]*2
   + ["Negania dei Fiori"]*3 + ["Grande uomo verdura"]*2 + ["Cavalier Arbusto"]*2
   + ["Lillà oscuro"]),
 # Botanico con le carte deboli da misurare (Mercato in BOT_T, Sacca,
 # Aggrovigliare, Bonosmaitropekia) in un corpo altrimenti efficiente
 "bil-botanico-deboli": ("Botanico", "Campo agricolo", BOT_T
   + ["Sede del seme", "Falciatore per disabilitazioni", "Casa fungo", "Granaio"]
   + ["Agricoltore solitario"]*3 + ["Piccolo uomo verdura"]*3 + ["Maiale"]*3
   + ["Negania dei Fiori"]*2 + ["Grande uomo verdura", "Bonosmaitropekia",
      "Florucertola"]
   + ["Sacca di Poter"]*2 + ["Aggrovigliare"]*2 + ["Lillà oscuro"]),
 # Mente-Luce: unica via per Angelus Novus (6 Luce) + Organigramma
 "bil-mente-luce": ("Mente", "Monti dei miracoli",
   ["Monti dei miracoli", "Luria", "Rovine proibite", "Città del risentimento",
    "Neroinina di Gulliver", "Lago di ghiacciavite", "Sentiero dei miracoli"]
   + ["Sala studi", "Biblioliblioteca"]
   + ["Studioso generico"]*3 + ["Sentinella metaforica"]*2
   + ["Golem schizofrenico"]*2 + ["Drago marino", "Torturatore di Valdiria",
      "Angelus Novus"]
   + ["Periodo"]*2 + ["Inciampare"]*2 + ["Obliterare"]*2
   + ["Necronegoziare", "Bomba mentale", "Organigramma della disperazione",
      "Microrivelazione", "Mangiapietrame"]),
 # Meccanico strutture/Raffinamento
 "bil-meccanico-raffinamento": ("Meccanico", "Yorkweather City", MEC_T
   + ["Fonderia BioTech", "Raffinamento BioTech", "Granaio", "Caverna",
      "Sede del seme", "Falciatore per disabilitazioni"]
   + ["G.R. Imperfect Machine"]*4 + ["Ingegnere"]*4 + ["V.C. 34 Il Vagabondo"]*2
   + ["Maiale"]*2 + ["Piccolo uomo verdura"]
   + ["Olio per guarnizioni meccaniche"]*3 + ["Semitrappola"]),
 # Mente strutture/studia con Organigramma
 "bil-mente-strutture": ("Mente", "Città del risentimento", MENTE_T
   + ["Sala studi", "Biblioliblioteca", "Macchina per le macchine"]
   + ["Studioso generico"]*4 + ["Sentinella metaforica"]*2
   + ["Golem schizofrenico"]*2 + ["Drago marino", "Torturatore di Valdiria"]
   + ["Periodo"]*2 + ["Inciampare"]*2 + ["Obliterare"]*2
   + ["Organigramma della disperazione", "Bomba mentale", "Pietra di legno",
      "Mangiapietrame"]),
}
for name, (el, start, cards) in EXTRA.items():
    S.register_deck(name, cards, el, start)

# Griglia ampia: aggro/controllo/teoria/splash/strutture per elemento.
# Luce e Meccanico restano proxy con splash Botanico (pool incompleto).
GRID = ["botanico-aggro", "botanico-controllo", "opt-botanico-clone",
        "opt-botanico-bonosma", "bil-botanico-strutture", "bil-botanico-deboli",
        "mente-aggro", "mente-controllo", "opt-mente-counter",
        "opt-mente-golem-bomba", "bil-mente-strutture", "bil-mente-luce",
        "luce-aggro", "luce-controllo",
        "meccanico-aggro", "meccanico-controllo", "opt-meccanico-rush",
        "bil-meccanico-raffinamento",
        "opt-splash-viadotto", "opt-splash-botanico-mente"]
# Matchup principali validazione finale: rappresentanti ottimizzati.
MAIN = ["botanico-aggro", "botanico-controllo", "mente-aggro",
        "opt-mente-counter", "luce-aggro", "luce-controllo",
        "meccanico-aggro", "bil-meccanico-raffinamento",
        "opt-splash-viadotto", "bil-mente-luce"]

def griglia(decks, n, seed, out):
    cells = {}; deck_w = Counter(); deck_g = Counter()
    card_g = Counter(); card_w = Counter(); effetti = Counter()
    for i, a in enumerate(decks):
        for b in decks[i+1:]:
            r = S.run(n, seed, deck_a=a, deck_b=b, swap_seats=True,
                      paired_seeds=True, workers=4, controlli=False)
            wa = r["vittorie_per_mazzo"].get(a, 0)
            cells[f"{a}_vs_{b}"] = {
                "vittorie": {a: wa, b: n - wa}, "partite": n,
                f"{a}_su_100": round(100*wa/n, 1),
                "mediana_turni": r["turni_mediana"], "timeout": r["timeout"],
                "primo_su_100": r["primo_vince_su_100"]}
            deck_w[a] += wa; deck_w[b] += n - wa
            deck_g[a] += n; deck_g[b] += n
            effetti.update(dict(r["effetti"]))
            for d in r["carta_vittorie_quando_giocata"]:
                k = (d["mazzo"], d["carta"])
                card_g[k] += d["partite_giocata"]
                card_w[k] += round(d["partite_giocata"]*d["vittorie_su_100"]/100)
            print(a, "vs", b, wa, "-", n-wa, "med", r["turni_mediana"], flush=True)
    ranking = [{"mazzo": d, "vittorie": deck_w[d], "partite": deck_g[d],
                "su_100": round(100*deck_w[d]/deck_g[d], 1)} for d in decks]
    ranking.sort(key=lambda x: -x["su_100"])
    carte = []
    for (d, c), g in card_g.items():
        if g >= 100:
            carte.append({"mazzo": d, "carta": c, "partite_giocata": g,
                          "inclusione_su_100": round(100*g/deck_g[d], 1),
                          "vittorie_su_100": round(100*card_w[(d, c)]/g, 1),
                          "delta_vs_mazzo": round(100*card_w[(d, c)]/g
                                                  - 100*deck_w[d]/deck_g[d], 1)})
    carte.sort(key=lambda x: -x["delta_vs_mazzo"])
    res = {"seme_base": seed, "partite_per_cella": n, "mazzi": decks,
           "classifica": ranking, "matchup": cells,
           "carta_quando_giocata": carte,
           "effetti_totali": effetti.most_common()}
    json.dump(res, open(out, "w"), indent=2, ensure_ascii=False)
    print("CLASSIFICA", [(r["mazzo"], r["su_100"]) for r in ranking])
    return res

def campo(deck, field, n, seed):
    """deck contro un campo di avversari: vittorie aggregate + dettaglio."""
    tot_w = tot = 0; det = {}; card_g = Counter(); card_w = Counter()
    for opp in field:
        if opp == deck:
            continue
        r = S.run(n, seed, deck_a=deck, deck_b=opp, swap_seats=True,
                  paired_seeds=True, workers=4, controlli=False)
        w = r["vittorie_per_mazzo"].get(deck, 0)
        det[opp] = round(100*w/n, 1); tot_w += w; tot += n
        for d in r["carta_vittorie_quando_giocata"]:
            if d["mazzo"] == deck:
                card_g[d["carta"]] += d["partite_giocata"]
                card_w[d["carta"]] += round(d["partite_giocata"]
                                             * d["vittorie_su_100"]/100)
    carte = {c: {"giocata": card_g[c],
                 "su_100": round(100*card_w[c]/card_g[c], 1)}
             for c in card_g if card_g[c] >= 30}
    return {"mazzo": deck, "su_100": round(100*tot_w/tot, 1),
            "vittorie": tot_w, "partite": tot, "dettaglio": det,
            "carte": carte}

FIELD = ["botanico-aggro", "botanico-controllo", "mente-aggro",
         "opt-mente-counter", "luce-aggro", "meccanico-aggro",
         "opt-splash-viadotto", "bil-mente-luce"]

def finale():
    res = griglia(MAIN, 2000, 900000, "bilanciamento-validazione-finale.json")
    # controllo sbilanciamento: deve restare sbilanciato
    r = S.run(2000, 950000, deck_a="controllo-forte", deck_b="controllo-debole",
              swap_seats=True, paired_seeds=True, workers=4, controlli=False)
    mirror = S.run(4000, 960000, deck_a="botanico-aggro",
                   deck_b="botanico-aggro", workers=4, controlli=False)
    extra = {"controllo_forte_vs_debole": {
                 "vittorie": r["vittorie_per_mazzo"], "partite": 2000,
                 "forte_su_100": round(100*r["vittorie_per_mazzo"]
                                       .get("controllo-forte", 0)/2000, 1),
                 "mediana_turni": r["turni_mediana"]},
             "mirror_botanico_aggro_4000": {
                 "primo_su_100": mirror["primo_vince_su_100"],
                 "ic95": mirror["intervallo_confidenza_95_su_100"],
                 "mediana_turni": mirror["turni_mediana"],
                 "timeout": mirror["timeout"]}}
    res["controlli"] = extra
    json.dump(res, open("bilanciamento-validazione-finale.json", "w"),
              indent=2, ensure_ascii=False)
    print("CONTROLLI", extra)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "griglia":
        griglia(GRID, int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif cmd == "main":
        griglia(MAIN, int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif cmd == "finale":
        finale()
    elif cmd == "campo":
        print(json.dumps(campo(sys.argv[2], FIELD, int(sys.argv[3]),
                               int(sys.argv[4])), indent=2, ensure_ascii=False))
