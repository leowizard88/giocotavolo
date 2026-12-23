"""Le 7 carte Sangue approvate il 23 dicembre, Duplodiota a 2 mana e i ritocchi al Botanico (3.10 e sei carte)."""
import pytest

from aiuti import CARTE
from paesaggio.azioni import Azione, applica, azioni_legali
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.mana import aggiungi_vegetali
from test_carte_nuove import ELEMENTI, crea, nomi, struttura, tavolo

SANGUE = ["Ombra del notturno", "Don Gately", "Yurakren", "Zorakren", "Aborto ambulante", "Esiliatore", "Jorren di Mira"]


def assalto(p, cr, difensore=None):
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(cr.uid, cr.lane)], {cr.uid: difensore} if difensore else {})


def rispondi(p, **risposte):
    p.scegli = lambda p, g, tema, o: risposte[tema](o) if tema in risposte else o[0]


def test_costi_e_valori():
    attesi = {"Ombra del notturno": ({"Sangue": 2, "Generico": 1}, 0, 3), "Don Gately": ({"Sangue": 2, "Generico": 2}, 4, 3),
              "Yurakren": ({"Sangue": 2}, 2, 2), "Zorakren": ({"Sangue": 2}, 2, 1), "Aborto ambulante": ({"Sangue": 1}, 1, 1),
              "Esiliatore": ({"Sangue": 2, "Generico": 2}, 1, 4), "Jorren di Mira": ({"Sangue": 2}, 1, 2)}
    assert {n: (CARTE[n].costo, CARTE[n].attacco, CARTE[n].vita) for n in SANGUE} == attesi
    assert all("Trascendenza" in CARTE[n].keyword_stampate for n in ("Yurakren", "Zorakren"))
    assert all("Letale" in CARTE[n].keyword_stampate for n in ("Aborto ambulante", "Esiliatore"))


def test_ombra_del_notturno_attacca_con_le_magie_in_mano():
    p = tavolo()
    cr = crea(p, 0, 0, "Ombra del notturno")
    p.giocatori[0].mano = [CARTE["Emorragia"], CARTE["Rendere luce"], CARTE["Maiale"], CARTE["Taglio viperico"]]
    assert attacco(cr) == 0
    vita = p.giocatori[1].vita
    assalto(p, cr)
    assert p.giocatori[1].vita == vita - 3 and attacco(cr) == 3
    p.giocatori[0].mano = []
    assert attacco(cr) == 3                                    # il conto si fa una volta, quando attacca
    emetti(p, Evento("fine_turno", {"giocatore": 0}))


def test_don_gately_muore_e_paga_1_vita_e_pesca():
    p = tavolo()
    vita, n = p.giocatori[0].vita, len(p.giocatori[0].mano)
    keyword.sacrifica(p, crea(p, 0, 0, "Don Gately"))
    assert p.giocatori[0].vita == vita - 1 and len(p.giocatori[0].mano) == n + 1


def test_yurakren_fa_scartare_una_carta_se_c_e():
    p = tavolo()
    p.giocatori[0].mano = [CARTE["Maiale"]]
    keyword.sacrifica(p, crea(p, 0, 0, "Yurakren"))
    assert p.giocatori[0].mano == [] and [c.nome for c in p.giocatori[0].cimitero] == ["Yurakren", "Maiale"]
    keyword.sacrifica(p, crea(p, 0, 0, "Yurakren"))
    assert p.giocatori[0].mano == []


@pytest.mark.parametrize("si", [True, False])
def test_zorakren_da_1_vita_e_puo_scoprire_una_creatura(si):
    p = tavolo()
    coperta = crea(p, 0, 1, "Maiale")
    struttura(p, 0, 1, "Granaio", coperta)
    rispondi(p, zorakren=lambda o: coperta if si else None)
    vita = p.giocatori[0].vita
    keyword.sacrifica(p, crea(p, 0, 0, "Zorakren"))
    assert p.giocatori[0].vita == vita + 1 and (coperta.coperta_da is None) == si


# ---- Aborto ambulante -------------------------------------------------------------------------------

def test_aborto_passa_all_avversario_invece_di_morire():
    p = tavolo()
    cr = crea(p, 0, 0, "Aborto ambulante")
    rispondi(p, lane=lambda o: o[-1])
    n = len(p.giocatori[0].mazzo), len(p.giocatori[1].mazzo)
    cr.danno = 1
    campo.controlla_morti(p)
    assert p.trova(cr.uid) is cr and (cr.controllore, cr.danno, cr.mal_evocazione) == (1, 0, True)
    assert (len(p.giocatori[0].mazzo), len(p.giocatori[1].mazzo)) == (n[0], n[1] - 2)            # macina chi la riceve
    keyword.sacrifica(p, cr)                                  # e torna indietro, all'infinito
    assert cr.controllore == 0 and [len(x.mazzo) for x in p.giocatori] == [n[0] - 2, n[1] - 2]
    campo.esilia(p, cr)
    assert p.trova(cr.uid) is None and p.giocatori[0].esilio == [CARTE["Aborto ambulante"]]


def test_aborto_ha_mantenimento_di_1_vita_e_chi_non_paga_lo_passa():
    p = tavolo()
    cr = crea(p, 0, 0, "Aborto ambulante")
    vita = p.giocatori[0].vita
    p.sceglie_pagare = lambda p, g, o: True
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].vita == vita - 1 and cr.controllore == 0
    p.sceglie_pagare = lambda p, g, o: False
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].vita == vita - 1 and cr.controllore == 1


def test_aborto_e_legale_su_ogni_terreno():
    p = tavolo("Praterie")
    assert campo.lane_legali(p, 0, CARTE["Aborto ambulante"]) == [0, 1, 2]
    assert campo.lane_legali(p, 0, CARTE["Yurakren"]) == []
    p = tavolo("Fossa Aberrante")
    assert campo.lane_legali(p, 0, CARTE["Aborto ambulante"]) == [0, 1, 2]


def test_aborto_va_al_cimitero_se_l_avversario_non_ha_terreni_o_se_e_coperto_o_senza_vita():
    p = tavolo()
    for ln in p.giocatori[1].lane:
        ln.terreno = None
    cr = crea(p, 0, 0, "Aborto ambulante")
    n = [len(x.mazzo) for x in p.giocatori]
    keyword.sacrifica(p, cr)
    assert p.trova(cr.uid) is None and p.giocatori[0].cimitero[-1] is CARTE["Aborto ambulante"]
    assert [len(x.mazzo) for x in p.giocatori] == n         # se non passa, nessuno macina
    p = tavolo()
    cr = crea(p, 0, 0, "Aborto ambulante")
    struttura(p, 0, 0, "Granaio", cr)
    keyword.sacrifica(p, cr)                                  # 4.21: coperta non ha effetti propri
    assert p.trova(cr.uid) is None
    p = tavolo()
    cr = crea(p, 0, 0, "Aborto ambulante")
    cr.vita_perm = -1                                         # neanche curata starebbe in vita
    campo.controlla_morti(p)
    assert p.trova(cr.uid) is None


def test_aborto_attaccante_che_cambia_controllo_smette_di_combattere():
    p = tavolo()
    cr, dif = crea(p, 0, 0, "Aborto ambulante"), crea(p, 1, 0, "Maiale")
    vita = p.giocatori[1].vita
    assalto(p, cr, dif)
    assert cr.controllore == 1 and p.trova(dif.uid) is None and p.giocatori[1].vita == vita


def test_aborto_colpito_da_primo_colpo_non_risponde():
    p = tavolo()
    cr, dif = crea(p, 0, 0, "Aborto ambulante"), crea(p, 1, 0, "Guerriero disonesto")
    dif.counter.clear()
    assalto(p, cr, dif)
    assert cr.controllore == 1 and p.trova(dif.uid) is dif and dif.danno == 0


# ---- Esiliatore ---------------------------------------------------------------------------------------

def test_esiliatore_esilia_una_propria_da_3_e_una_bersaglio_fino_a_3_una_volta_per_turno():
    p = tavolo()
    e, mia, piccola = crea(p, 0, 0, "Esiliatore"), crea(p, 0, 1, "Don Gately"), crea(p, 0, 2, "Maiale")
    sua, grossa = crea(p, 1, 0, "Duplodiota"), crea(p, 1, 1, "Grande uomo verdura")
    az = [a for a in azioni_legali(p, 0) if a.uid == e.uid and a.tipo == "attivata"]
    assert {a.scelte for a in az} == {("uid", e.uid), ("uid", mia.uid)}
    assert {a.bersagli[0] for a in az} == {sua.uid, piccola.uid}
    vita = p.giocatori[0].vita
    applica(p, next(a for a in az if a.scelte == ("uid", mia.uid) and a.bersagli[0] == sua.uid), g=0)
    assert p.trova(mia.uid) is None and p.trova(sua.uid) is None and p.trova(grossa.uid) is grossa
    assert p.giocatori[0].esilio == [CARTE["Don Gately"]] and p.giocatori[1].esilio == [CARTE["Duplodiota"]]
    assert p.giocatori[0].vita == vita                        # l'esilio non è la morte di Don Gately
    crea(p, 0, 1, "Don Gately")
    assert not [a for a in azioni_legali(p, 0) if a.uid == e.uid and a.tipo == "attivata"]


def test_esiliatore_puo_esiliare_se_stesso():
    p = tavolo()
    e, sua = crea(p, 0, 0, "Esiliatore"), crea(p, 1, 0, "Aborto ambulante")
    applica(p, next(a for a in azioni_legali(p, 0) if a.uid == e.uid and a.tipo == "attivata"), g=0)
    assert p.trova(e.uid) is None and p.trova(sua.uid) is None


# ---- Jorren di Mira ------------------------------------------------------------------------------------

def test_jorren_salva_nel_mazzo_una_creatura_e_i_suoi_effetti_di_morte_non_scattano():
    p = tavolo()
    j, don = crea(p, 0, 0, "Jorren di Mira"), crea(p, 0, 1, "Don Gately")
    rispondi(p, jorren=lambda o: j)
    vita, mano, mazzo = p.giocatori[0].vita, len(p.giocatori[0].mano), len(p.giocatori[0].mazzo)
    keyword.distruggi(p, don)
    assert p.trova(don.uid) is None and p.trova(j.uid) is None
    assert p.giocatori[0].vita == vita + 1 and len(p.giocatori[0].mano) == mano
    assert len(p.giocatori[0].mazzo) == mazzo + 1 and CARTE["Don Gately"] in p.giocatori[0].mazzo
    assert p.giocatori[0].cimitero == [CARTE["Jorren di Mira"]]


def test_jorren_si_puo_rifiutare_e_non_vale_per_token_avversarie_e_se_stesso():
    p = tavolo()
    j, don = crea(p, 0, 0, "Jorren di Mira"), crea(p, 0, 1, "Don Gately")
    rispondi(p, jorren=lambda o: None)
    keyword.distruggi(p, don)
    assert p.giocatori[0].cimitero == [CARTE["Don Gately"]] and p.trova(j.uid) is j
    p.scegli = lambda p, g, tema, o: pytest.fail(tema)
    keyword.distruggi(p, campo.entra_creatura(p, 0, CARTE["Maiale"], 1, token=True))
    keyword.distruggi(p, crea(p, 1, 1, "Maiale"))
    keyword.distruggi(p, j)
    assert p.trova(j.uid) is None


def test_jorren_un_salvataggio_conta_come_lasciare_il_campo():
    p = tavolo()
    j, b = crea(p, 0, 0, "Jorren di Mira"), crea(p, 0, 1, "Singolo bestione frammentario")
    b.attacco_perm, b.vita_perm = -4, -4                      # Ossessione è finita: 1/1 (7.21)
    rispondi(p, jorren=lambda o: j)
    keyword.sacrifica(p, b)
    assert [o.carta.nome for o in p.giocatori[0].reliquiario] == ["Frammento"]


def test_ossessione_viene_prima_di_jorren():
    p = tavolo()
    crea(p, 0, 0, "Jorren di Mira")
    b = crea(p, 0, 1, "Singolo bestione frammentario")
    p.scegli = lambda p, g, tema, o: pytest.fail(tema)
    keyword.sacrifica(p, b)
    assert p.trova(b.uid) is b


# ---- Duplodiota e Botanico ------------------------------------------------------------------------------

def test_costi_ritoccati():
    assert CARTE["Duplodiota"].costo == {"Generico": 2} and CARTE["Lillà oscuro"].costo == {"Botanico": 2}


def test_3_10_ogni_giocatore_tiene_5_vegetali_senza_contenitori():
    p = tavolo()
    aggiungi_vegetali(p, 0, 9)
    assert p.giocatori[0].vegetali == 5
    crea(p, 0, 0, "Bombospino")
    aggiungi_vegetali(p, 0, 4)
    assert p.giocatori[0].vegetali == 9


def test_spinomostro_paga_1_vegetale():
    p = tavolo()
    cr = crea(p, 0, 0, "Spinomostro")
    p.giocatori[0].vegetali = 1
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.trova(cr.uid) is cr and p.giocatori[0].vegetali == 0
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.trova(cr.uid) is None


def test_draghetto_entra_con_2_vegetali():
    p = tavolo()
    crea(p, 0, 0, "Draghetto del frutteto")
    assert p.giocatori[0].vegetali == 2


def test_bonosmaitropekia_costa_1_vegetale_in_piu():
    p = tavolo()
    p.giocatori[0].mana = {e: 9 for e in ELEMENTI}
    p.giocatori[0].mano = [CARTE["Bonosmaitropekia"]]
    p.giocatori[0].vegetali = 0
    assert not [a for a in azioni_legali(p, 0) if a.carta == "Bonosmaitropekia"]
    p.giocatori[0].vegetali = 1
    applica(p, next(a for a in azioni_legali(p, 0) if a.carta == "Bonosmaitropekia"), g=0)
    assert nomi(p, 0) == ["Bonosmaitropekia"] and p.giocatori[0].vegetali == 0


def test_casa_fungo_copia_per_1_vegetale():
    p = tavolo()
    cr = crea(p, 0, 0, "Maiale")
    struttura(p, 0, 0, "Casa fungo", cr)
    campo.scopri_forzata(p, cr)
    p.giocatori[0].vegetali = 1
    abilita.usa_attivata(p, 0, cr, "copia")
    from paesaggio.regole.pila import risolvi_cima
    if p.pila:
        risolvi_cima(p)
    assert nomi(p, 0) == ["Maiale", "Maiale"] and p.giocatori[0].vegetali == 0


# ---- 7.21: difetto trovato con le prove sotto sforzo ------------------------------------------------------

def test_7_21_ossessione_non_torna_in_una_lane_rimasta_senza_terreno():
    p = tavolo()
    b = crea(p, 0, 0, "Singolo bestione frammentario")
    for i in (1, 2):
        p.giocatori[0].lane[i].terreno = None
    campo.rimuovi_terreno(p, 0, 0)
    assert p.trova(b.uid) is None and p.giocatori[0].cimitero[-1] is CARTE["Singolo bestione frammentario"]


def test_l_ia_non_paga_per_aborto_e_lo_passa():
    from paesaggio.ia.scelte import paga_predefinito
    p = tavolo()
    assert paga_predefinito(p, 0, crea(p, 0, 0, "Aborto ambulante")) is False
