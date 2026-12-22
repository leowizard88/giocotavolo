"""Regola 6.3 per le IA: fare mana con le proprie abilità (i Cristalli) quando serve a pagare qualcosa che vale la pena."""
import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.azioni import applica, azioni_per_ia
from paesaggio.carte import tutte  # noqa: F401
from paesaggio.eventi import Evento, emetti
from paesaggio.esperimenti.partita import _installa, sceglie_risposta
from paesaggio.ia.montecarlo import IAMonteCarlo
from paesaggio.ia.rapida import IARapida
from paesaggio.regole import abilita, campo
from paesaggio.regole.mana import aggiungi_mana

FABBRICHE = [IARapida, lambda s, g, m: IAMonteCarlo(s, g, m, continuazioni=1)]


def scena(fase="principale", di_turno=0):
    p = partita_vuota(seme=1)
    for g in (0, 1):
        for lane in range(3):
            p.metti_terreno(g, lane, CARTE["Praterie"])
        p.giocatori[g].mazzo = [CARTE["Praterie"]] * 10
    p.turno, p.giocatore_di_turno, p.fase = 5, di_turno, fase
    return p


@pytest.mark.parametrize("fabbrica", FABBRICHE)
def test_l_ia_usa_un_cristallo_per_giocare_una_creatura(fabbrica):
    """Nella Fase Secondaria, l'ultima occasione del turno: prima, per la Monte Carlo, aspettare vale uguale."""
    p = scena("secondaria")
    carta = CARTE["Bombospino"]
    p.giocatori[0].mano = [carta]
    aggiungi_mana(p, 0, {e: n for e, n in carta.costo.items() if e != "Generico"})
    aggiungi_mana(p, 0, {"Generico": carta.costo.get("Generico", 0) - 1})
    abilita.crea_cristalli(p, 0, 1, "prova")
    ia = fabbrica(5, 0, None)
    _installa(p, (ia, fabbrica(5, 1, None)))
    legali = azioni_per_ia(p, 0)
    con = [a for a in legali if a.carta == carta.nome]
    assert con and all(len(a.mana) == 1 for a in con)
    az = ia.agisce(p, 0, legali)
    assert az in con
    applica(p, az, g=0)
    assert [c.carta for c in p.creature(0)] == [carta] and p.giocatori[0].reliquiario == [] and p.giocatori[0].mana == {}


@pytest.mark.parametrize("fabbrica", FABBRICHE)
def test_il_cristallo_da_il_colore_che_manca(fabbrica):
    p = scena("secondaria")
    p.giocatori[0].mano = [CARTE["Bombospino"]]
    aggiungi_mana(p, 0, {"Meccanico": 1})
    abilita.crea_cristalli(p, 0, 1, "prova")
    ia = fabbrica(5, 0, None)
    _installa(p, (ia, fabbrica(5, 1, None)))
    az = ia.agisce(p, 0, azioni_per_ia(p, 0))
    assert az.carta == "Bombospino" and az.mana
    applica(p, az, g=0)
    assert [c.carta.nome for c in p.creature(0)] == ["Bombospino"] and p.giocatori[0].mana == {}


def test_se_il_mana_basta_i_cristalli_non_si_toccano():
    p = scena()
    p.giocatori[0].mano = [CARTE["Maiale"]]
    aggiungi_mana(p, 0, {"Botanico": 5})
    abilita.crea_cristalli(p, 0, 2, "prova")
    assert all(a.mana == () for a in azioni_per_ia(p, 0))


@pytest.mark.parametrize("fabbrica", FABBRICHE)
def test_l_ia_usa_un_cristallo_per_rispondere(fabbrica):
    p = scena("secondaria", di_turno=1)
    p.giocatori[0].mano = [CARTE["Emorragia"]]
    bersaglio = p.metti_creatura(1, 0, CARTE["Paladino di Combrance"])
    bersaglio.counter.clear()
    costo = CARTE["Emorragia"].costo
    aggiungi_mana(p, 0, {e: n for e, n in costo.items() if e != "Generico"})
    manca = costo.get("Generico", 0)
    if not manca:                                                # tutto colorato: il Cristallo sceglie il colore
        p.giocatori[0].mana = {e: n - 1 for e, n in costo.items() if n > 1}
    abilita.crea_cristalli(p, 0, max(1, manca), "prova")
    ia = fabbrica(5, 0, None)
    _installa(p, (ia, fabbrica(5, 1, None)))
    az = sceglie_risposta(ia, p, 0)
    assert az is not None and az.carta == "Emorragia" and az.mana
    applica(p, az, g=0)
    assert p.giocatori[0].reliquiario == []


def test_l_ia_usa_un_cristallo_per_non_perdere_una_creatura():
    p = scena("mantenimenti_normali")
    golem = campo.entra_creatura(p, 0, CARTE["Golem schizofrenico"], 0)
    abilita.crea_cristalli(p, 0, 1, "prova")
    _installa(p, (IARapida(5, 0, None), IARapida(5, 1, None)))
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.trova(golem.uid) is golem and p.giocatori[0].reliquiario == []


def test_una_persona_non_vede_le_azioni_con_il_mana_dentro():
    from paesaggio.azioni import azioni_legali
    p = scena()
    p.giocatori[0].mano = [CARTE["Bombospino"]]
    aggiungi_mana(p, 0, {"Botanico": 1})
    abilita.crea_cristalli(p, 0, 1, "prova")
    assert all(a.mana == () for a in azioni_legali(p, 0)) and any(a.mana for a in azioni_per_ia(p, 0))
