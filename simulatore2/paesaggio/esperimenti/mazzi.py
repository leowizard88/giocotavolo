"""Gli starter deck: le liste di scripts/main.gd (STARTER_DECKS), 30 carte ciascuna, con il Terreno iniziale.
I nomi delle carte stanno nel file dati starter.json, non nel codice."""
import json
import os
from dataclasses import dataclass, field

from .esegui import Compito, carte_predefinite, esegui
from .misure import aggrega, margine95

with open(os.path.join(os.path.dirname(__file__), "starter.json"), encoding="utf-8") as _f:
    STARTER_DECKS = json.load(_f)


def mazzo_starter(elemento):
    """(lista di 30 nomi, nome del Terreno iniziale)."""
    m = STARTER_DECKS[elemento]
    nomi = [n for n, q in m["carte"].items() for _ in range(q)]
    return nomi, m["terreno"]


# ---- la matrice degli starter (Task 20) -------------------------------------------------------------------------


@dataclass
class CoppiaRisultato:
    """Gli starter a e b: vittorie di ciascuno (su tutti i posti), pareggi, e chi inizia."""
    partite: int
    vittorie_a: int
    vittorie_b: int
    pareggi: int
    perc_a: float            # percentuale di vittoria di a sulle partite decise
    margine_a: float         # margine al 95%, in punti
    vittorie_primo: int
    partite_decise: int


@dataclass
class Risultato:
    coppie: dict = field(default_factory=dict)       # (a, b) -> CoppiaRisultato, con a <= b nell'ordine degli starter
    per_mazzo: dict = field(default_factory=dict)    # starter -> (percentuale, margine) contro gli altri starter
    misure: dict = field(default_factory=dict)       # misure aggregate di tutte le partite
    esiti: list = field(default_factory=list)


def mazzo_per_formato(elemento, formato, carte):
    """Lo starter, portato al numero di carte del formato (vedi `adatta_mazzo`)."""
    nomi, terreno = mazzo_starter(elemento)
    if len(nomi) != formato.carte_mazzo:
        from .formato import adatta_mazzo
        nomi = adatta_mazzo(nomi, formato.carte_mazzo, carte)
    return nomi, terreno


def matrice_starter(formato, ia, partite_per_coppia=1000, semi=None, processi=4, elementi=None, carte=None, mazzi=None,
                    speculari=True):
    """Tutte le coppie di starter (compresa la partita speculare), `partite_per_coppia` partite ciascuna con i
    mazzi che si scambiano di posto a ogni partita; chi inizia lo decide il seme. `semi` è la lista dei semi di base.
    `carte` è un pool diverso da quello del progetto, `mazzi` sostituisce le liste ({starter: (nomi, Terreno)})."""
    pool = carte
    carte = carte or carte_predefinite()
    mazzi = mazzi or {}
    elementi = tuple(elementi or STARTER_DECKS)
    semi = list(semi if semi is not None else range(partite_per_coppia))[:partite_per_coppia]
    coppie = [(a, b) for i, a in enumerate(elementi) for b in elementi[i:] if speculari or a != b]
    tutte = [(a, b) for i, a in enumerate(elementi) for b in elementi[i:]]
    indice = {c: i for i, c in enumerate(tutte)}         # il seme di una coppia non dipende da `speculari`
    compiti = []
    for a, b in coppie:
        da, db = (mazzi.get(e) or mazzo_per_formato(e, formato, carte) for e in (a, b))
        for k, s in enumerate(semi):
            posti = (da, db) if k % 2 == 0 else (db, da)
            compiti.append(Compito(formato, posti, int(s) * 1009 + indice[a, b], ia, carte=pool, etichetta=(a, b, k % 2)))
    esiti = esegui(compiti, processi)
    r = Risultato(esiti=esiti)
    contro_altri = {e: [0, 0] for e in elementi}             # vittorie, partite decise contro altri starter
    for (a, b) in coppie:
        mie = [x for x in esiti if x.etichetta[:2] == (a, b)]
        va = vb = pari = vp = 0
        for x in mie:
            posto_a = x.etichetta[2]                          # 0: a al posto 0
            if x.vincitore is None:
                pari += 1
                continue
            if x.vincitore == x.primo:
                vp += 1
            if x.vincitore == posto_a:
                va += 1
            else:
                vb += 1
        decise = va + vb
        r.coppie[(a, b)] = CoppiaRisultato(len(mie), va, vb, pari, 100.0 * va / decise if decise else 0.0,
                                           margine95(va, decise), vp, decise)
        if a != b:
            contro_altri[a][0] += va
            contro_altri[a][1] += decise
            contro_altri[b][0] += vb
            contro_altri[b][1] += decise
    for e, (v, n) in contro_altri.items():
        r.per_mazzo[e] = (100.0 * v / n if n else 0.0, margine95(v, n))
    r.misure = aggrega([x.misure for x in esiti])
    return r
