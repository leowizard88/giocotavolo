import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti, iscrivi
from paesaggio.regole import campo
from paesaggio.regole.campo import attacco, cura_creatura, controlla_morti, vita_massima
from paesaggio.regole.keyword import (distruggi, ha_keyword, imprigiona, infetta, infliggi_danno,
                                      manda_al_cimitero, pacifizza, puo_usare_abilita, sacrifica, sospendi)
from paesaggio.regole.mana import aggiungi_mana


def in_principale(p, g=0):
    p.turno = 3
    p.giocatore_di_turno = g
    p.fase = "principale"
    return p


def terreno(p, g, lane, nome="Praterie"):
    return p.metti_terreno(g, lane, CARTE[nome])


def crea(p, g, lane, atk=1, vita=1, nome="Maiale", mal=False):
    """Una creatura della carta data, con le statistiche volute (modificatori permanenti)."""
    c = CARTE[nome]
    cr = p.metti_creatura(g, lane, c)
    cr.attacco_perm, cr.vita_perm = atk - c.attacco, vita - c.vita
    cr.mal_evocazione = mal
    return cr


def vita_residua(cr):
    return vita_massima(cr) - cr.danno


def inizio_turno(p, g):
    p.giocatore_di_turno = g
    emetti(p, Evento("inizio_turno", {"giocatore": g}))


def fine_turno(p, g):
    emetti(p, Evento("fine_turno", {"giocatore": g}))


def in_campo(p, cr):
    return p.trova(cr.uid) is cr


# ---- Keyword stampate sulle carte ------------------------------------------

def test_keyword_stampate_dal_testo():
    assert CARTE["Ragno delle fogne"].keyword_stampate == {"Letale"}
    assert CARTE["Omino vampiro"].keyword_stampate == {"Drenaggio", "Incorruttibile"}
    assert CARTE["Florucertola"].keyword_stampate == {"Primo colpo"}
    assert CARTE["G.R. Perfect Machine"].keyword_stampate == {"Trascendenza", "Doppio colpo"}
    assert CARTE["Guerriero disonesto"].keyword_stampate == {"Primo colpo"}   # Scudo è un counter, non una keyword
    assert CARTE["Maiale"].keyword_stampate == frozenset()
    assert CARTE["Fumatore incallito"].keyword_stampate == frozenset()        # Sorpassare solo a condizione


def test_ha_keyword_stampata_acquisita_e_da_aura():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0)
    assert not ha_keyword(cr, "Letale")
    cr.keyword.add("Letale")
    assert ha_keyword(cr, "Letale")
    cr2 = crea(p, 0, 0)
    cr2.dati["keyword_aura"] = {"Furtivo"}
    assert ha_keyword(cr2, "Furtivo") and not ha_keyword(cr2, "Letale")
    assert ha_keyword(crea(p, 0, 0, nome="Ragno delle fogne"), "Letale")


# ---- 7.1, 7.4 --------------------------------------------------------------

def test_7_1_aperto_nemmeno_token_trappola():
    from paesaggio.regole.pila import piazza_trappola
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Lande di cemento")
    with pytest.raises(AzioneIllegale, match="6.14"):
        piazza_trappola(p, 0, CARTE["Cubo di pseudohumus"], 0, token=True)


def test_7_4_difensiva_cade_con_tre_colpi():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0)
    assert campo.colpi_necessari(p.metti_struttura(0, 0, CARTE["Sede del seme"])) == 3
    assert CARTE["Sede del seme"].difensiva


# ---- 7.5 Dolore ------------------------------------------------------------

def test_7_5_dolore_perde_attacco_e_pesca_anche_se_muore():
    p = partita_vuota()
    terreno(p, 0, 0)
    p.giocatori[0].mazzo = [CARTE["Maiale"]] * 3
    cr = crea(p, 0, 0, 3, 1)
    cr.keyword.add("Dolore")
    infliggi_danno(p, None, cr, 1)
    assert attacco(cr) == 2
    assert len(p.giocatori[0].mano) == 1
    controlla_morti(p)
    assert not in_campo(p, cr)                       # pescato anche se il danno la uccide


def test_7_5_dolore_solo_con_danno_almeno_1():
    p = partita_vuota()
    terreno(p, 0, 0)
    p.giocatori[0].mazzo = [CARTE["Maiale"]]
    cr = crea(p, 0, 0, 3, 3)
    cr.keyword.add("Dolore")
    infliggi_danno(p, None, cr, 0)
    assert attacco(cr) == 3 and p.giocatori[0].mano == []


# ---- 7.7 Drenaggio ---------------------------------------------------------

def test_7_7_drenaggio_danno_per_intero_anche_oltre_la_vita():
    p = partita_vuota()
    terreno(p, 0, 0)
    terreno(p, 1, 0)
    p.giocatori[0].vita = 10
    drena = crea(p, 0, 0, 5, 5, nome="Omino vampiro")
    vittima = crea(p, 1, 0, 1, 2)
    infliggi_danno(p, drena, vittima, 5)
    assert p.giocatori[0].vita == 15                  # 5, non 2


def test_7_7_drenaggio_danno_prevenuto_non_cura_e_non_si_somma():
    p = partita_vuota()
    terreno(p, 0, 0)
    terreno(p, 1, 0)
    p.giocatori[0].vita = 10
    drena = crea(p, 0, 0, 4, 4, nome="Omino vampiro")
    drena.keyword.add("Drenaggio")                    # stampato e acquisito: non si sommano
    scudata = crea(p, 1, 0, 1, 9)
    scudata.counter["Scudo"] = 1
    infliggi_danno(p, drena, scudata, 4)
    assert p.giocatori[0].vita == 10                  # danno prevenuto
    infliggi_danno(p, drena, scudata, 4)
    assert p.giocatori[0].vita == 14


# ---- 7.12 Imprigionata, 7.24 Pacifizzata, 7.35 Sospendi --------------------

def test_7_12_imprigionata_non_agisce_ma_subisce():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0)
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    cr = crea(p, 0, 0, 2, 2)
    imprigiona(p, cr)
    assert "Imprigionata" in cr.stati and not puo_usare_abilita(cr)
    with pytest.raises(AzioneIllegale, match="7.12"):
        campo.copri(p, 0, cr, s)
    infliggi_danno(p, None, cr, 1)
    assert cr.danno == 1                              # subisce danni ed effetti


def test_7_12_imprigionata_non_esce_da_una_struttura():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0)
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    cr = crea(p, 0, 0)
    campo.copri(p, 0, cr, s)
    p.giocatori[0].spostamento_usato = False
    imprigiona(p, cr)
    with pytest.raises(AzioneIllegale, match="7.12"):
        campo.scopri(p, 0, cr)


def test_7_24_pacifizzata_difende_e_usa_le_abilita_ma_non_attacca():
    from paesaggio.regole.combattimento import attaccanti_possibili
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0)
    pacifizza(p, cr)
    assert cr not in attaccanti_possibili(p, 0)
    assert puo_usare_abilita(cr)
    assert "Pacifizzata" in cr.stati


def test_7_24_pacifizzata_stampata_sulla_carta():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = campo.entra_creatura(p, 0, CARTE["Predicatore"], 0)
    assert "Pacifizzata" in cr.stati


def test_7_35_sospendi_x_turni():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0)
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    cr = crea(p, 0, 0)
    campo.copri(p, 0, cr, s)
    sospendi(p, cr, 2)
    assert cr.coperta_da is None                      # si scopre
    assert cr.counter["Sospensione"] == 2 and "Sospesa" in cr.stati and not puo_usare_abilita(cr)
    inizio_turno(p, 1)                                # non è un turno del suo controllore
    assert cr.counter["Sospensione"] == 2
    inizio_turno(p, 0)
    assert cr.counter["Sospensione"] == 1 and "Sospesa" in cr.stati
    inizio_turno(p, 0)
    assert "Sospensione" not in cr.counter and "Sospesa" not in cr.stati   # torna normale


def test_7_35_sospesa_non_difende_non_attacca():
    from paesaggio.regole.combattimento import attaccanti_possibili
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0)
    sospendi(p, cr, 1)
    assert cr not in attaccanti_possibili(p, 0)


# ---- 7.14 Indistruttibile, 7.31 Scudo --------------------------------------

def test_7_14_indistruttibile_distruggi():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 2, 3)
    cr.keyword.add("Indistruttibile")
    assert distruggi(p, cr) is False                  # Cataclisma divino non la toglie
    assert in_campo(p, cr)
    manda_al_cimitero(p, cr)                          # Inciampare sì: non distrugge né danneggia
    assert not in_campo(p, cr) and CARTE["Maiale"] in p.giocatori[0].cimitero


def test_7_14_indistruttibile_danno_resta_a_1_vita():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 2, 3)
    cr.keyword.add("Indistruttibile")
    infliggi_danno(p, None, cr, 9)
    controlla_morti(p)
    assert in_campo(p, cr) and vita_residua(cr) == 1


def test_7_14_indistruttibile_sacrificio_e_vita_massima():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 2, 3)
    cr.keyword.add("Indistruttibile")
    cr.vita_temp = -9                                 # vita massima a 0 o meno
    controlla_morti(p)
    assert in_campo(p, cr)
    sacrifica(p, cr)
    assert not in_campo(p, cr)


def test_7_31_scudo_previene_tutto_il_danno_una_volta():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 1, 3)
    cr.counter["Scudo"] = 2
    assert infliggi_danno(p, None, cr, 9) == 0
    assert cr.danno == 0 and cr.counter["Scudo"] == 1
    assert infliggi_danno(p, None, cr, 9) == 0
    assert "Scudo" not in cr.counter
    assert infliggi_danno(p, None, cr, 2) == 2


def test_7_31_scudo_previene_la_distruzione_ma_non_il_sacrificio():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0)
    cr.counter["Scudo"] = 1
    assert distruggi(p, cr) is False and in_campo(p, cr) and "Scudo" not in cr.counter
    cr.counter["Scudo"] = 1
    sacrifica(p, cr)
    assert not in_campo(p, cr)


def test_7_31_scudo_non_protegge_da_riduzione_vita_massima_e_cimitero_diretto():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0)
    cr.counter["Scudo"] = 1
    cr.vita_temp = -1                                 # riduzione della vita massima
    controlla_morti(p)
    assert not in_campo(p, cr)
    cr2 = crea(p, 0, 0)
    cr2.counter["Scudo"] = 1
    manda_al_cimitero(p, cr2)
    assert not in_campo(p, cr2)


# ---- 7.17 Letale -----------------------------------------------------------

def test_7_17_letale_uccide_qualunque_vita():
    p = partita_vuota()
    terreno(p, 0, 0)
    terreno(p, 1, 0)
    ragno = crea(p, 0, 0, 1, 1, nome="Ragno delle fogne")
    grosso = crea(p, 1, 0, 1, 20)
    infliggi_danno(p, ragno, grosso, 1)
    assert not in_campo(p, grosso)


def test_7_17_letale_contro_scudo():
    p = partita_vuota()
    terreno(p, 0, 0)
    terreno(p, 1, 0)
    ragno = crea(p, 0, 0, 1, 1, nome="Ragno delle fogne")
    scudata = crea(p, 1, 0, 1, 20)
    scudata.counter["Scudo"] = 1
    infliggi_danno(p, ragno, scudata, 1)
    assert in_campo(p, scudata) and "Scudo" not in scudata.counter     # nessuna morte, Scudo consumato


def test_7_17_letale_non_funziona_contro_indistruttibile():
    p = partita_vuota()
    terreno(p, 0, 0)
    terreno(p, 1, 0)
    ragno = crea(p, 0, 0, 1, 1, nome="Ragno delle fogne")
    indi = crea(p, 1, 0, 1, 20)
    indi.keyword.add("Indistruttibile")
    infliggi_danno(p, ragno, indi, 1)
    assert in_campo(p, indi)


def test_7_17_letale_con_danno_zero_non_uccide():
    p = partita_vuota()
    terreno(p, 0, 0)
    terreno(p, 1, 0)
    ragno = crea(p, 0, 0, 0, 1, nome="Ragno delle fogne")
    vittima = crea(p, 1, 0, 1, 5)
    infliggi_danno(p, ragno, vittima, 0)
    assert in_campo(p, vittima)


# ---- 7.13 Incorruttibile ---------------------------------------------------

def test_7_13_incorruttibile_stampata_non_bersaglio_avversario():
    from paesaggio.regole.pila import bersaglio_valido
    p = partita_vuota()
    terreno(p, 1, 0)
    sasso = crea(p, 1, 0, nome="Soldato di pietra")
    assert not bersaglio_valido(p, sasso, type("V", (), {"g": 0})())
    assert bersaglio_valido(p, sasso, type("V", (), {"g": 1})())
    assert sasso in campo.creature_scoperte(p, 1)                      # colpita dagli effetti globali
    infliggi_danno(p, None, sasso, 1)                                  # subisce danno
    assert sasso.danno == 1


# ---- 7.15 Infetta, 7.27 Prione ---------------------------------------------

def test_7_15_infetta_danno_a_ogni_turno_del_controllore():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 1, 5)
    infetta(p, cr)
    inizio_turno(p, 1)
    assert cr.danno == 0
    inizio_turno(p, 0)
    inizio_turno(p, 0)
    assert cr.danno == 2 and "Infetta" in cr.stati


def test_7_27_prione_perde_attacco_e_danno_a_ogni_turno():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 3, 5)
    cr.stati.add("Prione")
    inizio_turno(p, 0)
    assert attacco(cr) == 2 and cr.danno == 1


def test_7_27_prione_si_passa_col_danno_di_combattimento():
    p = partita_vuota()
    terreno(p, 0, 0)
    terreno(p, 1, 0)
    malato = crea(p, 0, 0, 2, 5)
    malato.stati.add("Prione")
    sano = crea(p, 1, 0, 2, 5)
    infliggi_danno(p, malato, sano, 2, combattimento=True)
    assert "Prione" in sano.stati
    altro = crea(p, 1, 0, 2, 5)
    infliggi_danno(p, sano, altro, 2, combattimento=False)             # non è danno di combattimento
    assert "Prione" not in altro.stati


def test_7_27_prione_subito_da_creatura_malata():
    p = partita_vuota()
    terreno(p, 0, 0)
    terreno(p, 1, 0)
    malato = crea(p, 0, 0, 2, 5)
    malato.stati.add("Prione")
    sano = crea(p, 1, 0, 2, 5)
    infliggi_danno(p, sano, malato, 2, combattimento=True)
    assert "Prione" in malato.stati
    infliggi_danno(p, malato, sano, 2, combattimento=True)
    assert "Prione" in sano.stati


# ---- 7.21 Ossessione -------------------------------------------------------

def test_7_21_ossessione_sacrificio():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 5, 7, nome="Cavaliere di Dyo")
    cr.danno = 3
    cr.counter["x"] = 1
    sacrifica(p, cr)
    assert in_campo(p, cr) and cr.lane == 0
    assert attacco(cr) == 2 and vita_massima(cr) == 3                  # dimezzati, per difetto
    assert cr.danno == 0 and cr.counter == {} and cr.mal_evocazione and cr.coperta_da is None
    assert p.giocatori[0].cimitero == []


def test_7_21_ossessione_gia_1_su_1_va_al_cimitero():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 1, 1, nome="Cavaliere di Dyo")
    sacrifica(p, cr)
    assert not in_campo(p, cr) and CARTE["Cavaliere di Dyo"] in p.giocatori[0].cimitero


def test_7_21_esempio_del_regolamento_un_7_1_torna_3_1_poi_1_1_poi_va_al_cimitero():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 7, 1, nome="Cavaliere di Dyo")
    for atteso in ((3, 1), (1, 1)):
        sacrifica(p, cr)
        assert in_campo(p, cr) and (attacco(cr), vita_massima(cr)) == atteso
    sacrifica(p, cr)
    assert not in_campo(p, cr) and p.giocatori[0].cimitero == [CARTE["Cavaliere di Dyo"]]


def test_7_21_le_aure_e_i_bonus_temporanei_non_contano():
    """Con un'aura +1/+1 si dimezzano comunque i valori stampati più i permanenti, e la creatura prima o poi muore."""
    from paesaggio.carte import tutte  # noqa: F401
    p = partita_vuota()
    terreno(p, 0, 0, "Big EB 7600")                               # +1/+1 alle creature scoperte della lane
    cr = crea(p, 0, 0, 5, 4, nome="Cavaliere di Dyo")
    emetti(p, Evento("prova", {}))                                # le aure si aggiornano dopo ogni evento
    cr.attacco_temp, cr.vita_temp = 3, 3
    assert (attacco(cr), vita_massima(cr)) == (9, 8)
    sacrifica(p, cr)
    assert (cr.carta.attacco + cr.attacco_perm, cr.carta.vita + cr.vita_perm) == (2, 2)
    assert (attacco(cr), vita_massima(cr)) == (3, 3)              # 2/2 più l'aura
    sacrifica(p, cr)
    assert (attacco(cr), vita_massima(cr)) == (2, 2) and in_campo(p, cr)
    sacrifica(p, cr)
    assert not in_campo(p, cr)


def test_7_21_ossessione_minimo_1():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 3, 1, nome="Cavaliere di Dyo")
    manda_al_cimitero(p, cr)
    assert attacco(cr) == 1 and vita_massima(cr) == 1


def test_7_21_ossessione_per_danno_e_non_per_esilio():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 4, 4, nome="Cavaliere di Dyo")
    infliggi_danno(p, None, cr, 9)
    controlla_morti(p)
    assert in_campo(p, cr) and vita_massima(cr) == 2
    campo.esilia(p, cr)
    assert not in_campo(p, cr) and p.giocatori[0].esilio and p.giocatori[0].cimitero == []


def test_7_21_senza_ossessione_il_sacrificio_rimuove():
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 2, 2)
    sacrifica(p, cr)
    assert not in_campo(p, cr)


def test_7_21_anche_l_ossessione_acquisita_dura_finche_i_valori_non_sono_1_e_1():
    """"Va davvero al cimitero solo quando quei due valori sono entrambi 1 o meno": le keyword acquisite restano."""
    p = partita_vuota()
    terreno(p, 0, 0)
    cr = crea(p, 0, 0, 4, 4, nome="Maiale")
    cr.keyword |= {"Ossessione", "Viaggiare"}
    for atteso in ((2, 2), (1, 1)):
        sacrifica(p, cr)
        assert in_campo(p, cr) and (attacco(cr), vita_massima(cr)) == atteso and "Viaggiare" in cr.keyword
    sacrifica(p, cr)
    assert not in_campo(p, cr)
