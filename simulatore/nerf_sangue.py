#!/usr/bin/env python3
"""Validazione nerf Sangue Leonardo 2026-12-20: Zombo 2 Sangue,
Sacrificio +2 mana, Emorragia 1 Sangue+1 Generico, Pianura produce 3.
2000 partite per matchup, posti scambiati, semi freschi 2026122200.
Prima = baseline ablazioni (semi 2026122100): Botanico 90, Mente 81,
Luce proxy 91, Meccanico proxy 94 su 100."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from simulatore import run

PRIMA = {"botanico": 90, "mente": 81, "luce": 91, "meccanico": 94}
AVVERSARI = ["botanico", "mente", "luce", "meccanico"]

def main():
    out = {"semi_base": 2026122200, "partite_per_matchup": 2000,
           "prima_su_100": PRIMA, "matchup": {}}
    for b in AVVERSARI:
        r = run(2000, 2026122200, deck_a="sangue", deck_b=b,
                swap_seats=True, paired_seeds=True, workers=2)
        vinte = r["vittorie_per_mazzo"].get("sangue", 0)
        out["matchup"][f"sangue vs {b}"] = {
            "vittorie_sangue": vinte, "su_100": round(100 * vinte / 2000),
            "turni_mediana": r["turni_mediana"], "timeout": r["timeout"],
            "crash": r.get("crash", 0)}
        print(b, vinte, out["matchup"][f"sangue vs {b}"]["su_100"],
              "mediana", r["turni_mediana"], "timeout", r["timeout"], flush=True)
    here = os.path.dirname(__file__)
    with open(os.path.join(here, "nerf-sangue-validazione.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    labels = [b + (" (proxy)" if b in ("luce", "meccanico") else "") for b in AVVERSARI]
    prima = [PRIMA[b] for b in AVVERSARI]
    dopo = [out["matchup"][f"sangue vs {b}"]["su_100"] for b in AVVERSARI]
    x = range(len(AVVERSARI))
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar([i - 0.2 for i in x], prima, width=0.4, label="Prima", color="#c98a8a")
    ax.bar([i + 0.2 for i in x], dopo, width=0.4, label="Dopo nerf", color="#8b1a1a")
    ax.axhline(50, color="black", linewidth=1)
    for i, v in enumerate(prima): ax.text(i - 0.2, v + 1, str(v), ha="center")
    for i, v in enumerate(dopo): ax.text(i + 0.2, v + 1, str(v), ha="center")
    ax.set_xticks(list(x)); ax.set_xticklabels(labels)
    ax.set_ylim(0, 100); ax.set_ylabel("Vittorie Sangue su 100 (2000 partite)")
    ax.set_title("Nerf Sangue 2026-12-20 — prima/dopo, semi freschi")
    ax.legend(); fig.tight_layout()
    d = os.path.join(here, "grafici-combinazioni"); os.makedirs(d, exist_ok=True)
    fig.savefig(os.path.join(d, "18-nerf-sangue-prima-dopo.png"), dpi=150)
    print("grafico 18 salvato")

if __name__ == "__main__":
    main()
