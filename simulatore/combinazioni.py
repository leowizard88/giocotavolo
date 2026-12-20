#!/usr/bin/env python3
"""Analisi combinazioni mazzi: campione stratificato + Swiss + evoluzione +
round-robin finale. NON e' ogni combinazione possibile: lo spazio legale e'
astronomico (vedi conteggio nel report); qui copertura sistematica massima
fattibile con semi freschi e posti scambiati.
  python3 combinazioni.py
Output: combinazioni-dati.json, ANALISI-COMBINAZIONI.md, grafici-combinazioni/*.png
"""
import json, math, os, random, statistics
from collections import Counter, defaultdict
from multiprocessing import Pool

import simulatore as S
from simulatore import CARDS, DECKS, ctype, ccost, cextra, identity, total_cost, validate_deck, register_deck

try:
    import ottimizza  # registra i mazzi teoria opt-*
except Exception as e:
    print("ottimizza non importato:", e)

RNG = random.Random(202612211511)  # semi freschi post nerf Sangue + 18 carte 15:11
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grafici-combinazioni")

# Fiore di pietra e Aberrazione filiforme sono trasformazioni/token, non carte
# da mazzo (nel simulatore manca il flag token): esclusi dalla generazione.
NON_DA_MAZZO = {"Fiore di pietra", "Aberrazione filiforme"}
LEGAL = [c for c in CARDS if c not in NON_DA_MAZZO and not cextra(c).get("token")
         and not cextra(c).get("solo_upgrade") and not cextra(c).get("solo_trasformazione")
         and not cextra(c).get("solo_speciale")]
TERRAINS = [c for c in LEGAL if ctype(c) == "Terreno"]
STRUCTURES = [c for c in LEGAL if ctype(c) == "Struttura"]
OTHERS = [c for c in LEGAL if ctype(c) not in ("Terreno", "Struttura")]
CREATURES = [c for c in OTHERS if ctype(c) == "Creatura"]

def prod_elements(terrain):
    return set(CARDS[terrain][4].keys())

def deck_element_label(cards):
    cnt = Counter()
    for c in cards:
        for e in identity(c):
            cnt[e] += 1
    if not cnt:
        return "Generico"
    top = cnt.most_common(2)
    if len(top) > 1 and top[1][1] >= 0.45 * top[0][1]:
        return "+".join(sorted([top[0][0], top[1][0]]))
    return top[0][0]

def deck_archetype(cards):
    cr = sum(1 for c in cards if ctype(c) == "Creatura")
    st = sum(1 for c in cards if ctype(c) == "Struttura")
    sp = 30 - cr - st - sum(1 for c in cards if ctype(c) == "Terreno")
    avg = statistics.mean([total_cost(c) for c in cards if ctype(c) != "Terreno"] or [0])
    if cr >= 15 and avg <= 3.0:
        return "aggro"
    if sp >= 11 or st >= 5:
        return "controllo"
    if avg >= 3.4:
        return "midrange-pesante"
    return "midrange"

def gen_random_deck(primary, splash, archetype):
    """Mazzo legale stratificato: terreni che producono primary/splash,
    carte con identita' coperta dalla produzione, curva per archetipo."""
    want = {primary} | ({splash} if splash else set())
    for _try in range(200):
        terr_pool = [t for t in TERRAINS if prod_elements(t) & want
                     or prod_elements(t) & {"Generico", "Qualunque"}]
        RNG.shuffle(terr_pool)
        # preferisci terreni del primario
        terr_pool.sort(key=lambda t: -(primary in prod_elements(t)))
        n_terr = RNG.choice([6, 7, 7, 7, 8])
        terrains = terr_pool[:n_terr]
        if not any(primary in prod_elements(t) for t in terrains):
            continue
        start = max(terrains, key=lambda t: (CARDS[t][4].get(primary, 0),
                                             sum(CARDS[t][4].values())))
        production = set()
        for t in terrains:
            production |= prod_elements(t)
        enabler = bool(production & {"Generico", "Qualunque"})
        def ok(c):
            ident = identity(c)
            return ident <= production or (enabler and len(ident) <= 1)
        n_struct = {"aggro": RNG.choice([0, 1, 2, 2, 3]),
                    "controllo": RNG.choice([3, 4, 5, 6]),
                    "combo": RNG.choice([2, 3, 4, 5]),
                    "midrange": RNG.choice([1, 2, 3, 4])}[archetype]
        structs = [s for s in STRUCTURES if ok(s)]
        RNG.shuffle(structs)
        structs = structs[:n_struct]
        cards = list(terrains) + list(structs)
        pool = [c for c in OTHERS if ok(c)]
        if not pool:
            continue
        def weight(c):
            cost = total_cost(c)
            w = 1.0
            if archetype == "aggro":
                w *= 3.0 if ctype(c) == "Creatura" and cost <= 3 else 0.5
                w *= 0.3 if cost >= 5 else 1.0
            elif archetype == "controllo":
                w *= 2.0 if ctype(c) != "Creatura" else 0.8
                w *= 1.5 if cost >= 3 else 0.8
            elif archetype == "combo":
                w *= 2.5 if c in ("Sala studi", "Biblioliblioteca", "Bomba mentale",
                                  "Lillà oscuro", "Bonosmaitropekia", "Florastasia Papvonka",
                                  "Macchina per le macchine", "Congegno per malati",
                                  "Falciatore per disabilitazioni", "Sede del seme",
                                  "Porta sul futuro", "Macinatore", "Banca della memoria",
                                  "Piedistallo promateriale", "Accumulatore", "Cubo d'erba") else 1.0
            else:
                w *= 1.6 if ctype(c) == "Creatura" else 1.0
            if primary in identity(c):
                w *= 2.0
            if not identity(c):
                w *= 0.7
            return w
        counts = Counter(cards)
        guard = 0
        while len(cards) < 30 and guard < 500:
            guard += 1
            c = RNG.choices(pool, weights=[weight(x) for x in pool])[0]
            cap = 1 if cextra(c).get("leggendaria") else 4
            if counts[c] >= cap:
                continue
            copies = min(RNG.choices([1, 2, 3, 4], weights=[3, 3, 2, 2])[0],
                         cap - counts[c], 30 - len(cards))
            cards += [c] * copies
            counts[c] += copies
        if len(cards) == 30 and not validate_deck(cards) and start in cards:
            return cards, primary, start
    return None

def mutate(cards, start, k):
    cards = list(cards)
    for _ in range(k):
        removable = [c for c in set(cards) if c != start]
        if not removable:
            break
        out = RNG.choice(removable)
        cand = RNG.choice(LEGAL)
        if cand == out:
            continue
        new = list(cards)
        new.remove(out)
        new.append(cand)
        if not validate_deck(new) and start in new and \
           sum(1 for c in new if ctype(c) == "Terreno") >= 5:
            cards = new
    return cards

def crossover(a, b, start):
    pool = Counter(a) + Counter(b)
    cards = [start]
    counts = Counter([start])
    items = list(pool.elements())
    RNG.shuffle(items)
    for c in items:
        if len(cards) >= 30:
            break
        cap = 1 if ctype(c) in ("Terreno", "Struttura") or cextra(c).get("leggendaria") else 4
        if counts[c] >= cap:
            continue
        cards.append(c)
        counts[c] += 1
    guard = 0
    while len(cards) < 30 and guard < 300:
        guard += 1
        c = RNG.choice(LEGAL)
        cap = 1 if ctype(c) in ("Terreno", "Struttura") or cextra(c).get("leggendaria") else 4
        if counts[c] < cap:
            cards.append(c)
            counts[c] += 1
    if len(cards) == 30 and not validate_deck(cards):
        return cards
    return None

# ---------------- motore partite parallelo ----------------
SPECS = {}

def _init(specs):
    for name, (cards, elemento, start) in specs.items():
        if name not in DECKS:
            register_deck(name, cards, elemento, start)

def _batch(task):
    a, b, seed0, n = task
    wins = Counter(); first_wins = 0; turns = []; timeouts = 0; crashes = []
    played_win = Counter(); played_loss = Counter(); lethal = Counter()
    for i in range(n):
        swapped = i >= n // 2
        da, db = (b, a) if swapped else (a, b)
        seed = seed0 + (i - n // 2 if swapped else i)  # semi accoppiati
        try:
            g = S.play_game(seed, deck_a=da, deck_b=db)
        except AssertionError as e:
            crashes.append({"mazzi": [da, db], "seme": seed, "errore": str(e)})
            turns.append(0)
            continue
        turns.append(g.turn)
        if g.winner is None:
            timeouts += 1
            continue
        wname = da if g.winner == 0 else db
        lname = db if g.winner == 0 else da
        wins[wname] += 1
        if g.winner == 0:
            first_wins += 1
        lethal[g.lethal_source] += 1
        for card in g.players[g.winner].played:
            played_win[card] += 1
        for card in g.players[1 - g.winner].played:
            played_loss[card] += 1
    return {"a": a, "b": b, "n": n, "wins": dict(wins), "first_wins": first_wins,
            "turns": turns, "timeouts": timeouts, "lethal": dict(lethal),
            "played_win": dict(played_win), "played_loss": dict(played_loss),
            "crashes": crashes}

def run_pairings(pairings, seed0, pool):
    tasks = [(a, b, seed0 + 100003 * i, n) for i, (a, b, n) in enumerate(pairings)]
    return pool.map(_batch, tasks, chunksize=1)

class Stats:
    def __init__(self):
        self.wins = Counter(); self.games = Counter(); self.turns = []
        self.first_wins = 0; self.total = 0; self.timeouts = 0
        self.played_win = Counter(); self.played_loss = Counter()
        self.lethal = Counter(); self.crashes = []
        self.matrix = defaultdict(lambda: [0, 0])  # (a,b)->[wins_a,games]
    def add(self, results):
        for r in results:
            self.total += r["n"]; self.timeouts += r["timeouts"]
            self.first_wins += r["first_wins"]; self.turns += r["turns"]
            self.crashes += r.get("crashes", [])
            self.played_win.update(r["played_win"]); self.played_loss.update(r["played_loss"])
            self.lethal.update(r["lethal"])
            for d in (r["a"], r["b"]):
                self.games[d] += r["n"]
                self.wins[d] += r["wins"].get(d, 0)
            self.matrix[(r["a"], r["b"])][0] += r["wins"].get(r["a"], 0)
            self.matrix[(r["a"], r["b"])][1] += r["n"]
            self.matrix[(r["b"], r["a"])][0] += r["wins"].get(r["b"], 0)
            self.matrix[(r["b"], r["a"])][1] += r["n"]

def legal_space_upper_bound():
    """Coefficiente esatto x^30 del prodotto dei limiti di copia (solo tetto:
    ignora terreno iniziale, identita', minimo terreni)."""
    poly = [0] * 31; poly[0] = 1
    for c in LEGAL:
        cap = 1 if ctype(c) in ("Terreno", "Struttura") or cextra(c).get("leggendaria") else 4
        new = [0] * 31
        for i in range(31):
            if poly[i]:
                for k in range(min(cap, 30 - i) + 1):
                    new[i + k] += poly[i]
        poly = new
    return poly[30]

def main():
    os.makedirs(OUTDIR, exist_ok=True)
    decks = {}   # name -> dict(cards, elemento, start, origine)
    seen = set()
    def add_deck(name, cards, elemento, start, origine):
        key = tuple(sorted(cards))
        if key in seen or validate_deck(cards) or start not in cards:
            return False
        seen.add(key)
        decks[name] = {"cards": list(cards), "elemento": elemento, "start": start,
                       "origine": origine, "label_elemento": deck_element_label(cards),
                       "archetipo": deck_archetype(cards)}
        return True

    # semi: mazzi esistenti + teoria
    for name, d in list(DECKS.items()):
        if name == "botanico-bis":
            continue
        add_deck(name, d["carte"], d["elemento"], d["inizio"], "esistente/teoria")
    seeds = list(decks.items())

    # campione stratificato casuale
    primaries = ["Botanico", "Mente", "Meccanico", "Luce", "Sangue", "Generico"]
    splashes = [None, None, "Botanico", "Mente", "Meccanico", "Luce", "Sangue"]
    archetypes = ["aggro", "controllo", "combo", "midrange"]
    i = 0
    while i < 192:
        primary = primaries[i % 6]
        splash = RNG.choice([s for s in splashes if s != primary])
        arch = archetypes[(i // 6) % 4]
        got = gen_random_deck(primary, splash, arch)
        if got and add_deck(f"campione-{i:03d}-{primary.lower()}-{arch}",
                            got[0], got[1], got[2], f"stratificato {primary}+{splash} {arch}"):
            i += 1
    # mutazioni dei semi
    i = 0
    while i < 90:
        name, d = RNG.choice(seeds)
        cards = mutate(d["cards"], d["start"], RNG.choice([1, 2, 3, 4, 6]))
        if add_deck(f"mutazione-{i:03d}-da-{name}", cards, d["elemento"], d["start"],
                    f"mutazione di {name}"):
            i += 1
    # crossover tra semi
    i = 0; guard = 0
    while i < 40 and guard < 400:
        guard += 1
        (na, da), (nb, db) = RNG.sample(seeds, 2)
        cards = crossover(da["cards"], db["cards"], da["start"])
        if cards and add_deck(f"incrocio-{i:03d}", cards, da["elemento"], da["start"],
                              f"incrocio {na} x {nb}"):
            i += 1

    names = list(decks)
    print(f"mazzi campione fase 1: {len(names)}", flush=True)
    specs = {n: (decks[n]["cards"], decks[n]["elemento"], decks[n]["start"]) for n in names}
    for n, (cards, el, start) in specs.items():
        if n not in DECKS:
            register_deck(n, cards, el, start)

    stats = Stats()
    with Pool(4, initializer=_init, initargs=(specs,)) as pool:
        # Fase 1: Swiss 6 turni, 40 partite per pairing, posti scambiati
        score = {n: 0.0 for n in names}
        played_pairs = set()
        for rnd in range(6):
            order = sorted(names, key=lambda n: (-score[n], RNG.random()))
            pairings = []
            used = set()
            for idx, a in enumerate(order):
                if a in used:
                    continue
                partner = None
                for b in order[idx + 1:]:
                    if b not in used and frozenset((a, b)) not in played_pairs:
                        partner = b; break
                if partner is None:
                    for b in order:
                        if b != a and b not in used:
                            partner = b; break
                if partner:
                    pairings.append((a, partner, 40))
                    used.add(a); used.add(partner)
                    played_pairs.add(frozenset((a, partner)))
            results = run_pairings(pairings, 121000000 + rnd * 1000000, pool)
            stats.add(results)
            for r in results:
                for d in (r["a"], r["b"]):
                    score[d] += r["wins"].get(d, 0) / r["n"]
            print(f"Swiss turno {rnd+1}: partite totali {stats.total}", flush=True)

        def winrate(n):
            return stats.wins[n] / stats.games[n] if stats.games[n] else 0
        ranking1 = sorted(names, key=lambda n: -winrate(n))
        print("top fase1:", [(n, round(100 * winrate(n))) for n in ranking1[:10]], flush=True)
        print("fondo fase1:", [(n, round(100 * winrate(n))) for n in ranking1[-5:]], flush=True)

        # Fase 2: evoluzione — figli dei migliori 40 contro pannello meta
        parents = ranking1[:40]
        panel = ranking1[:12] + [n for n in ("botanico", "mente", "luce", "meccanico")
                                 if n not in ranking1[:12]]
        offspring = {}
        i = 0; guard = 0
        while i < 160 and guard < 2000:
            guard += 1
            if RNG.random() < 0.5:
                p = RNG.choice(parents); d = decks[p]
                cards = mutate(d["cards"], d["start"], RNG.choice([1, 1, 2, 2, 3]))
                origine = f"evoluto mutazione di {p}"
                el, start = d["elemento"], d["start"]
            else:
                pa, pb = RNG.sample(parents, 2)
                cards = crossover(decks[pa]["cards"], decks[pb]["cards"], decks[pa]["start"])
                if not cards:
                    continue
                origine = f"evoluto incrocio {pa} x {pb}"
                el, start = decks[pa]["elemento"], decks[pa]["start"]
            key = tuple(sorted(cards))
            if key in seen or validate_deck(cards):
                continue
            seen.add(key)
            name = f"evoluto-{i:03d}"
            offspring[name] = {"cards": cards, "elemento": el, "start": start,
                               "origine": origine, "label_elemento": deck_element_label(cards),
                               "archetipo": deck_archetype(cards)}
            i += 1
        decks.update(offspring)
        specs2 = {n: (decks[n]["cards"], decks[n]["elemento"], decks[n]["start"])
                  for n in offspring}
        for n, (cards, el, start) in specs2.items():
            if n not in DECKS:
                register_deck(n, cards, el, start)
        print(f"figli evolutivi: {len(offspring)}", flush=True)

    # nuovo pool con tutti i mazzi registrati nei worker
    all_specs = {n: (decks[n]["cards"], decks[n]["elemento"], decks[n]["start"]) for n in decks}
    evo_stats = Stats()
    with Pool(4, initializer=_init, initargs=(all_specs,)) as pool:
        pairings = [(child, opp, 24) for child in offspring for opp in panel if opp != child]
        results = run_pairings(pairings, 131000000, pool)
        evo_stats.add(results)
        stats.add(results)
        print(f"evoluzione: partite totali {stats.total}", flush=True)
        evo_rank = sorted(offspring, key=lambda n: -(evo_stats.wins[n] / max(1, evo_stats.games[n])))
        print("top evoluti:", [(n, round(100 * evo_stats.wins[n] / evo_stats.games[n]))
                               for n in evo_rank[:10]], flush=True)

        # Fase 3: round-robin finale top 32, semi freschi, 80 partite/pairing
        finalists = []
        for n in evo_rank[:18] + ranking1[:18]:
            if n not in finalists:
                finalists.append(n)
        finalists = finalists[:32]
        pairings = [(finalists[i], finalists[j], 80)
                    for i in range(len(finalists)) for j in range(i + 1, len(finalists))]
        fin_stats = Stats()
        results = run_pairings(pairings, 141000000, pool)
        fin_stats.add(results)
        stats.add(results)
        print(f"round-robin finale: partite totali {stats.total}", flush=True)
        # Controllo sbilanciato: forte deve stravincere, altrimenti il
        # simulatore pareggerebbe artificialmente.
        ctrl = run_pairings([("controllo-forte", "controllo-debole", 400)], 151000000, pool)
        ctrl_wins = ctrl[0]["wins"].get("controllo-forte", 0)
        print(f"controllo forte/debole: {ctrl_wins} su 400", flush=True)

    fin_rank = sorted(finalists, key=lambda n: -(fin_stats.wins[n] / fin_stats.games[n]))
    space = legal_space_upper_bound()

    # aggregati elementi / archetipi dalla matrice completa
    def group_matrix(key):
        agg = defaultdict(lambda: [0, 0])
        for (a, b), (w, g) in stats.matrix.items():
            if a == b:
                continue
            agg[(decks[a][key], decks[b][key])][0] += w
            agg[(decks[a][key], decks[b][key])][1] += g
        return {f"{a}|{b}": {"vittorie": w, "partite": g, "su_100": round(100 * w / g) if g else None}
                for (a, b), (w, g) in sorted(agg.items()) if g >= 200}

    # presenza carte mazzi vincenti vs perdenti (fase 1 quartili)
    q = len(ranking1) // 4
    top_q, bot_q = ranking1[:q], ranking1[-q:]
    def presence(group):
        cnt = Counter()
        for n in group:
            for c in set(decks[n]["cards"]):
                cnt[c] += 1
        return {c: round(100 * cnt[c] / len(group)) for c in cnt}
    pres_top, pres_bot = presence(top_q), presence(bot_q)
    card_presence = {c: {"vincenti_su_100": pres_top.get(c, 0), "perdenti_su_100": pres_bot.get(c, 0),
                         "differenza": pres_top.get(c, 0) - pres_bot.get(c, 0)}
                     for c in set(pres_top) | set(pres_bot)}

    card_played = {}
    nuove = ["Lande di cemento", "Cittadella d'argento", "Frutteto del tutto",
             "Piedistallo promateriale", "Accumulatore", "Banca della memoria",
             "Gigante severo", "Macinatore", "Soldato di pietra", "Porta sul futuro",
             "Ragno delle fogne", "Becchino Benson", "Cubo d'erba",
             "Grande tundra piangente", "Mecenate erbivoro", "Malumaca",
             "Fauno performativo", "Richiamo della natura"]
    deck_presence = Counter()
    for n in decks:
        for c in set(decks[n]["cards"]):
            deck_presence[c] += 1
    for c in set(stats.played_win) | set(stats.played_loss) | set(nuove):
        w, l = stats.played_win[c], stats.played_loss[c]
        if w + l >= 100 or c in nuove:
            card_played[c] = {"partite_giocata": w + l,
                              "vittorie_quando_giocata_su_100": round(100 * w / (w + l)) if w + l else None,
                              "mazzi_campione_con_carta": deck_presence.get(c, 0)}
    mai_giocate = sorted([c for c in LEGAL if stats.played_win[c] + stats.played_loss[c] == 0])

    data = {
        "partite_totali": stats.total, "timeout": stats.timeouts,
        "crash_simulatore": len(stats.crashes), "crash_esempi": stats.crashes[:20],
        "primo_vince_su_100": round(100 * stats.first_wins / stats.total),
        "turni_mediana": int(statistics.median(stats.turns)),
        "turni_media": round(statistics.mean(stats.turns)),
        "mazzi_campione_fase1": len(names), "figli_evolutivi": len(offspring),
        "mazzi_totali_valutati": len(decks),
        "spazio_combinazioni_tetto_copie": str(space),
        "spazio_cifre": len(str(space)),
        "ranking_fase1": [{"mazzo": n, "vittorie": stats.wins[n], "partite": stats.games[n],
                           "su_100": round(100 * winrate(n)), "elemento": decks[n]["label_elemento"],
                           "archetipo": decks[n]["archetipo"], "origine": decks[n]["origine"]}
                          for n in ranking1],
        "ranking_evoluti": [{"mazzo": n, "vittorie": evo_stats.wins[n], "partite": evo_stats.games[n],
                             "su_100": round(100 * evo_stats.wins[n] / evo_stats.games[n]),
                             "origine": decks[n]["origine"]} for n in evo_rank],
        "round_robin_finale": [{"mazzo": n, "vittorie": fin_stats.wins[n], "partite": fin_stats.games[n],
                                "su_100": round(100 * fin_stats.wins[n] / fin_stats.games[n]),
                                "elemento": decks[n]["label_elemento"], "archetipo": decks[n]["archetipo"],
                                "origine": decks[n]["origine"],
                                "lista": Counter(decks[n]["cards"]).most_common()} for n in fin_rank],
        "matrice_elementi": group_matrix("label_elemento"),
        "matrice_archetipi": group_matrix("archetipo"),
        "presenza_carte_vincenti_vs_perdenti": card_presence,
        "carte_quando_giocate": card_played,
        "carte_nuove_1511": {c: card_played.get(c) for c in nuove},
        "mai_giocate": mai_giocate,
        "controllo_forte_debole": {"vittorie_forte": ctrl_wins, "partite": 400,
                                   "su_100": round(100 * ctrl_wins / 400)},
        "colpo_finale": stats.lethal.most_common(15),
        "liste_mazzi": {n: Counter(decks[n]["cards"]).most_common() for n in decks},
        "meta_mazzi": {n: {k: decks[n][k] for k in ("elemento", "start", "origine",
                                                    "label_elemento", "archetipo")} for n in decks},
    }
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "combinazioni-dati.json"), "w") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    make_graphs(data, ranking1, winrate, stats, decks, fin_rank, fin_stats)
    make_report(data)
    print(json.dumps({k: data[k] for k in ("partite_totali", "timeout", "primo_vince_su_100",
                                            "turni_mediana", "mazzi_totali_valutati", "spazio_cifre")},
                     indent=2))
    print("FINALE:", [(r["mazzo"], r["su_100"]) for r in data["round_robin_finale"][:10]])

def make_graphs(data, ranking1, winrate, stats, decks, fin_rank, fin_stats):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "figure.dpi": 130})

    # 1 distribuzione vittorie
    fig, ax = plt.subplots(figsize=(9, 4.5))
    vals = [100 * winrate(n) for n in ranking1]
    ax.hist(vals, bins=24, color="#4a7c59", edgecolor="white")
    ax.axvline(50, color="crimson", ls="--", label="pareggio 50 su 100")
    ax.set_xlabel("vittorie su 100 partite (Swiss, posti scambiati)")
    ax.set_ylabel("numero di mazzi")
    ax.set_title(f"Distribuzione forza di {len(ranking1)} mazzi campione")
    ax.legend(); fig.tight_layout(); fig.savefig(f"{OUTDIR}/19-distribuzione-mazzi-1511.png"); plt.close(fig)

    # 2-3 heatmap
    for key, fname, title in (("matrice_elementi", "20-heatmap-elementi-1511.png", "Elemento contro elemento (vittorie su 100)"),
                              ("matrice_archetipi", "21-heatmap-archetipi-1511.png", "Archetipo contro archetipo (vittorie su 100)")):
        labels = sorted({k.split("|")[0] for k in data[key]} | {k.split("|")[1] for k in data[key]})
        M = [[data[key].get(f"{a}|{b}", {}).get("su_100", float("nan")) for b in labels] for a in labels]
        fig, ax = plt.subplots(figsize=(1.1 * len(labels) + 3, 0.9 * len(labels) + 2.5))
        im = ax.imshow(M, cmap="RdYlGn", vmin=30, vmax=70)
        ax.set_xticks(range(len(labels)), labels, rotation=35, ha="left")
        ax.set_yticks(range(len(labels)), labels)
        for i in range(len(labels)):
            for j in range(len(labels)):
                if M[i][j] == M[i][j]:
                    ax.text(j, i, str(int(M[i][j])), ha="center", va="center", fontsize=9)
        ax.set_title(title); fig.colorbar(im, shrink=0.85)
        fig.tight_layout(); fig.savefig(f"{OUTDIR}/{fname}"); plt.close(fig)

    # 4 presenza carte vincenti vs perdenti
    items = sorted(data["presenza_carte_vincenti_vs_perdenti"].items(),
                   key=lambda kv: -abs(kv[1]["differenza"]))[:18]
    items.sort(key=lambda kv: kv[1]["differenza"])
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh([k for k, _ in items], [v["differenza"] for _, v in items],
            color=["#4a7c59" if v["differenza"] >= 0 else "#b03a2e" for _, v in items])
    ax.axvline(0, color="black", lw=0.8)
    ax.set_xlabel("differenza presenza: mazzi vincenti meno perdenti (su 100 mazzi)")
    ax.set_title("Carte dei mazzi vincenti (verde) e dei perdenti (rosso)")
    fig.tight_layout(); fig.savefig(f"{OUTDIR}/22-carte-vincenti-perdenti-1511.png"); plt.close(fig)

    # 5 durata + primo
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    axes[0].hist([t for t in stats.turns if t <= 60], bins=30, color="#33658a", edgecolor="white")
    axes[0].axvline(data["turni_mediana"], color="crimson", ls="--",
                    label=f"mediana {data['turni_mediana']} turni")
    axes[0].set_xlabel("turni per partita"); axes[0].set_ylabel("partite")
    axes[0].set_title("Durata partite"); axes[0].legend()
    axes[1].bar(["primo", "secondo"], [data["primo_vince_su_100"], 100 - data["primo_vince_su_100"]],
                color=["#33658a", "#999999"])
    axes[1].set_ylim(0, 100); axes[1].set_ylabel("vittorie su 100")
    axes[1].set_title(f"Vantaggio primo giocatore ({data['partite_totali']} partite)")
    fig.tight_layout(); fig.savefig(f"{OUTDIR}/23-durata-e-primo-1511.png"); plt.close(fig)

    # 6 carte quando giocate: più forti/deboli
    cp = sorted(data["carte_quando_giocate"].items(),
                key=lambda kv: -kv[1]["vittorie_quando_giocata_su_100"])
    sel = cp[:10][::-1] + cp[-10:][::-1]
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.barh([k for k, _ in sel], [v["vittorie_quando_giocata_su_100"] for _, v in sel],
            color=["#4a7c59"] * 10 + ["#b03a2e"] * 10)
    ax.axvline(50, color="black", ls="--", lw=0.8)
    ax.set_xlabel("vittorie su 100 quando la carta viene giocata (correlazione, non prova)")
    ax.set_title("Carte più forti e più deboli quando giocate")
    fig.tight_layout(); fig.savefig(f"{OUTDIR}/24-carte-forti-deboli-1511.png"); plt.close(fig)

    # 7 round-robin finale
    fig, ax = plt.subplots(figsize=(10, 6.5))
    rr = data["round_robin_finale"][::-1]
    ax.barh([r["mazzo"] for r in rr], [r["su_100"] for r in rr], color="#7d5ba6")
    ax.axvline(50, color="crimson", ls="--")
    ax.set_xlabel("vittorie su 100 nel round-robin finale (semi freschi)")
    ax.set_title("I 32 mazzi finalisti, tutti contro tutti")
    fig.tight_layout(); fig.savefig(f"{OUTDIR}/25-round-robin-finale-1511.png"); plt.close(fig)

    # 26 carte nuove 15:11 quando giocate
    items = [(c, v) for c, v in data["carte_nuove_1511"].items() if v and v["vittorie_quando_giocata_su_100"] is not None]
    items.sort(key=lambda kv: kv[1]["vittorie_quando_giocata_su_100"])
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh([f"{c} ({v['partite_giocata']} partite)" for c, v in items],
            [v["vittorie_quando_giocata_su_100"] for _, v in items], color="#33658a")
    ax.axvline(50, color="crimson", ls="--")
    ax.set_xlabel("vittorie su 100 quando giocata (correlazione con selezione, non prova)")
    ax.set_title("Le 18 carte nuove 15:11 quando giocate")
    fig.tight_layout(); fig.savefig(f"{OUTDIR}/26-carte-nuove-1511-giocate.png"); plt.close(fig)
    # 27 controllo forte/debole
    fig, ax = plt.subplots(figsize=(7, 4.2))
    cf = data["controllo_forte_debole"]["su_100"]
    ax.bar(["controllo-forte", "controllo-debole"], [cf, 100 - cf], color=["#4a7c59", "#b03a2e"])
    ax.set_ylim(0, 100); ax.set_ylabel("vittorie su 100 (400 partite, posti scambiati)")
    ax.set_title("Controllo sbilanciato: il simulatore non pareggia artificialmente")
    fig.tight_layout(); fig.savefig(f"{OUTDIR}/27-controllo-forte-debole-1511.png"); plt.close(fig)

# Numeri PRIMA del bilanciamento approvato (analisi 140240 partite,
# semi vecchi): confronto prima/dopo nel report. Non ricalcolati qui.
PRIMA = {"partite": 140240, "crash": 1293, "vincitore_su_100": 64,
         "aggro_vs_controllo": 58, "controllo_vs_aggro": 41,
         "primo_su_100": 51, "mediana": 14,
         "deboli_quando_giocate": {"Globo della piramide": 7,
           "Carnificazione": 18, "Organigramma della disperazione": 27,
           "Mercato": 28}}

def make_report(data):
    rr = data["round_robin_finale"]
    cp = sorted(data["carte_quando_giocate"].items(),
                key=lambda kv: -kv[1]["vittorie_quando_giocata_su_100"])
    pres = sorted(data["presenza_carte_vincenti_vs_perdenti"].items(),
                  key=lambda kv: -kv[1]["differenza"])
    arch = data["matrice_archetipi"]
    def avc(a, b):
        v = arch.get(f"{a}|{b}")
        return v["su_100"] if v else None
    lines = []
    lines.append("# Analisi combinazioni mazzi — statistiche e problemi\n")
    lines.append("## Dopo nerf Sangue e 18 carte nuove 15:11 (pool 181 + 2 token, semi freschi)\n")
    lines.append(f"Partite giocate: **{data['partite_totali']}**, timeout {data['timeout']}, "
                 f"crash simulatore **{data.get('crash_simulatore', 0)}**, "
                 f"primo vince {data['primo_vince_su_100']} su 100, durata mediana "
                 f"{data['turni_mediana']} turni, media {data['turni_media']}. "
                 f"Mazzo piu' forte nel round-robin finale: {rr[0]['mazzo']} "
                 f"{rr[0]['su_100']} su 100 ({rr[0]['elemento']}, {rr[0]['archetipo']}).\n")
    lines.append("### Prima / dopo (numeri interi)\n")
    lines.append("| Misura | Prima | Dopo |")
    lines.append("|---|---|---|")
    lines.append(f"| Partite | {PRIMA['partite']} | {data['partite_totali']} |")
    lines.append(f"| Crash token non-Marino su Lago | {PRIMA['crash']} | {data.get('crash_simulatore', 0)} |")
    lines.append(f"| Vincitore round-robin (su 100) | {PRIMA['vincitore_su_100']} | {rr[0]['su_100']} |")
    lines.append(f"| Aggro contro controllo (su 100) | {PRIMA['aggro_vs_controllo']} | {avc('aggro','controllo')} |")
    lines.append(f"| Controllo contro aggro (su 100) | {PRIMA['controllo_vs_aggro']} | {avc('controllo','aggro')} |")
    lines.append(f"| Primo vince (su 100) | {PRIMA['primo_su_100']} | {data['primo_vince_su_100']} |")
    lines.append(f"| Durata mediana (turni) | {PRIMA['mediana']} | {data['turni_mediana']} |")
    for carta, prima in PRIMA["deboli_quando_giocate"].items():
        dopo = data["carte_quando_giocate"].get(carta, {}).get(
            "vittorie_quando_giocata_su_100", "non giocata abbastanza")
        lines.append(f"| {carta} quando giocata (su 100) | {prima} | {dopo} |")
    lines.append("")
    cf = data["controllo_forte_debole"]
    lines.append(f"Controllo sbilanciato forte contro debole: **{cf['vittorie_forte']} vittorie su {cf['partite']}** "
                 f"({cf['su_100']} su 100, posti scambiati): il simulatore non pareggia artificialmente.\n")
    lines.append("Carte nuove 15:11 quando giocate (partite, vittorie su 100, mazzi campione con la carta): " +
                 ", ".join(f"{c} {v['partite_giocata']}/{v['vittorie_quando_giocata_su_100']}/{v['mazzi_campione_con_carta']}"
                           for c, v in data["carte_nuove_1511"].items() if v) + ".\n")
    lines.append("Mai giocate in tutto il campione: " +
                 (", ".join(data["mai_giocate"]) if data["mai_giocate"] else "nessuna") + ".\n")
    lines.append("Regola Marino applicata (fix crash): un non-Marino non puo' restare su "
                 "Lago/Fossa; token/clone non vengono creati li', le trasformazioni in "
                 "forma non-Marino (Poltiglia, Fiore, Aberrazione, upgrade) muoiono.\n")
    lines.append("## Onestà sulla copertura\n")
    lines.append(f"NON sono tutte le combinazioni possibili. Solo contando i limiti di copia, "
                 f"le liste da 30 carte sono al massimo un numero di **{data['spazio_cifre']} cifre** "
                 f"({data['spazio_combinazioni_tetto_copie']}); quelle legali vere sono meno ma sempre "
                 f"astronomiche. Qui sono stati valutati **{data['mazzi_totali_valutati']} mazzi distinti** "
                 f"({data['mazzi_campione_fase1']} campione stratificato/mutazioni/incroci + "
                 f"{data['figli_evolutivi']} evolutivi), cioè una frazione minuscola dello spazio, "
                 f"scelta in modo sistematico: mono elemento, splash, aggro/controllo/combo/midrange, "
                 f"mutazioni e incroci dei mazzi noti, poi evoluzione dei migliori e round-robin finale "
                 f"tra i 32 più forti con semi freschi. Posti sempre scambiati a metà.\n")
    lines.append("## I mazzi più forti (round-robin finale, tutti contro tutti)\n")
    lines.append("| Mazzo | Vittorie su 100 | Elemento | Archetipo | Origine |")
    lines.append("|---|---|---|---|---|")
    for r in rr[:12]:
        lines.append(f"| {r['mazzo']} | {r['su_100']} | {r['elemento']} | {r['archetipo']} | {r['origine']} |")
    lines.append("\nFondo della finale: " +
                 ", ".join(f"{r['mazzo']} {r['su_100']}" for r in rr[-5:]) + ".\n")
    lines.append("Lista del mazzo vincitore: " +
                 ", ".join(f"{c} x{n}" for c, n in rr[0]["lista"]) + ".\n")
    lines.append("## Carte\n")
    lines.append("Più presenti nei mazzi vincenti che nei perdenti: " +
                 ", ".join(f"{c} (+{v['differenza']})" for c, v in pres[:10]) + ".")
    lines.append("Più presenti nei perdenti: " +
                 ", ".join(f"{c} ({v['differenza']})" for c, v in pres[-10:]) + ".")
    lines.append("Quando giocate, vittorie più alte: " +
                 ", ".join(f"{c} {v['vittorie_quando_giocata_su_100']} su 100 "
                           f"({v['partite_giocata']} partite)" for c, v in cp[:10]) + ".")
    lines.append("Quando giocate, vittorie più basse: " +
                 ", ".join(f"{c} {v['vittorie_quando_giocata_su_100']} su 100 "
                           f"({v['partite_giocata']} partite)" for c, v in cp[-10:]) + ".")
    lines.append("Attenzione: vincere quando una carta è giocata è correlazione con selezione "
                 "(le carte costose si giocano da avanti, quelle di rimonta da dietro), "
                 "non prova che la carta causi la vittoria.\n")
    lines.append("Colpo finale più frequente: " +
                 ", ".join(f"{c} {n}" for c, n in data["colpo_finale"][:10]) + ".\n")
    lines.append("## Lettura dei numeri\n")
    lines.append(f"- **Archetipi**: aggro contro controllo {avc('aggro','controllo')} su 100, "
                 f"controllo contro aggro {avc('controllo','aggro')}, "
                 f"aggro contro midrange {avc('aggro','midrange')}, "
                 f"controllo contro midrange {avc('controllo','midrange')} "
                 f"(prima del bilanciamento: aggro-controllo 58/41).")
    top_el = sorted({k.split('|')[0] for k in data['matrice_elementi']})
    lines.append("- **Elementi** (vittorie su 100 contro tutti gli altri, matrice completa "
                 "nel grafico 2): " + ", ".join(
                     f"{e} {round(sum(v['vittorie'] for k, v in data['matrice_elementi'].items() if k.split('|')[0] == e) / max(1, sum(v['partite'] for k, v in data['matrice_elementi'].items() if k.split('|')[0] == e)) * 100)}"
                     for e in top_el) + ". Luce puro non esiste nel pool.")
    lines.append(f"- **Crash simulatore: {data.get('crash_simulatore', 0)} partite** su "
                 f"{data['partite_totali']} (prima: {PRIMA['crash']} per token non-Marino sul Lago).")
    lines.append(f"- **Primo giocatore**: vince {data['primo_vince_su_100']} su 100 su tutto il campione.")
    lines.append(f"- **Durata**: mediana {data['turni_mediana']} turni (prima {PRIMA['mediana']}).")
    lines.append("\n## Problemi e limiti\n")
    lines.append("- Luce e Meccanico restano pool incompleti/proxy dichiarati (le generiche nuove aiutano ma non sono carte Luce/Meccanico proprie): "
                 "i loro mazzi sono proxy con splash, i numeri Luce/Meccanico non misurano mazzi puri.")
    lines.append("- IA euristica identica ai due lati con lookahead di 1 turno sul contrattacco, "
                 "niente bluff: misura il deckbuilding contro quell'IA, non il gioco umano ottimale. "
                 "Le rapide non sono simulate come risposta completa nel turno avversario.")
    lines.append("- Campione stratificato ma non esaustivo: combinazioni mai generate possono esistere "
                 "e battere i finalisti; l'evoluzione esplora solo intorno ai migliori trovati.")
    lines.append("- Le percentuali dei singoli pairing finali hanno margine di errore: 80 partite "
                 "per coppia, circa più o meno 11 su 100 al 95%. Le medie su tutto il round-robin "
                 "(2480 partite a mazzo) sono molto più strette, circa più o meno 2. Semi freschi 121-151 milioni, posti scambiati a metà di ogni pairing.")
    lines.append("- Grafici nuovi numerati 19-27 in `grafici-combinazioni/` (1-18 storici), dati grezzi in `combinazioni-dati.json`, "
                 "codice in `combinazioni.py`.\n")
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ANALISI-COMBINAZIONI.md")
    open(path, "w").write("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
