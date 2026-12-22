"""L'avversario "Difficile": attacca con le creature giuste, difende quando serve e gioca partite intere."""
import dataclasses

import pytest
from paesaggio.azioni import azioni_legali
from paesaggio.config import FormatoPartita
from paesaggio.dati import carica_carte, percorso_carte_predefinito
from paesaggio.ia.rapida import IARapida, difesa_euristica
from paesaggio.regole.combattimento import DichiarazioneAttacco
from paesaggio.stato import Partita
from ia_forte import IAForte
from sessione import LIVELLI, MAZZI_PRONTI, Sessione

CARTE = carica_carte(percorso_carte_predefinito())


def scena(di_turno=0):
    p = Partita.nuova(FormatoPartita(), CARTE, seme=1)
    for g in (0, 1):
        for lane in range(3):
            p.metti_terreno(g, lane, CARTE["Praterie"])
        p.giocatori[g].mazzo = [CARTE["Praterie"]] * 10
    p.turno, p.giocatore_di_turno, p.fase = 1, di_turno, "combattimento"
    return p


def creatura(p, g, lane, att, vita):
    cr = p.metti_creatura(g, lane, dataclasses.replace(CARTE["Maiale"], attacco=att, vita=vita, testo=""))
    cr.mal_evocazione = False
    return cr


def test_attacca_solo_con_chi_non_viene_mangiato():
    p = scena()
    mie = [creatura(p, 0, lane, 2, 2) for lane in range(3)]
    creatura(p, 1, 1, 5, 5)
    az = IAForte(3, 0, None).agisce(p, 0, azioni_legali(p, 0))
    assert az.tipo == "attacco"
    assert {d[0] for d in az.dati} == {mie[0].uid, mie[2].uid}


def test_non_attacca_se_non_conviene():
    p = scena()
    creatura(p, 0, 1, 1, 1)
    creatura(p, 1, 1, 5, 5)
    assert IAForte(3, 0, None).agisce(p, 0, azioni_legali(p, 0)).tipo == "passa"


def test_sacrifica_un_difensore_per_non_perdere():
    p = scena(di_turno=1)
    p.giocatori[0].vita = 6
    nemici = [creatura(p, 1, lane, 3, 9) for lane in (0, 2)]
    for lane in (0, 2):
        creatura(p, 0, lane, 2, 2)
    attacchi = [DichiarazioneAttacco(c.uid, c.lane, "giocatore") for c in nemici]
    assert difesa_euristica(p, attacchi) == {}                 # la regola fissa perderebbe subito la partita
    difese = IAForte(3, 0, None).difende(p, attacchi)
    assert difese
    assert all(c.controllore == 0 and c is p.trova(c.uid) for c in difese.values())


def test_decidere_non_tocca_la_partita():
    p = scena(di_turno=1)
    nemico = creatura(p, 1, 0, 3, 3)
    mia = creatura(p, 0, 0, 3, 3)
    IAForte(3, 0, None).difende(p, [DichiarazioneAttacco(nemico.uid, 0, "giocatore")])
    assert (nemico.danno, mia.danno, p.giocatori[0].vita) == (0, 0, 22)
    assert p.trova(mia.uid) is mia


def test_i_tre_livelli_sono_diversi():
    ia = {k: f(1, 0, list(MAZZI_PRONTI[0]["carte"])) for k, f in LIVELLI.items()}
    assert isinstance(ia["difficile"], IAForte)
    assert type(ia["normale"]) is IARapida
    assert ia["facile"].candidati < ia["normale"].candidati


@pytest.mark.parametrize("seme", [1, 2, 3])
def test_partita_intera_fra_livelli(seme):
    n = len(MAZZI_PRONTI)
    s = Sessione({"giocatori": [{"tipo": "ia", "mazzo": MAZZI_PRONTI[seme % n]["id"], "livello": "difficile"},
                                {"tipo": "ia", "mazzo": MAZZI_PRONTI[(seme * 2 + 1) % n]["id"], "livello": "normale"}], "seme": seme})
    for _ in range(3000):
        if s.fine:
            break
        s.avanza()
    assert s.fine
