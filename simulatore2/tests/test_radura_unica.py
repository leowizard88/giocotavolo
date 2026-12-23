"""Task 52: una sola Radura per tutti i mazzi (1.4, 1.7), approvata il 2026-12-22. Produce 2 mana di un elemento scelto a
ogni fase Produzioni e ospita creature di qualsiasi identità di mana."""
import pytest

from aiuti import CARTE, CREATURE_BOTANICO, mazzo_semplice, partita_vuota
from paesaggio.config import FormatoPartita
from paesaggio.dati import ELEMENTI
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.ia.scelte import predefinita
from paesaggio.ia.valutazione import valuta
from paesaggio.ia.vista import vista_di
from paesaggio.regole import campo
from paesaggio.regole.campo import sostituisci_terreno
from paesaggio.regole.mana import produci
from paesaggio.regole.preparazione import prepara_partita, valida_mazzo
from paesaggio.carte import tutte  # noqa: F401

R = "Radura"
VECCHIE = ("Radura di sangue", "Radura di luce", "Radura meccanica", "Radura della mente", "Radura botanica",
           "Radura generica")


def in_campo(p, g, lane, nome):
    t = p.metti_terreno(g, lane, CARTE[nome])
    t.dati["entrato_turno"] = -1
    return t


def scelte(p, *risposte):
    """Le risposte in ordine; restituisce le domande ricevute."""
    chieste, da_dare = [], list(risposte)

    def scegli(p, g, tema, opzioni):
        chieste.append((g, tema, tuple(opzioni)))
        return da_dare.pop(0) if da_dare else opzioni[0]
    p.scegli = scegli
    return chieste


# ---- la carta ----

def test_c_e_una_sola_radura_con_il_testo_approvato():
    c = CARTE[R]
    assert {x.nome for x in CARTE.values() if x.iniziale} == {R}
    assert (c.tipo, c.produzione, c.slot, c.fuori_mazzo) == ("Terreno", {"Generico": 2}, 2, False)
    assert c.testo == ("Produce 2 mana di un elemento a tua scelta. Ospita creature di qualsiasi "
                       "identità di mana.")
    assert c.identita == frozenset() and c.ospita_tutti and c.elemento_a_scelta


@pytest.mark.parametrize("vecchia", VECCHIE)
def test_i_mazzi_scritti_con_le_radure_di_prima_valgono_ancora(vecchia):
    assert CARTE[vecchia] is CARTE[R]
    valida_mazzo(mazzo_semplice((vecchia, "Campo agricolo")), CARTE, FormatoPartita())
    with pytest.raises(AzioneIllegale, match="Radura"):
        valida_mazzo(mazzo_semplice((vecchia, R)), CARTE, FormatoPartita())


def test_solo_i_terreni_che_lo_dicono_hanno_l_elemento_a_scelta():
    assert {c.nome for c in CARTE.values() if c.elemento_a_scelta} == {R, "Frutteto del tutto", "Sentiero dei miracoli"}


# ---- la produzione (1.7, 4.3) ----

def test_1_7_e_4_3_dal_primo_turno_si_sceglie_l_elemento_e_se_ne_ottengono_2():
    m = mazzo_semplice((R, "Campo agricolo"))
    p = prepara_partita(FormatoPartita(), CARTE, (m, m), ((R, 1), (R, 0)), seme=3, primo=0)
    p.turno = 1
    chieste = scelte(p, "Mente")
    produci(p, 0)
    assert p.giocatori[0].mana == {"Mente": 2} and p.giocatori[1].mana == {}
    assert chieste == [(0, "produce", ELEMENTI)]


def test_4_3_l_elemento_si_sceglie_di_nuovo_a_ogni_turno():
    p = partita_vuota()
    in_campo(p, 0, 0, R)
    chieste = scelte(p, "Sangue", "Luce")
    for turno, atteso in ((1, "Sangue"), (3, "Luce")):
        p.turno, p.giocatori[0].mana = turno, {}
        produci(p, 0)
        assert p.giocatori[0].mana == {atteso: 2}
    assert len(chieste) == 2


# ---- chi ci sta (3.9, 4.4, 4.13) ----

@pytest.mark.parametrize("elemento", ELEMENTI)
def test_4_13_ospita_creature_di_ogni_elemento(elemento):
    p = partita_vuota()
    in_campo(p, 0, 0, R)
    assert 0 in campo.lane_legali(p, 0, next(c for c in CARTE.values() if c.tipo == "Creatura" and c.identita == {elemento}
                                             and "Marino" not in c.keyword_stampate))


def test_4_4_si_sostituisce_solo_se_il_terreno_nuovo_ospita_chi_c_e_gia():
    p = partita_vuota()
    p.turno, p.giocatore_di_turno, p.fase = 1, 0, "principale"
    in_campo(p, 0, 0, R)
    p.metti_creatura(0, 0, CARTE["Maiale"])
    p.giocatori[0].mano += [CARTE["Fiume di sangue"], CARTE["Praterie"]]
    with pytest.raises(AzioneIllegale, match="4.4"):
        sostituisci_terreno(p, 0, CARTE["Fiume di sangue"], 0)
    sostituisci_terreno(p, 0, CARTE["Praterie"], 0)
    assert p.giocatori[0].lane[0].terreno.carta.nome == "Praterie"


# ---- le carte che leggono che cosa produce un Terreno ----

def test_negania_non_ha_il_bonus_perche_la_radura_non_produce_solo_botanico():
    p = partita_vuota()
    in_campo(p, 0, 0, R)
    p.metti_creatura(0, 0, CARTE["Negania dei Fiori"])
    scelte(p, "Botanico")
    p.turno = 1
    produci(p, 0)
    assert p.giocatori[0].mana == {"Botanico": 2}


@pytest.mark.parametrize("nome", [R, "Frutteto del tutto", "Sentiero dei miracoli"])
def test_piedistallo_promateriale_sceglie_fra_gli_elementi_che_il_terreno_potrebbe_produrre(nome):
    from test_carte_botanico_pool import gioca
    p = partita_vuota()
    t = in_campo(p, 0, 0, nome)
    p.turno, p.giocatore_di_turno, p.fase = 1, 0, "principale"
    c = CARTE["Piedistallo promateriale"]
    p.giocatori[0].mana = dict(c.costo)
    chieste = scelte(p, t, "Luce", "Sangue")
    gioca(p, 0, c.nome)
    assert chieste[1][1:] == ("tipo_mana", ELEMENTI)
    p.turno, p.giocatori[0].mana = 3, {}
    produci(p, 0)
    assert p.giocatori[0].mana == {"Sangue": 2 + (nome == "Frutteto del tutto"), "Luce": 2}


@pytest.mark.parametrize("nome", [R, "Frutteto del tutto", "Sentiero dei miracoli"])
@pytest.mark.parametrize("prodotto, atteso", [("Sangue", {"Sangue": 1}), ("Luce", {"Luce": 2})])
def test_pioggia_toglie_1_mana_solo_se_si_produce_l_elemento_scelto(nome, prodotto, atteso):
    from paesaggio.regole.pila import gioca_incantesimo, risolvi_cima
    p = partita_vuota()
    t = in_campo(p, 1, 0, nome)
    p.turno, p.giocatore_di_turno, p.fase = 1, 0, "principale"
    c = CARTE["Pioggia"]
    p.giocatori[0].mano.append(c)
    p.giocatori[0].mana = dict(c.costo)
    chieste = scelte(p, "Sangue", prodotto)
    gioca_incantesimo(p, 0, c, t)
    risolvi_cima(p)
    assert chieste == [(0, "mana_pioggia", ELEMENTI)]
    p.turno, p.giocatore_di_turno = 2, 1
    produci(p, 1)
    assert p.giocatori[1].mana == {e: q + (nome == "Frutteto del tutto") for e, q in atteso.items()}


# ---- l'IA ----

def test_l_ia_prende_l_elemento_che_serve_alla_mano():
    p = partita_vuota()
    p.giocatori[0].mano = [CARTE["Maiale"]]
    assert predefinita(p, 0, "produce", ELEMENTI, p.rng) == "Botanico"


def test_4_3_chi_sceglie_sa_gia_quanto_mana_danno_gli_altri_terreni():
    p = partita_vuota()
    for i, nome in enumerate((R, "Praterie", "Fiume di sangue")):
        in_campo(p, 0, i, nome)
    visto = []
    p.scegli = lambda p, g, tema, opzioni: visto.append(dict(p.giocatori[g].mana)) or "Luce"
    p.turno = 1
    produci(p, 0)
    assert visto == [{"Botanico": 2, "Sangue": 3}] and p.giocatori[0].mana == {"Botanico": 2, "Sangue": 3, "Luce": 2}


def test_l_ia_conta_il_mana_degli_altri_terreni():
    p = partita_vuota()
    in_campo(p, 0, 0, R)
    in_campo(p, 0, 1, "Praterie")
    p.turno, p.giocatore_di_turno = 1, 0
    p.giocatori[0].mano = [CARTE["Maiale"], CARTE["Omino vampiro"]]
    assert CARTE["Omino vampiro"].identita == {"Sangue"}
    p.scegli = lambda p, g, tema, opzioni: predefinita(p, g, tema, opzioni, p.rng)
    produci(p, 0)
    assert p.giocatori[0].mana == {"Sangue": 2, "Botanico": 2}


def test_l_ia_non_insegue_una_carta_che_non_potra_pagare():
    """Con 2 mana dalla Radura si gioca chi costa 2 Luce, non chi ne costa 3 Sangue."""
    p = partita_vuota()
    in_campo(p, 0, 0, R)
    due_luce = next(c for c in CARTE.values() if c.costo in ({"Luce": 2}, {"Luce": 1, "Generico": 1}) and not c.fuori_mazzo)
    p.turno, p.giocatore_di_turno = 1, 0
    p.giocatori[0].mano = [CARTE["Omino vampiro"], due_luce]
    p.scegli = lambda p, g, tema, opzioni: predefinita(p, g, tema, opzioni, p.rng)
    produci(p, 0)
    assert p.giocatori[0].mana == {"Luce": 2}


def test_l_ia_sceglie_l_elemento_con_cui_gioca_piu_mana_in_tutto():
    """Con Praterie (2 Botanico) e la Radura: 2 Botanico in più pagano due carte, 2 Luce una sola."""
    p = partita_vuota()
    in_campo(p, 0, 0, R)
    in_campo(p, 0, 1, "Praterie")
    due = {e: next(c for c in CARTE.values() if c.costo == {e: 2} and not c.fuori_mazzo) for e in ("Luce", "Botanico")}
    tre = next(c for c in CARTE.values() if c.costo == {"Luce": 3} and not c.fuori_mazzo)
    p.turno, p.giocatore_di_turno = 1, 0
    p.giocatori[0].mano = [tre, due["Botanico"], due["Botanico"]]
    p.scegli = lambda p, g, tema, opzioni: predefinita(p, g, tema, opzioni, p.rng)
    produci(p, 0)
    assert p.giocatori[0].mana == {"Botanico": 4}


@pytest.mark.parametrize("dove", ["campo", "mazzo", "cimitero"])
def test_l_ia_senza_bisogni_in_mano_resta_sull_elemento_del_suo_mazzo(dove):
    p = partita_vuota()
    if dove == "campo":
        in_campo(p, 0, 1, "Praterie")
        p.metti_creatura(0, 1, CARTE["Maiale"])
    else:
        getattr(p.giocatori[0], dove).extend(CARTE[n] for n in CREATURE_BOTANICO)
    p.metti_terreno(1, 0, CARTE["Fiume di sangue"])                                 # l'avversario non conta
    p.metti_creatura(1, 0, CARTE["Omino vampiro"])
    assert predefinita(p, 0, "produce", ELEMENTI, p.rng) == "Botanico"


def test_l_ia_non_guarda_il_mazzo_avversario():
    p = partita_vuota()
    p.giocatori[1].mazzo = [CARTE["Maiale"]] * 5
    p.giocatori[1].mano = [CARTE["Maiale"]] * 5
    a = predefinita(p, 0, "produce", ELEMENTI, p.rng)
    p.giocatori[1].mazzo = p.giocatori[1].mano = [CARTE["Omino vampiro"]] * 5
    assert predefinita(p, 0, "produce", ELEMENTI, p.rng) == a


def test_per_l_ia_un_terreno_a_scelta_vale_quanto_uno_dell_elemento_che_serve():
    def valore(nome):
        p = partita_vuota()
        in_campo(p, 0, 0, nome)
        p.giocatori[0].mano = [CARTE["Maiale"]]
        return valuta(vista_di(p, 0))
    assert valore(R) == valore("Praterie")
    assert valore("Viadotto qualunque") < valore(R)                                 # il generico vero vale meno
    assert valore("Fiume di sangue") < valore(R)
