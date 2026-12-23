"""Task 13: carte dello starter Luce."""
import pytest

import paesaggio.carte.botanico  # noqa: F401
import paesaggio.carte.luce  # noqa: F401
import paesaggio.carte.mente  # noqa: F401
import paesaggio.carte.sangue  # noqa: F401
from aiuti import CARTE, partita_vuota, viaggia
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.mana import aggiungi_mana, guadagna_vita, perdi_vita
from paesaggio.regole.pila import annuncia, piazza_trappola, risolvi_cima
from paesaggio.regole.preparazione import controlla_fine

LURIA = "Luria (Citta)"


def base(terreno=LURIA):
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            t = p.metti_terreno(g, i, CARTE[terreno])
            t.dati["entrato_turno"] = 0
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
    return p


def terreno(p, g, lane, nome):
    t = p.metti_terreno(g, lane, CARTE[nome])
    t.dati["entrato_turno"] = 0
    return t


def crea(p, g, lane, nome):
    cr = campo.entra_creatura(p, g, CARTE[nome], lane)
    cr.mal_evocazione = False
    return cr


def gioca(p, g, nome, bersagli=(), **kw):
    c = CARTE[nome]
    p.giocatori[g].mano.append(c)
    aggiungi_mana(p, g, dict(c.costo))
    return abilita.gioca_magia(p, g, c, bersagli=bersagli, **kw)


def reliquia(p, g, nome):
    gioca(p, g, nome)
    risolvi_cima(p)
    return p.giocatori[g].reliquiario[-1]


def inizio_turno(p, g=0):
    p.giocatore_di_turno = g
    emetti(p, Evento("inizio_turno", {"giocatore": g}))


# ---- Vita: guadagna e perdi (regola 1.2 e testi delle carte) -------------------------

def test_guadagna_vita_senza_angelus_somma_e_controlla_la_fine():
    p = base()
    p.giocatori[0].vita = 10
    guadagna_vita(p, 0, 3, CARTE[LURIA])
    assert p.giocatori[0].vita == 13 and p.esito is None


def test_perdi_vita_sottrae_e_segnala_vita_persa():
    p = base()
    perdi_vita(p, 1, 4)
    assert p.giocatori[1].vita == p.formato.vita - 4
    assert (p.turno, ("persa", 1)) in p.usi_turno


# ---- Angelus Novus -----------------------------------------------------------------

def test_angelus_novus_sopra_11_perdi_subito():
    p = base()
    p.giocatori[0].vita = 12
    crea(p, 0, 0, "Angelus Novus")
    controlla_fine(p)
    assert p.esito is not None and p.esito.vincitore == 1


@pytest.mark.parametrize("vita", [10, 11])
def test_angelus_novus_a_10_o_11_regole_normali(vita):
    p = base()
    p.giocatori[0].vita = vita
    crea(p, 0, 0, "Angelus Novus")
    controlla_fine(p)
    assert p.esito is None
    perdi_vita(p, 0, 20)
    assert p.esito is not None and p.esito.vincitore == 1       # da 10 o 11 il danno letale vale


def test_angelus_novus_sotto_10_prima_del_danno_letale_resti_a_1():
    p = base()
    p.giocatori[0].vita = 9
    crea(p, 0, 0, "Angelus Novus")
    perdi_vita(p, 0, 20)
    assert p.giocatori[0].vita == 1 and p.esito is None


def test_angelus_novus_protegge_anche_dal_danno_diretto_in_combattimento():
    p = base()
    p.giocatori[0].vita = 3
    crea(p, 0, 0, "Angelus Novus")
    att = crea(p, 1, 0, "Paladino di Combrance")                    # 3 danni
    p.giocatore_di_turno, p.fase = 1, "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 0)], {})
    assert p.giocatori[0].vita == 1 and p.esito is None


def test_angelus_novus_non_protegge_dal_pagamento_di_vita():
    p = base()
    p.giocatori[0].vita = 3
    crea(p, 0, 0, "Angelus Novus")
    with pytest.raises(AzioneIllegale):
        from paesaggio.regole.mana import paga_vita
        paga_vita(p, 0, 5)                                          # 3.8: non si paga più vita di quella che si ha


def test_angelus_novus_le_cure_da_carte_luce_fanno_perdere_altrettanta_vita():
    p = base()
    p.giocatori[0].vita = 9
    crea(p, 0, 0, "Angelus Novus")
    guadagna_vita(p, 0, 3, CARTE[LURIA])                            # Luria è una carta Luce
    assert p.giocatori[0].vita == 6


def test_angelus_novus_le_cure_da_carte_non_luce_restano_cure():
    p = base()
    p.giocatori[0].vita = 5
    crea(p, 0, 0, "Angelus Novus")
    guadagna_vita(p, 0, 3, CARTE["Maiale"])
    assert p.giocatori[0].vita == 8


def test_angelus_novus_non_attacca():
    p = base()
    a = crea(p, 0, 0, "Angelus Novus")
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})


def test_angelus_novus_solo_per_il_suo_controllore():
    p = base()
    p.giocatori[0].vita = 10
    p.giocatori[1].vita = 9
    crea(p, 0, 0, "Angelus Novus")
    perdi_vita(p, 1, 20)
    assert p.esito is not None and p.esito.vincitore == 0           # l'avversario non è protetto


# ---- Paladino, Urlatore ---------------------------------------------------------------

def test_paladino_di_combrance_entra_con_scudo():
    p = base()
    pal = crea(p, 0, 0, "Paladino di Combrance")
    assert pal.counter.get("Scudo") == 1


def test_urlatore_onesto_da_piu_uno_attacco_agli_umani_scoperti_propri():
    p = base()
    ur = crea(p, 0, 0, "Urlatore onesto")                           # Umano 1/2 anche lui
    pal = crea(p, 0, 0, "Paladino di Combrance")                    # Umano
    mai = crea(p, 0, 0, "Maiale")                                   # Bestia
    nem = crea(p, 1, 0, "Urlatore onesto")
    assert attacco(ur) == 2 and attacco(pal) == 4 and attacco(mai) == mai.carta.attacco and attacco(nem) == 2


# ---- Akranos sovrano dei cieli --------------------------------------------------------

def test_akranos_gli_altri_attaccanti_luce_hanno_piu_uno_fino_a_fine_turno():
    p = base()
    ak = crea(p, 0, 0, "Akranos sovrano dei cieli")
    pal = crea(p, 0, 1, "Paladino di Combrance")                    # identità Luce
    mai = crea(p, 0, 2, "Maiale")                                   # identità Botanico
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(ak.uid, 0), DichiarazioneAttacco(pal.uid, 1),
                             DichiarazioneAttacco(mai.uid, 2)], {})
    assert (attacco(pal), vita_massima(pal)) == (pal.carta.attacco + 1, pal.carta.vita + 1)
    assert (attacco(mai), vita_massima(mai)) == (mai.carta.attacco, mai.carta.vita)
    assert (attacco(ak), vita_massima(ak)) == (6, 6)                # "gli altri": Akranos non si potenzia


def test_akranos_alla_morte_guadagna_6_vita():
    p = base()
    ak = crea(p, 0, 0, "Akranos sovrano dei cieli")
    p.giocatori[0].vita = 10
    keyword.manda_al_cimitero(p, ak)
    assert p.giocatori[0].vita == 16


def test_akranos_mantenimento_cumulativo_1_2_4_luce_e_senza_pagare_va_al_cimitero():
    p = base()
    ak = crea(p, 0, 0, "Akranos sovrano dei cieli")
    for dovuto in (1, 2, 4):
        aggiungi_mana(p, 0, {"Luce": dovuto})
        emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
        assert p.trova(ak.uid) is ak
        assert p.giocatori[0].mana.get("Luce", 0) == 0
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))     # 8 Luce non pagabili
    assert p.trova(ak.uid) is None


def test_akranos_e_leggendaria_una_sola_copia_in_campo():
    p = base()
    crea(p, 0, 0, "Akranos sovrano dei cieli")
    with pytest.raises(AzioneIllegale):
        gioca(p, 0, "Akranos sovrano dei cieli")


def test_akranos_viaggiare_sposta_e_scopre_una_volta_per_turno():
    p = base()
    ak = crea(p, 0, 0, "Akranos sovrano dei cieli")
    viaggia(p, 0, ak, 2)
    assert ak.lane == 2
    with pytest.raises(AzioneIllegale):
        viaggia(p, 0, ak, 1)


def test_akranos_impazzira_rende_indistruttibile_una_leggendaria_fino_a_fine_turno():
    p = base()
    ak = crea(p, 0, 0, "Akranos sovrano dei cieli")
    gioca(p, 0, "Akranos impazzirà", bersagli=[ak])
    risolvi_cima(p)
    keyword.infliggi_danno(p, ak, ak, 20)
    campo.controlla_morti(p)
    assert p.trova(ak.uid) is ak and ak.danno > 0
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert not keyword.ha_keyword(ak, "Indistruttibile")


def test_akranos_impazzira_su_una_creatura_non_leggendaria_non_fa_nulla():
    p = base()
    pal = crea(p, 0, 0, "Paladino di Combrance")
    gioca(p, 0, "Akranos impazzirà", bersagli=[pal])
    risolvi_cima(p)
    assert not keyword.ha_keyword(pal, "Indistruttibile")


# ---- Terreni -----------------------------------------------------------------------------

def copri(p, cr, nome="Granaio"):
    s = p.metti_struttura(cr.controllore, cr.lane, CARTE[nome])
    s.coperte.append(cr)
    cr.coperta_da = s.uid
    return s


def test_luria_un_punto_vita_per_ogni_gruppo_di_tre_creature_coperte():
    p = base("Praterie")
    terreno(p, 0, 0, LURIA)
    p.giocatori[0].vita = 10
    for i in range(3):
        copri(p, crea(p, 0, i, "Maiale"))
    inizio_turno(p, 0)
    assert p.giocatori[0].vita == 11                       # 3 coperte = 1 gruppo
    for i in range(3):
        copri(p, crea(p, 0, i, "Maiale"))
    for i in range(2):
        copri(p, crea(p, 0, i, "Maiale"))                  # 8 coperte = 2 gruppi
    p.giocatori[0].vita = 10
    inizio_turno(p, 0)
    assert p.giocatori[0].vita == 12


def test_luria_non_conta_le_scoperte_ne_vale_nel_turno_avversario():
    p = base("Praterie")
    terreno(p, 0, 0, LURIA)
    p.giocatori[0].vita = 10
    for i in range(3):
        crea(p, 0, i, "Maiale")
    inizio_turno(p, 0)
    assert p.giocatori[0].vita == 10
    for c in list(p.creature(0)):
        copri(p, c)
    inizio_turno(p, 1)
    assert p.giocatori[0].vita == 10


def test_foresta_degli_spiriti_animali_continuo_spirito_coperta_potenzia_un_animale_scoperto():
    p = base("Foresta degli spiriti animali")
    cervo = crea(p, 0, 0, "Cervo felice")
    k = crea(p, 0, 0, "Cavaliere di Kryo")
    assert (attacco(cervo), vita_massima(cervo)) == (1, 2)
    copri(p, k)
    emetti(p, Evento("inizio_fase", {"fase": "x", "giocatore": 0}))
    assert (attacco(cervo), vita_massima(cervo)) == (2, 3)


def test_foresta_degli_spiriti_animali_senza_animali_non_fa_nulla():
    p = base("Foresta degli spiriti animali")
    k = crea(p, 0, 0, "Cavaliere di Kryo")
    copri(p, k)
    emetti(p, Evento("inizio_fase", {"fase": "x", "giocatore": 0}))
    assert attacco(k) == k.carta.attacco


def test_foresta_degli_spiriti_animali_innesco_cura_pari_al_danno_diretto_di_un_animale_spirito():
    import dataclasses
    p = base("Praterie")
    terreno(p, 0, 0, "Foresta degli spiriti animali")
    ibrido = dataclasses.replace(CARTE["Cervo felice"], sottotipi=("Animale", "Spirito"))
    cr = campo.entra_creatura(p, 0, ibrido, 0)
    p.giocatori[0].vita = 10
    emetti(p, Evento("danno_diretto", {"fonte": cr, "giocatore": 1, "quantita": 3}))
    assert p.giocatori[0].vita == 13
    cervo = crea(p, 0, 0, "Cervo felice")                   # solo Animale: niente cura
    emetti(p, Evento("danno_diretto", {"fonte": cervo, "giocatore": 1, "quantita": 3}))
    assert p.giocatori[0].vita == 13


def test_monastero_di_wb_una_sola_creatura_scoperta():
    p = base()
    terreno(p, 0, 1, "Monastero di W.B.")
    crea(p, 0, 1, "Paladino di Combrance")
    assert 1 not in campo.lane_legali(p, 0, CARTE["Urlatore onesto"])
    with pytest.raises(AzioneIllegale):
        campo.controlla_lane_creatura(p, 0, CARTE["Urlatore onesto"], 1)
    assert 0 in campo.lane_legali(p, 0, CARTE["Urlatore onesto"])


def test_monastero_di_wb_una_coperta_non_conta_come_scoperta():
    p = base()
    terreno(p, 0, 1, "Monastero di W.B.")
    copri(p, crea(p, 0, 1, "Paladino di Combrance"))
    assert 1 in campo.lane_legali(p, 0, CARTE["Urlatore onesto"])


def test_monastero_di_wb_trascendenza_solo_se_nessuna_creatura_coperta_nel_terreno():
    p = base()
    terreno(p, 0, 1, "Monastero di W.B.")
    pal = crea(p, 0, 1, "Paladino di Combrance")
    assert keyword.ha_keyword(pal, "Trascendenza")
    copri(p, pal)
    nuova = crea(p, 0, 1, "Urlatore onesto")
    assert not keyword.ha_keyword(nuova, "Trascendenza")


def test_sentiero_dei_miracoli_produce_un_elemento_a_scelta():
    p = base()
    terreno(p, 0, 0, "Sentiero dei miracoli")
    p.scegli = lambda p, g, tema, opzioni: "Mente" if "Mente" in opzioni else opzioni[0]
    from paesaggio.regole.mana import produci
    p.giocatori[0].mana = {}
    t0 = p.giocatori[0].lane[0].terreno
    p.giocatori[0].lane[1].terreno = None
    p.giocatori[0].lane[2].terreno = None
    produci(p, 0)
    assert p.giocatori[0].mana == {"Mente": 2}


def test_sentiero_dei_miracoli_ospita_creature_di_qualsiasi_identita():
    p = base()
    terreno(p, 0, 0, "Sentiero dei miracoli")
    assert 0 in campo.lane_legali(p, 0, CARTE["Maiale"])
    assert 0 in campo.lane_legali(p, 0, CARTE["Angelus Novus"])


# ---- Creature -------------------------------------------------------------------------

def test_cannibale_di_pietra_alla_morte_distrugge_una_reliquia_bersaglio():
    p = base()
    p.giocatore_di_turno = 1
    rel = reliquia(p, 1, "Sangue del martire")
    p.giocatore_di_turno = 0
    c = crea(p, 0, 0, "Cannibale di pietra")
    keyword.manda_al_cimitero(p, c)
    assert rel not in p.giocatori[1].reliquiario
    assert CARTE["Sangue del martire"] in p.giocatori[1].cimitero


def test_cannibale_di_pietra_senza_reliquie_non_fa_nulla():
    p = base()
    c = crea(p, 0, 0, "Cannibale di pietra")
    keyword.manda_al_cimitero(p, c)
    assert p.trova(c.uid) is None


def test_predicatore_e_pacifizzato_e_da_fede_al_terreno():
    p = base()
    pr = crea(p, 0, 0, "Predicatore")
    assert "Pacifizzata" in pr.stati
    assert keyword.stadio_fede(p, 0, 0) == "Agnostico"


def test_fante_luriano_su_luria_prende_piu_uno_quando_e_scelto_come_difensore():
    p = base()
    fante = crea(p, 0, 0, "Fante luriano")
    att = crea(p, 1, 0, "Maiale")
    p.giocatore_di_turno, p.fase = 1, "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 0)], {att.uid: fante})
    assert (fante.attacco_perm, fante.vita_perm) == (1, 1)


def test_fante_luriano_fuori_da_luria_non_cresce():
    p = base("Praterie")
    fante = crea(p, 0, 0, "Fante luriano")
    att = crea(p, 1, 0, "Maiale")
    p.giocatore_di_turno, p.fase = 1, "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 0)], {att.uid: fante})
    assert (fante.attacco_perm, fante.vita_perm) == (0, 0)


def test_sismocronimetro_alato_e_cavaliere_di_dyo_hanno_le_keyword_stampate():
    p = base()
    s = crea(p, 0, 0, "Sismocronimetro alato")
    d = crea(p, 0, 0, "Cavaliere di Dyo")
    assert keyword.ha_keyword(s, "Trascendenza") and keyword.ha_keyword(d, "Ossessione")


# ---- Magie ---------------------------------------------------------------------------------

def test_accumulatore_un_counter_a_turno_e_con_tre_crea_un_cristallo_perdendo_1_vita():
    p = base()
    acc = reliquia(p, 0, "Accumulatore")
    for _ in range(3):
        inizio_turno(p, 0)
    assert acc.counter.get("Accumulo") == 3
    vita = p.giocatori[0].vita
    abilita.usa_attivata(p, 0, acc, "cristallo")
    risolvi_cima(p)
    assert acc.counter.get("Accumulo", 0) == 0
    assert any(o.carta.nome == "Cristallo di mana" for o in p.giocatori[0].reliquiario)
    assert p.giocatori[0].vita == vita - 1


def test_accumulatore_con_meno_di_tre_counter_non_si_attiva():
    p = base()
    acc = reliquia(p, 0, "Accumulatore")
    inizio_turno(p, 0)
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, acc, "cristallo")


def test_accumulatore_non_conta_i_turni_avversari():
    p = base()
    acc = reliquia(p, 0, "Accumulatore")
    inizio_turno(p, 1)
    assert acc.counter.get("Accumulo", 0) == 0


def test_architettare_riprende_una_struttura_dal_cimitero():
    p = base()
    p.giocatori[0].cimitero += [CARTE["Granaio"], CARTE["Maiale"]]
    gioca(p, 0, "Architettare", bersagli=[CARTE["Granaio"]])
    risolvi_cima(p)
    assert CARTE["Granaio"] in p.giocatori[0].mano and CARTE["Granaio"] not in p.giocatori[0].cimitero


def test_architettare_non_riprende_una_carta_che_non_e_una_struttura():
    p = base()
    p.giocatori[0].cimitero.append(CARTE["Maiale"])
    gioca(p, 0, "Architettare", bersagli=[CARTE["Maiale"]])
    risolvi_cima(p)
    assert CARTE["Maiale"] not in p.giocatori[0].mano


def _trappola_avversaria(p, nome, lane):
    p.giocatore_di_turno = 1
    aggiungi_mana(p, 1, dict(CARTE[nome].costo))
    t = piazza_trappola(p, 1, CARTE[nome], lane)
    p.giocatore_di_turno = 0
    return t


def test_confinamento_sospende_per_3_turni_l_attaccante_e_va_al_cimitero():
    p = base()
    t = _trappola_avversaria(p, "Confinamento", 0)
    att = crea(p, 0, 0, "Paladino di Combrance")
    p.fase = "combattimento"
    vita = p.giocatori[1].vita
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 0)], {})
    assert "Sospesa" in att.stati and att.counter.get("Sospensione") == 3
    assert p.giocatori[1].vita == vita                      # l'attacco non infligge danno
    assert CARTE["Confinamento"] in p.giocatori[1].cimitero
    assert not p.giocatori[1].lane[0].trappole


def test_confinamento_sospende_tutti_gli_attaccanti_della_lane_e_costa_3():
    assert CARTE["Confinamento"].costo == {"Generico": 3}
    p = base()
    _trappola_avversaria(p, "Confinamento", 0)
    a, b, altrove, fermo = crea(p, 0, 0, "Maiale"), crea(p, 0, 0, "Drugo"), crea(p, 0, 1, "Maiale"), crea(p, 0, 0, "Maiale")
    p.fase, vita = "combattimento", p.giocatori[1].vita
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0), DichiarazioneAttacco(b.uid, 0), DichiarazioneAttacco(altrove.uid, 1)], {})
    assert [c.counter.get("Sospensione") for c in (a, b, altrove, fermo)] == [3, 3, None, None]
    assert p.giocatori[1].vita == vita - 2                  # passa solo chi attacca un'altra lane


def test_confinamento_non_scatta_per_un_attacco_alle_altre_lane():
    p = base()
    t = _trappola_avversaria(p, "Confinamento", 0)
    att = crea(p, 0, 1, "Paladino di Combrance")
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 1)], {})
    assert "Sospesa" not in att.stati and t in p.giocatori[1].lane[0].trappole


def test_ripristino_creature_cura_tutte_le_scoperte_proprie():
    p = base()
    a, b, nem = crea(p, 0, 0, "Paladino di Combrance"), crea(p, 0, 1, "Maiale"), crea(p, 1, 0, "Maiale")
    coperta = crea(p, 0, 2, "Maiale")
    copri(p, coperta)
    for c in (a, b, nem, coperta):
        c.danno = 1
    gioca(p, 0, "Ripristino creature")
    risolvi_cima(p)
    assert a.danno == 0 and b.danno == 0
    assert nem.danno == 1 and coperta.danno == 1


def test_riposo_cura_completamente_una_creatura():
    p = base()
    pal = crea(p, 0, 0, "Paladino di Combrance")
    pal.danno = 3
    gioca(p, 0, "Riposo", bersagli=[pal])
    risolvi_cima(p)
    assert pal.danno == 0


def test_rosario_vita_massima_permanente_piu_uno_e_cura_uno():
    p = base()
    pal = crea(p, 0, 0, "Paladino di Combrance")
    pal.danno = 2
    gioca(p, 0, "Rosario", bersagli=[pal])
    risolvi_cima(p)
    assert vita_massima(pal) == pal.carta.vita + 1 and pal.danno == 1


def test_sangue_del_martire_2_luce_con_una_leggendaria_altrimenti_1():
    p = base()
    reliquia(p, 0, "Sangue del martire")
    p.giocatori[0].mana = {}
    emetti(p, Evento("produzioni", {"giocatore": 0}))
    assert p.giocatori[0].mana.get("Luce") == 1
    crea(p, 0, 0, "Angelus Novus")
    p.giocatori[0].vita = 10
    p.giocatori[0].mana = {}
    emetti(p, Evento("produzioni", {"giocatore": 0}))
    assert p.giocatori[0].mana.get("Luce") == 2
    p.giocatori[0].mana = {}
    emetti(p, Evento("produzioni", {"giocatore": 1}))       # non è la tua fase Produzioni
    assert p.giocatori[0].mana.get("Luce", 0) == 0


def test_serenita_piu_due_vita_massima_alle_scoperte_della_lane_per_4_turni():
    from paesaggio.regole.pila import gioca_incantesimo
    p = base()
    a = crea(p, 0, 0, "Paladino di Combrance")
    altra = crea(p, 0, 1, "Maiale")
    t = p.giocatori[0].lane[0].terreno
    aggiungi_mana(p, 0, dict(CARTE["Serenità"].costo))
    gioca_incantesimo(p, 0, CARTE["Serenità"], t)
    risolvi_cima(p)
    assert vita_massima(a) == a.carta.vita + 2 and vita_massima(altra) == altra.carta.vita
    for _ in range(5):
        p.turno += 1
        emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert vita_massima(a) == a.carta.vita


def test_serenita_non_vale_per_le_coperte():
    from paesaggio.regole.pila import gioca_incantesimo
    p = base()
    a = crea(p, 0, 0, "Paladino di Combrance")
    copri(p, a)
    aggiungi_mana(p, 0, dict(CARTE["Serenità"].costo))
    gioca_incantesimo(p, 0, CARTE["Serenità"], p.giocatori[0].lane[0].terreno)
    risolvi_cima(p)
    assert vita_massima(a) == a.carta.vita


def test_lo_starter_luce_completo_passa_la_verifica_del_mazzo():
    import json
    import paesaggio.esperimenti.mazzi                       # carica gli effetti di tutte le carte: il mazzo ne usa anche di altri elementi
    from paesaggio.carte.registro import verifica_mazzo
    carte = json.load(open("paesaggio/esperimenti/starter.json"))["Luce"]["carte"]
    assert sum(carte.values()) == 30
    verifica_mazzo(list(carte), CARTE)


# ---- Cavaliere di Kryo -----------------------------------------------------------------------------

def _kryo_contro(p, bersaglio):
    k = next(c for c in p.creature(0) if c.carta.nome == "Cavaliere di Kryo")
    bersaglio.keyword.add("Trascendenza")                   # 7.37: Kryo ha Trascendenza, difende solo chi la ha
    p.giocatore_di_turno, p.fase = 0, "combattimento"
    p.usi_turno.discard((p.turno, "combattimento"))
    svolgi_combattimento(p, [DichiarazioneAttacco(k.uid, 0)], {k.uid: bersaglio})
    return k


def test_kryo_la_creatura_che_distruggerebbe_resta_pacifizzata_a_1_vita_e_marcata():
    p = base()
    k = crea(p, 0, 0, "Cavaliere di Kryo")
    dif = crea(p, 1, 0, "Maiale")                
    dif.carta.vita
    _kryo_contro(p, dif)
    assert p.trova(dif.uid) is dif and "Pacifizzata" in dif.stati
    assert vita_massima(dif) - dif.danno == 1 and dif.dati["marcata_da"] == k.uid


def test_kryo_attacca_di_nuovo_la_marcata_la_controlla_per_due_turni_una_volta_sola():
    p = base()
    k = crea(p, 0, 0, "Cavaliere di Kryo")
    dif = crea(p, 1, 0, "Maiale")
    dif.attacco_perm = -dif.carta.attacco                   # Kryo ha 1 vita: qui deve sopravvivere allo scambio
    _kryo_contro(p, dif)
    _kryo_contro(p, dif)
    assert dif.controllore == 0 and p.trova(dif.uid) is dif and k.dati["controllo_usato"]
    assert vita_massima(dif) - dif.danno >= 1
    emetti(p, Evento("fine_turno", {"giocatore": 0}))        # fine del turno in cui l'ha presa
    assert dif.controllore == 0
    emetti(p, Evento("fine_turno", {"giocatore": 1}))
    assert dif.controllore == 0
    emetti(p, Evento("fine_turno", {"giocatore": 0}))        # fine del prossimo turno di chi controlla Kryo
    assert dif.controllore == 1 and dif.lane == 0


def test_kryo_dopo_aver_usato_il_controllo_la_marcata_resta_pacifizzata_a_1_vita_senza_controllo():
    p = base()
    k = crea(p, 0, 0, "Cavaliere di Kryo")
    k.dati["controllo_usato"] = True
    dif = crea(p, 1, 0, "Maiale")
    dif.dati["marcata_da"] = k.uid
    dif.danno = vita_massima(dif) - 1
    _kryo_contro(p, dif)
    assert p.trova(dif.uid) is dif and dif.controllore == 1 and "Pacifizzata" in dif.stati
    assert vita_massima(dif) - dif.danno == 1


def test_kryo_una_marcatura_di_un_altro_kryo_non_vale_per_il_controllo():
    p = base()
    crea(p, 0, 0, "Cavaliere di Kryo")
    dif = crea(p, 1, 0, "Maiale")
    dif.dati["marcata_da"] = 9999
    _kryo_contro(p, dif)
    assert dif.controllore == 1 and "Pacifizzata" in dif.stati


def test_kryo_con_scudo_il_difensore_non_subisce_danno_e_non_si_marca():
    p = base()
    crea(p, 0, 0, "Cavaliere di Kryo")
    dif = crea(p, 1, 0, "Maiale")
    dif.counter["Scudo"] = 1
    _kryo_contro(p, dif)
    assert "marcata_da" not in dif.dati and "Pacifizzata" not in dif.stati


def test_kryo_attacca_solo_la_lane_frontale_anche_con_furtivo():
    p = base()
    k = crea(p, 0, 0, "Cavaliere di Kryo")
    k.keyword.add("Furtivo")
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(k.uid, 1)], {})


def test_kryo_non_toglie_l_ultimo_punto_vita_all_avversario():
    p = base()
    k = crea(p, 0, 0, "Cavaliere di Kryo")
    p.giocatori[1].vita = 2
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(k.uid, 0)], {})
    assert p.giocatori[1].vita == 1 and p.esito is None
    p.usi_turno.discard((p.turno, "combattimento"))
    k.ha_difeso = False
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(k.uid, 0)], {})
    assert p.giocatori[1].vita == 1 and p.esito is None


def test_kryo_puo_stare_in_qualsiasi_lane_per_spostamento_o_controllo_ma_non_per_evocazione():
    p = base("Praterie")                                      # Terreno Botanico: Kryo è Luce
    kd = CARTE["Cavaliere di Kryo"]
    assert campo.lane_legali(p, 0, kd) == []
    assert campo.lane_legali(p, 0, kd, movimento=True) == [0, 1, 2]
    assert campo.lane_legali(p, 0, CARTE["Paladino di Combrance"], movimento=True) == []


def test_kryo_prende_il_controllo_anche_in_una_lane_di_un_altro_elemento():
    p = base("Praterie")
    k = crea(p, 1, 0, "Cavaliere di Kryo")
    assert campo.cambia_controllo(p, k, 0)
    assert k.controllore == 0
