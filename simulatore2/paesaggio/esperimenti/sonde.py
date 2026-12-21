"""Task 26: carte sonda, senza testo o con una sola keyword, aggiunte a una copia del pool.

Le carte vere hanno costo, statistiche e testo legati tra loro: una regressione sulle carte vere non sa dire quanto
vale un punto di mana. Le sonde variano una cosa alla volta, quindi i coefficienti sono puliti."""
import dataclasses

from ..carte import registro
from ..dati import ELEMENTI

COSTI = (1, 2, 3, 4, 5, 6)
KEYWORD_SONDA = ("Dolore", "Doppio colpo", "Drenaggio", "Furiosa", "Furtivo", "Incorruttibile", "Indistruttibile",
                 "Letale", "Marino", "Ossessione", "Pacifizzata", "Primo colpo", "Sorpassare", "Trascendenza",
                 "Viaggiare")
CORPI_KEYWORD = ((2, 2, 2), (3, 3, 3))                     # (costo, attacco, vita)
PRODUZIONI = (1, 2, 3, 4, 5)


def corpi():
    """(costo, attacco, vita): per ogni costo c il totale va da c a 3c, bilanciato; a 2c anche sbilanciato."""
    out = set()
    for c in COSTI:
        for t in {max(2, c), max(2, round(1.5 * c)), 2 * c, round(2.5 * c), 3 * c}:
            out.add((c, t // 2, t - t // 2))
            out.add((c, t - t // 2, t // 2))
        if c >= 2:
            out |= {(c, c + c // 2, c - c // 2), (c, c - c // 2, c + c // 2)}
    return sorted(out)


def _creatura(modello, c, a, v, testo=""):
    nome = f"Sonda {c} {a}/{v}" + (f" {testo}" if testo else "")
    return dataclasses.replace(modello, nome=nome, costo={"Generico": c}, attacco=a, vita=v, produzione={}, slot=0,
                               sottotipi=(), difensiva=False, testo=testo, stato="definitiva", alias=())


def _terreno(modello, elemento, n, slot):
    return dataclasses.replace(modello, nome=f"Sonda Terreno {elemento} {n} slot {slot}", costo={}, attacco=0, vita=0,
                               produzione={elemento: n}, slot=slot, sottotipi=(), testo="", stato="definitiva",
                               alias=())


def pool_con_sonde(carte):
    """Una copia del pool con le sonde in più: creature generiche, creature con una keyword, Terreni con 2 slot e
    produzione da 1 a 5, Terreni da 2 mana con 0, 1 e 3 slot."""
    creatura = next(carte[k] for k in sorted(carte) if carte[k].tipo == "Creatura")
    terreno = next(carte[k] for k in sorted(carte) if carte[k].tipo == "Terreno")
    nuove = [_creatura(creatura, *b) for b in corpi()]
    nuove += [_creatura(creatura, *b, testo=k + ".") for b in CORPI_KEYWORD for k in KEYWORD_SONDA]
    for e in ELEMENTI:
        nuove += [_terreno(terreno, e, n, 2) for n in PRODUZIONI] + [_terreno(terreno, e, 2, s) for s in (0, 1, 3)]
    for c in nuove:
        if c.nome not in registro._EFFETTI:
            registro.carta(c.nome)(registro.EffettiCarta)
    return dict(carte) | {c.nome: c for c in nuove}


def dati_sonda(c):
    """Le grandezze da usare nella regressione."""
    return {"costo": c.costo_totale, "statistiche": c.attacco + c.vita, "attacco": c.attacco, "vita": c.vita,
            "keyword": c.testo.rstrip("."), "produzione": sum(c.produzione.values()), "slot": c.slot}
