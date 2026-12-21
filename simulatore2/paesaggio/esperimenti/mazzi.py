"""Gli starter deck: le liste di scripts/main.gd (STARTER_DECKS), 30 carte ciascuna, con il Terreno iniziale.
I nomi delle carte stanno nel file dati starter.json, non nel codice."""
import json
import os

with open(os.path.join(os.path.dirname(__file__), "starter.json"), encoding="utf-8") as _f:
    STARTER_DECKS = json.load(_f)


def mazzo_starter(elemento):
    """(lista di 30 nomi, nome del Terreno iniziale)."""
    m = STARTER_DECKS[elemento]
    nomi = [n for n, q in m["carte"].items() for _ in range(q)]
    return nomi, m["terreno"]
