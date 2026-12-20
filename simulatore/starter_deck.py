#!/usr/bin/env python3
"""Starter deck 30 carte, uno per elemento (Botanico/Mente/Sangue/Luce/Meccanico).

Obiettivo: round-robin tutti contro tutti con ogni pairing 45-55 su 100,
validazione su semi freschi >=2000 partite/pairing, controllo forte/debole.
Identita' coerente: carte non-Terreno con identita' del solo elemento del
mazzo oppure generiche (nessuna identita'); Terreni che producono l'elemento
oppure generici/Qualunque. Splash di altro elemento = 0 salvo dichiarazione
esplicita nei dati (Luce/Meccanico: pool scarso, vedi report).
Ottimizzazione: hill-climbing a swap singoli con semi accoppiati e posti
scambiati, vincoli starter (terreni 6-8, creature >=9, generiche non-Terreno
<=8, firme bloccate). Formato: confronto 30/35/40, vita, mano, primo
pesca/salta, limite mano, sugli starter equilibrati (estensioni 35/40
dichiarate, stessa regola per tutti).
Uso: python3 starter_deck.py [valuta|ottimizza|valida|formato|tutto]
"""
import json, math, random, statistics, sys, time
from collections import Counter
from itertools import combinations
from multiprocessing import Pool

import simulatore as S
from simulatore import CARDS, ctype, ccost, cextra, identity, validate_deck, register_deck

ELEMENTI = ["Botanico", "Mente", "Sangue", "Luce", "Meccanico"]
GENERIC_TERRAINS = {"Lande di cemento", "Cittadella d'argento", "Frutteto del tutto",
                    "Viadotto qualunque", "Sentiero dei miracoli"}

# Firme bloccate: almeno 1 copia deve restare (identita' dello starter).
FIRME = {
 "Botanico": ["Campo agricolo", "Sede del seme", "Lillà oscuro"],
 "Mente": ["Città del risentimento", "Sala studi"],
 "Sangue": ["Fiume di sangue", "Zombo"],
 "Luce": ["Luria", "Paladino di Combrance"],
 "Meccanico": ["Yorkweather City", "Fonderia BioTech", "G.R. Imperfect Machine"],
}
INIZIO = {"Botanico": "Campo agricolo", "Mente": "Città del risentimento",
          "Sangue": "Fiume di sangue", "Luce": "Foresta degli spiriti animali",
          "Meccanico": "Yorkweather City"}

STARTER_V0 = {
 "Botanico": (["Campo agricolo","Praterie","Campi giurati","Serra di Yuva","Mercato",
               "Boschi di sempricerna","Grande tundra piangente"]
  + ["Sede del seme","Falciatore per disabilitazioni","Fontana della beatitudine"]
  + ["Agricoltore solitario"]*3 + ["Piccolo uomo verdura"]*2 + ["Maiale"]*2
  + ["Negania dei Fiori"]*2 + ["Malumaca"]*2 + ["Fauno performativo"]
  + ["Mecenate erbivoro"]*2 + ["Fantasma silvestre","Blob di liane"]
  + ["Lillà oscuro","Taglio viperico","Cubo d'erba","Ritorno all'humus"]),
 "Mente": (["Città del risentimento","Agorà dell'agape","Cava di cristalloidi",
            "Neroinina di Gulliver","Lago di ghiacciavite","Monti dei miracoli",
            "Viadotto qualunque"]
  + ["Sala studi","Torre di controllo","Camera di prismi"]
  + ["Studioso generico"]*2 + ["Anziano"] + ["Fantasma della spazzatura"]*3
  + ["Fantamasma"]*3 + ["Drago volante dei novi pensieri"]*2
  + ["Stregone della solitudine"]
  + ["Bomba mentale","Inciampare","Manipolazione","Multa mentale",
     "Legge imparziale","Pietra di Howller","Endocanalizzatore",
     "Porta sul futuro"]),
 "Sangue": (["Fiume di sangue","Caveau sinistro","Pianura lancinante",
             "Festa delle baccanti","Landa Laida","Campi di fango","Necropoli"]
  + ["Villa Morte","Prigioni di Saegan","Granaio"]
  + ["Zombo"]*2 + ["Muro di carne"]*2 + ["Ragno delle fogne"]*2
  + ["Becchino Benson"]*2 + ["Fumatore incallito"]*2
  + ["Emorragia","Paura","Rianimare","Vortice del terrore","Amuleto spinato",
     "Statua di sangue","Emomagia","Sacrificio del sangue","Contratto vampirico",
     "Valanga di sangue"]),
 # 2026-12-21: Fante x2, Dyo, Kryo, Predicatore (Luce pura; Monastero/
 # W.B. fuori: splash Meccanico). Fuori 1 Rosario/Serenita'/Ripristino/
 # Architettare, Elisir, Accumulatore. Giocattolo eterno dentro.
 "Luce": (["Luria","Rovine proibite","Foresta degli spiriti animali",
           "Monti dei miracoli","Viadotto qualunque","Sentiero dei miracoli"]
  + ["Granaio","Caverna","Fontana della beatitudine"]
  + ["Paladino di Combrance"]*2 + ["Urlatore onesto"]*2 + ["Angelus Novus"]
  + ["Soldato di pietra"]*2 + ["Cannibale di pietra","Sismocronimetro alato"]
  + ["Fante luriano"]*2 + ["Cavaliere di Dyo","Cavaliere di Kryo","Predicatore"]
  + ["Rosario","Serenità","Ripristino creature","Architettare",
     "Cataclisma divino","Confinamento","Giocattolo eterno"]),
 # 2026-12-21: Stazione, R.Z. x3, Volontario x2, S.Z. x2, Prototipo,
 # Axis, Kit, Mina (Meccanico puro; Monastero/Sito/W.B. fuori: splash
 # Luce/Sangue nella produzione/costo). Fuori Soldato x3, Cannibale,
 # Granaio, Terremoto, 1 G.R./Ingegnere, 2 V.C., 2 Olio.
 "Meccanico": (["Yorkweather City","Centrale di produzione R-13","Big EB 7600",
                "Stazione ferroviaria adiacente",
                "Viadotto qualunque","Sentiero dei miracoli","Frutteto del tutto"]
  + ["Fonderia BioTech","Raffinamento BioTech"]
  + ["G.R. Imperfect Machine"]*3 + ["Ingegnere"]*3
  + ["V.C. 34 Il Vagabondo"]*2
  + ["Serie R.Z. Modello d'assalto base"]*3
  + ["Volontario Esperimento BioLib"]*2
  + ["Serie S.Z. Modello di supporto tecnico"]*2
  + ["Prototipo Biolib Mk Ultra: Insuccesso","Axis 001, Macchina di Carne"]
  + ["Kit di disassemblaggio","Mina a elettroni Zap"]
  + ["Olio per guarnizioni meccaniche"]*2),
}

# Starter Omini Leonardo 2026-12-20: multicolore dichiarato (non uno
# starter-elemento): Terreni Sangue/Botanico/Mente/Luce/Meccanico,
# identita' per lane, generiche ovunque. Terreno iniziale Ominopoli.
# Stessa lista in simulatore.DECKS["omini"]; matchup in matchup_omini.py.
STARTER_OMINI = (["Ominopoli","Monti dei miracoli","Luria","Città del risentimento",
                  "Cava di cristalli","Praterie","Yorkweather City"]
 + ["Casa di cura","Bordello immane"]
 + ["Omino rosso"]*2 + ["Omino verde"]*2 + ["Omino blu"]*2
 + ["Omino divertente","Omino nero","Omino pazzo","Omino del bene","Re omino","Omino di cristallo",
    "Omino fantasma","Omino amore","Omino triste"]
 + ["Regolatore MKULTRA","Macina omini","Stampante di omini","Duplicazione"]
 + ["Affetto reciproco"]*2)
INIZIO_OMINI = "Ominopoli"

# Pool candidati per swap: identita' elemento o generiche (niente splash).
def candidate_pool(el):
    out = []
    for n in CARDS:
        if cextra(n).get("token") or cextra(n).get("solo_upgrade") \
           or cextra(n).get("solo_trasformazione") or cextra(n).get("solo_speciale"):
            continue
        if n in ("Ripristino del Paesaggio",  # effetto assente nel simulatore
                 "Lande di cemento", "Cittadella d'argento",  # prod. generica 4-5: fuori dagli starter
                 "Severance", "Rubino dell'immortalità",  # staple generiche omogeneizzanti
                 "Fiore di pietra", "Aberrazione filiforme", "Poltiglia di carne",
                 "Rottami", "Bollicine d'erba"):  # trasformazioni/token, non da mazzo
            continue
        if ctype(n) == "Terreno":
            prod = set(CARDS[n][4])
            if el in prod or prod & {"Generico", "Qualunque"}:
                out.append(n)
        elif identity(n) <= {el}:
            out.append(n)
    return out

def splash_count(cards, el):
    """Carte con identita'/produzione di altro elemento (generiche escluse)."""
    n = 0
    for c in cards:
        if ctype(c) == "Terreno":
            prod = set(CARDS[c][4]) - {"Generico", "Qualunque"}
            if prod and el not in prod: n += 1
        elif identity(c) - {el}:
            n += 1
    return n

def generic_count(cards):
    return sum(1 for c in cards if ctype(c) != "Terreno" and not identity(c))

def constraints_ok(cards, el, size=30):
    if validate_deck(cards, size=size): return False
    cnt = Counter(cards)
    terr = sum(1 for c in cards if ctype(c) == "Terreno")
    crea = sum(1 for c in cards if ctype(c) == "Creatura")
    if not (6 <= terr <= (9 if size>30 else 8)): return False
    if crea < (12 if size>30 else 9): return False
    cap=(11 if el in ("Luce","Meccanico") else 8)+(4 if size>30 else 0)
    if generic_count(cards) > cap: return False
    if splash_count(cards, el) > 0: return False
    if any(cnt[f] < 1 for f in FIRME[el]): return False
    if INIZIO[el] not in cnt: return False
    return True

# --- motore batch: posti scambiati, semi accoppiati -----------------------
def _init(specs):
    for name, (cards, el, inizio) in specs.items():
        S.DECKS[name] = {"elemento": el, "inizio": inizio, "carte": list(cards)}

def _batch(task):
    a, b, seed0, n, kw = task
    wins = Counter(); first = 0; turns = []; timeouts = 0; crashes = []
    distinct = []; played = Counter(); scarti = 0
    card_games = Counter(); card_wins = Counter()
    for i in range(n):
        swapped = i >= n // 2
        da, db = (b, a) if swapped else (a, b)
        seed = seed0 + (i - n // 2 if swapped else i)
        try:
            g = S.play_game(seed, deck_a=da, deck_b=db, **kw)
        except Exception as e:
            crashes.append({"mazzi": [da, db], "seme": seed, "errore": str(e)})
            continue
        turns.append(g.turn)
        distinct.append(len(set(g.players[0].played) | set(g.players[1].played)))
        played.update(g.players[0].played); played.update(g.players[1].played)
        scarti += (g.players[0].effects.get("limite_mano_scarto", 0)
                   + g.players[1].effects.get("limite_mano_scarto", 0))
        if g.winner is None:
            timeouts += 1; continue
        wins[da if g.winner == 0 else db] += 1
        for seat, dn in ((0, da), (1, db)):
            for card in g.players[seat].played:
                card_games[(dn, card)] += 1
                if g.winner == seat: card_wins[(dn, card)] += 1
        if g.winner == 0: first += 1
    return {"a": a, "b": b, "n": n, "wins": dict(wins), "first": first,
            "turns": turns, "timeouts": timeouts, "crashes": crashes,
            "distinct": distinct, "played": dict(played), "scarti_mano": scarti,
            "card_games": {f"{k[0]}|{k[1]}": v for k, v in card_games.items()},
            "card_wins": {f"{k[0]}|{k[1]}": v for k, v in card_wins.items()}}

def evaluate(decks, n, seed0, kw=None, workers=4):
    """decks: {nome: (carte, elemento, inizio)}. Round-robin completo."""
    kw = kw or {}
    names = list(decks)
    tasks = [(a, b, seed0 + 100003 * i, n, kw)
             for i, (a, b) in enumerate(combinations(names, 2))]
    with Pool(workers, initializer=_init, initargs=(decks,)) as pool:
        results = pool.map(_batch, tasks)
    matrix = {a: {} for a in names}
    turns, first, total, timeouts, crashes, distinct = [], 0, 0, 0, [], []
    played = Counter(); scarti = 0; card_games = Counter(); card_wins = Counter()
    for r in results:
        a, b = r["a"], r["b"]
        wa, wb = r["wins"].get(a, 0), r["wins"].get(b, 0)
        matrix[a][b] = {"vittorie": wa, "partite": r["n"],
                        "su_100": round(100 * wa / r["n"], 1)}
        matrix[b][a] = {"vittorie": wb, "partite": r["n"],
                        "su_100": round(100 * wb / r["n"], 1)}
        turns += r["turns"]; distinct += r["distinct"]
        first += r["first"]; total += r["n"]; timeouts += r["timeouts"]
        crashes += r["crashes"]; played.update(r["played"])
        scarti += r["scarti_mano"]
        card_games.update(r.get("card_games", {})); card_wins.update(r.get("card_wins", {}))
    for a in names:
        w = sum(matrix[a][b]["vittorie"] for b in names if b != a)
        g = sum(matrix[a][b]["partite"] for b in names if b != a)
        matrix[a]["_media"] = {"vittorie": w, "partite": g,
                               "su_100": round(100 * w / g, 1)}
    turns_sorted = sorted(turns)
    def pct(q): return turns_sorted[min(len(turns_sorted) - 1, int(q * len(turns_sorted)))]
    return {"matrice": matrix, "partite": total, "primo_su_100": round(100 * first / total, 1),
            "turni_mediana": int(statistics.median(turns)),
            "turni_media": round(statistics.mean(turns), 1),
            "turni_p10": pct(0.10), "turni_p90": pct(0.90),
            "lampo_max10_turni_su_100": round(100 * sum(1 for t in turns if t <= 10) / len(turns), 1),
            "lunghe_min30_turni_su_100": round(100 * sum(1 for t in turns if t >= 30) / len(turns), 1),
            "timeout": timeouts, "crash": crashes,
            "carte_distinte_giocate_media": round(statistics.mean(distinct), 1),
            "scarti_limite_mano_per_partita": round(scarti / total, 2),
            "giocate_totali": played.most_common(),
            "carta_per_mazzo": {k: {"partite_giocata": v,
                "vittorie_su_100": round(100 * card_wins.get(k, 0) / v, 1)}
                for k, v in sorted(card_games.items())}}

def objective(ev, names):
    """Penalita': fuori 45-55 pesa quadratico, deviazione dal 50 lineare."""
    pen = 0.0
    for a, b in combinations(names, 2):
        p = ev["matrice"][a][b]["su_100"]
        pen += max(0.0, abs(p - 50) - 5) ** 2 + 0.3 * abs(p - 50)
    return pen

def print_matrix(ev, names):
    print("        " + "".join(f"{n[:9]:>10}" for n in names) + "     media")
    for a in names:
        row = "".join(f"{ev['matrice'][a][b]['su_100']:>10}" if a != b else f"{'—':>10}"
                      for b in names)
        print(f"{a[:9]:<9}{row}  {ev['matrice'][a]['_media']['su_100']:>7}")
    print(f"primo {ev['primo_su_100']}  mediana {ev['turni_mediana']}  "
          f"p10 {ev['turni_p10']} p90 {ev['turni_p90']}  timeout {ev['timeout']}  "
          f"crash {len(ev['crash'])}  obiettivo {objective(ev, names):.1f}")

def specs(starter):
    return {f"starter-{el.lower()}": (starter[el], el, INIZIO[el]) for el in ELEMENTI}

# --- ottimizzazione --------------------------------------------------------
def evaluate_one(starter, el, n, seed0, kw=None):
    """Solo i 4 pairing del mazzo el (screening candidati)."""
    sp = specs(starter)
    name = f"starter-{el.lower()}"
    tasks = []
    for i, other in enumerate(ELEMENTI):
        if other == el: continue
        tasks.append((name, f"starter-{other.lower()}", seed0 + 100003 * i, n, kw or {}))
    with Pool(4, initializer=_init, initargs=(sp,)) as pool:
        results = pool.map(_batch, tasks)
    out = {}
    for r in results:
        out[r["b"]] = round(100 * r["wins"].get(name, 0) / r["n"], 1)
    return out

def deck_penalty(pcts):
    return sum(max(0.0, abs(p - 50) - 5) ** 2 + 0.3 * abs(p - 50) for p in pcts.values())

def gen_candidates(starter, el, ev, rng, k, size=30):
    """Swap singoli guidati: mazzo debole -> corpo efficiente; forte -> lento."""
    cards = starter[el]
    avg = ev["matrice"][f"starter-{el.lower()}"]["_media"]["su_100"]
    pool = candidate_pool(el)
    cnt = Counter(cards)
    cands = []
    tries = 0
    while len(cands) < k and tries < k * 40:
        tries += 1
        # rimozione: mai firma se copia unica
        removable = [c for c in set(cards)
                     if not (c in FIRME[el] and cnt[c] <= 1)]
        if avg > 53:  # forte: togli efficienti, aggiungi lenti/supporto
            rem_w = [3 if ctype(c) == "Creatura" and CARDS[c][2] >= 2 else 1
                     for c in removable]
            add_pool = [c for c in pool if c not in cnt or cnt[c] < 4]
            add_w = [3 if sum(ccost(c).values()) >= 4 or ctype(c) != "Creatura" else 1
                     for c in add_pool]
        elif avg < 47:  # debole: togli lenti/magie, aggiungi corpo efficiente
            rem_w = [3 if ctype(c) != "Creatura" and ctype(c) != "Terreno" else 1
                     for c in removable]
            add_pool = [c for c in pool if c not in cnt or cnt[c] < 4]
            add_w = [4 if ctype(c) == "Creatura" and CARDS[c][2] >= 2
                     and sum(ccost(c).values()) <= 5 else
                     2 if ctype(c) == "Creatura" else 1 for c in add_pool]
        else:
            rem_w = [1] * len(removable)
            add_pool = [c for c in pool if c not in cnt or cnt[c] < 4]
            add_w = [1] * len(add_pool)
        rem = rng.choices(removable, weights=rem_w)[0]
        add = rng.choices(add_pool, weights=add_w)[0]
        if add == rem: continue
        new = list(cards); new.remove(rem); new.append(add)
        if not constraints_ok(new, el, size=size): continue
        if (rem, add) in [(c[0], c[1]) for c in cands]: continue
        cands.append((rem, add, new))
    return cands

def ottimizza(rounds=6, k=4, n_screen=160, seed_base=220000000, da_correnti=False):
    starter = load_starter() if da_correnti else {el: list(STARTER_V0[el]) for el in ELEMENTI}
    rng = random.Random(20261220)
    history = []
    ev = evaluate(specs(starter), 400, seed0=seed_base)
    print("round 0"); print_matrix(ev, list(specs(starter))); sys.stdout.flush()
    best_obj = objective(ev, list(specs(starter)))
    history.append({"round": 0, "obiettivo": round(best_obj, 1),
                    "medie": {el: ev["matrice"][f"starter-{el.lower()}"]["_media"]["su_100"]
                              for el in ELEMENTI}})
    for rnd in range(1, rounds + 1):
        # candidati per ogni mazzo, screen con semi comuni
        cand_all = []
        for el in ELEMENTI:
            for rem, add, new in gen_candidates(starter, el, ev, rng, k):
                cand_all.append((el, rem, add, new))
        scored = []
        for el, rem, add, new in cand_all:
            trial = dict(starter); trial[el] = new
            pcts = evaluate_one(trial, el, n_screen, seed0=seed_base + rnd * 1000000)
            # penalita' del mazzo + effetto speculare sugli avversari (stessi pairing)
            pen = deck_penalty(pcts)
            scored.append((pen, el, rem, add, new, pcts))
        scored.sort(key=lambda x: x[0])
        # baseline screen dello stato attuale per confronto equo
        base_pen = {}
        for el in ELEMENTI:
            pcts = evaluate_one(starter, el, n_screen, seed0=seed_base + rnd * 1000000)
            base_pen[el] = deck_penalty(pcts)
        applied = []
        # applica al massimo uno swap per mazzo, solo se migliora lo screen
        used = set()
        for pen, el, rem, add, new, pcts in scored:
            if el in used: continue
            if pen < base_pen[el] - 2:
                starter[el] = new; used.add(el)
                applied.append({"elemento": el, "fuori": rem, "dentro": add,
                                "penalita_screen": round(pen, 1),
                                "base_screen": round(base_pen[el], 1),
                                "pairing_screen": pcts})
        ev_new = evaluate(specs(starter), 400, seed0=seed_base + rnd * 777777)
        obj_new = objective(ev_new, list(specs(starter)))
        print(f"round {rnd} applicati {len(applied)} obiettivo {obj_new:.1f} (prima {best_obj:.1f})")
        for a in applied: print("  ", a["elemento"], "-", a["fuori"], "+", a["dentro"])
        print_matrix(ev_new, list(specs(starter))); sys.stdout.flush()
        history.append({"round": rnd, "obiettivo": round(obj_new, 1),
                        "applicati": applied,
                        "medie": {el: ev_new["matrice"][f"starter-{el.lower()}"]["_media"]["su_100"]
                                  for el in ELEMENTI},
                        "starter": {el: sorted(starter[el]) for el in ELEMENTI}})
        ev, best_obj = ev_new, obj_new
        json.dump({"storia": history, "starter": starter},
                  open("starter-ottimizzazione.json", "w"), ensure_ascii=False, indent=1)
        if all(45 <= ev["matrice"][f"starter-{a.lower()}"][f"starter-{b.lower()}"]["su_100"] <= 55
               for a, b in combinations(ELEMENTI, 2)):
            print("tutti i pairing 45-55 allo screen 400"); break
    return starter, history

# --- validazione, controllo, formato --------------------------------------
def load_starter():
    d = json.load(open("starter-ottimizzazione.json"))
    return {el: d["starter"][el] for el in ELEMENTI}

def valida(starter, n=2000, seed0=710000000):
    ev = evaluate(specs(starter), n, seed0=seed0)
    print(f"VALIDAZIONE semi freschi {n}/pairing"); print_matrix(ev, list(specs(starter)))
    # controllo forte/debole: starter Botanico vs controlli esistenti + mirror
    sp = specs(starter)
    sp["controllo-forte"] = (S.DECKS["controllo-forte"]["carte"], "Botanico", "Campo agricolo")
    sp["controllo-debole"] = (S.DECKS["controllo-debole"]["carte"], "Botanico", "Campo agricolo")
    tasks = [("controllo-forte", "controllo-debole", seed0 + 5000001, 2000, {}),
             ("starter-botanico", "controllo-debole", seed0 + 5000002, 1000, {}),
             ("starter-botanico", "controllo-forte", seed0 + 5000003, 1000, {})]
    with Pool(4, initializer=_init, initargs=(sp,)) as pool:
        res = pool.map(_batch, tasks)
    controllo = {}
    for r in res:
        controllo[f"{r['a']} vs {r['b']}"] = {
            "vittorie_a": r["wins"].get(r["a"], 0), "partite": r["n"],
            "a_su_100": round(100 * r["wins"].get(r["a"], 0) / r["n"], 1),
            "timeout": r["timeouts"], "crash": len(r["crashes"])}
        print(controllo[f"{r['a']} vs {r['b']}"])
    return ev, controllo

def extend_deck(cards, el, size):
    """Estensione 35/40 dichiarata, stessa regola per tutti: copie extra
    (max 4) delle carte elemento gia' nel mazzo, creature prima; poi nuove
    carte elemento; poi generiche. Terreni: +1 a 40 se disponibile."""
    deck = list(cards); cnt = Counter(deck)
    pool = candidate_pool(el)
    def prio(c):
        in_deck = cnt[c] > 0
        elem = bool(identity(c) & {el})
        crea = ctype(c) == "Creatura"
        terr = ctype(c) == "Terreno"
        return (0 if terr and size >= 40 and sum(1 for x in deck if ctype(x)=="Terreno") < 8 else 1,
                0 if in_deck else 1, 0 if elem else 1, 0 if crea else 1,
                sum(ccost(c).values()), c)
    while len(deck) < size:
        cand = [c for c in pool
                if cnt[c] < (1 if ctype(c) in ("Terreno", "Struttura")
                             or cextra(c).get("leggendaria") else 4)]
        cand.sort(key=prio)
        add = cand[0]; deck.append(add); cnt[add] += 1
    errs = validate_deck(deck, size=size)
    assert not errs, (el, size, errs)
    return deck

def formato(starter, n=400, seed0=810000000):
    """Griglia formato sugli starter equilibrati. Ogni cella: round-robin
    completo, posti scambiati, semi accoppiati. 40 carte = estensioni
    dichiarate (extend_deck), non lo stesso mazzo diluito."""
    cells = []
    def run_cell(nome, decks, kw, note):
        sp = {f"starter-{el.lower()}": (decks[el], el, INIZIO[el]) for el in ELEMENTI}
        ev = evaluate(sp, n, seed0=seed0 + len(cells) * 1000003, kw=kw)
        cell = {"cella": nome, "note": note, "kw": {k: v for k, v in kw.items()},
                "primo_su_100": ev["primo_su_100"],
                "turni_mediana": ev["turni_mediana"], "turni_media": ev["turni_media"],
                "turni_p10": ev["turni_p10"], "turni_p90": ev["turni_p90"],
                "lampo_max10_su_100": ev["lampo_max10_turni_su_100"],
                "lunghe_min30_su_100": ev["lunghe_min30_turni_su_100"],
                "timeout": ev["timeout"], "crash": len(ev["crash"]),
                "carte_distinte_media": ev["carte_distinte_giocate_media"],
                "scarti_mano_per_partita": ev["scarti_limite_mano_per_partita"],
                "medie_mazzi": {el: ev["matrice"][f"starter-{el.lower()}"]["_media"]["su_100"]
                                for el in ELEMENTI},
                "pairing_min": min(ev["matrice"][f"starter-{a.lower()}"][f"starter-{b.lower()}"]["su_100"]
                                   for a, b in combinations(ELEMENTI, 2)),
                "pairing_max": max(ev["matrice"][f"starter-{a.lower()}"][f"starter-{b.lower()}"]["su_100"]
                                   for a, b in combinations(ELEMENTI, 2))}
        cells.append(cell)
        print(cell); sys.stdout.flush()
        return cell
    d35 = {el: extend_deck(starter[el], el, 35) for el in ELEMENTI}
    d40 = {el: extend_deck(starter[el], el, 40) for el in ELEMENTI}
    run_cell("30 carte, vita 22, mano 5, primo pesca, limite mano 6 (attuale)",
             starter, {}, "baseline")
    run_cell("35 carte, resto uguale", d35, {"deck_size": 35}, "estensioni +5")
    run_cell("40 carte, resto uguale", d40, {"deck_size": 40}, "estensioni +10 (Leonardo: 40)")
    run_cell("40 carte, vita 24", d40, {"deck_size": 40, "life": 24}, "")
    run_cell("40 carte, mano 6", d40, {"deck_size": 40, "hand_size": 6}, "secondo 7")
    run_cell("30 carte, vita 20", starter, {"life": 20}, "")
    run_cell("30 carte, vita 24", starter, {"life": 24}, "")
    run_cell("30 carte, mano 4", starter, {"hand_size": 4}, "secondo 5")
    run_cell("30 carte, mano 6", starter, {"hand_size": 6}, "secondo 7")
    run_cell("30 carte, primo salta pesca", starter, {"first_draws": False}, "")
    run_cell("30 carte, limite mano 5", starter, {"limite_mano": 5}, "")
    run_cell("30 carte, limite mano 7", starter, {"limite_mano": 7}, "")
    run_cell("30 carte, nessun limite mano", starter, {"limite_mano": 99}, "")
    return cells, d35, d40

def export(starter, ev, controllo, cells, d35, d40, storia):
    data = {"starter": {}, "validazione": ev, "controllo_forte_debole": controllo,
            "formato": cells, "storia_ottimizzazione": storia}
    lines = []
    for el in ELEMENTI:
        cards = starter[el]; cnt = Counter(cards)
        order = {"Terreno": 0, "Struttura": 1, "Creatura": 2}
        sorted_cards = sorted(cnt, key=lambda c: (order.get(ctype(c), 3), c))
        data["starter"][el] = {
            "terreno_iniziale": INIZIO[el], "carte": cards,
            "lista": [{"carta": c, "copie": cnt[c], "tipo": ctype(c)} for c in sorted_cards],
            "splash_altro_elemento": splash_count(cards, el),
            "generiche_non_terreno": generic_count(cards),
            "terreni_generici": [c for c in cards if c in GENERIC_TERRAINS],
            "estensione_35": d35[el], "estensione_40": d40[el]}
        lines.append(f"# Starter {el} — terreno iniziale: {INIZIO[el]}")
        for c in sorted_cards:
            lines.append(f"{cnt[c]}x {c}")
        lines.append("")
    json.dump(data, open("starter-deck-dati.json", "w"), ensure_ascii=False, indent=1)
    open("starter-deck-liste.txt", "w").write("\n".join(lines))
    # grafico matrice
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names = ELEMENTI
    M = [[50.0 if a == b else ev["matrice"][f"starter-{a.lower()}"][f"starter-{b.lower()}"]["su_100"]
          for b in names] for a in names]
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(M, vmin=30, vmax=70, cmap="RdYlGn")
    ax.set_xticks(range(5), names, rotation=30, ha="left")
    ax.set_yticks(range(5), names)
    for i in range(5):
        for j in range(5):
            ax.text(j, i, "—" if i == j else f"{M[i][j]:.0f}", ha="center", va="center")
    ax.set_title("Starter deck: vittorie su 100 (riga vs colonna)\nvalidazione semi freschi, posti scambiati")
    fig.colorbar(im, ax=ax, label="su 100")
    fig.tight_layout(); fig.savefig("grafici-combinazioni/31-matrice-starter-deck.png", dpi=150)
    print("export ok")


def ottimizza40(rounds=4, k=4, n_screen=120):
    """Puo' il formato 40 essere riequilibrato? Hill-climbing dalle estensioni."""
    starter = load_starter()
    decks = {el: extend_deck(starter[el], el, 40) for el in ELEMENTI}
    rng = random.Random(404040)
    kw = {"deck_size": 40}
    sp = {f"starter-{el.lower()}": (decks[el], el, INIZIO[el]) for el in ELEMENTI}
    ev = evaluate(sp, 300, seed0=910000000, kw=kw)
    print("40 round 0"); print_matrix(ev, list(sp)); sys.stdout.flush()
    storia = [{"round": 0, "medie": {el: ev["matrice"][f"starter-{el.lower()}"]["_media"]["su_100"] for el in ELEMENTI}}]
    for rnd in range(1, rounds + 1):
        cand = []
        for el in ELEMENTI:
            for rem, add, new in gen_candidates(decks, el, ev, rng, k, size=40):
                cand.append((el, rem, add, new))
        scored = []
        for el, rem, add, new in cand:
            trial = dict(decks); trial[el] = new
            pcts = evaluate_one(trial, el, n_screen, 910000000 + rnd * 1000000, kw=kw)
            scored.append((deck_penalty(pcts), el, rem, add, new))
        base = {}
        for el in ELEMENTI:
            pcts = evaluate_one(decks, el, n_screen, 910000000 + rnd * 1000000, kw=kw)
            base[el] = deck_penalty(pcts)
        used, applied = set(), []
        for pen, el, rem, add, new in sorted(scored, key=lambda x: x[0]):
            if el in used or pen >= base[el] - 2: continue
            decks[el] = new; used.add(el)
            applied.append({"elemento": el, "fuori": rem, "dentro": add})
        sp = {f"starter-{el.lower()}": (decks[el], el, INIZIO[el]) for el in ELEMENTI}
        ev = evaluate(sp, 300, seed0=910000000 + rnd * 777777, kw=kw)
        print(f"40 round {rnd} applicati {len(applied)}"); print_matrix(ev, list(sp))
        for a in applied: print("  ", a)
        sys.stdout.flush()
        storia.append({"round": rnd, "applicati": applied,
                       "medie": {el: ev["matrice"][f"starter-{el.lower()}"]["_media"]["su_100"] for el in ELEMENTI},
                       "mazzi40": decks})
        json.dump({"storia": storia, "mazzi40": decks, "valutazione": ev},
                  open("starter-formato40-ottimizzazione.json", "w"), ensure_ascii=False, indent=1)
    return decks, ev

if __name__ == "__main__":
    for el in ELEMENTI:
        assert constraints_ok(STARTER_V0[el], el), (el, validate_deck(STARTER_V0[el]),
            generic_count(STARTER_V0[el]), splash_count(STARTER_V0[el], el))
    cmd = sys.argv[1] if len(sys.argv) > 1 else "valuta"
    if cmd == "ottimizza40":
        ottimizza40()
    elif cmd == "tutto":
        starter = load_starter()
        ev, controllo = valida(starter)
        cells, d35, d40 = formato(starter, n=300)
        storia = json.load(open("starter-ottimizzazione.json"))["storia"]
        export(starter, ev, controllo, cells, d35, d40, storia)
    elif cmd == "ottimizza":
        ottimizza(rounds=int(sys.argv[2]) if len(sys.argv) > 2 else 6, seed_base=620000000, da_correnti=True)
    elif cmd == "valuta":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 400
        t = time.time()
        ev = evaluate(specs(STARTER_V0), n, seed0=210000000)
        print_matrix(ev, list(specs(STARTER_V0)))
        print(f"{time.time()-t:.0f}s")

