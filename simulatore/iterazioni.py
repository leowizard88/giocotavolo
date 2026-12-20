#!/usr/bin/env python3
"""Ablazioni bilanciamento: UNA modifica alla volta (patch CARDS/BAL in
processo), mazzi rilevanti contro il campo ottimizzato (bilanciamento.FIELD),
400/matchup, seme tuning 810000, posti scambiati, semi accoppiati.
Uso: python3 iterazioni.py <gruppo>  -> appende bilanciamento-tuning.json
Gruppi: deboli, forti, strutture, pacchetto (patch cumulative in PACCHETTO).
"""
import copy, json, sys
import simulatore as S
import bilanciamento as B

def patch(name, cost=None, atk=None, hp=None, prod=None, slot=None, extra=None):
    t = list(S.CARDS[name])
    if cost is not None: t[1] = cost
    if atk is not None: t[2] = atk
    if hp is not None: t[3] = hp
    if prod is not None: t[4] = prod
    if slot is not None: t[5] = slot
    if extra is not None: t[8] = {**t[8], **extra}
    S.CARDS[name] = tuple(t)

def bal(**kw):
    S.BAL.update(kw)

BOT = ["bil-botanico-deboli", "botanico-controllo"]
MEN = ["bil-mente-luce", "bil-mente-strutture"]
MEC = ["bil-meccanico-raffinamento", "meccanico-controllo"]
AGG = ["mente-aggro", "botanico-aggro", "luce-aggro", "meccanico-aggro"]

SCENARI = {
 # --- deboli ---
 "mercato_1B_slot1": (BOT, lambda: patch("Mercato", prod={"Botanico": 1}, slot=1)),
 "mercato_1B_slot1_costi": (BOT, lambda: (patch("Mercato", prod={"Botanico": 1}, slot=1),
    bal(mercato_mana_vegetali=1, mercato_resurrezione_vegetali=2))),
 "mercato_slot2": (BOT, lambda: patch("Mercato", slot=2)),
 "sacca_costo2": (BOT, lambda: patch("Sacca di Poter", cost={"Botanico": 1, "Generico": 1})),
 "sacca_counter": (BOT, lambda: bal(sacca_counter=1, sacca_seconda_vegetali=1)),
 "sacca_counter_costo2": (BOT, lambda: (patch("Sacca di Poter",
    cost={"Botanico": 1, "Generico": 1}), bal(sacca_counter=1, sacca_seconda_vegetali=1))),
 "bonosma_5mana_veg2": (BOT, lambda: patch("Bonosmaitropekia",
    cost={"Botanico": 2, "Generico": 3}, extra={"vegetali": 2})),
 "bonosma_4mana_veg2": (BOT, lambda: patch("Bonosmaitropekia",
    cost={"Botanico": 2, "Generico": 2}, extra={"vegetali": 2})),
 "bonosma_5mana_veg3_stats55": (BOT, lambda: patch("Bonosmaitropekia",
    cost={"Botanico": 2, "Generico": 3}, atk=5, hp=5)),
 "raffinamento_gear2_t2_c3": (MEC, lambda: (patch("Raffinamento BioTech",
    extra={"ingranaggi": 2}), bal(raffinamento_turni=2,
    raffinamento_counter_ingranaggi=3))),
 "raffinamento_gear0_t2_c3": (MEC, lambda: (patch("Raffinamento BioTech",
    extra={"ingranaggi": 0}), bal(raffinamento_turni=2,
    raffinamento_counter_ingranaggi=3))),
 "angelus_5L": (MEN, lambda: patch("Angelus Novus", cost={"Luce": 5})),
 "angelus_4L": (MEN, lambda: patch("Angelus Novus", cost={"Luce": 4})),
 "organigramma_5G": (MEN, lambda: patch("Organigramma della disperazione",
    cost={"Generico": 5})),
 "organigramma_4G": (MEN, lambda: patch("Organigramma della disperazione",
    cost={"Generico": 4})),
 "aggrovigliare_3turni": (BOT, lambda: bal(aggrovigliare_turni=3)),
 "aggrovigliare_1B1G": (BOT, lambda: patch("Aggrovigliare",
    cost={"Botanico": 1, "Generico": 1})),
 "aggrovigliare_1B_3turni": (BOT, lambda: (patch("Aggrovigliare",
    cost={"Botanico": 1}), bal(aggrovigliare_turni=3))),
 # --- forti ---
 "florucertola_costo5": (AGG, lambda: patch("Florucertola",
    cost={"Botanico": 2, "Generico": 3})),
 "florucertola_pompa2veg": (AGG, lambda: bal(florucertola_pompa_vegetali=2)),
 "grande_veg3": (AGG, lambda: bal(grande_vegetali=3)),
 "grande_hp4_veg3": (AGG, lambda: (patch("Grande uomo verdura", hp=4),
    bal(grande_vegetali=3))),
 "grande_costo5": (AGG, lambda: patch("Grande uomo verdura",
    cost={"Botanico": 1, "Generico": 4})),
 "semitrappola_costo4": (["botanico-controllo", "luce-controllo"],
    lambda: patch("Semitrappola", cost={"Botanico": 3, "Generico": 1})),
 "semitrappola_no_rinvigorisci": (["botanico-controllo", "luce-controllo"],
    lambda: bal(semitrappola_rinvigorisci=0)),
 "lilla_costo5": (AGG, lambda: patch("Lillà oscuro", cost={"Botanico": 5})),
 "lilla_germoglia_fisso": (AGG, lambda: bal(lilla_germoglia_crescita=0)),
 "lilla_no_rinvigorisci": (AGG, lambda: bal(lilla_rinvigorisci=0)),
 "drago_costo6": (["mente-aggro", "bil-mente-luce"], lambda: patch("Drago marino",
    cost={"Mente": 2, "Generico": 4})),
 "drago_hp1": (["mente-aggro", "bil-mente-luce"], lambda: patch("Drago marino", hp=1)),
 "drago_atk2": (["mente-aggro", "bil-mente-luce"], lambda: patch("Drago marino", atk=2)),
 "torturatore_costo5": (["mente-aggro", "bil-mente-luce"],
    lambda: patch("Torturatore di Valdiria", cost={"Mente": 4, "Generico": 1})),
 "torturatore_atk3": (["mente-aggro", "bil-mente-luce"],
    lambda: patch("Torturatore di Valdiria", atk=3)),
 "inciampare_costo4": (["mente-aggro", "opt-mente-counter"],
    lambda: patch("Inciampare", cost={"Mente": 1, "Generico": 3})),
 "inciampare_2M2G": (["mente-aggro", "opt-mente-counter"],
    lambda: patch("Inciampare", cost={"Mente": 2, "Generico": 2})),
 "bomba_costo3": (["mente-aggro", "opt-mente-golem-bomba"],
    lambda: patch("Bomba mentale", cost={"Mente": 2, "Generico": 1})),
 "bomba_no_espandi": (["mente-aggro", "opt-mente-golem-bomba"],
    lambda: bal(bomba_espandi=0)),
 "golem_hp3": (["mente-aggro", "opt-mente-golem-bomba"],
    lambda: patch("Golem schizofrenico", hp=3)),
 "golem_costo5": (["mente-aggro", "opt-mente-golem-bomba"],
    lambda: patch("Golem schizofrenico", cost={"Mente": 2, "Generico": 3})),
 "negania_hp2": (AGG, lambda: patch("Negania dei Fiori", hp=2)),
 "negania_costo4": (AGG, lambda: patch("Negania dei Fiori",
    cost={"Botanico": 2, "Generico": 2})),
 "cavalier_costo4": (AGG, lambda: patch("Cavalier Arbusto",
    cost={"Botanico": 2, "Generico": 2})),
 "vc_hp1_atk2": (["meccanico-aggro", "opt-meccanico-rush"],
    lambda: patch("V.C. 34 Il Vagabondo", atk=2)),
 # --- strutture / controllo ---
 "sala_biblio_costo1M1G": (["bil-mente-strutture", "mente-controllo"],
    lambda: (patch("Sala studi", cost={"Mente": 1, "Generico": 1}),
             patch("Biblioliblioteca", cost={"Mente": 1, "Generico": 1}))),
 "studia_2turni": (["bil-mente-strutture", "mente-controllo"],
    lambda: bal(studia_turni=2)),
 "macchina_costo3": (["bil-mente-strutture", "mente-controllo"],
    lambda: patch("Macchina per le macchine", cost={"Mente": 2, "Generico": 1})),
 "casa_fungo_costo2_clone3": (["bil-botanico-strutture", "opt-botanico-clone"],
    lambda: (patch("Casa fungo", cost={"Botanico": 1, "Generico": 1}),
             bal(casa_fungo_clone_vegetali=3))),
 "treno_costo1": (["bil-botanico-strutture", "botanico-controllo"],
    lambda: patch("Treno dei tulipani", cost={"Generico": 1})),
 "frassino_costo1B1G": (["bil-botanico-strutture", "botanico-controllo"],
    lambda: patch("Frassino dell'impiccato", cost={"Botanico": 1, "Generico": 1})),
 "triste_costo3": (["bil-botanico-strutture"],
    lambda: patch("Triste castello di Caroto", cost={"Botanico": 1, "Generico": 2})),
 "tempio_costo3": (["opt-botanico-bonosma"],
    lambda: patch("Tempio del sacrificio del girasole",
                  cost={"Botanico": 1, "Generico": 2})),
 "vegefabbrica_costo3": (["opt-botanico-bonosma"],
    lambda: patch("Vegefabbrica di vegetorture", cost={"Botanico": 2, "Generico": 1})),
 "sede_costo1B1G": (["bil-botanico-strutture", "botanico-controllo"],
    lambda: patch("Sede del seme", cost={"Botanico": 1, "Generico": 1})),
 "falciatore_costo2": (["bil-botanico-strutture", "botanico-controllo"],
    lambda: patch("Falciatore per disabilitazioni",
                  cost={"Botanico": 1, "Generico": 1})),
 "fonderia_gear2": (MEC, lambda: patch("Fonderia BioTech",
    cost={"Meccanico": 1}, extra={})),
}

GROUPS = {
 "deboli": ["mercato_1B_slot1", "mercato_1B_slot1_costi", "mercato_slot2",
   "sacca_costo2", "sacca_counter", "sacca_counter_costo2",
   "bonosma_5mana_veg2", "bonosma_4mana_veg2", "bonosma_5mana_veg3_stats55",
   "raffinamento_gear2_t2_c3", "raffinamento_gear0_t2_c3",
   "angelus_5L", "angelus_4L", "organigramma_5G", "organigramma_4G",
   "aggrovigliare_3turni", "aggrovigliare_1B1G", "aggrovigliare_1B_3turni"],
 "forti": ["florucertola_costo5", "florucertola_pompa2veg", "grande_veg3",
   "grande_hp4_veg3", "grande_costo5", "semitrappola_costo4",
   "semitrappola_no_rinvigorisci", "lilla_costo5", "lilla_germoglia_fisso",
   "lilla_no_rinvigorisci", "drago_costo6", "drago_hp1", "drago_atk2",
   "torturatore_costo5", "torturatore_atk3", "inciampare_costo4",
   "inciampare_2M2G", "bomba_costo3", "bomba_no_espandi", "golem_hp3",
   "golem_costo5", "negania_hp2", "negania_costo4", "cavalier_costo4",
   "vc_hp1_atk2"],
 "strutture": ["sala_biblio_costo1M1G", "studia_2turni", "macchina_costo3",
   "casa_fungo_costo2_clone3", "treno_costo1", "frassino_costo1B1G",
   "triste_costo3", "tempio_costo3", "vegefabbrica_costo3",
   "sede_costo1B1G", "falciatore_costo2"],
}

SCENARI.update({
 "golem_atk2": (["mente-aggro", "opt-mente-golem-bomba"],
    lambda: patch("Golem schizofrenico", atk=2)),
 "negania_atk2": (AGG, lambda: patch("Negania dei Fiori", atk=2)),
 "cavalier_solace4": (AGG, lambda: bal(solace_vegetali=4)),
 "viadotto_slot1": (["opt-splash-viadotto", "mente-aggro"],
    lambda: patch("Viadotto qualunque", slot=1)),
 "sentiero_slot1": (["opt-splash-viadotto", "mente-aggro"],
    lambda: patch("Sentiero dei miracoli", slot=1)),
 "rovine_prod2": (["luce-aggro", "luce-controllo", "bil-mente-luce"],
    lambda: patch("Rovine proibite", prod={"Luce": 2})),
 "bigeb_prod2": (["meccanico-aggro", "opt-meccanico-rush"],
    lambda: patch("Big EB 7600", prod={"Meccanico": 2})),
 "granaio_cura2": (["bil-botanico-strutture", "botanico-controllo"],
    lambda: bal(granaio_cura=2)),
 "caverna_counter": (["bil-botanico-strutture", "meccanico-controllo"],
    lambda: bal(caverna_counter=1)),
 "ia_strutture_dopo": (["bil-botanico-strutture", "bil-mente-strutture",
    "botanico-controllo", "mente-controllo"],
    lambda: bal(ia_strutture_dopo_creature=1)),
 "studioso_costo2": (["mente-aggro", "opt-mente-counter"],
    lambda: patch("Studioso generico", cost={"Mente": 1, "Generico": 1})),
 "sentinella_costo2": (["mente-aggro", "opt-mente-counter"],
    lambda: patch("Sentinella metaforica", cost={"Mente": 1, "Generico": 1})),
 "olio_costo4": (["meccanico-aggro", "opt-meccanico-rush"],
    lambda: patch("Olio per guarnizioni meccaniche",
                  cost={"Generico": 3, "Meccanico": 1})),
 "gr_upgrade5": (["meccanico-aggro", "opt-meccanico-rush"], lambda: None),
})
GROUPS["batch2"] = ["golem_atk2", "negania_atk2", "cavalier_solace4",
  "viadotto_slot1", "sentiero_slot1", "rovine_prod2", "bigeb_prod2",
  "granaio_cura2", "caverna_counter", "ia_strutture_dopo",
  "studioso_costo2", "sentinella_costo2", "olio_costo4"]

def run_scenarios(names, seed=810000, n=400, out="bilanciamento-tuning.json"):
    orig_cards = copy.deepcopy(S.CARDS); orig_bal = dict(S.BAL)
    try:
        results = json.load(open(out))
    except FileNotFoundError:
        results = {"seme_tuning": seed, "partite_per_matchup": n, "scenari": {}}
    for name in names:
        S.CARDS.clear(); S.CARDS.update(copy.deepcopy(orig_cards))
        S.BAL.clear(); S.BAL.update(orig_bal)
        decks, fn = SCENARI[name]; fn()
        res = {d: B.campo(d, B.FIELD, n, seed) for d in decks}
        results["scenari"][name] = {"partite_per_matchup": n, "mazzi": res}
        json.dump(results, open(out, "w"), indent=2, ensure_ascii=False)
        print(name, {d: r["su_100"] for d, r in res.items()}, flush=True)
    S.CARDS.clear(); S.CARDS.update(orig_cards)
    S.BAL.clear(); S.BAL.update(orig_bal)
    return results

if __name__ == "__main__":
    arg = sys.argv[1]
    names = GROUPS[arg] if arg in GROUPS else arg.split(",")
    run_scenarios(names, n=int(sys.argv[2]) if len(sys.argv)>2 else 400)
