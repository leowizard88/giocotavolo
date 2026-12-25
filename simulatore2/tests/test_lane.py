"""Regola 1.1: "questa lane" e "qui" sono solo il lato in cui si trova la carta. Chi guarda anche davanti lo scrive: "lane avversaria di fronte"."""
import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.carte import tutte  # noqa: F401
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import campo, keyword
from paesaggio.regole.pila import risolvi_cima
from paesaggio.regole.turno import svolgi_fase

CAVIE = ("Maiale", "Soldato di pietra", "Umano Guerriero", "Omino rosso", "Zombo")
FASI = ("inizio", "mantenimenti_speciali", "produzioni", "mantenimenti_normali", "finale")


def _dopo(carta, dove, azione):
    """Le creature avversarie nella lane `dove`, dopo che `carta`, nella mia lane 1, ha visto succedere `azione`."""
    p = partita_vuota()
    p.turno, p.giocatore_di_turno, p.fase = 6, 0, "principale"
    p.scegli, p.sceglie_pagare = (lambda p, g, tema, opzioni: opzioni[0]), (lambda *a, **k: True)
    for g in p.giocatori:
        for i in range(3):
            p.metti_terreno(g.idx, i, carta if carta.tipo == "Terreno" and (g.idx, i) == (0, 0) else CARTE["Radura"])
        g.mazzo, g.cimitero, g.vegetali, g.ingranaggi = [CARTE["Maiale"]] * 20, [CARTE["Maiale"]] * 3, 4, 4
    if carta.tipo == "Creatura":
        p.metti_creatura(0, 0, carta)
    elif carta.tipo == "Struttura":
        p.metti_struttura(0, 0, carta)
    cavie = [p.metti_creatura(1, dove, CARTE[n]) for n in CAVIE]
    emetti(p, Evento("inizio_fase", {"fase": "principale", "giocatore": 0}))
    if azione == "muore":
        campo._muori(p, cavie[0])
        campo.controlla_morti(p)
    elif azione == "danno":
        keyword.infliggi_danno(p, None, cavie[1], 1)
    elif azione == "counter":
        campo.metti_counter(p, cavie[0], 1)
    elif azione != "resta":
        p.giocatore_di_turno = int(azione == "turno avversario")
        for fase in FASI:
            svolgi_fase(p, fase, lambda *a: None)
    while p.pila:
        risolvi_cima(p)
    return [(p.trova(c.uid) is c, campo.attacco(c), campo.vita_massima(c) - c.danno, sorted(c.keyword),
             sorted(c.dati.get("keyword_aura", ())), sorted(c.stati)) for c in cavie], \
        [(g.vita, g.vegetali, g.ingranaggi, g.conoscenza, sum(g.mana.values()), len(g.mano)) for g in p.giocatori]


@pytest.mark.parametrize("carta", [c for c in CARTE.values() if c.tipo in ("Creatura", "Struttura", "Terreno")],
                         ids=lambda c: c.nome)
def test_1_1_solo_chi_lo_scrive_guarda_la_lane_di_fronte(carta):
    guarda = any(_dopo(carta, 0, a) != _dopo(carta, 2, a)
                 for a in ("resta", "muore", "danno", "counter", "mio turno", "turno avversario"))
    scritto = "lane avversaria di fronte" in carta.testo and "Attacca solo" not in carta.testo
    assert guarda == scritto, carta.testo


def test_1_1_si_chiama_sempre_allo_stesso_modo():
    assert [c.nome for c in CARTE.values() if "lane frontale" in c.testo
            or "di fronte" in c.testo.replace("lane avversaria di fronte", "")] == []
