#!/usr/bin/env python3
"""Perché Sangue risulta così forte? Ablazioni diagnostiche 2026-12-20.

Ogni scenario: Sangue vs Botanico/Mente/Luce proxy/Meccanico proxy,
2000 partite per matchup, posti scambiati, semi accoppiati e FRESCHI
(diversi da matchup_sangue_botanico.py, base 20261220).
Nessun nerf applicato alle carte: patch temporanee in questo processo
(CARDS/BAL/mazzi registrati), ripristinate a fine scenario.

Scenari:
 1 baseline            Sangue attuale
 2 terreni_cap1        produzione Terreni Sangue cappata a 1
 3 senza_zombo_token   via Zombo x4 (sostituti dichiarati) + niente token Zombie
 4 senza_emorragia     via Emorragia x3 (Psicoemorragia non è nel mazzo)
 5 senza_muro_rianimare via Muro di carne x3 e Rianimare x2
 6 interpretazioni_godot Furtivo/Sorpassare come in Godot (tick già allineato)
 7 avversari_ottimizzati miglior candidato anti-Sangue per elemento,
                       scelto su semi di selezione, validato su semi freschi

Uso: python3 ablazioni_sangue.py [partite] [seme]
Scrive ablazioni-sangue.json e grafici 16/17.
"""
import json, os, sys
from collections import Counter
import simulatore as S

OPPONENTS = ["botanico", "mente", "luce", "meccanico"]
ORIG_CARDS = dict(S.CARDS)
ORIG_BAL = dict(S.BAL)
ORIG_DECKS = {k: {"elemento": v["elemento"], "inizio": v["inizio"],
                  "carte": list(v["carte"])} for k, v in S.DECKS.items()}

def reset():
    S.CARDS.clear(); S.CARDS.update(ORIG_CARDS)
    S.BAL.clear(); S.BAL.update(ORIG_BAL)
    for k in list(S.DECKS):
        if k not in ORIG_DECKS:
            del S.DECKS[k]
    for k, v in ORIG_DECKS.items():
        S.DECKS[k] = {"elemento": v["elemento"], "inizio": v["inizio"],
                      "carte": list(v["carte"])}

def patch(name, prod=None):
    t = list(S.CARDS[name])
    if prod is not None:
        t[4] = prod
    S.CARDS[name] = tuple(t)

def variant_deck(name, base, remove, add):
    cards = list(ORIG_DECKS[base]["carte"])
    for c in remove:
        cards.remove(c)
    cards += add
    assert len(cards) == 30, (name, len(cards))
    errs = S.validate_deck(cards)
    assert not errs, (name, errs)
    S.DECKS[name] = {"elemento": ORIG_DECKS[base]["elemento"],
                     "inizio": ORIG_DECKS[base]["inizio"], "carte": cards}
    return name

# --- scenari 1-6: (nome, descrizione, setup) -> nome mazzo Sangue da usare
def setup_baseline():
    return "sangue"

def setup_terreni_cap1():
    for name, card in list(S.CARDS.items()):
        if card[0] == "Terreno" and card[4].get("Sangue", 0) > 1:
            prod = dict(card[4]); prod["Sangue"] = 1
            patch(name, prod=prod)
    return "sangue"

def setup_senza_zombo():
    S.BAL["niente_token_zombie"] = 1
    # sostituti legali dichiarati: Cannibale 2->4, Muro 3->4, Paura 1->2
    return variant_deck("sangue-senza-zombo", "sangue",
                        ["Zombo"] * 4,
                        ["Cannibale di pietra"] * 2 + ["Muro di carne", "Paura"])

def setup_senza_emorragia():
    # Psicoemorragia non è nel mazzo Sangue (richiede Mente): solo Emorragia.
    # sostituti: Sacrificio 2->4, Emomagia 1->2
    return variant_deck("sangue-senza-emorragia", "sangue",
                        ["Emorragia"] * 3,
                        ["Sacrificio del sangue"] * 2 + ["Emomagia"])

def setup_senza_muro_rianimare():
    # sostituti: Cannibale 2->4, Paura 1->3, Vortice 2->3
    return variant_deck("sangue-senza-muro-rianimare", "sangue",
                        ["Muro di carne"] * 3 + ["Rianimare"] * 2,
                        ["Cannibale di pietra"] * 2 + ["Paura"] * 2 +
                        ["Vortice del terrore"])

def setup_godot():
    # Godot: Furtivo difeso solo da Furtive; Sorpassare = danno in eccesso.
    # Tick Fiume/Pianura: già identico (inizio turno controllore, Zombie
    # immuni solo al Fiume) in simulatore e Godot: nessuna differenza.
    S.BAL["furtivo_godot"] = 1
    S.BAL["sorpassare_godot"] = 1
    return "sangue"

SCENARI = [
    ("1_baseline", "Sangue attuale", setup_baseline),
    ("2_terreni_cap1", "Produzione Terreni Sangue cappata a 1", setup_terreni_cap1),
    ("3_senza_zombo_token", "Senza Zombo e senza token Zombie", setup_senza_zombo),
    ("4_senza_emorragia", "Senza Emorragia (Psicoemorragia fuori mazzo)",
     setup_senza_emorragia),
    ("5_senza_muro_rianimare", "Senza Muro di carne e Rianimare",
     setup_senza_muro_rianimare),
    ("6_interpretazioni_godot", "Furtivo/Sorpassare come Godot, tick identico",
     setup_godot),
]

# --- scenario 7: candidati avversari anti-Sangue per elemento
def anti_decks():
    """Registra varianti anti-Sangue; ritorna {elemento: [nomi candidati]}."""
    cand = {
        "botanico": ["botanico", "botanico-aggro", "botanico-controllo",
                     "controllo-forte"],
        "mente": ["mente", "mente-aggro", "mente-controllo"],
        "luce": ["luce", "luce-aggro", "luce-controllo"],
        "meccanico": ["meccanico", "meccanico-aggro", "meccanico-controllo"],
    }
    # Botanico anti: muri 0/4, Furtivo, counter trappola, pump
    cand["botanico"].append(variant_deck(
        "botanico-anti-sangue", "botanico-aggro",
        ["Agricoltore solitario"] * 2 + ["Piccolo uomo verdura"] * 2 +
        ["Lillà oscuro"],
        ["Blob di liane"] * 2 + ["Fantasma silvestre", "Taglio viperico",
         "Crescita disumana"]))
    # Mente anti: rimozioni/counter economici contro Zombo e magie Sangue
    cand["mente"].append(variant_deck(
        "mente-anti-sangue", "mente-controllo",
        ["Ripristino strutture", "Bisturi di mana", "Igiene mentale",
         "Pioggia", "Necronegoziare"],
        ["Inciampare"] * 2 + ["Obliterare", "Manipolazione",
         "Ansiolitico d'emergenza"]))
    cand["mente"].append(variant_deck(
        "mente-anti-sangue-aggro", "mente-aggro",
        ["Elisir abietto", "Agorrare", "Sismocronimetro alato",
         "Cannibale di pietra"],
        ["Inciampare"] * 2 + ["Obliterare"] * 2))
    # Luce anti (proxy): cure, Serenità, Cannibale extra
    cand["luce"].append(variant_deck(
        "luce-anti-sangue", "luce-aggro",
        ["Agricoltore solitario"] * 2 + ["Piccolo uomo verdura"],
        ["Ripristino creature", "Serenità", "Cannibale di pietra"]))
    # Meccanico anti (proxy): più V.C./Olio, Cannibale generico
    cand["meccanico"].append(variant_deck(
        "meccanico-anti-sangue", "meccanico-aggro",
        ["Piccolo uomo verdura"] * 2 + ["Maiale"],
        ["Cannibale di pietra"] * 2 + ["Olio per guarnizioni meccaniche"]))
    return cand

def run_matchup(deck_a, deck_b, n, seed):
    r = S.run(n, seed, deck_a=deck_a, deck_b=deck_b, swap_seats=True,
              paired_seeds=True, workers=4)
    wins_a = r["vittorie_per_mazzo"].get(deck_a, 0)
    eff = dict(r["effetti"])
    played = dict(r["giocate_totali"])
    keys = ["zombo_token", "landa_zombie", "fiume_tick", "pianura_tick",
            "sorpassare", "sorpassare_eccesso", "caveau_danno",
            "sacrificio_sangue", "muro_carne_vita", "vortice_terrore",
            "campi_fango", "creature_morte"]
    return {
        "mazzo_a": deck_a, "mazzo_b": deck_b, "partite": n,
        "vittorie_a": wins_a, "a_su_100": round(100 * wins_a / n),
        "timeout": r["timeout"], "turni_mediana": r["turni_mediana"],
        "primo_su_100": round(r["primo_vince_su_100"]),
        "effetti": {k: eff.get(k, 0) for k in keys},
        "giocate": {c: played.get(c, 0) for c in
                    ["Zombo", "Emorragia", "Muro di carne", "Rianimare",
                     "Pianura lancinante", "Fiume di sangue",
                     "Spinomostro", "Fantasma silvestre"]},
    }

def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 2026122100
    sel_n = max(500, n // 2)
    sel_seed = seed + 777000  # semi di selezione, diversi da validazione
    out = {"partite_per_matchup": n, "seme_validazione": seed,
           "semi": "freschi, accoppiati, posti scambiati",
           "scenari": {}, "selezione_avversari": {}}

    for name, desc, setup in SCENARI:
        reset()
        deck = setup()
        out["scenari"][name] = {"descrizione": desc, "matchup": {}}
        for opp in OPPONENTS:
            m = run_matchup(deck, opp, n, seed)
            out["scenari"][name]["matchup"][opp] = m
            print(f"{name:28s} vs {opp:10s} sangue {m['a_su_100']:3d}/100 "
                  f"mediana {m['turni_mediana']} timeout {m['timeout']}",
                  flush=True)

    # Scenario 7: selezione candidati (semi selezione), poi validazione fresca
    reset()
    cand = anti_decks()
    best = {}
    for element, names in cand.items():
        rows = []
        for deck_b in names:
            m = run_matchup("sangue", deck_b, sel_n, sel_seed)
            rows.append({"candidato": deck_b, "partite": sel_n,
                         "sangue_su_100": m["a_su_100"],
                         "timeout": m["timeout"]})
            print(f"selezione {element:10s} {deck_b:26s} "
                  f"sangue {m['a_su_100']:3d}/100", flush=True)
        out["selezione_avversari"][element] = rows
        best[element] = min(rows, key=lambda r: r["sangue_su_100"])["candidato"]
    out["scenari"]["7_avversari_ottimizzati"] = {
        "descrizione": "Miglior candidato anti-Sangue per elemento "
                       f"(selezione {sel_n} partite, validazione {n} semi freschi)",
        "scelti": best, "matchup": {}}
    for element in OPPONENTS:
        m = run_matchup("sangue", best[element], n, seed)
        out["scenari"]["7_avversari_ottimizzati"]["matchup"][element] = m
        print(f"{'7_avversari_ottimizzati':28s} vs {best[element]:26s} "
              f"sangue {m['a_su_100']:3d}/100 mediana {m['turni_mediana']} "
              f"timeout {m['timeout']}", flush=True)

    reset()
    # delta vs baseline, punti su 100
    base = out["scenari"]["1_baseline"]["matchup"]
    for name, sc in out["scenari"].items():
        sc["delta_vs_baseline"] = {
            opp: sc["matchup"][opp]["a_su_100"] - base[opp]["a_su_100"]
            for opp in OPPONENTS}
        sc["media_su_100"] = round(sum(sc["matchup"][o]["a_su_100"]
                                       for o in OPPONENTS) / len(OPPONENTS))
    out["delta_media_vs_baseline"] = {
        name: sc["media_su_100"] - out["scenari"]["1_baseline"]["media_su_100"]
        for name, sc in out["scenari"].items()}

    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "ablazioni-sangue.json"), "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    grafici(out)
    print("scritto ablazioni-sangue.json + grafici 16/17")
    for name, sc in out["scenari"].items():
        print(name, "media", sc["media_su_100"],
              "delta", out["delta_media_vs_baseline"][name],
              {o: sc["matchup"][o]["a_su_100"] for o in OPPONENTS})

def grafici(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    labels = {
        "1_baseline": "1 Baseline",
        "2_terreni_cap1": "2 Terreni cap 1",
        "3_senza_zombo_token": "3 Senza Zombo/token",
        "4_senza_emorragia": "4 Senza Emorragia",
        "5_senza_muro_rianimare": "5 Senza Muro/Rianimare",
        "6_interpretazioni_godot": "6 Interpretazioni Godot",
        "7_avversari_ottimizzati": "7 Avversari ottimizzati",
    }
    names = list(labels)
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "grafici-combinazioni")
    os.makedirs(d, exist_ok=True)
    # 16: media + delta
    fig, ax = plt.subplots(figsize=(10, 5))
    vals = [out["scenari"][k]["media_su_100"] for k in names]
    cols = ["#8b1a1a"] + ["#555577"] * 5 + ["#2e6b30"]
    ax.barh([labels[k] for k in names][::-1], vals[::-1], color=cols[::-1])
    ax.axvline(50, color="black", linewidth=1)
    for i, (k, v) in enumerate(zip(names[::-1], vals[::-1])):
        delta = out["delta_media_vs_baseline"][k]
        ax.text(v + 1, i, f"{v} ({delta:+d})", va="center")
    ax.set_xlim(0, 110)
    ax.set_xlabel("Vittorie Sangue su 100, media 4 matchup "
                  "(2000 partite ciascuno, delta vs baseline)")
    ax.set_title("Perché Sangue è forte? Ablazioni 2026-12-20")
    fig.tight_layout()
    fig.savefig(os.path.join(d, "16-ablazioni-sangue-media.png"), dpi=150)
    plt.close(fig)
    # 17: dettaglio per avversario
    fig, ax = plt.subplots(figsize=(11, 6))
    x = range(len(names))
    width = 0.2
    for i, opp in enumerate(OPPONENTS):
        vals = [out["scenari"][k]["matchup"][opp]["a_su_100"] for k in names]
        bars = ax.bar([j + (i - 1.5) * width for j in x], vals, width=width,
                      label=opp + (" (proxy)" if opp in ("luce", "meccanico")
                                   else ""))
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1, str(v),
                    ha="center", fontsize=8)
    ax.axhline(50, color="black", linewidth=1)
    ax.set_xticks(list(x))
    ax.set_xticklabels([labels[k] for k in names], rotation=20, ha="right")
    ax.set_ylim(0, 108)
    ax.set_ylabel("Vittorie Sangue su 100")
    ax.set_title("Ablazioni Sangue per avversario (2000 partite, posti scambiati)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(d, "17-ablazioni-sangue-dettaglio.png"), dpi=150)
    plt.close(fig)

if __name__ == "__main__":
    main()
