"""Task 22: la prima campagna di misure. Ogni passo scrive i suoi risultati (JSON e HTML) nella cartella indicata.

    python3 -m paesaggio.esperimenti.campagna starter_rapida CARTELLA [partite_per_coppia]
    python3 -m paesaggio.esperimenti.campagna starter_mc CARTELLA [partite_per_coppia] [continuazioni]
    python3 -m paesaggio.esperimenti.campagna formati CARTELLA [partite_per_coppia]
    python3 -m paesaggio.esperimenti.campagna comitato CARTELLA [partite]
"""
import json
import os
import sys
import time

from ..config import FormatoPartita
from ..ia.rapida import IARapida
from .diagnosi import DatiDiagnosi, diagnosi
from .formato import confronta_formati, formati_di_partenza
from .mazzi import STARTER_DECKS, matrice_starter, mazzo_starter
from .rapporto import scrivi_rapporto


def _risultato_a_dict(r):
    return {"misure": r.misure, "per_mazzo": r.per_mazzo,
            "coppie": {f"{a} contro {b}": c.__dict__ for (a, b), c in r.coppie.items()}}


def starter_rapida(cartella, partite=1000, processi=4):
    t = time.time()
    r = matrice_starter(FormatoPartita(), IARapida, partite, processi=processi)
    segn = diagnosi(DatiDiagnosi(esiti=r.esiti))
    dati = _risultato_a_dict(r)
    dati["secondi"] = time.time() - t
    scrivi_rapporto(dati, segn, cartella)
    return r, segn


def starter_mc(cartella, partite=200, continuazioni=4, processi=4):
    import functools
    from ..ia.montecarlo import IAMonteCarlo
    t = time.time()
    r = matrice_starter(FormatoPartita(), functools.partial(IAMonteCarlo, continuazioni=continuazioni), partite,
                        processi=processi)
    dati = _risultato_a_dict(r)
    dati["secondi"] = time.time() - t
    dati["continuazioni"] = continuazioni
    scrivi_rapporto(dati, [], cartella)
    return r


def formati(cartella, partite=100, processi=4):
    t = time.time()
    risultati = confronta_formati(formati_di_partenza(), IARapida, partite, processi=processi)
    dati = {"secondi": time.time() - t, "formati": {
        f"vita {f.vita}, mazzo {f.carte_mazzo}, mano {f.mano}, {'il primo pesca' if f.primo_pesca else 'il primo non pesca'}":
        _risultato_a_dict(r) for f, r in risultati.items()}}
    scrivi_rapporto(dati, [], cartella)
    return risultati


def comitato(cartella, partite=500, processi=4):
    """A/B di Re omino: il Comitato com'era (può prendere anche creature avversarie) e com'è (solo le proprie)."""
    from .ab import Variante, confronto_ab
    from ..carte.varianti_regole import comitato_prima
    t = time.time()
    omini = mazzo_starter("Omini")
    avversari = [mazzo_starter(e) for e in STARTER_DECKS]
    r = confronto_ab(Variante("comitato su qualunque creatura", mazzo=omini, contesto=comitato_prima),
                     Variante("comitato solo sulle proprie", mazzo=omini), avversari, partite, IARapida,
                     processi=processi)
    dati = {"secondi": time.time() - t, "ab": {k: v for k, v in r.__dict__.items()}}
    scrivi_rapporto(dati, [], cartella)
    return r


def carte(cartella, partite=60, elementi=("Luce", "Meccanico"), nomi_extra=(), processi=4):
    """A/B di ogni carta non Terreno degli starter indicati contro una carta neutra dello stesso costo, contro tutti gli
    starter. `nomi_extra`: coppie (starter, carta) in più."""
    from ..ia.rapida import IARapida as ia
    from .diagnosi import ab_carta
    from .esegui import carte_predefinite
    t = time.time()
    pool = carte_predefinite()
    avversari = [mazzo_starter(e) for e in STARTER_DECKS]
    lavori = [(e, n) for e in elementi for n in STARTER_DECKS[e]["carte"] if pool[n].tipo != "Terreno"]
    lavori += list(nomi_extra)
    out = {}
    for e, n in lavori:
        ab = ab_carta(n, mazzo_starter(e), avversari, pool, partite, ia, processi=processi, etichetta=e)
        out[f"{e}: {n}"] = ab.__dict__
        print(f"{e}: {n}: {ab.differenza:+.1f} (±{ab.margine:.1f})", flush=True)
    scrivi_rapporto({"secondi": time.time() - t, "carte": out}, [], cartella)
    return out


if __name__ == "__main__":
    passo, cartella = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else None
    os.makedirs(cartella, exist_ok=True)
    if passo == "starter_rapida":
        starter_rapida(cartella, n or 1000)
    elif passo == "starter_mc":
        starter_mc(cartella, n or 200, int(sys.argv[4]) if len(sys.argv) > 4 else 4)
    elif passo == "formati":
        formati(cartella, n or 100)
    elif passo == "carte":
        carte(cartella, n or 60, tuple(sys.argv[4].split(",")) if len(sys.argv) > 4 else ("Luce", "Meccanico"))
    elif passo == "comitato":
        comitato(cartella, n or 500)
    else:
        raise SystemExit(f"passo sconosciuto: {passo}")
    print(json.dumps({"passo": passo, "cartella": cartella}))
