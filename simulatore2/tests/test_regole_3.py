import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.regole.mana import (aggiungi_mana, aggiungi_vegetali, brucia_mana, espandi_conoscenza,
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


def test_3_6_mana_brucia_per_entrambi():
    p = partita_vuota()
    aggiungi_mana(p, 0, {"Mente": 2})
    aggiungi_mana(p, 1, {"Sangue": 1})
    brucia_mana(p)
    assert sum(p.giocatori[0].mana.values()) == 0 and sum(p.giocatori[1].mana.values()) == 0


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
    aggiungi_vegetali(p, 0, 3)
    aggiungi_vegetali(p, 0, 3)
    assert p.giocatori[0].vegetali == 4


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
    assert p.giocatori[0].ingranaggi == 0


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
