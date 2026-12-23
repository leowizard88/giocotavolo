"""Task 28: le scelte dentro gli effetti. L'IA prevede con una scelta e poi deve fare proprio quella."""
import random

import pytest
from aiuti import CARTE, partita_vuota
from paesaggio.azioni import Azione, applica, azioni_legali
from paesaggio.carte import registro
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.casuali import mazzo_casuale
from paesaggio.esperimenti.partita import _installa, gioca_partita
from paesaggio.ia.montecarlo import IAMonteCarlo
from paesaggio.ia.rapida import IARapida
from paesaggio.ia.scelte import predefinita, scarti


def scena():
    p = partita_vuota(seme=1)
    for g in (0, 1):
        for lane in range(3):
            p.metti_terreno(g, lane, CARTE["Praterie"])
        p.giocatori[g].mazzo = [CARTE["Praterie"]] * 10
    p.turno, p.giocatore_di_turno, p.fase = 1, 0, "principale"
    return p


@pytest.fixture
def carta_con_scelte(monkeypatch):
    """Una Magia che chiede due cose: chi perde 6 vita e chi perde altre 3 (la prima opzione è sempre quella sbagliata)."""
    def effetto(p, voce):
        from paesaggio.carte.registro import effetti_di  # noqa: F401
        from paesaggio.regole.abilita import scegli
        for tema, n in (("prova_uno", 6), ("prova_due", 3)):
            chi = scegli(p, 0, tema, ["io", "avversario"])
            p.giocatori[0 if chi == "io" else 1].vita -= n
    nome = "Pioggia di meteoriti di carta"
    import dataclasses
    base = next(c for c in CARTE.values() if c.tipo == "Magia normale")
    carta = dataclasses.replace(base, nome=nome, costo={}, testo="Prova.", alias=())
    monkeypatch.setitem(registro._EFFETTI, nome, registro.EffettiCarta(effetto=effetto))
    return carta


@pytest.mark.parametrize("fabbrica", [IARapida, lambda s, g, m: IAMonteCarlo(s, g, m, continuazioni=1)])
def test_l_ia_fa_davvero_la_scelta_che_ha_valutato(carta_con_scelte, fabbrica):
    p = scena()
    p.carte = dict(p.carte) | {carta_con_scelte.nome: carta_con_scelte}
    p.giocatori[0].mano = [carta_con_scelte]
    ia = (fabbrica(5, 0, None), fabbrica(5, 1, None))
    _installa(p, ia)
    legali = [a for a in azioni_legali(p, 0) if a.carta == carta_con_scelte.nome]
    az = ia[0].agisce(p, 0, legali)
    assert az.carta == carta_con_scelte.nome
    applica(p, az, g=0)
    assert [g.vita for g in p.giocatori] == [22, 13]


@pytest.mark.parametrize("seme", range(8))
@pytest.mark.parametrize("fabbrica", [IARapida, lambda s, g, m: IAMonteCarlo(s, g, m, continuazioni=1)])
def test_il_copione_sopravvive_alle_risposte(carta_con_scelte, fabbrica, seme):
    """Prima che la magia si risolva chi l'ha giocata è interrogato anche come risposta (6.6), con una rapida giocabile
    in mano: che passi o che risponda, le scelte già decise per la magia restano quelle."""
    p = scena()
    p.carte = dict(p.carte) | {carta_con_scelte.nome: carta_con_scelte}
    p.metti_creatura(1, 0, CARTE["Maiale"])
    p.giocatori[0].mano = [carta_con_scelte, CARTE["Emorragia"]]
    p.giocatori[0].mana = {"Generico": 1, "Sangue": 1}
    ia = (fabbrica(seme, 0, None), fabbrica(seme, 1, None))
    _installa(p, ia)
    chieste = []

    def rispondi(q, g):
        chieste.append(g)
        a = ia[g].agisce(q, g, azioni_legali(q, g, risposta=True), risposta=True)
        if a.tipo == "passa":
            return False
        applica(q, a, g=g, risolvi=False)
        return True
    p.rispondi = rispondi
    az = ia[0].agisce(p, 0, [a for a in azioni_legali(p, 0) if a.carta == carta_con_scelte.nome])
    applica(p, az, g=0)
    assert 0 in chieste
    assert [g.vita for g in p.giocatori] == [22, 13]


def test_scelta_predefinita_del_colore_serve_alla_mano():
    p = scena()
    p.giocatori[0].mano = [CARTE["Mecenate erbivoro"], CARTE["Cervo felice"]]
    rng = random.Random(1)
    assert predefinita(p, 0, "colore", ["Sangue", "Luce", "Meccanico", "Mente", "Botanico"], rng) == "Botanico"


def test_scelta_predefinita_distrugge_il_peggiore_dei_miei_e_il_migliore_dei_suoi():
    p = scena()
    forte, debole = p.metti_creatura(0, 0, CARTE["Cannibale di pietra"]), p.metti_creatura(0, 0, CARTE["Malumaca"])
    sua, suo = p.metti_creatura(1, 0, CARTE["Malumaca"]), p.metti_creatura(1, 1, CARTE["Cannibale di pietra"])
    rng = random.Random(1)
    assert predefinita(p, 0, "sacrifica", [forte, debole], rng) is debole
    assert predefinita(p, 0, "distruggi", [forte, sua, suo], rng) is suo


def test_scarta_prima_i_terreni_di_troppo_poi_le_carte_piu_care():
    p = scena()
    mano = [CARTE["Maiale"], CARTE["Praterie"], CARTE["Gigante severo"], CARTE["Malumaca"]]
    assert set(scarti(p, 0, mano, 2)) == {1, 2}


def test_partite_intere_senza_errori():
    for s in range(6):
        rng = random.Random(s)
        m = (mazzo_casuale("Mente", CARTE, rng), mazzo_casuale("Sangue", CARTE, rng))
        e = gioca_partita(FormatoPartita(), CARTE, m, s, ia=IARapida)
        assert e.motivo
        assert e.hash_registro == gioca_partita(FormatoPartita(), CARTE, m, s, ia=IARapida).hash_registro
