import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti, iscrivi
from paesaggio.regole.turno import FASI, gioca_turno, puo_agire_fuori_turno, usa_spostamento


def test_2_2_ordine_fasi():
    p = partita_vuota()
    p.giocatori[0].mazzo = [CARTE["Maiale"]] * 5
    viste = []
    iscrivi(p, "inizio_fase", 0, lambda p, e: viste.append(e.dati["fase"]))
    gioca_turno(p, azioni_fase=lambda p, fase: None)
    assert tuple(viste) == FASI
    assert FASI == ("pesca", "inizio", "mantenimenti_speciali", "produzioni", "mantenimenti_normali",
                    "principale", "combattimento", "secondaria", "finale")


def test_2_2_pesca_e_passaggio_turno():
    p = partita_vuota()
    p.giocatori[0].mazzo = [CARTE["Maiale"]] * 5
    p.giocatori[1].mazzo = [CARTE["Maiale"]] * 5
    gioca_turno(p, azioni_fase=lambda p, fase: None)
    assert len(p.giocatori[0].mano) == 1
    assert p.giocatore_di_turno == 1 and p.turno == 2


def test_2_3_ordine_inneschi():
    p = partita_vuota()
    p.giocatore_di_turno = 1
    ordine = []
    iscrivi(p, "prova", 0, lambda p, e: ordine.append("avversario"))
    iscrivi(p, "prova", 1, lambda p, e: ordine.append("di turno A"))
    iscrivi(p, "prova", 1, lambda p, e: ordine.append("di turno B"))
    emetti(p, Evento("prova", {}))
    assert ordine == ["di turno A", "di turno B", "avversario"]
    # il giocatore di turno sceglie l'ordine dei propri
    ordine.clear()
    p.ordina_inneschi = lambda p, g, lista: list(reversed(lista))
    emetti(p, Evento("prova", {}))
    assert ordine == ["di turno B", "di turno A", "avversario"]


def test_2_4_uno_spostamento():
    p = partita_vuota()
    usa_spostamento(p, 0)
    with pytest.raises(AzioneIllegale, match="2.4"):
        usa_spostamento(p, 0)
    p.giocatori[0].mazzo = [CARTE["Maiale"]] * 3
    p.giocatori[1].mazzo = [CARTE["Maiale"]] * 3
    gioca_turno(p, azioni_fase=lambda p, fase: None)
    gioca_turno(p, azioni_fase=lambda p, fase: None)
    usa_spostamento(p, 0)  # nuovo turno: di nuovo disponibile


def test_2_5_turno_avversario():
    assert puo_agire_fuori_turno("magia_rapida")
    assert puo_agire_fuori_turno("rivela_trappola")
    assert puo_agire_fuori_turno("abilita_qualunque")
    for t in ("terreno", "creatura", "struttura", "magia_normale", "trappola", "spostamento"):
        assert not puo_agire_fuori_turno(t)


def test_2_mal_evocazione_finisce_al_proprio_turno():
    p = partita_vuota()
    p.metti_terreno(1, 0, CARTE["Praterie"])
    cr = p.metti_creatura(1, 0, CARTE["Maiale"])
    p.giocatori[0].mazzo = [CARTE["Maiale"]] * 3
    p.giocatori[1].mazzo = [CARTE["Maiale"]] * 3
    gioca_turno(p, azioni_fase=lambda p, fase: None)  # turno del giocatore 0
    assert cr.mal_evocazione
    gioca_turno(p, azioni_fase=lambda p, fase: None)  # turno del giocatore 1
    assert not cr.mal_evocazione
