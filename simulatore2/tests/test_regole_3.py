import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.azioni import applica, sguardi_possibili
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import iscrivi
from paesaggio.regole.mana import (aggiungi_mana, aggiungi_vegetali, brucia_mana, espandi_conoscenza, guarda_mazzo,
                                   paga, paga_vita, produci, puo_pagare, rispetta_capacita)


def test_3_2_parte_elementale():
    p = partita_vuota()
    aggiungi_mana(p, 0, {"Generico": 3})
    assert not puo_pagare(p, 0, {"Mente": 2})
    aggiungi_mana(p, 0, {"Mente": 2})
    assert puo_pagare(p, 0, {"Mente": 2, "Generico": 3})


def test_3_2_generica_con_qualsiasi_mana():
    p = partita_vuota()
    aggiungi_mana(p, 0, {"Sangue": 2, "Botanico": 1})
    assert puo_pagare(p, 0, {"Sangue": 1, "Generico": 2})
    paga(p, 0, {"Sangue": 1, "Generico": 2})
    assert sum(p.giocatori[0].mana.values()) == 0


def test_3_3_generico_solo_parte_generica():
    p = partita_vuota()
    aggiungi_mana(p, 0, {"Generico": 5})
    assert not puo_pagare(p, 0, {"Luce": 1})
    with pytest.raises(AzioneIllegale, match="3.2"):
        paga(p, 0, {"Luce": 1})


def test_3_5_riduzione_minimo_zero():
    p = partita_vuota()
    assert puo_pagare(p, 0, {"Generico": 1}, riduzione=3)
    aggiungi_mana(p, 0, {"Mente": 1})
    assert puo_pagare(p, 0, {"Mente": 1, "Generico": 2}, riduzione=2)
    assert not puo_pagare(p, 0, {"Mente": 2, "Generico": 2}, riduzione=5)  # la parte elementale resta


def test_3_6_a_fine_turno_brucia_solo_il_mana_di_chi_non_e_di_turno():
    p = partita_vuota()
    p.giocatore_di_turno = 0
    aggiungi_mana(p, 0, {"Mente": 2})
    aggiungi_mana(p, 1, {"Sangue": 1})
    chi = []
    iscrivi(p, "prima_di_bruciare", 0, lambda p, e: chi.append(e.dati["giocatore"]))
    brucia_mana(p)
    assert p.giocatori[0].mana == {"Mente": 2} and p.giocatori[1].mana == {}
    assert chi == [1]


def test_3_6_esempio_di_anna_e_bruno_su_turni_veri():
    """Anna produce 6 mana, ne spende 4 e passa; nel turno di Bruno paga una Magia rapida da 2, oppure il mana
    avanzato brucia quando Bruno finisce il turno."""
    from paesaggio.regole.turno import gioca_turno
    for risponde in (True, False):
        p = partita_vuota()
        for g in (0, 1):
            p.giocatori[g].mazzo = [CARTE["Maiale"]] * 5
        for lane in range(3):
            p.metti_terreno(0, lane, CARTE["Praterie"])          # 2 mana ciascuno: 6
        visti = []

        def turno_di_anna(p, fase):
            if fase == "principale":
                assert sum(p.giocatori[0].mana.values()) == 6
                paga(p, 0, {"Generico": 4})

        def turno_di_bruno(p, fase):
            if fase == "principale":
                visti.append(sum(p.giocatori[0].mana.values()))
                if risponde:
                    paga(p, 0, {"Botanico": 2})
                aggiungi_mana(p, 1, {"Sangue": 1})
        gioca_turno(p, turno_di_anna)
        gioca_turno(p, turno_di_bruno)
        assert visti == [2]
        assert p.giocatori[0].mana == {}                         # brucia alla fine del turno di Bruno
        assert p.giocatori[1].mana == {"Sangue": 1}              # quello di Bruno resta per il turno di Anna
        gioca_turno(p, lambda p, fase: None)
        assert p.giocatori[1].mana == {} and sum(p.giocatori[0].mana.values()) == 6     # si riparte da zero


def test_3_6_il_mana_ottenuto_nel_turno_avversario_brucia_alla_fine_di_quel_turno():
    from paesaggio.regole.turno import gioca_turno
    p = partita_vuota()
    for g in (0, 1):
        p.giocatori[g].mazzo = [CARTE["Maiale"]] * 5
    gioca_turno(p, lambda p, fase: aggiungi_mana(p, 1, {"Luce": 1}) if fase == "secondaria" else None)
    assert p.giocatori[1].mana == {}


def test_3_8_vita_pagabile():
    p = partita_vuota()
    p.giocatori[0].vita = 3
    with pytest.raises(AzioneIllegale, match="3.8"):
        paga_vita(p, 0, 4)
    paga_vita(p, 0, 3)
    assert p.giocatori[0].vita == 0 and p.esito.vincitore == 1


def test_3_10_vegetali_oltre_capacita_persi():
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Praterie"])
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    s.capacita["vegetali"] = 4
    aggiungi_vegetali(p, 0, 6)
    aggiungi_vegetali(p, 0, 6)
    assert p.giocatori[0].vegetali == 9                        # 5 di base più i 4 del contenitore


def test_3_10_rinvigorisci():
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Praterie"])
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    s.capacita["vegetali"] = 20
    p.giocatori[0].rinvigorisci = 2
    aggiungi_vegetali(p, 0, 1)
    assert p.giocatori[0].vegetali == 3


def test_3_12_contenitore_rimosso():
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Praterie"])
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    s.capacita["ingranaggi"] = 10
    p.giocatori[0].ingranaggi = 8
    p.giocatori[0].lane[0].strutture.remove(s)
    rispetta_capacita(p, 0)
    assert p.giocatori[0].ingranaggi == 5                      # 3.11: 5 si tengono anche senza contenitori


def test_3_13_espandi_conoscenza():
    p = partita_vuota()
    for _ in range(6):
        espandi_conoscenza(p, 0)
    assert p.giocatori[0].conoscenza == 21 and p.giocatori[0].espansioni == 6


def test_4_3_produzione():
    p = partita_vuota()
    p.turno = 5
    t = p.metti_terreno(0, 0, CARTE["Foresta degli spiriti animali"])
    t.dati["entrato_turno"] = 4
    nuovo = p.metti_terreno(0, 1, CARTE["Praterie"])
    nuovo.dati["entrato_turno"] = 5  # giocato in questo turno: non produce
    produci(p, 0)
    assert p.giocatori[0].mana == {"Luce": 1, "Botanico": 1}


# ---- 3.13: guardare le prime carte del proprio mazzo ---------------------------------------

def _con_conoscenza(n=3):
    p = partita_vuota()
    p.giocatori[0].conoscenza = n
    p.giocatori[0].mazzo = [CARTE[x] for x in ("Maiale", "Emorragia", "Granaio", "Praterie")]     # la cima è in fondo
    return p


def test_3_13_si_guardano_le_prime_x_carte_pagando_x_vita_e_restano_in_ordine():
    p = _con_conoscenza()
    visti = []
    p.osservatore = lambda q, ev: visti.append(ev) if ev.tipo == "mazzo_guardato" else None
    prima, vita = list(p.giocatori[0].mazzo), p.giocatori[0].vita
    assert [c.nome for c in guarda_mazzo(p, 0, 2)] == ["Praterie", "Granaio"]
    assert p.giocatori[0].vita == vita - 2 and p.giocatori[0].mazzo == prima
    assert p.giocatori[0].conoscenza == 3                      # non si spende
    assert visti[0].dati["giocatore"] == 0 and [c.nome for c in visti[0].dati["carte"]] == ["Praterie", "Granaio"]


def test_3_13_una_volta_per_turno_anche_nel_turno_avversario():
    p = _con_conoscenza()
    p.giocatore_di_turno = 1
    guarda_mazzo(p, 0, 1)
    with pytest.raises(AzioneIllegale, match="3.13"):
        guarda_mazzo(p, 0, 1)
    p.turno += 1
    guarda_mazzo(p, 0, 1)


@pytest.mark.parametrize("x", [0, 4, -1])
def test_3_13_x_va_da_1_alla_conoscenza(x):
    with pytest.raises(AzioneIllegale, match="3.13"):
        guarda_mazzo(_con_conoscenza(), 0, x)


def test_3_13_le_azioni_dicono_quante_carte_si_possono_guardare():
    p = _con_conoscenza(9)
    assert [a.scelte for a in sguardi_possibili(p, 0)] == [1, 2, 3, 4]          # nel mazzo ce ne sono 4
    p.giocatori[0].vita = 2
    assert [a.scelte for a in sguardi_possibili(p, 0)] == [1, 2]                # 3.8
    applica(p, sguardi_possibili(p, 0)[0], g=0)
    assert p.giocatori[0].vita == 1 and sguardi_possibili(p, 0) == []
    assert sguardi_possibili(p, 1) == []
