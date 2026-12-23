"""Task 54: le 33 carte approvate il 22 dicembre e i loro 3 token, una prova (o più) per ogni frase del testo."""
import pytest

from aiuti import CARTE, partita_vuota, viaggia
from paesaggio.azioni import Azione, applica, azioni_legali
from paesaggio.carte import tutte  # noqa: F401
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.combattimento import DichiarazioneAttacco, difensori_possibili, svolgi_combattimento
from paesaggio.regole.mana import aggiungi_ingranaggi, produci
from paesaggio.regole.pila import annuncia, risolvi_cima
from paesaggio.regole.preparazione import pesca

VC = "Viadotto qualunque"
ELEMENTI = ("Sangue", "Luce", "Meccanico", "Mente", "Botanico", "Generico")


def tavolo(terreno=VC, g=0):
    p = partita_vuota()
    for h in (0, 1):
        for i in range(3):
            p.metti_terreno(h, i, CARTE[terreno]).dati["entrato_turno"] = 0
        p.giocatori[h].mazzo = [CARTE["Maiale"]] * 12
    p.turno, p.giocatore_di_turno, p.fase = 3, g, "principale"
    return p


def terreno(p, g, lane, nome):
    t = p.metti_terreno(g, lane, CARTE[nome])
    t.dati["entrato_turno"] = 0
    return t


def crea(p, g, lane, nome, **kw):
    cr = campo.entra_creatura(p, g, CARTE[nome], lane, **kw)
    cr.mal_evocazione = False
    return cr


def struttura(p, g, lane, nome, coperta=None):
    s = campo.entra_struttura(p, g, CARTE[nome], lane)
    if coperta is not None:
        campo.copri(p, g, coperta, s, gratis=True)
    return s


def trappola(p, g, lane, nome):
    from paesaggio.stato import CartaInCampo
    t = CartaInCampo(CARTE[nome], p.uid(), g, g, coperta=True, dati={"token": False})
    p.giocatori[g].lane[lane].trappole.append(t)
    return t


def gioca(p, g, nome, *bersagli, **kw):
    """Annuncia la carta con tutto il mana che serve e la risolve."""
    p.giocatori[g].mana = {e: 9 for e in ELEMENTI}
    p.giocatori[g].mano.append(CARTE[nome])
    voce = abilita.gioca_magia(p, g, CARTE[nome], bersagli=bersagli, **kw)
    risolvi_cima(p)
    return voce


def assalto(p, *attaccanti, difese=None):
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(c.uid, c.lane) for c in attaccanti], difese or {})


def inizio_turno(p, g):
    p.giocatore_di_turno = g
    emetti(p, Evento("inizio_turno", {"giocatore": g}))


def nomi(p, g):
    return sorted(c.carta.nome for c in p.creature(g))


def oggetti(p, g):
    return [o.carta.nome for o in p.giocatori[g].reliquiario]


def fede(p, g, lane, stadio):
    keyword.dai_fede(p, g, lane)
    p.giocatori[g].lane[lane].fede["stadio"] = {"Agnostico": 1, "Credente": 2, "Devoto": 3}[stadio]
    emetti(p, Evento("prova", {}))


def corpo(cr):
    return attacco(cr), vita_massima(cr)


# ---- Omini ---------------------------------------------------------------------------------------------------------------

def test_omino_di_cioccolata_al_cimitero_da_3_ingranaggi_e_un_counter_a_un_altro_omino():
    p = tavolo()
    morto, altro, coperto = crea(p, 0, 0, "Omino di cioccolata"), crea(p, 0, 1, "Omino cannuccia"), crea(p, 0, 2, "Omino di cavi")
    struttura(p, 0, 2, "Granaio", coperto)
    suo = crea(p, 1, 0, "Omino cannuccia")
    keyword.sacrifica(p, morto)
    assert p.giocatori[0].ingranaggi == 3
    assert corpo(altro) == (3, 3) and corpo(coperto) == (1, 1) and corpo(suo) == (2, 2)


def test_omino_di_cioccolata_da_solo_da_solo_gli_ingranaggi():
    p = tavolo()
    keyword.sacrifica(p, crea(p, 0, 0, "Omino di cioccolata"))
    assert p.giocatori[0].ingranaggi == 3


def test_omino_cannuccia_osserva_3_quando_un_tuo_omino_lascia_il_campo_lei_compresa():
    p = tavolo()
    viste = []
    p.scegli = lambda p, g, tema, o: viste.append((g, len(o))) or o[0]
    cannuccia, a, b, c = (crea(p, 0, 0, n) for n in ("Omino cannuccia", "Omino di cavi", "Omino di cavi", "Omino di cavi"))
    crea(p, 1, 0, "Omino di cavi")
    keyword.sacrifica(p, a)
    campo.esilia(p, b)
    campo.torna_in_mano(p, c)
    assert viste == [(0, 4)] * 3                                 # "nessuna" e le 3 carte guardate
    keyword.sacrifica(p, crea(p, 0, 1, "Maiale"))                # non è un Omino
    keyword.sacrifica(p, next(p.creature(1)))                    # non è tuo
    assert len(viste) == 3
    keyword.sacrifica(p, cannuccia)
    assert len(viste) == 4


def test_omino_cannuccia_coperta_non_guarda_gli_altri_omini():
    p = tavolo()
    viste = []
    p.scegli = lambda p, g, tema, o: viste.append(g) or o[0]
    cannuccia = crea(p, 0, 0, "Omino cannuccia")
    struttura(p, 0, 0, "Granaio", cannuccia)
    keyword.sacrifica(p, crea(p, 0, 1, "Omino di cavi"))
    assert viste == []


def test_omino_di_cavi_da_1_vita_agli_altri_omini_scoperti():
    p = tavolo()
    cavi, altro, coperto = crea(p, 0, 0, "Omino di cavi"), crea(p, 0, 1, "Omino cannuccia"), crea(p, 0, 2, "Omino cannuccia")
    maiale, suo = crea(p, 0, 1, "Maiale"), crea(p, 1, 0, "Omino cannuccia")
    struttura(p, 0, 2, "Granaio", coperto)
    assert [corpo(c) for c in (cavi, altro, coperto, suo)] == [(1, 1), (2, 3), (2, 2), (2, 2)]
    assert vita_massima(maiale) == CARTE["Maiale"].vita
    crea(p, 0, 1, "Omino di cavi")
    assert corpo(altro) == (2, 4) and corpo(cavi) == (1, 2)


# ---- Meccanico -----------------------------------------------------------------------------------------------------------

def test_areoplanino_paga_3_ingranaggi_in_qualunque_momento_e_dura_un_turno():
    p = tavolo(g=1)
    cr = crea(p, 0, 0, "Areoplanino di carta di lame")
    assert not [a for a in azioni_legali(p, 0, risposta=True) if a.tipo == "attivata"]
    aggiungi_ingranaggi(p, 0, 4)
    azione = next(a for a in azioni_legali(p, 0, risposta=True) if a.tipo == "attivata" and a.uid == cr.uid)
    applica(p, azione, g=0)
    assert p.giocatori[0].ingranaggi == 1 and all(keyword.ha_keyword(cr, k) for k in ("Trascendenza", "Doppio colpo"))
    emetti(p, Evento("fine_turno", {"giocatore": 1}))
    assert not keyword.ha_keyword(cr, "Trascendenza") and not keyword.ha_keyword(cr, "Doppio colpo")


def test_donna_di_latta_keyword_mantenimento_e_ingranaggi_alla_fine():
    p = tavolo()
    cr = crea(p, 0, 0, "Donna di latta")
    assert {"Incorruttibile", "Doppio colpo"} <= cr.carta.keyword_stampate
    aggiungi_ingranaggi(p, 0, 1)
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.trova(cr.uid) is cr and p.giocatori[0].ingranaggi == 0
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.trova(cr.uid) is None and p.giocatori[0].ingranaggi == 3


def test_bestione_lascia_un_frammento_ma_il_ritorno_di_ossessione_non_conta():
    p = tavolo()
    cr = crea(p, 0, 0, "Singolo bestione frammentario")
    assert {"Primo colpo", "Ossessione"} <= cr.carta.keyword_stampate
    p.giocatori[0].ingranaggi = 0
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))    # non paga: 4/4 torna 2/2, poi 1/1, poi muore
    assert corpo(cr) == (2, 2) and oggetti(p, 0) == []
    keyword.sacrifica(p, cr)
    assert corpo(cr) == (1, 1) and oggetti(p, 0) == []
    keyword.sacrifica(p, cr)
    assert p.trova(cr.uid) is None and oggetti(p, 0) == ["Frammento"]
    campo.esilia(p, crea(p, 0, 0, "Singolo bestione frammentario"))
    campo.torna_in_mano(p, crea(p, 0, 0, "Singolo bestione frammentario"))
    assert oggetti(p, 0) == ["Frammento"] * 3


def test_bestione_entra_con_1_ingranaggio_ma_non_quando_torna_per_ossessione():
    p = tavolo()
    cr = crea(p, 0, 0, "Singolo bestione frammentario")
    assert p.giocatori[0].ingranaggi == 1
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert corpo(cr) == (4, 4) and p.giocatori[0].ingranaggi == 0
    keyword.sacrifica(p, cr)
    assert corpo(cr) == (2, 2) and p.giocatori[0].ingranaggi == 0
    p.giocatori[0].ingranaggi = 5
    crea(p, 0, 1, "Singolo bestione frammentario")
    assert p.giocatori[0].ingranaggi == 5                         # la capacità è 5 (3.11)


def test_frammento_si_sacrifica_per_1_vita_e_1_ingranaggio():
    p = tavolo()
    o = abilita.crea_token_oggetto(p, 0, CARTE["Frammento"])
    vita = p.giocatori[0].vita
    applica(p, next(a for a in azioni_legali(p, 0) if a.uid == o.uid), g=0)
    assert (p.giocatori[0].vita, p.giocatori[0].ingranaggi) == (vita - 1, 1)
    assert oggetti(p, 0) == [] and CARTE["Frammento"] not in p.giocatori[0].cimitero


def test_ascensore_senza_creatura_non_chiede_il_mantenimento():
    p = tavolo()
    chieste = []
    p.sceglie_pagare = lambda p, g, o: chieste.append(o) or True
    s = struttura(p, 0, 0, "Ascensore tubolare")
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert chieste == [] and p.trova(s.uid) is s


def test_ascensore_con_una_creatura_paga_1_ingranaggio_o_va_al_cimitero():
    p = tavolo()
    cr = crea(p, 0, 0, "Maiale")
    s = struttura(p, 0, 0, "Ascensore tubolare", cr)
    aggiungi_ingranaggi(p, 0, 1)
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.trova(s.uid) is s and p.giocatori[0].ingranaggi == 0
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.trova(s.uid) is None and cr.coperta_da is None and p.trova(cr.uid) is cr


def test_ascensore_da_1_attacco_permanente_alla_coperta_a_ogni_tuo_turno():
    p = tavolo()
    cr = crea(p, 0, 0, "Maiale")
    struttura(p, 0, 0, "Ascensore tubolare", cr)
    inizio_turno(p, 0)
    inizio_turno(p, 1)
    inizio_turno(p, 0)
    assert corpo(cr) == (CARTE["Maiale"].attacco + 2, CARTE["Maiale"].vita)


def test_babbo_natale_scarta_una_carta_per_3_ingranaggi_se_vuole():
    for voglia in (True, False):
        p = tavolo()
        cr = crea(p, 0, 0, "Babbo Natale Metallizzato")
        p.giocatori[0].mano = [CARTE["Maiale"], CARTE["Malumaca"]]
        p.scegli = lambda p, g, tema, o, v=voglia: o[1] if v else None
        assalto(p, cr)
        g = p.giocatori[0]
        assert (g.ingranaggi, len(g.mano), len(g.cimitero)) == ((3, 1, 1) if voglia else (0, 2, 0))


def test_babbo_natale_non_scatta_se_e_difeso_e_senza_carte_in_mano_non_chiede():
    p = tavolo()
    cr, dif = crea(p, 0, 0, "Babbo Natale Metallizzato"), crea(p, 1, 0, "Maiale")
    p.scegli = lambda p, g, tema, o: pytest.fail("non si chiede niente")
    p.giocatori[0].mano = [CARTE["Maiale"]]
    assalto(p, cr, difese={cr.uid: dif})
    p = tavolo()
    p.scegli = lambda p, g, tema, o: pytest.fail("non si chiede niente")
    assalto(p, crea(p, 0, 0, "Babbo Natale Metallizzato"))
    assert not CARTE["Babbo Natale Metallizzato"].leggendaria


def test_drugo_viaggia_e_ha_salute_quando_e_coperto():
    p = tavolo()
    cr = crea(p, 0, 0, "Drugo")
    assert {"Viaggiare", "Salute"} <= cr.carta.keyword_stampate
    viaggia(p, 0, cr, 2)
    cr.danno = 1
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert cr.lane == 2 and cr.danno == 1
    struttura(p, 0, 2, "Granaio", cr)
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert cr.danno == 0


# ---- Terreni -------------------------------------------------------------------------------------------------------------

def test_dreamland_aggiunge_un_counter_e_non_si_ripete():
    p = tavolo()
    terreno(p, 0, 0, "Dreamland Deponia")
    qui, altrove = crea(p, 0, 0, "Maiale"), crea(p, 0, 1, "Maiale")
    a, v = CARTE["Maiale"].attacco, CARTE["Maiale"].vita
    campo.metti_counter(p, qui)
    assert corpo(qui) == (a + 2, v + 2)
    campo.metti_counter(p, qui, 3)                               # tre insieme: uno in più, non tre
    campo.metti_counter(p, altrove)
    assert corpo(qui) == (a + 6, v + 6) and corpo(altrove) == (a + 1, v + 1)


def test_dreamland_non_tocca_una_creatura_coperta():
    p = tavolo()
    terreno(p, 0, 0, "Dreamland Deponia")
    cr = crea(p, 0, 0, "Maiale")
    struttura(p, 0, 0, "Granaio", cr)
    campo.metti_counter(p, cr)
    assert attacco(cr) == CARTE["Maiale"].attacco + 1             # 4.21


def test_lago_di_pesci_titanio_ospita_tutti_e_da_un_pesce_per_una_creatura_non_token():
    p = tavolo()
    terreno(p, 0, 0, "Lago di pesci titanio")
    assert {0} <= set(campo.lane_legali(p, 0, CARTE["Donna di latta"])) & set(campo.lane_legali(p, 0, CARTE["Drago marino"]))
    assert 0 not in campo.lane_legali(p, 0, CARTE["Maiale"])       # l'identità conta sempre per le non Marine
    keyword.sacrifica(p, crea(p, 0, 0, "Drugo"))
    pesce = next(p.creature(0))
    assert (pesce.carta.nome, pesce.lane, pesce.token, corpo(pesce)) == ("Pesce titanio", 0, True, (3, 2))
    assert "Marino" in pesce.carta.keyword_stampate
    keyword.sacrifica(p, pesce)
    keyword.sacrifica(p, crea(p, 0, 1, "Drugo"))
    assert list(p.creature(0)) == []


def test_lago_di_pesci_titanio_produce_2_meccanico():
    assert CARTE["Lago di pesci titanio"].produzione == {"Meccanico": 2}


def test_lago_di_pesci_titanio_un_pesce_solo_per_turno():
    p = tavolo()
    terreno(p, 0, 0, "Lago di pesci titanio")
    for _ in range(3):
        keyword.sacrifica(p, crea(p, 0, 0, "Drugo"))
    assert nomi(p, 0) == ["Pesce titanio"]
    p.turno += 1                                                 # vale anche nel turno avversario (6.4)
    keyword.sacrifica(p, crea(p, 0, 0, "Drugo"))
    assert nomi(p, 0) == ["Pesce titanio"] * 2


def test_lago_di_pesci_titanio_non_conta_esilio_e_ritorno_di_ossessione():
    p = tavolo()
    terreno(p, 0, 0, "Lago di pesci titanio")
    campo.esilia(p, crea(p, 0, 0, "Drugo"))
    cr = crea(p, 0, 0, "Singolo bestione frammentario")
    keyword.sacrifica(p, cr)
    assert nomi(p, 0) == ["Singolo bestione frammentario"]


def test_poste_comunali_da_viaggiare_alle_scoperte_della_lane():
    p = tavolo()
    terreno(p, 0, 0, "Poste comunali")
    qui, altrove, suo = crea(p, 0, 0, "Omino di cavi"), crea(p, 0, 1, "Omino di cavi"), crea(p, 1, 0, "Omino di cavi")
    assert [keyword.ha_keyword(c, "Viaggiare") for c in (qui, altrove, suo)] == [True, False, False]
    assert {a.scelte for a in azioni_legali(p, 0) if a.nome == "Viaggiare" and a.uid == qui.uid} == {1, 2}
    viaggia(p, 0, qui, 1)
    assert not keyword.ha_keyword(qui, "Viaggiare")


def test_ponte_sconveniente_produce_di_piu_per_ogni_struttura():
    for strutture, atteso in (((), 1), (("Granaio",), 2), (("Sede del seme",), 3)):
        p = tavolo()
        terreno(p, 0, 0, "Ponte sconveniente")
        for i in (1, 2):
            p.giocatori[0].lane[i].terreno = None
        for n in strutture:
            struttura(p, 0, 0, n)
        assert all(CARTE[n].difensiva == (atteso == 3) for n in strutture)
        produci(p, 0)
        assert p.giocatori[0].mana.get("Meccanico", 0) == atteso and sum(p.giocatori[0].mana.values()) == atteso


def test_ponte_sconveniente_da_1_1_alle_creature_meccanico_scoperte_della_lane():
    p = tavolo()
    terreno(p, 0, 0, "Ponte sconveniente")
    qui, altrove, token = crea(p, 0, 0, "Omino di cavi"), crea(p, 0, 1, "Omino di cavi"), crea(p, 0, 0, "Rottami", token=True)
    assert corpo(qui)[0] == 2 and corpo(altrove)[0] == 1 and corpo(token) == (0, 1)
    struttura(p, 0, 0, "Granaio", qui)
    assert corpo(qui)[0] == 1


def test_via_boiardo_27_le_strutture_cadono_con_1_colpo_in_meno():
    p = tavolo()
    terreno(p, 0, 0, "Via Boiardo 27")
    qui, dif, altrove = struttura(p, 0, 0, "Granaio"), struttura(p, 0, 0, "Sede del seme"), struttura(p, 0, 1, "Granaio")
    assert [campo.colpi_necessari(s, p) for s in (qui, dif, altrove)] == [1, 2, 2]
    campo.colpisci_struttura(p, qui, None)
    assert p.trova(qui.uid) is None and nomi(p, 0) == []           # non è Landa Laida: nessuno Zombie


# ---- Magie ---------------------------------------------------------------------------------------------------------------

def test_lucius_infundo_pesca_e_mette_un_counter():
    p = tavolo()
    mia, botanica, sua = crea(p, 0, 0, "Omino cannuccia"), crea(p, 0, 0, "Maiale"), crea(p, 1, 0, "Omino cannuccia")
    p.giocatori[0].mana = {e: 9 for e in ELEMENTI}
    p.giocatori[0].mano = [CARTE["Lucius Infundo"]]
    assert {a.bersagli for a in azioni_legali(p, 0) if a.carta == "Lucius Infundo"} == {(mia.uid,)}
    applica(p, Azione("gioca", carta="Lucius Infundo", bersagli=(mia.uid,)), g=0)
    assert corpo(mia) == (3, 3) and len(p.giocatori[0].mano) == 1 and corpo(sua) == (2, 2) and botanica.danno == 0


def test_alba_di_eternit_costa_3_luce_e_1_generico():
    assert CARTE["Alba di Eternit"].costo == {"Luce": 3, "Generico": 1}


def test_alba_di_eternit_cura_e_con_una_carta_in_esilio_mette_un_counter():
    for esilio in (False, True):
        p = tavolo()
        a, b, sua = crea(p, 0, 0, "Donna di latta"), crea(p, 0, 1, "Babbo Natale Metallizzato"), crea(p, 1, 0, "Donna di latta")
        coperta = crea(p, 0, 2, "Donna di latta")
        struttura(p, 0, 2, "Granaio", coperta)
        a.danno = sua.danno = coperta.danno = 2
        if esilio:
            p.giocatori[1].esilio.append(CARTE["Maiale"])
        gioca(p, 0, "Alba di Eternit")
        assert (a.danno, sua.danno, coperta.danno) == (0, 2, 2)
        assert (corpo(a), corpo(b)) == (((3, 4), (4, 6)) if esilio else ((2, 3), (3, 5)))
        assert corpo(coperta) == corpo(sua) == (2, 3)


def test_griglia_di_calcolo_ognuno_divide_le_sue_e_l_altro_sceglie():
    p = tavolo()
    mie = [crea(p, 0, i, "Omino cannuccia") for i in range(3)]
    sue = [crea(p, 1, i, "Donna di latta") for i in range(2)]
    coperta = crea(p, 1, 2, "Donna di latta")
    struttura(p, 1, 2, "Granaio", coperta)
    domande = []

    def scegli(p, g, tema, o):
        domande.append((g, tema))
        if tema == "griglia_dividi":                             # il primo gruppo: la prima propria creatura
            return next((x for x in o if x in (mie[0], sue[0])), None)
        return o[1] if g == 0 else o[0]                          # chi gioca sceglie il secondo gruppo, l'altro il primo
    p.scegli = scegli
    gioca(p, 0, "Griglia di calcolo")
    assert [t for t in domande if t[1] == "griglia_scegli"] == [(0, "griglia_scegli"), (1, "griglia_scegli")]
    assert [p.trova(c.uid) is c for c in (*mie, *sue, coperta)] == [False, True, True, True, False, True]


def test_griglia_di_calcolo_non_e_distruzione_e_un_gruppo_vuoto_salva_tutti():
    p = tavolo()
    crea(p, 0, 0, "Maiale").counter["Scudo"] = 1
    sua = crea(p, 1, 0, "Maiale")
    p.scegli = lambda p, g, tema, o: None if tema == "griglia_dividi" else (o[0] if g == 0 else o[1])
    gioca(p, 0, "Griglia di calcolo")                            # nessuno nel primo gruppo: tutti stanno nel secondo
    assert p.trova(sua.uid) is sua                               # chi gioca ha scelto il gruppo vuoto
    assert list(p.creature(0)) == []                             # lo Scudo non protegge (8.9)


def test_ciao_e_addio_solo_su_costo_3_o_inferiore():
    for nome, esilio in (("Ciao!", False), ("Addio!", True)):
        p = tavolo()
        piccola, grande = crea(p, 1, 0, "Drugo"), crea(p, 1, 1, "Babbo Natale Metallizzato")
        incorr, mia = crea(p, 1, 2, "Donna di latta"), crea(p, 0, 0, "Omino di cavi")
        p.giocatori[0].mana = {e: 9 for e in ELEMENTI}
        p.giocatori[0].mano = [CARTE[nome]]
        assert {a.bersagli[0] for a in azioni_legali(p, 0) if a.carta == nome} == {piccola.uid, mia.uid}
        piccola.counter["Scudo"] = 1                             # non è distruzione: lo Scudo non c'entra
        applica(p, Azione("gioca", carta=nome, bersagli=(piccola.uid,)), g=0)
        assert p.trova(piccola.uid) is None and p.trova(grande.uid) is grande and p.trova(incorr.uid) is incorr
        g = p.giocatori[1]
        assert (g.esilio, g.cimitero) == (([CARTE["Drugo"]], []) if esilio else ([], [CARTE["Drugo"]]))


def test_ciao_fa_tornare_chi_ha_ossessione_addio_no():
    for nome, resta in (("Ciao!", True), ("Addio!", False)):
        p = tavolo()
        cr = crea(p, 1, 0, "Drugo")
        cr.keyword.add("Ossessione")
        gioca(p, 0, nome, cr)
        assert (p.trova(cr.uid) is cr) == resta


def test_rendere_luce_distrugge_una_reliquia_e_il_suo_controllore_ha_un_miracolo():
    from paesaggio.stato import CartaInCampo
    p = tavolo()
    r = CartaInCampo(CARTE["Statua di sangue"], p.uid(), 1, 1, coperta=False)
    p.giocatori[1].reliquiario.append(r)
    mio = abilita.crea_token_oggetto(p, 0, CARTE["Frammento"])
    abilita.crea_token_oggetto(p, 1, CARTE["Cristallo di mana"])
    p.giocatori[0].mana = {e: 9 for e in ELEMENTI}
    p.giocatori[0].mano = [CARTE["Rendere luce"]] * 2
    assert {a.bersagli[0] for a in azioni_legali(p, 0) if a.tipo == "gioca" and a.carta == "Rendere luce"} == {r.uid, mio.uid}
    applica(p, Azione("gioca", carta="Rendere luce", bersagli=(r.uid,)), g=0)
    assert oggetti(p, 1) == ["Cristallo di mana", "Miracolo"] and p.giocatori[1].cimitero == [CARTE["Statua di sangue"]]
    applica(p, Azione("gioca", carta="Rendere luce", bersagli=(mio.uid,)), g=0)
    assert oggetti(p, 0) == ["Miracolo"]


def test_rendere_luce_distrugge_anche_una_magia_oggetto_ma_non_un_token_oggetto():
    from paesaggio.stato import CartaInCampo
    p = tavolo()
    oggetto = CartaInCampo(CARTE["Cubo convertitore verde"], p.uid(), 1, 1, coperta=False)
    p.giocatori[1].reliquiario.append(oggetto)
    for n in ("Cristallo di mana", "Miracolo", "Bolla di sangue"):
        abilita.crea_token_oggetto(p, 1, CARTE[n])
    p.giocatori[0].mana = {e: 9 for e in ELEMENTI}
    p.giocatori[0].mano = [CARTE["Rendere luce"]]
    assert {a.bersagli[0] for a in azioni_legali(p, 0) if a.tipo == "gioca" and a.carta == "Rendere luce"} == {oggetto.uid}
    applica(p, Azione("gioca", carta="Rendere luce", bersagli=(oggetto.uid,)), g=0)
    assert oggetti(p, 1) == ["Cristallo di mana", "Miracolo", "Bolla di sangue", "Miracolo"]
    assert p.giocatori[1].cimitero == [CARTE["Cubo convertitore verde"]]


def test_rendere_luce_ha_ciclo_1():
    p = tavolo()
    p.giocatori[0].mano = [CARTE["Rendere luce"]]
    applica(p, Azione("ciclo", carta="Rendere luce"), g=0)
    assert oggetti(p, 0) == ["Cristallo di mana"] and p.giocatori[0].mano == []
    assert p.giocatori[0].cimitero == [CARTE["Rendere luce"]]


def test_chiedere_il_permesso_su_una_creatura_in_campo():
    p = tavolo(g=1)
    sua, mia = crea(p, 1, 0, "Maiale"), crea(p, 0, 0, "Maiale")
    p.giocatori[0].mana = {"Mente": 1, "Botanico": 1}
    p.giocatori[0].mano = [CARTE["Chiedere il permesso"]]
    assert {a.bersagli[0] for a in azioni_legali(p, 0, risposta=True) if a.carta} == {sua.uid}
    applica(p, Azione("gioca", carta="Chiedere il permesso", bersagli=(sua.uid,)), g=0)
    emetti(p, Evento("fine_turno", {"giocatore": 1}))
    assert keyword.ha_keyword(sua, "Educazione") and not keyword.ha_keyword(mia, "Educazione")


def test_chiedere_il_permesso_in_risposta_a_una_creatura_che_viene_giocata():
    p = tavolo(g=1)
    p.giocatori[1].mana = {e: 9 for e in ELEMENTI}
    p.giocatori[1].mano, p.giocatori[0].mano = [CARTE["Maiale"]], [CARTE["Chiedere il permesso"]]
    p.giocatori[0].mana = {"Mente": 2}
    abilita.gioca_magia(p, 1, CARTE["Maiale"], lane=0)
    risposte = [a for a in azioni_legali(p, 0, risposta=True) if a.carta]
    assert [a.bersagli for a in risposte] == [(("v", 0),)]
    viste = []
    from paesaggio.eventi import iscrivi
    iscrivi(p, "creatura_entrata", 1, lambda p, e: viste.append(keyword.ha_keyword(e.dati["creatura"], "Educazione")))
    applica(p, risposte[0], g=0, risolvi=False)
    risolvi_cima(p)
    risolvi_cima(p)
    assert viste == [True] and keyword.ha_keyword(next(p.creature(1)), "Educazione")


def test_chiedere_il_permesso_vale_anche_per_un_robot_giocato_con_la_centrale():
    from paesaggio.carte.meccanico import gioca_robot_con_centrale
    p = tavolo(g=1)
    terreno(p, 1, 0, "Centrale di produzione R-13")
    coperta = crea(p, 1, 1, "Maiale")
    struttura(p, 1, 1, "Granaio", coperta)
    robot = next(c for c in CARTE.values() if "Robot" in c.sottotipi and c.identita == {"Meccanico"} and not c.fuori_mazzo)
    p.giocatori[1].mana = {e: 9 for e in ELEMENTI}
    p.giocatori[1].mano = [robot]
    gioca_robot_con_centrale(p, 1, robot, 0, [coperta])
    p.giocatori[0].mana, p.giocatori[0].mano = {"Mente": 2}, [CARTE["Chiedere il permesso"]]
    applica(p, next(a for a in azioni_legali(p, 0, risposta=True) if a.bersagli == (("v", 0),)), g=0, risolvi=False)
    risolvi_cima(p)
    risolvi_cima(p)
    cr = next(c for c in p.creature(1) if c.carta is robot)
    assert keyword.ha_keyword(cr, "Educazione") and attacco(cr) == robot.attacco + 1


# ---- Abaco e trappole ----------------------------------------------------------------------------------------------------

def _abaco(p, g=0):
    return abilita.crea_token_oggetto(p, g, CARTE["Abaco di lame"])


def test_abaco_di_lame_l_avversario_perde_1_vita_al_massimo_2_volte_per_turno():
    p = tavolo()
    _abaco(p)
    p.scegli = lambda *a: pytest.fail("non si sceglie niente")
    g = p.giocatori[1]
    vita = g.vita
    aggiungi_ingranaggi(p, 0, 1)
    assert g.vita == vita - 1
    aggiungi_ingranaggi(p, 0, 3)
    assert (g.vita, len(g.mazzo)) == (vita - 2, 12)
    aggiungi_ingranaggi(p, 1, 2)                                 # gli ingranaggi dell'avversario non contano
    p.turno += 1
    aggiungi_ingranaggi(p, 0, 3)                                 # la capacità è 5: ne tiene 1
    assert g.vita == vita - 3 and p.giocatori[0].ingranaggi == 5


def test_bulloni_a_sorpresa_dopo_una_pesca_fuori_dalla_fase_pesca():
    p = tavolo(g=1)
    t = trappola(p, 0, 0, "Bulloni a sorpresa")
    g, vita = p.giocatori[1], p.giocatori[1].vita
    p.fase = "pesca"
    pesca(p, 1)
    assert t.coperta and len(g.mano) == 1
    p.fase = "secondaria"
    pesca(p, 0)
    assert t.coperta
    pesca(p, 1, 2)                                               # finita tutta la pesca: ha 3 carte, ne scarta 1
    assert (len(g.mano), g.vita, len(g.cimitero)) == (2, vita - 2, 1)
    assert p.giocatori[0].cimitero == [CARTE["Bulloni a sorpresa"]] and not p.giocatori[0].lane[0].trappole


def test_bulloni_a_sorpresa_vale_anche_nella_fase_pesca_dell_altro():
    p = tavolo(g=0)
    trappola(p, 0, 0, "Bulloni a sorpresa")
    p.fase, vita = "pesca", p.giocatori[1].vita
    pesca(p, 1)
    assert p.giocatori[1].vita == vita - 2 and p.giocatori[1].mano == []


def test_incudine_10_danni_e_esilio_senza_trascendenza():
    p = tavolo(g=1)
    t = trappola(p, 0, 0, "Incudine su testa")
    cr, vita = crea(p, 1, 0, "Singolo bestione frammentario"), p.giocatori[0].vita
    assalto(p, cr)
    assert p.trova(cr.uid) is None and p.giocatori[1].esilio == [CARTE["Singolo bestione frammentario"]]   # niente Ossessione
    assert p.giocatori[0].vita == vita and p.trova(t.uid) is None


def test_incudine_non_scatta_con_trascendenza_sorpassare_o_attacco_gia_annullato():
    from paesaggio.eventi import iscrivi
    for keyword_, annulla in (("Trascendenza", False), ("Sorpassare", False), (None, True)):
        p = tavolo(g=1)
        t = trappola(p, 0, 0, "Incudine su testa")
        cr = crea(p, 1, 0, "Maiale")
        if keyword_:
            cr.keyword.add(keyword_)
        if annulla:
            iscrivi(p, "attacco_dichiarato", 1, lambda p, e: setattr(e.dati["attacco"], "annullato", True))
        assalto(p, cr)
        assert t.coperta and p.trova(cr.uid) is cr


@pytest.mark.parametrize("nome", ["Semitrappola", "Confinamento", "Mina a elettroni Zap", "Incudine su testa"])
@pytest.mark.parametrize("caso", ["Sorpassare", "annullato", "sospesa"])
def test_5_7_e_7_34_nessuna_trappola_scatta_per_un_attacco_che_non_c_e_piu(nome, caso):
    from paesaggio.eventi import iscrivi
    p = tavolo(g=1)
    t = trappola(p, 0, 0, nome)
    cr = crea(p, 1, 0, "Maiale")
    if caso == "Sorpassare":
        cr.keyword.add("Sorpassare")
    elif caso == "annullato":
        iscrivi(p, "attacco_dichiarato", 1, lambda p, e: setattr(e.dati["attacco"], "annullato", True))
    else:
        iscrivi(p, "attacco_dichiarato", 1, lambda p, e: keyword.sospendi(p, cr, 2))
    assalto(p, cr)
    assert t.coperta and p.trova(cr.uid) is cr


def test_5_7_due_trappole_nella_stessa_lane_la_seconda_aspetta():
    p = tavolo(g=1)
    mina, conf = trappola(p, 0, 0, "Mina a elettroni Zap"), trappola(p, 0, 0, "Confinamento")
    cr = crea(p, 1, 0, "Maiale")
    cr.vita_perm = 3
    assalto(p, cr)
    assert sorted((mina.coperta, conf.coperta)) == [False, True]


def test_incudine_chi_sopravvive_attacca_e_non_resta_marcato_per_l_esilio():
    p = tavolo(g=1)
    trappola(p, 0, 0, "Incudine su testa")
    cr, vita = crea(p, 1, 0, "Maiale"), p.giocatori[0].vita
    cr.counter["Scudo"] = 1
    assalto(p, cr)
    assert p.trova(cr.uid) is cr and p.giocatori[0].vita == vita - attacco(cr)
    keyword.sacrifica(p, cr)
    assert p.giocatori[1].esilio == []


def test_bomg_con_due_attaccanti_danno_pari_a_meta_del_proprio_attacco():
    p = tavolo(g=1)
    t = trappola(p, 0, 0, "Bomg!")
    bestia, omino, altrove = crea(p, 1, 0, "Babbo Natale Metallizzato"), crea(p, 1, 0, "Areoplanino di carta di lame"), \
        crea(p, 1, 1, "Drugo")
    vita = p.giocatori[0].vita
    assalto(p, bestia, omino, altrove)
    assert bestia.danno == 1 and p.trova(omino.uid) is None and altrove.danno == 0       # 3/2 = 1, 2/2 = 1
    assert p.giocatori[0].vita == vita - 6 and p.trova(t.uid) is None


def test_bomg_non_scatta_con_un_solo_attaccante():
    p = tavolo(g=1)
    t = trappola(p, 0, 0, "Bomg!")
    a, b = crea(p, 1, 0, "Drugo"), crea(p, 1, 1, "Drugo")
    assalto(p, a, b)
    assert t.coperta and a.danno == 0


def test_drimaldello_annulla_tutti_gli_attacchi_alla_lane_e_costa_1_vita():
    p = tavolo(g=1)
    t = trappola(p, 0, 0, "Drimaldello di pasticci")
    a, b, altrove = crea(p, 1, 0, "Drugo"), crea(p, 1, 0, "Donna di latta"), crea(p, 1, 1, "Drugo")
    vita = p.giocatori[0].vita
    assalto(p, a, b, altrove)
    assert p.giocatori[0].vita == vita - 1 - 3 and p.trova(t.uid) is None              # anche il Doppio colpo è annullato
    assert p.giocatori[0].cimitero == [CARTE["Drimaldello di pasticci"]]


# ---- Fede ----------------------------------------------------------------------------------------------------------------

def test_religioso_segue_lo_stadio_della_sua_lane():
    p = tavolo()
    cr = crea(p, 0, 0, "Religioso")
    assert corpo(cr) == (2, 2)                                   # senza Fede non è Agnostico (7.8)
    for stadio, atteso in (("Agnostico", (0, 2)), ("Credente", (3, 2)), ("Devoto", (4, 4))):
        fede(p, 0, 0, stadio)
        assert corpo(cr) == atteso


def test_paladino_segue_lo_stadio_e_da_agnostico_non_difende():
    p = tavolo(g=1)
    cr, att = crea(p, 0, 0, "Paladino di Golash"), crea(p, 1, 0, "Drugo")
    attacco_ = DichiarazioneAttacco(att.uid, 0)
    assert difensori_possibili(p, attacco_) == [cr]
    fede(p, 0, 0, "Agnostico")
    assert difensori_possibili(p, attacco_) == [] and corpo(cr) == (2, 3)
    fede(p, 0, 0, "Credente")
    assert difensori_possibili(p, attacco_) == [cr] and corpo(cr) == (3, 3) and not keyword.ha_keyword(cr, "Doppio colpo")
    fede(p, 0, 0, "Devoto")
    assert corpo(cr) == (3, 4) and keyword.ha_keyword(cr, "Doppio colpo")


def test_prete_da_fede_a_tutti_i_tuoi_terreni_con_creature_e_finisce_con_lui():
    p = tavolo()
    crea(p, 0, 1, "Maiale")
    keyword.dai_fede(p, 0, 1)
    crea(p, 1, 0, "Maiale")
    prete = crea(p, 0, 0, "Prete di Golash")
    assert [keyword.stadio_fede(p, 0, i) for i in range(3)] == ["Agnostico", "Agnostico", None]
    assert keyword.stadio_fede(p, 1, 0) is None
    crea(p, 0, 2, "Maiale")
    assert keyword.stadio_fede(p, 0, 2) == "Agnostico"
    keyword.sacrifica(p, prete)
    assert [keyword.stadio_fede(p, 0, i) for i in range(3)] == [None, "Agnostico", None]   # la 1 l'aveva da un'altra carta


def test_prete_coperto_non_da_fede():
    p = tavolo()
    prete = crea(p, 0, 0, "Prete di Golash")
    crea(p, 0, 1, "Maiale")
    struttura(p, 0, 0, "Granaio", prete)
    assert keyword.stadio_fede(p, 0, 1) is None                   # 4.21


def test_liberatore_crea_un_token_a_ogni_cura_che_toglie_danno():
    p = tavolo()
    crea(p, 0, 0, "Liberatore di Golash")
    mia, sua = crea(p, 0, 1, "Donna di latta"), crea(p, 1, 0, "Donna di latta")
    campo.cura_creatura(p, mia)
    assert "Umano Guerriero" not in nomi(p, 0)                    # non c'era danno da togliere (8.7)
    mia.danno = sua.danno = 2
    campo.cura_creatura(p, mia, 1)
    campo.cura_creatura(p, sua)                                  # vale per qualunque creatura
    token = [c for c in p.creature(0) if c.carta.nome == "Umano Guerriero"]
    assert len(token) == 2 and all(c.token and corpo(c) == (1, 1) for c in token)
    assert {"Umano", "Guerriero"} <= set(token[0].carta.sottotipi)


def test_chiesa_diroccata_secondo_lo_stadio():
    for stadio, atteso, danno in ((None, (0, 0), 0), ("Agnostico", (0, 0), 1), ("Credente", (0, 1), 0), ("Devoto", (1, 1), 0)):
        p = tavolo()
        cr = crea(p, 0, 0, "Donna di latta")
        struttura(p, 0, 0, "Chiesa diroccata", cr)
        if stadio:
            fede(p, 0, 0, stadio)
        inizio_turno(p, 1)
        inizio_turno(p, 0)
        assert corpo(cr) == (2 + atteso[0], 3 + atteso[1]) and cr.danno == danno


def test_cattedrale_crea_un_token_se_la_lane_e_vuota_e_tiene_la_fede_a_credente():
    p = tavolo()
    struttura(p, 0, 0, "Cattedrale di Golash")
    assert nomi(p, 0) == ["Umano Guerriero"] and keyword.stadio_fede(p, 0, 0) == "Credente"
    inizio_turno(p, 0)
    assert nomi(p, 0) == ["Umano Guerriero"]
    keyword.distruggi(p, next(p.creature(0)))
    assert keyword.stadio_fede(p, 0, 0) is None                   # nella lane non ci sono creature (7.8)
    inizio_turno(p, 1)
    assert nomi(p, 0) == []
    inizio_turno(p, 0)
    assert nomi(p, 0) == ["Umano Guerriero"] and keyword.stadio_fede(p, 0, 0) == "Credente"


def test_cattedrale_la_fede_sale_a_devoto_e_dopo_una_distruzione_torna_a_credente():
    p = tavolo()
    s = struttura(p, 0, 0, "Cattedrale di Golash")
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert keyword.stadio_fede(p, 0, 0) == "Devoto"
    inizio_turno(p, 0)
    keyword.distruggi(p, crea(p, 0, 0, "Maiale"))
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert keyword.stadio_fede(p, 0, 0) == "Credente"
    campo._cade(p, s)
    assert keyword.stadio_fede(p, 0, 0) is None


def test_cattedrale_la_coperta_ha_risveglio_e_incorruttibile_per_sempre():
    p = tavolo()
    cr = crea(p, 0, 0, "Drugo")
    s = struttura(p, 0, 0, "Cattedrale di Golash", cr)
    assert nomi(p, 0) == ["Drugo"]                                # c'era già una creatura
    campo._cade(p, s)
    assert {"Risveglio", "Incorruttibile"} <= cr.keyword


def test_serenizzare_la_lane_non_si_attacca_nel_prossimo_turno_avversario():
    p = tavolo()
    t = p.giocatori[0].lane[1].terreno
    gioca(p, 0, "Serenizzare", t)
    a, b = crea(p, 1, 1, "Drugo"), crea(p, 1, 0, "Drugo")
    p.turno, p.giocatore_di_turno = 4, 1
    with pytest.raises(AzioneIllegale):
        assalto(p, a)
    vita = p.giocatori[0].vita
    assalto(p, b)
    assert p.giocatori[0].vita == vita - 3
    p.turno = 6
    assalto(p, a)
    assert p.giocatori[0].vita == vita - 6


def test_un_annuncio_di_magia_non_e_una_creatura_per_chiedere_il_permesso():
    p = tavolo(g=1)
    p.giocatori[1].mana = {e: 9 for e in ELEMENTI}
    p.giocatori[1].mano = [CARTE["Periodo"]]
    annuncia(p, 1, CARTE["Periodo"], effetto=lambda p, v: None)
    p.giocatori[0].mana, p.giocatori[0].mano = {"Mente": 2}, [CARTE["Chiedere il permesso"]]
    assert [a for a in azioni_legali(p, 0, risposta=True) if a.carta] == []


NUOVE = ["Omino di cioccolata", "Omino cannuccia", "Omino di cavi", "Areoplanino di carta di lame", "Donna di latta",
         "Singolo bestione frammentario", "Drugo", "Babbo Natale Metallizzato", "Dreamland Deponia", "Lago di pesci titanio",
         "Poste comunali", "Ponte sconveniente", "Via Boiardo 27", "Ascensore tubolare", "Lucius Infundo", "Alba di Eternit",
         "Griglia di calcolo", "Ciao!", "Addio!", "Rendere luce", "Chiedere il permesso", "Abaco di lame", "Bulloni a sorpresa",
         "Incudine su testa", "Bomg!", "Drimaldello di pasticci", "Religioso", "Prete di Golash", "Paladino di Golash",
         "Liberatore di Golash", "Chiesa diroccata", "Cattedrale di Golash", "Serenizzare"]


def test_le_33_carte_stanno_nei_mazzi_e_i_3_token_no():
    assert len(NUOVE) == 33 and all(not CARTE[n].fuori_mazzo for n in NUOVE)
    assert all(CARTE[n].fuori_mazzo for n in ("Frammento", "Pesce titanio", "Umano Guerriero"))


# ---- 4.21: una creatura coperta non ha effetti propri, tranne quelli che parlano della copertura ------------------------

def test_4_21_una_creatura_coperta_non_ha_effetti_propri():
    p = tavolo()
    p.scegli = lambda p, g, tema, o: pytest.fail(tema)
    anziano = crea(p, 0, 0, "Anziano")
    struttura(p, 0, 0, "Granaio", anziano)
    pesca(p, 0)
    draghetto = crea(p, 0, 1, "Draghetto del frutteto")
    struttura(p, 0, 1, "Granaio", draghetto)
    for i in (0, 2):
        p.giocatori[0].lane[i].terreno = None
    produci(p, 0)
    assert p.giocatori[0].mana.get("Botanico", 0) == 0


def test_4_21_restano_gli_effetti_che_parlano_della_copertura():
    from paesaggio.carte.registro import _EFFETTI
    assert {n for n, e in _EFFETTI.items() if e.anche_coperta} == {"Agricoltore solitario", "Duplodiota"}
    p = tavolo()
    duplo = crea(p, 0, 0, "Duplodiota")
    struttura(p, 0, 0, "Granaio", duplo)
    keyword.distruggi(p, crea(p, 1, 0, "Maiale"))
    assert nomi(p, 0) == ["Duplodiota", "Duplodiota"]
