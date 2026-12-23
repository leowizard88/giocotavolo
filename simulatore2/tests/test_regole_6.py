import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti, iscrivi
from paesaggio.regole.campo import entra_creatura
from paesaggio.regole.mana import aggiungi_mana
from paesaggio.regole.pila import (abilita_di_mana, annuncia, annulla, bersaglio_valido, finestra_azioni, finestra_risposte,
                                   gioca_incantesimo, piazza_trappola, risolvi_cima, rivela_trappola)


def in_principale(p, g=0):
    p.turno = 3
    p.giocatore_di_turno = g
    p.fase = "principale"
    return p


def terreno(p, g, lane, nome):
    return p.metti_terreno(g, lane, CARTE[nome])


def ricco(p, g):
    aggiungi_mana(p, g, {"Mente": 9, "Luce": 9, "Sangue": 9, "Botanico": 9, "Meccanico": 9, "Generico": 9})


# ---- Tempi (6.2, 6.3, 6.4) -------------------------------------------------

def test_6_2_tempi():
    p = in_principale(partita_vuota())
    ricco(p, 0)
    ricco(p, 1)
    annuncia(p, 0, CARTE["Periodo"])                       # normale con pila vuota: legale
    with pytest.raises(AzioneIllegale, match="6.2"):       # normale con pila non vuota: illegale
        annuncia(p, 0, CARTE["Periodo"])
    annuncia(p, 1, CARTE["Rosario"])                       # rapida in risposta: legale
    assert len(p.pila) == 2


def test_6_2_normale_solo_nel_proprio_turno_e_in_fase_principale_o_secondaria():
    p = in_principale(partita_vuota())
    ricco(p, 0)
    ricco(p, 1)
    with pytest.raises(AzioneIllegale, match="6.2"):
        annuncia(p, 1, CARTE["Periodo"])                   # turno avversario
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale, match="6.2"):
        annuncia(p, 0, CARTE["Periodo"])
    annuncia(p, 0, CARTE["Rosario"])                       # la rapida va bene sempre
    annuncia(p, 1, CARTE["Rosario"])


def test_6_2_rapida_non_in_risposta_a_trappola_rivelata():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    ricco(p, 0)
    ricco(p, 1)
    t = piazza_trappola(p, 0, CARTE["Confinamento"], 0)
    effetto_visto = []

    def effetto(p):
        effetto_visto.append(True)
        with pytest.raises(AzioneIllegale, match="6.7"):
            annuncia(p, 1, CARTE["Rosario"])

    rivela_trappola(p, 0, t, effetto)
    assert effetto_visto == [True]
    annuncia(p, 1, CARTE["Rosario"])                       # finita la trappola, si può di nuovo


def test_6_3_abilita_senza_tempo():
    p = in_principale(partita_vuota(), g=0)
    ricco(p, 1)
    annuncia(p, 1, CARTE["Pietra di Pulsar"], abilita=True, pagamento={"costo": {}})   # turno avversario
    assert len(p.pila) == 1 and p.pila[0].tipo == "abilita"


def test_6_3_abilita_di_mana_fuori_pila():
    p = in_principale(partita_vuota())
    ricco(p, 0)
    annuncia(p, 0, CARTE["Periodo"])
    prima = len(p.pila)
    abilita_di_mana(p, 1, {"Mente": 2})
    assert len(p.pila) == prima and p.giocatori[1].mana == {"Mente": 2}


def test_6_4_una_volta_per_turno():
    p = in_principale(partita_vuota())
    pietra = CARTE["Pietra di Pulsar"]
    annuncia(p, 0, pietra, abilita=True, pagamento={"costo": {}}, chiave_turno=("pietra", 1))
    with pytest.raises(AzioneIllegale, match="6.4"):
        annuncia(p, 0, pietra, abilita=True, pagamento={"costo": {}}, chiave_turno=("pietra", 1))
    annuncia(p, 0, pietra, abilita=True, pagamento={"costo": {}}, chiave_turno=("pietra", 2))  # un'altra copia
    p.turno += 1                                            # turno avversario: di nuovo usabile
    p.giocatore_di_turno = 1
    annuncia(p, 0, pietra, abilita=True, pagamento={"costo": {}}, chiave_turno=("pietra", 1))


# ---- Pila (6.6, 6.8, 6.9) --------------------------------------------------

def test_6_6_ordine_pila():
    p = in_principale(partita_vuota())          # di turno: giocatore 0
    ricco(p, 0)
    ricco(p, 1)
    risolte, chiesti = [], []
    iscrivi(p, "voce_risolta", 0, lambda p, e: risolte.append(e.dati["voce"].dati["nome"]))
    a = annuncia(p, 1, CARTE["Rosario"])         # rapida dell'avversario nel mio turno
    a.dati["nome"] = "A"

    fatto = []

    def rispondi(p, g):
        chiesti.append(g)
        if g == 0 and len(p.pila) == 1 and not fatto:
            fatto.append(1)
            b = annuncia(p, 0, CARTE["Rosario"])
            b.dati["nome"] = "B"
            return True
        return False

    p.rispondi = rispondi
    finestra_risposte(p)
    assert risolte == ["B", "A"]                 # l'ultima annunciata si risolve per prima
    assert chiesti == [0, 1, 0,                  # risposta, passa, passa: si risolve B
                       0, 1]                     # poi risponde prima il giocatore di turno
    assert p.pila == []


def test_6_6_costi_pagati_all_annuncio():
    p = in_principale(partita_vuota())
    aggiungi_mana(p, 0, {"Mente": 1, "Generico": 1})
    annuncia(p, 0, CARTE["Periodo"])
    assert p.giocatori[0].mana == {}
    with pytest.raises(AzioneIllegale, match="3.2"):
        annuncia(p, 0, CARTE["Rosario"])


def test_6_8_bersaglio_non_valido():
    p = in_principale(partita_vuota())
    terreno(p, 1, 0, "Praterie")
    ricco(p, 0)
    da_colpire = p.metti_creatura(1, 0, CARTE["Maiale"])
    altra = p.metti_creatura(1, 0, CARTE["Maiale"])
    s = p.metti_struttura(1, 0, CARTE["Granaio"])
    colpite = []
    voce = annuncia(p, 0, CARTE["Periodo"], bersagli=[da_colpire, altra],
                    effetto=lambda p, v: colpite.extend(v.validi))
    from paesaggio.regole.campo import copri
    p.giocatore_di_turno = 1
    p.fase = "principale"
    copri(p, 1, da_colpire, s)                  # prima della risoluzione il bersaglio viene coperto
    risolvi_cima(p)
    assert colpite == [altra]                   # sugli altri bersagli validi sì
    assert CARTE["Periodo"] in p.giocatori[0].cimitero
    assert voce.validi == [altra]


def test_6_8_nessun_bersaglio_valido_nessun_effetto():
    p = in_principale(partita_vuota())
    terreno(p, 1, 0, "Praterie")
    ricco(p, 0)
    cr = p.metti_creatura(1, 0, CARTE["Maiale"])
    visto = []
    annuncia(p, 0, CARTE["Periodo"], bersagli=[cr], effetto=lambda p, v: visto.append(1))
    p.giocatori[1].lane[0].creature.remove(cr)   # lascia il campo
    risolvi_cima(p)
    assert visto == [] and CARTE["Periodo"] in p.giocatori[0].cimitero


def test_6_8_bersaglio_incorruttibile_avversario():
    p = in_principale(partita_vuota())
    terreno(p, 1, 0, "Praterie")
    cr = p.metti_creatura(1, 0, CARTE["Maiale"])
    voce_mia = type("V", (), {"g": 0})()
    voce_sua = type("V", (), {"g": 1})()
    assert bersaglio_valido(p, cr, voce_mia)
    cr.keyword.add("Incorruttibile")
    assert not bersaglio_valido(p, cr, voce_mia)
    assert bersaglio_valido(p, cr, voce_sua)


def test_6_9_annulla():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    aggiungi_mana(p, 0, {"Botanico": 1, "Generico": 1})
    entrate = []
    iscrivi(p, "creatura_entrata", 0, lambda p, e: entrate.append(e))
    voce = annuncia(p, 0, CARTE["Maiale"], lane=0)
    assert p.giocatori[0].mana == {}
    annulla(p, voce)
    risolvi_cima(p)
    assert list(p.creature(0)) == [] and entrate == []     # non entra, niente effetti di entrata
    assert CARTE["Maiale"] in p.giocatori[0].cimitero
    assert p.giocatori[0].mana == {}                       # costi non rimborsati


def test_6_9_creatura_non_annullata_entra():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    aggiungi_mana(p, 0, {"Botanico": 1, "Generico": 1})
    annuncia(p, 0, CARTE["Maiale"], lane=0)
    risolvi_cima(p)
    assert len(list(p.creature(0))) == 1


def test_6_9_creatura_lane_illegale_rifiutata_all_annuncio():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Luria")
    aggiungi_mana(p, 0, {"Botanico": 1, "Generico": 1})
    with pytest.raises(AzioneIllegale, match="4.13"):
        annuncia(p, 0, CARTE["Maiale"], lane=0)
    assert p.giocatori[0].mana == {"Botanico": 1, "Generico": 1} and p.pila == []


# ---- Destinazione dopo la risoluzione (6.10-6.12) -------------------------

def test_6_10_normali_e_rapide_al_cimitero():
    p = in_principale(partita_vuota())
    ricco(p, 0)
    ricco(p, 1)
    annuncia(p, 0, CARTE["Periodo"])
    annuncia(p, 1, CARTE["Rosario"])
    risolvi_cima(p)
    risolvi_cima(p)
    assert p.giocatori[1].cimitero == [CARTE["Rosario"]]
    assert p.giocatori[0].cimitero == [CARTE["Periodo"]]


def test_6_11_oggetto_resta_a_destra():
    p = in_principale(partita_vuota())
    ricco(p, 0)
    annuncia(p, 0, CARTE["Cubo convertitore verde"])
    risolvi_cima(p)
    assert [o.carta.nome for o in p.giocatori[0].reliquiario] == ["Cubo convertitore verde"]
    assert p.giocatori[0].cimitero == []


def test_6_11_oggetto_immediato_al_cimitero():
    p = in_principale(partita_vuota())
    ricco(p, 0)
    annuncia(p, 0, CARTE["Cristallo di Botan"], persiste=False)
    risolvi_cima(p)
    assert p.giocatori[0].reliquiario == []
    assert p.giocatori[0].cimitero == [CARTE["Cristallo di Botan"]]


def test_6_12_reliquia_resta_a_destra():
    p = in_principale(partita_vuota())
    ricco(p, 0)
    annuncia(p, 0, CARTE["Pietra di Pulsar"])
    risolvi_cima(p)
    assert [o.carta.nome for o in p.giocatori[0].reliquiario] == ["Pietra di Pulsar"]
    assert p.trova(p.giocatori[0].reliquiario[0].uid) is p.giocatori[0].reliquiario[0]


def test_6_1_le_magie_sono_giocate():
    p = in_principale(partita_vuota())
    ricco(p, 0)
    viste = []
    iscrivi(p, "magia_giocata", 0, lambda p, e: viste.append(e.dati["carta"].nome))
    annuncia(p, 0, CARTE["Periodo"])
    assert viste == ["Periodo"]


# ---- Incantesimi (6.13) ----------------------------------------------------

def fine_turno(p, g):
    emetti(p, Evento("fine_turno", {"giocatore": g}))


def test_6_13_durata_scritta_sulla_carta():
    assert CARTE["Necrosi"].durata == 3
    assert CARTE["Serenità"].durata == 4
    assert CARTE["Maiale"].durata is None


def test_6_13_durata_incantesimo_su_terreno_proprio():
    p = in_principale(partita_vuota())              # turno 3, giocatore 0
    t = terreno(p, 0, 0, "Praterie")
    ricco(p, 0)
    gioca_incantesimo(p, 0, CARTE["Necrosi"], t)
    risolvi_cima(p)
    inc = p.giocatori[0].lane[0].incantesimi[0]
    assert inc.counter["turni"] == 3
    fine_turno(p, 0)                                # il turno in cui si gioca non conta
    assert inc.counter["turni"] == 3
    fine_turno(p, 1)                                # i turni dell'avversario non contano
    assert inc.counter["turni"] == 3
    p.turno = 5
    fine_turno(p, 0)
    assert inc.counter["turni"] == 2
    p.turno = 7
    fine_turno(p, 0)
    assert inc.counter["turni"] == 1
    p.turno = 9
    fine_turno(p, 0)
    assert p.giocatori[0].lane[0].incantesimi == []
    assert CARTE["Necrosi"] in p.giocatori[0].cimitero


def test_6_13_durata_incantesimo_su_terreno_avversario():
    p = in_principale(partita_vuota())
    t = terreno(p, 1, 0, "Praterie")
    ricco(p, 0)
    gioca_incantesimo(p, 0, CARTE["Necrosi"], t)
    risolvi_cima(p)
    inc = p.giocatori[1].lane[0].incantesimi[0]
    assert inc.proprietario == 0
    fine_turno(p, 0)                                # i turni si contano per il controllore del Terreno
    assert inc.counter["turni"] == 3
    p.turno = 4
    fine_turno(p, 1)
    assert inc.counter["turni"] == 2


def test_6_13_terreno_via_incantesimo_al_cimitero():
    from paesaggio.regole.campo import rimuovi_terreno
    p = in_principale(partita_vuota())
    t = terreno(p, 1, 0, "Praterie")
    ricco(p, 0)
    gioca_incantesimo(p, 0, CARTE["Necrosi"], t)
    risolvi_cima(p)
    rimuovi_terreno(p, 1, 0)
    assert CARTE["Necrosi"] in p.giocatori[0].cimitero      # va al cimitero del proprietario
    assert p.giocatori[1].lane[0].incantesimi == []


def test_6_13_piu_incantesimi_sullo_stesso_terreno():
    p = in_principale(partita_vuota())
    t = terreno(p, 0, 0, "Praterie")
    ricco(p, 0)
    gioca_incantesimo(p, 0, CARTE["Necrosi"], t)
    risolvi_cima(p)
    gioca_incantesimo(p, 0, CARTE["Serenità"], t)
    risolvi_cima(p)
    assert len(p.giocatori[0].lane[0].incantesimi) == 2


def test_6_13_terreno_non_piu_valido_incantesimo_al_cimitero():
    from paesaggio.regole.campo import rimuovi_terreno
    p = in_principale(partita_vuota())
    t = terreno(p, 1, 0, "Praterie")
    ricco(p, 0)
    gioca_incantesimo(p, 0, CARTE["Necrosi"], t)
    rimuovi_terreno(p, 1, 0)                                # prima della risoluzione
    risolvi_cima(p)
    assert CARTE["Necrosi"] in p.giocatori[0].cimitero
    assert p.giocatori[1].lane[0].incantesimi == []


def test_6_13_solo_su_un_terreno():
    p = in_principale(partita_vuota())
    ricco(p, 0)
    with pytest.raises(AzioneIllegale, match="6.13"):
        gioca_incantesimo(p, 0, CARTE["Necrosi"], None)


# ---- Trappole (6.14-6.17) --------------------------------------------------

def test_6_14_una_trappola_per_terreno():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    ricco(p, 0)
    t = piazza_trappola(p, 0, CARTE["Confinamento"], 0)
    assert t.coperta and t in p.giocatori[0].lane[0].trappole
    with pytest.raises(AzioneIllegale, match="6.14"):
        piazza_trappola(p, 0, CARTE["Semitrappola"], 0)


def test_6_14_costo_al_piazzamento_e_solo_proprio_terreno():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 1, 0, "Praterie")
    aggiungi_mana(p, 0, {"Generico": 3})
    piazza_trappola(p, 0, CARTE["Confinamento"], 0)
    assert p.giocatori[0].mana == {}
    p2 = in_principale(partita_vuota())
    with pytest.raises(AzioneIllegale, match="6.14"):       # lane senza Terreno
        piazza_trappola(p2, 0, CARTE["Confinamento"], 0)
    terreno(p2, 0, 0, "Praterie")
    with pytest.raises(AzioneIllegale, match="3.2"):         # senza mana
        piazza_trappola(p2, 0, CARTE["Confinamento"], 0)


def test_6_14_solo_nella_propria_fase_principale_o_secondaria():
    p = in_principale(partita_vuota(), g=1)
    terreno(p, 0, 0, "Praterie")
    ricco(p, 0)
    with pytest.raises(AzioneIllegale, match="6.14"):
        piazza_trappola(p, 0, CARTE["Confinamento"], 0)


def test_6_14_terreno_aperto_senza_trappole():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Lande di cemento")
    ricco(p, 0)
    with pytest.raises(AzioneIllegale, match="6.14"):
        piazza_trappola(p, 0, CARTE["Confinamento"], 0)


def test_6_14_i_token_si_accumulano():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    ricco(p, 0)
    piazza_trappola(p, 0, CARTE["Confinamento"], 0)
    for _ in range(3):
        piazza_trappola(p, 0, CARTE["Cubo di pseudohumus"], 0, token=True)
    assert len(p.giocatori[0].lane[0].trappole) == 4


def test_6_15_il_piazzamento_non_rivela_l_identita():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    ricco(p, 0)
    t = piazza_trappola(p, 0, CARTE["Confinamento"], 0)
    assert t.coperta is True


def test_6_16_rivela_obbligatoria_facoltativa():
    for facoltativa, sceglie, rivelata in ((False, False, True), (True, False, False), (True, True, True)):
        p = in_principale(partita_vuota())
        terreno(p, 0, 0, "Praterie")
        ricco(p, 0)
        t = piazza_trappola(p, 0, CARTE["Confinamento"], 0)
        p.sceglie_rivelare = lambda p, g, trappola, s=sceglie: s
        usata = []
        esito = rivela_trappola(p, 0, t, lambda p: usata.append(1), facoltativa=facoltativa)
        assert esito is rivelata and bool(usata) is rivelata
        assert (t not in p.giocatori[0].lane[0].trappole) is rivelata
        assert t.coperta is (not rivelata)


def test_6_16_dopo_l_effetto_cimitero_salvo_permanenti():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 0, 1, "Praterie")
    ricco(p, 0)
    a = piazza_trappola(p, 0, CARTE["Confinamento"], 0)
    b = piazza_trappola(p, 0, CARTE["Nanoparticella involontaria"], 1)
    resta = []
    iscrivi(p, "trappola_rivelata", 1, lambda p, e: resta.append(e.dati["permanente"]))
    rivela_trappola(p, 0, a, lambda p: None)
    rivela_trappola(p, 0, b, lambda p: None, permanente=True)
    assert resta == [False, True]
    assert CARTE["Confinamento"] in p.giocatori[0].cimitero
    assert b in p.giocatori[0].lane[1].trappole and b.coperta is False
    assert CARTE["Nanoparticella involontaria"] not in p.giocatori[0].cimitero


def test_6_16_token_trappola_scompare():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    t = piazza_trappola(p, 0, CARTE["Cubo di pseudohumus"], 0, token=True)
    rivela_trappola(p, 0, t, lambda p: None)
    assert p.giocatori[0].cimitero == [] and p.giocatori[0].lane[0].trappole == []


def test_6_7_trappola_si_risolve_subito_e_puo_innescare():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    ricco(p, 0)
    t = piazza_trappola(p, 0, CARTE["Confinamento"], 0)
    viste = []
    iscrivi(p, "trappola_rivelata", 1, lambda p, e: viste.append(e.dati["trappola"]))
    rivela_trappola(p, 0, t, lambda p: None)
    assert viste == [t] and p.pila == [] and p.trappola_in_risoluzione is False


def test_6_17_ordine_scelto_dal_controllore():
    p = in_principale(partita_vuota(), g=1)
    terreno(p, 0, 0, "Praterie")
    terreno(p, 0, 1, "Praterie")
    ricco(p, 0)
    p.giocatore_di_turno = 0
    a = piazza_trappola(p, 0, CARTE["Confinamento"], 0)
    b = piazza_trappola(p, 0, CARTE["Semitrappola"], 1)
    ordine = []
    for t in (a, b):
        iscrivi(p, "condizione", 0, lambda p, e, t=t: rivela_trappola(p, 0, t, lambda p, t=t: ordine.append(t)))
    p.ordina_inneschi = lambda p, g, lista: list(reversed(lista))
    emetti(p, Evento("condizione", {}))
    assert ordine == [b, a]


# ---- Funzioni di campo introdotte con la pila ------------------------------

def test_entra_creatura_non_paga():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    cr = entra_creatura(p, 0, CARTE["Maiale"], 0)
    assert cr in p.giocatori[0].lane[0].creature and cr.mal_evocazione


def test_6_9_struttura_passa_dalla_pila_ed_e_annullabile():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Campo agricolo")
    aggiungi_mana(p, 0, {"Luce": 2})
    v = annuncia(p, 0, CARTE["Granaio"], lane=0)
    risolvi_cima(p)
    assert len(p.giocatori[0].lane[0].strutture) == 1
    v2 = annuncia(p, 0, CARTE["Granaio"], lane=0)
    annulla(p, v2)
    risolvi_cima(p)
    assert len(p.giocatori[0].lane[0].strutture) == 1
    assert CARTE["Granaio"] in p.giocatori[0].cimitero
    with pytest.raises(AzioneIllegale, match="4.7"):
        annuncia(p, 0, CARTE["Granaio"])               # serve la lane


def test_6_6_finestra_azioni_a_pila_vuota():
    """Prima del danno (5.9) entrambi possono giocare rapide anche se la pila è vuota."""
    p = in_principale(partita_vuota())          # di turno: giocatore 0
    ricco(p, 1)
    chiesti, risolte = [], []
    iscrivi(p, "voce_risolta", 0, lambda p, e: risolte.append(e.dati["voce"].g))
    fatto = []

    def rispondi(p, g):
        chiesti.append(g)
        if g == 1 and not fatto:
            fatto.append(1)
            annuncia(p, 1, CARTE["Rosario"])
            return True
        return False

    p.rispondi = rispondi
    finestra_azioni(p)
    assert risolte == [1] and p.pila == []
    assert chiesti == [0, 1,            # il giocatore di turno passa, l'avversario annuncia
                       0, 1,            # risposte: passano entrambi, si risolve
                       0, 1]            # poi riparte la finestra: passano entrambi, si chiude
