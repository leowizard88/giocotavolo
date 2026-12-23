"""Regola 6.6 alla prova peggiore: mentre un Innesco aspetta nella pila, ciò da cui viene o ciò di cui parla lascia il campo.
Mazzi casuali pieni di carte con un Innesco; nessuna eccezione e invarianti sempre vere. SFORZO=n moltiplica le partite."""
import os
import random

import pytest

from aiuti import CARTE
from paesaggio.carte import tutte  # noqa: F401
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti import partita
from paesaggio.invarianti import controlla_invarianti
from paesaggio.regole import campo, keyword, pila
from paesaggio.stato import CreaturaInCampo, StrutturaInCampo

UNICHE = {c.nome: c for c in CARTE.values() if not c.fuori_mazzo}
CON_INNESCO = sorted(n for n, c in UNICHE.items() if "Innesco" in c.testo and c.tipo != "Terreno")
TERRENI = sorted(n for n, c in UNICHE.items() if c.tipo == "Terreno" and not c.iniziale)
RADURE = sorted(n for n, c in UNICHE.items() if c.iniziale)


def mazzo(rng):
    radura = rng.choice(RADURE)
    carte = [radura, *rng.sample(TERRENI, 11)]
    while len(carte) < 40:
        c = UNICHE[rng.choice(CON_INNESCO)]
        if carte.count(c.nome) < (1 if c.leggendaria or c.tipo == "Struttura" else 4):
            carte.append(c.nome)
    return carte, radura


def togli(p, o):
    if p.trova(o.uid) is not o:
        return
    if isinstance(o, CreaturaInCampo):
        keyword.manda_al_cimitero(p, o)
    elif isinstance(o, StrutturaInCampo):
        campo._cade(p, o)
    else:
        keyword._perdi_oggetto(p, o)


@pytest.mark.parametrize("seme", range(4 * int(os.environ.get("SFORZO", 1))))
def test_6_6_un_innesco_regge_anche_se_la_sua_carta_sparisce(seme, monkeypatch):
    rng, vera, violazioni, tolte = random.Random(seme), partita.sceglie_risposta, [], []

    def risposta(ia, p, g):
        v = p.pila[-1] if p.pila else None
        if v is not None and v.tipo == "innesco" and "tolto" not in v.dati and len(p.pila) < 8 and rng.random() < 0.6:
            v.dati["tolto"] = True
            togli(p, rng.choice([v.dati["fonte_oggetto"], *[x for x in v.dati["evento"].dati.values() if hasattr(x, "uid")]]))
            tolte.append(v.carta.nome)
            return None
        return vera(ia, p, g)
    monkeypatch.setattr(partita, "sceglie_risposta", risposta)
    monkeypatch.setattr(pila, "_qualcuno_risponde", lambda p, g: p.rispondi is not None)
    for i in range(12):
        partita.gioca_partita(FormatoPartita(), CARTE, (mazzo(rng), mazzo(rng)), seme * 1000 + i, registra=False,
                              controlla=lambda p: violazioni.extend(controlla_invarianti(p)))
    assert violazioni == [] and len(set(tolte)) > 10
