"""Task 54: come l'IA usa le carte approvate il 22 dicembre. Prove sulla situazione, non sui nomi: l'IA non conosce i nomi."""
import random

from paesaggio.azioni import PASSA, azioni_legali
from paesaggio.eventi import Evento, emetti
from paesaggio.ia.rapida import IARapida
from paesaggio.ia.scelte import paga_predefinito, predefinita
from paesaggio.ia.valutazione import valuta
from paesaggio.ia.vista import vista_di
from paesaggio.regole import abilita, keyword
from test_carte_nuove import CARTE, ELEMENTI, crea, fede, struttura, tavolo

RNG = random.Random(1)


def scelta(p, g, tema, opzioni):
    return predefinita(p, g, tema, opzioni, RNG)


def ia(g=0, mazzo=("Maiale",)):
    return IARapida(3, g, list(mazzo) * 30, candidati=99)


def usa_lame(p, g=0):
    legali = [a for a in azioni_legali(p, g) if a.tipo in ("attivata", "passa")]
    return ia(g).agisce(p, g, legali) is not PASSA


def test_le_keyword_di_un_turno_si_pagano_solo_quando_la_creatura_puo_attaccare():
    p = tavolo()
    cr = crea(p, 0, 0, "Areoplanino di carta di lame")
    p.giocatori[0].ingranaggi = 3
    assert usa_lame(p)
    for cambia in (lambda: setattr(p, "fase", "secondaria"), lambda: setattr(cr, "mal_evocazione", True),
                   lambda: setattr(p, "giocatore_di_turno", 1)):
        w_fase, w_mal, w_g = p.fase, cr.mal_evocazione, p.giocatore_di_turno
        cambia()
        assert not usa_lame(p)
        p.fase, cr.mal_evocazione, p.giocatore_di_turno = w_fase, w_mal, w_g


def test_gli_ingranaggi_del_mantenimento_non_si_bruciano():
    p = tavolo()
    crea(p, 0, 0, "Areoplanino di carta di lame")
    crea(p, 0, 1, "Singolo bestione frammentario")
    p.giocatori[0].ingranaggi = 3
    assert not usa_lame(p)
    p.giocatori[0].ingranaggi = 4
    assert usa_lame(p)


def test_un_token_da_1_ingranaggio_si_sacrifica_solo_se_serve_al_mantenimento():
    for creature, atteso in (((), False), (("Singolo bestione frammentario",), True)):
        p = tavolo()
        for n in creature:
            crea(p, 0, 0, n)
        abilita.crea_token_oggetto(p, 0, CARTE["Frammento"])
        assert usa_lame(p) == atteso


def test_il_mantenimento_della_struttura_si_conta_e_si_paga():
    p = tavolo()
    cr = crea(p, 0, 0, "Maiale")
    s = struttura(p, 0, 0, "Ascensore tubolare", cr)
    p.giocatori[0].vita = 2
    p.fase = "mantenimenti_normali"
    assert paga_predefinito(p, 0, s)
    p.fase = "principale"
    senza = valuta(vista_di(p, 0))
    p.giocatori[0].ingranaggi = 1
    assert valuta(vista_di(p, 0)) > senza + 1                    # con 1 ingranaggio la Struttura resta


def test_griglia_due_gruppi_che_valgono_uguale_e_si_prende_il_piu_caro():
    p = tavolo()
    grande, a, b, c = (crea(p, 0, i % 3, n) for i, n in enumerate(
        ("Babbo Natale Metallizzato", "Drugo", "Omino cannuccia", "Omino di cavi")))
    creature, primo = [grande, a, b, c], []
    while True:
        resto = [x for x in creature if x not in primo]
        x = scelta(p, 0, "griglia_dividi", [None, *resto])
        if x is None:
            break
        primo.append(x)
    vale = {id(x): v for x, v in zip(creature, (8, 5, 4, 2))}
    assert abs(sum(vale[id(x)] for x in primo) - 19 / 2) < 1       # 9 e 10
    assert scelta(p, 1, "griglia_scegli", [[a], [grande]]) == [grande]
    assert scelta(p, 1, "griglia_scegli", [[a, b, c], [grande]]) == [a, b, c]


def test_abaco_si_macina_finche_il_mazzo_e_lungo():
    p = tavolo()
    g = p.giocatori[1]
    assert scelta(p, 1, "abaco", ["vita", "macina"]) == "macina"
    g.mazzo = g.mazzo[:4]
    assert scelta(p, 1, "abaco", ["vita", "macina"]) == "vita"
    g.vita = 2
    assert scelta(p, 1, "abaco", ["vita", "macina"]) == "macina"


def test_babbo_natale_scarta_un_terreno_di_troppo_o_quando_mancano_ingranaggi():
    p = tavolo()
    maiale, terreno = CARTE["Maiale"], CARTE["Praterie"]
    assert scelta(p, 0, "babbo_natale", [None, maiale, terreno]) is terreno        # le tre lane hanno già un Terreno
    assert scelta(p, 0, "babbo_natale", [None, maiale, maiale]) is None
    crea(p, 0, 0, "Singolo bestione frammentario")
    assert scelta(p, 0, "babbo_natale", [None, maiale, maiale]) is maiale
    p.giocatori[0].ingranaggi = 1
    assert scelta(p, 0, "babbo_natale", [None, maiale, maiale]) is None


def test_osserva_manda_in_fondo_i_terreni_solo_quando_bastano():
    p = tavolo()
    maiale, terreno = CARTE["Maiale"], CARTE["Praterie"]
    p.giocatori[0].mano = []
    assert scelta(p, 0, "osserva_in_fondo", [None, maiale, terreno]) is terreno
    assert scelta(p, 0, "osserva_in_fondo", [None, maiale]) is None
    p.giocatori[0].lane[1].terreno = p.giocatori[0].lane[2].terreno = None
    assert scelta(p, 0, "osserva_in_fondo", [None, terreno]) is None


def test_scarta_prima_i_terreni_di_troppo():
    p = tavolo()
    assert scelta(p, 0, "scarta", [CARTE["Maiale"], CARTE["Praterie"]]) is CARTE["Praterie"]
    p.giocatori[0].lane[1].terreno = None
    assert scelta(p, 0, "scarta", [CARTE["Maiale"], CARTE["Praterie"]]) is CARTE["Maiale"]


def test_la_fede_si_valuta_guardando_lo_stadio_che_arriva():
    """Appena arriva la Fede il Terreno è Agnostico e la creatura è più debole, ma a fine turno sarà Credente."""
    p = tavolo()
    crea(p, 0, 0, "Religioso")
    prima = valuta(vista_di(p, 0))
    foto = repr([(c.dati, c.keyword) for c in p.creature()])
    fede(p, 0, 0, "Agnostico")
    con = valuta(vista_di(p, 0))
    assert con > prima - 0.8                                     # senza guardare avanti perderebbe 2,3
    fede(p, 0, 0, "Credente")
    assert valuta(vista_di(p, 0)) > prima + 1
    p.giocatori[0].lane[0].fede = None
    emetti(p, Evento("prova", {}))
    assert repr([(c.dati, c.keyword) for c in p.creature()]) == foto   # guardare avanti non cambia la partita


def test_non_poter_difendere_e_un_peso_e_non_un_vantaggio():
    p = tavolo()
    cr = crea(p, 0, 0, "Drugo")
    prima = valuta(vista_di(p, 0))
    cr.keyword.add("Non può difendere")
    assert valuta(vista_di(p, 0)) < prima


def test_una_lane_protetta_vale_l_attacco_che_ferma():
    p = tavolo()
    for _ in range(3):                                     # 12 di attacco pronti davanti a una lane vuota
        crea(p, 1, 0, "Babbo Natale Metallizzato")
    p.giocatori[0].mana = {e: 2 for e in ELEMENTI}
    p.giocatori[0].mano = [CARTE["Serenizzare"]]
    a = ia().agisce(p, 0, azioni_legali(p, 0))
    assert a.carta == "Serenizzare" and a.bersagli == (p.giocatori[0].lane[0].terreno.uid,)
    p = tavolo()
    p.giocatori[0].mana, p.giocatori[0].mano = {"Luce": 2}, [CARTE["Serenizzare"]]
    assert ia().agisce(p, 0, azioni_legali(p, 0)) is PASSA


def test_educazione_si_da_alla_creatura_avversaria_che_attacca_di_piu():
    p = tavolo(g=1)
    crea(p, 1, 0, "Omino di cavi")
    forte = crea(p, 1, 1, "Singolo bestione frammentario")
    p.giocatori[1].ingranaggi = 5
    p.giocatori[0].mana, p.giocatori[0].mano = {"Mente": 1, "Luce": 1}, [CARTE["Chiedere il permesso"]]
    a = ia().agisce(p, 0, azioni_legali(p, 0, risposta=True), risposta=True)
    assert a.bersagli == (forte.uid,)
    assert not keyword.ha_keyword(forte, "Educazione")
