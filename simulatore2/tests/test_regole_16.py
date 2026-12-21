"""Task 16: interfacce di motore richieste dalle carte del resto del pool."""
import dataclasses

import pytest

import paesaggio.carte.botanico  # noqa: F401
import paesaggio.carte.omini  # noqa: F401
from aiuti import CARTE, partita_vuota
from paesaggio.carte.registro import Attivata, EffettiCarta, _EFFETTI
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword, mana
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.mana import aggiungi_mana, aggiungi_vegetali
from paesaggio.regole.pila import risolvi_cima


def base(terreno="Praterie"):
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            t = p.metti_terreno(g, i, CARTE[terreno])
            t.dati["entrato_turno"] = 0
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
    return p


def crea(p, g, lane, nome):
    cr = campo.entra_creatura(p, g, CARTE[nome], lane)
    cr.mal_evocazione = False
    return cr


def test_mantenimento_con_costo_calcolato_al_momento():
    p = base()
    cr = crea(p, 0, 0, "Maiale")
    cr.dati["mantenimento"] = {"costo": {}, "costo_fn": lambda p, o: {"vegetali": len(list(p.creature(0)))},
                               "tipo": "normale", "cumulativo": False}
    p.giocatori[0].vegetali = 5
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].vegetali == 4 and p.trova(cr.uid) is cr
    crea(p, 0, 1, "Maiale")
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].vegetali == 2


def test_mantenimento_alternativo_di_una_carta_se_il_costo_normale_non_e_pagabile():
    p = base()
    cr = crea(p, 0, 0, "Maiale")
    cr.dati["mantenimento"] = {"costo": {"vita": 99}, "tipo": "normale", "cumulativo": False}
    p.giocatori[0].vegetali = 1
    keyword.MANTENIMENTI_ALTERNATIVI.append(lambda p, g, o: {"vegetali": 1})
    try:
        emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    finally:
        keyword.MANTENIMENTI_ALTERNATIVI.pop()
    assert p.trova(cr.uid) is cr and p.giocatori[0].vegetali == 0


def test_gioca_magia_accetta_la_lane_per_una_creatura():
    p = base()
    c = CARTE["Maiale"]
    p.giocatori[0].mano.append(c)
    aggiungi_mana(p, 0, dict(c.costo))
    abilita.gioca_magia(p, 0, c, lane=1)
    risolvi_cima(p)
    assert [x.lane for x in p.creature(0)] == [1]


def test_lane_legali_con_testo_qualsiasi_terreno():
    p = base("Fiume di sangue")
    c = dataclasses.replace(CARTE["Maiale"], testo="Può essere giocata su qualsiasi Terreno, ignorando l'identità di mana.")
    assert campo.lane_legali(p, 0, CARTE["Maiale"]) == []
    assert campo.lane_legali(p, 0, c) == [0, 1, 2]


def test_vegetali_extra_solo_per_gli_effetti():
    p = base()
    p.giocatori[0].vegetali = 0
    p.capacita = lambda g, risorsa: 20                     # capacità di prova
    mana.VEGETALI_EXTRA.append(lambda p, g: 1 if g == 0 else 0)
    try:
        aggiungi_vegetali(p, 0, 2)
        assert p.giocatori[0].vegetali == 3
        aggiungi_vegetali(p, 0, 2, da_effetto=False)
        assert p.giocatori[0].vegetali == 5
        aggiungi_vegetali(p, 1, 2)
        assert p.giocatori[1].vegetali == 2
    finally:
        mana.VEGETALI_EXTRA.pop()


def test_attivate_temporanee_di_una_creatura_sono_usabili_e_scadono_a_fine_turno():
    p = base()
    cr = crea(p, 0, 0, "Maiale")
    usata = []
    cr.dati["attivate_turno"] = [Attivata("prova", lambda p, o, v, s: usata.append(o), rapida=True)]
    abilita.usa_attivata(p, 0, cr, "prova")
    risolvi_cima(p)
    assert usata == [cr]
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, cr, "prova")


def test_prevenzione_della_distruzione_di_una_struttura():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Granaio"], 0)
    campo.PREVENZIONI_STRUTTURA.append(lambda p, st: True)
    try:
        campo.colpisci_struttura(p, s, None)
        campo.colpisci_struttura(p, s, None)
    finally:
        campo.PREVENZIONI_STRUTTURA.pop()
    assert s in p.giocatori[0].lane[0].strutture and s.colpi == campo.colpi_necessari(s) - 1


def test_copia_di_un_attivata_pagata_con_vegetali():
    p = base()
    cr = crea(p, 0, 0, "Maiale")
    n = []
    cr.dati["attivate_turno"] = [Attivata("v", lambda p, o, v, s: n.append(1), costo={"vegetali": 2}, rapida=True)]
    p.giocatori[0].vegetali = 2
    abilita.COPIE_ATTIVATE.append(lambda p, g, att, costo: costo.get("vegetali", 0) > 0)
    try:
        abilita.usa_attivata(p, 0, cr, "v")
        while p.pila:
            risolvi_cima(p)
    finally:
        abilita.COPIE_ATTIVATE.pop()
    assert n == [1, 1] and p.giocatori[0].vegetali == 0


def test_chi_deve_attaccare_prima_non_puo_essere_dopo_le_altre():
    p = base()
    flo = crea(p, 0, 0, "Florucertola")
    altra = crea(p, 0, 1, "Maiale")
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(flo.uid, 0), DichiarazioneAttacco(altra.uid, 1)], {},
                             ordine=[altra.uid, flo.uid])


def test_chi_deve_attaccare_prima_e_primo_nell_ordine_predefinito():
    p = base()
    ordine = []
    flo = crea(p, 0, 0, "Florucertola")
    altra = crea(p, 0, 1, "Maiale")
    p.fase = "combattimento"
    emetti_originale = campo.emetti
    svolgi_combattimento(p, [DichiarazioneAttacco(altra.uid, 1), DichiarazioneAttacco(flo.uid, 0)], {})
    scambi = [c.carta.nome for c, _ in p.scambi]
    assert scambi[0] == "Florucertola"


def test_arciere_di_mais_lane_laterale_attacca_solo_la_propria_e_mai_la_centrale():
    p = base()
    a = crea(p, 0, 0, "Arciere di mais")
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 1)], {})
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})


def test_arciere_di_mais_al_centro_attacca_una_lane_laterale_e_mai_la_centrale():
    p = base()
    a = crea(p, 0, 1, "Arciere di mais")
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 1)], {})
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 2)], {})


def test_un_attaccante_nella_lane_centrale_puo_attaccare_un_arciere_in_una_lane_laterale():
    p = base()
    arc = crea(p, 1, 0, "Arciere di mais")
    att = crea(p, 0, 1, "Maiale")
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 0)], {att.uid: arc})
    assert arc.danno == att.carta.attacco or p.trova(arc.uid) is None
    p2 = base()
    att2 = crea(p2, 0, 1, "Maiale")
    p2.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p2, [DichiarazioneAttacco(att2.uid, 0)], {})
