import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti, iscrivi
from paesaggio.regole.mana import aggiungi_mana
from paesaggio.regole.turno import (FASI, gioca_turno, pesca_a_pagamento, puo_agire_fuori_turno,
                                    puo_pescare_a_pagamento, usa_spostamento)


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


# ---- 2.6 pesca a pagamento ---------------------------------------------------------------------------

def in_secondaria(mana, mazzo=3, fase="secondaria"):
    p = partita_vuota()
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, fase
    p.giocatori[0].mazzo = [CARTE["Maiale"]] * mazzo
    aggiungi_mana(p, 0, mana)
    return p


def test_2_6_si_pagano_4_mana_di_qualsiasi_tipo_e_si_pesca_una_carta():
    p = in_secondaria({"Generico": 1, "Botanico": 2, "Sangue": 2})
    viste = []
    iscrivi(p, "carta_pescata", 0, lambda p, e: viste.append(e.dati["giocatore"]))
    pesca_a_pagamento(p, 0)
    gio = p.giocatori[0]
    assert [c.nome for c in gio.mano] == ["Maiale"] and len(gio.mazzo) == 2
    assert sum(gio.mana.values()) == 1
    assert viste == [0]                                    # è una pesca a tutti gli effetti
    assert p.pila == []                                    # non passa dalla pila


def test_2_6_una_volta_per_turno():
    p = in_secondaria({"Botanico": 9})
    pesca_a_pagamento(p, 0)
    with pytest.raises(AzioneIllegale, match="2.6"):
        pesca_a_pagamento(p, 0)
    p.turno += 2
    pesca_a_pagamento(p, 0)
    assert len(p.giocatori[0].mano) == 2


def test_2_6_solo_nella_propria_secondaria_a_pila_vuota_e_con_carte_nel_mazzo():
    for fase in FASI:
        p = in_secondaria({"Botanico": 4}, fase=fase)
        assert puo_pescare_a_pagamento(p, 0) == (fase == "secondaria"), fase
    p = in_secondaria({"Botanico": 4})
    aggiungi_mana(p, 1, {"Botanico": 4})
    p.giocatori[1].mazzo = [CARTE["Maiale"]]
    assert not puo_pescare_a_pagamento(p, 1)               # non è il suo turno
    p.pila.append(object())
    assert not puo_pescare_a_pagamento(p, 0)
    p.pila.clear()
    p.giocatori[0].mazzo = []
    with pytest.raises(AzioneIllegale, match="2.6"):
        pesca_a_pagamento(p, 0)
    assert p.esito is None and p.giocatori[0].mana == {"Botanico": 4}
    p = in_secondaria({"Botanico": 3})
    with pytest.raises(AzioneIllegale, match="2.6"):
        pesca_a_pagamento(p, 0)


def test_2_6_e_fra_le_azioni_legali_e_le_riduzioni_di_costo_non_contano():
    from paesaggio.azioni import Azione, applica, azioni_legali
    from paesaggio.carte import tutte  # noqa: F401
    p = in_secondaria({"Mente": 3})
    p.metti_terreno(0, 0, CARTE["Radura della mente"])
    p.metti_creatura(0, 0, CARTE["Sentinella metaforica"])   # le carte Mente costano 1 mana generico in meno
    assert Azione("pesca_pagata") not in azioni_legali(p, 0)
    aggiungi_mana(p, 0, {"Mente": 1})
    assert Azione("pesca_pagata") in azioni_legali(p, 0)
    applica(p, Azione("pesca_pagata"))
    assert len(p.giocatori[0].mano) == 1 and p.giocatori[0].mana == {}
    assert Azione("pesca_pagata") not in azioni_legali(p, 0)


def test_2_6_la_carta_pescata_si_puo_giocare_subito():
    from paesaggio.azioni import Azione, applica, azioni_legali
    from paesaggio.carte import tutte  # noqa: F401
    p = in_secondaria({"Botanico": 9})
    p.metti_terreno(0, 0, CARTE["Praterie"])
    applica(p, Azione("pesca_pagata"))
    assert Azione("gioca", carta="Maiale", lane=0) in azioni_legali(p, 0)
