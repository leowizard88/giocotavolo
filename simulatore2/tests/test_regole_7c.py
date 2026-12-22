"""Sezione 7, blocco C: keyword di risorse, mazzo, lane e azioni."""
import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.carte import tutte  # noqa: F401
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.pila import risolvi_cima
from paesaggio.regole.campo import colpi_necessari, vita_massima
from paesaggio.regole.mana import aggiungi_mana, aggiungi_vegetali


def base():
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            p.metti_terreno(g, i, CARTE["Praterie"])
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
    return p


def crea(p, g, lane, nome="Maiale", atk=None, vita=None):
    c = CARTE[nome]
    cr = p.metti_creatura(g, lane, c)
    if atk is not None:
        cr.attacco_perm = atk - c.attacco
    if vita is not None:
        cr.vita_perm = vita - c.vita
    cr.mal_evocazione = False
    return cr


def fine_turno(p, g):
    p.giocatore_di_turno = g
    emetti(p, Evento("fine_turno", {"giocatore": g}))


def inizio_turno(p, g):
    p.giocatore_di_turno = g
    emetti(p, Evento("inizio_turno", {"giocatore": g}))


# ---- 7.2 Comitato 3 --------------------------------------------------------

def test_7_2_comitato_solo_proprie():
    p = base()
    re = crea(p, 0, 0)
    a, b = crea(p, 0, 1), crea(p, 0, 2)
    nemica = crea(p, 1, 1)
    assert keyword.forma_comitato(p, re, [a, b, nemica]) is False
    assert re.dati.get("comitato") is None and a.lane == 1


def test_7_2_comitato_sposta_nella_lane_ignorando_identita():
    p = base()
    p.metti_terreno(0, 0, CARTE["Yorkweather City"])
    re = crea(p, 0, 0, nome="Re omino")
    a, b, c = (crea(p, 0, i, atk=1) for i in (1, 2, 1))
    assert keyword.forma_comitato(p, re, [a, b, c]) is True
    assert {a.lane, b.lane, c.lane} == {0}
    assert set(re.dati["comitato"]) == {a.uid, b.uid, c.uid}


def test_7_2_comitato_serve_un_tipo_in_comune_e_scoperte():
    p = base()
    re = crea(p, 0, 0)
    a, b = crea(p, 0, 1), crea(p, 0, 1)
    altro = crea(p, 0, 2, nome="Ingegnere")
    assert keyword.forma_comitato(p, re, [a, b, altro]) is False
    coperta = crea(p, 0, 1)
    s = p.metti_struttura(0, 1, CARTE["Granaio"])
    s.coperte.append(coperta)
    coperta.coperta_da = s.uid
    assert keyword.forma_comitato(p, re, [a, b, coperta]) is False


def test_7_2_comitato_un_solo_spostamento_impossibile_nessun_comitato():
    p = base()
    re = crea(p, 0, 0)
    a, b, c = crea(p, 0, 1), crea(p, 0, 1), crea(p, 0, 2)
    keyword.RESTRIZIONI_LANE.append(lambda p, cr, g, lane: not (cr is c and lane == 0))
    try:
        assert keyword.forma_comitato(p, re, [a, b, c]) is False
    finally:
        keyword.RESTRIZIONI_LANE.pop()
    assert a.lane == 1 and c.lane == 2 and "comitato" not in re.dati


def test_7_2_comitato_marino_non_si_sposta():
    p = base()
    p.metti_terreno(0, 0, CARTE["Lago di ghiacciavite"])
    re = crea(p, 0, 1)
    a, b, c = crea(p, 0, 2), crea(p, 0, 2), crea(p, 0, 2)
    re.lane = 0
    assert keyword.forma_comitato(p, re, [a, b, c]) is False


def test_7_2_comitato_protegge_a_1_vita_finche_resta_un_membro():
    p = base()
    re = crea(p, 0, 0, vita=3)
    a, b, c = crea(p, 0, 0), crea(p, 0, 0), crea(p, 0, 0)
    keyword.forma_comitato(p, re, [a, b, c])
    assert keyword.distruggi(p, re) is False and vita_massima(re) - re.danno == 1
    keyword.sacrifica(p, re)
    assert p.trova(re.uid) is None


def test_7_2_comitato_senza_membri_non_protegge():
    p = base()
    re = crea(p, 0, 0, vita=3)
    a, b, c = crea(p, 0, 0), crea(p, 0, 0), crea(p, 0, 0)
    keyword.forma_comitato(p, re, [a, b, c])
    for x in (a, b, c):
        keyword.sacrifica(p, x)
    assert keyword.distruggi(p, re) is True


# ---- 7.3 Depressa ----------------------------------------------------------

def test_7_3_depressa_esce_pagando_di_nuovo_il_costo():
    p = base()
    cr = crea(p, 0, 1)
    s = p.metti_struttura(0, 1, CARTE["Granaio"])
    campo.copri(p, 0, cr, s)
    cr.stati.add("Depressa")
    p.giocatori[0].spostamento_usato = False
    with pytest.raises(AzioneIllegale, match="7.3"):
        campo.scopri(p, 0, cr)
    assert cr.coperta_da == s.uid and not p.giocatori[0].spostamento_usato
    aggiungi_mana(p, 0, {"Botanico": 1, "Generico": 1})
    campo.scopri(p, 0, cr)
    assert cr.coperta_da is None and "Depressa" not in cr.stati


def test_7_3_depressa_la_struttura_cade_la_creatura_si_scopre():
    p = base()
    cr = crea(p, 0, 1)
    s = p.metti_struttura(0, 1, CARTE["Granaio"])
    campo.copri(p, 0, cr, s)
    cr.stati.add("Depressa")
    campo.colpisci_struttura(p, s, None)
    campo.colpisci_struttura(p, s, None)
    assert cr.coperta_da is None and "Depressa" not in cr.stati


# ---- 7.8 Fede ---------------------------------------------------------------

def test_7_8_fede_sale_a_fine_turno_senza_distruzioni():
    p = base()
    crea(p, 0, 1)
    keyword.dai_fede(p, 0, 1)
    assert keyword.stadio_fede(p, 0, 1) == "Agnostico"
    fine_turno(p, 0)
    assert keyword.stadio_fede(p, 0, 1) == "Credente"
    fine_turno(p, 0)
    fine_turno(p, 0)
    assert keyword.stadio_fede(p, 0, 1) == "Devoto"


def test_7_8_fede_torna_agnostica_se_c_e_una_distruzione():
    p = base()
    cr = crea(p, 0, 1)
    crea(p, 0, 1)
    keyword.dai_fede(p, 0, 1)
    fine_turno(p, 0)
    keyword.distruggi(p, cr)                                   # un sacrificio non è una distruzione (8.9)
    fine_turno(p, 0)
    assert keyword.stadio_fede(p, 0, 1) == "Agnostico"


def test_7_8_fede_solo_con_creature_e_scompare_senza():
    p = base()
    with pytest.raises(AzioneIllegale, match="7.8"):
        keyword.dai_fede(p, 0, 1)
    cr = crea(p, 0, 1)
    keyword.dai_fede(p, 0, 1)
    campo.esilia(p, cr)
    fine_turno(p, 0)
    assert keyword.stadio_fede(p, 0, 1) is None


def test_7_8_fede_scompare_se_il_terreno_lascia_il_campo():
    p = base()
    crea(p, 0, 1)
    keyword.dai_fede(p, 0, 1)
    campo.rimuovi_terreno(p, 0, 1)
    assert keyword.stadio_fede(p, 0, 1) is None


# ---- 7.11 Germoglia, 7.28 Rinvigorisci ---------------------------------------

def test_7_11_germoglia_raddoppia_a_ogni_volta():
    p = base()
    s1 = p.metti_struttura(0, 0, CARTE["Granaio"])
    keyword.germoglia(p, 0)
    assert colpi_necessari(s1) == 3
    s2 = p.metti_struttura(0, 1, CARTE["Granaio"])
    assert colpi_necessari(s2) == 2                   # giocata dopo: nessun bonus
    keyword.germoglia(p, 0)
    assert colpi_necessari(s1) == 5 and colpi_necessari(s2) == 4
    keyword.germoglia(p, 0)
    assert colpi_necessari(s1) == 9


def test_7_11_germoglia_non_tocca_le_strutture_avversarie():
    p = base()
    nemica = p.metti_struttura(1, 0, CARTE["Granaio"])
    keyword.germoglia(p, 0)
    assert colpi_necessari(nemica) == 2


def test_7_28_rinvigorisci_si_somma():
    p = base()
    p.metti_struttura(0, 0, CARTE["Granaio"]).capacita["vegetali"] = 10
    p.metti_struttura(1, 0, CARTE["Granaio"]).capacita["vegetali"] = 10
    keyword.ottieni_rinvigorisci(p, 0)
    keyword.ottieni_rinvigorisci(p, 0)
    aggiungi_vegetali(p, 0, 1)
    assert p.giocatori[0].vegetali == 3
    aggiungi_vegetali(p, 1, 1)
    assert p.giocatori[1].vegetali == 1


# ---- 7.16 Leggendaria -------------------------------------------------------

def test_7_16_leggendaria_una_sola_con_lo_stesso_nome():
    p = base()
    p.metti_terreno(0, 0, CARTE["Monastero di W.B."])
    crea(p, 0, 0, nome="Akranos sovrano dei cieli")
    with pytest.raises(AzioneIllegale, match="7.16"):
        campo.controlla_lane_creatura(p, 0, CARTE["Akranos sovrano dei cieli"], 0)


def test_7_16_leggendaria_dell_avversario_non_conta():
    p = base()
    p.metti_terreno(0, 0, CARTE["Monastero di W.B."])
    crea(p, 1, 0, nome="Akranos sovrano dei cieli")
    campo.controlla_lane_creatura(p, 0, CARTE["Akranos sovrano dei cieli"], 0)


def test_7_16_leggendaria_nel_mazzo_al_massimo_una_copia():
    from paesaggio.regole.preparazione import valida_mazzo
    from paesaggio.config import FormatoPartita
    nomi = ["Akranos sovrano dei cieli"] * 2 + ["Praterie"] * 28
    with pytest.raises(AzioneIllegale, match="7.16"):
        valida_mazzo(nomi, CARTE, FormatoPartita())


# ---- 7.18 Macina, 7.22 Osserva, 7.23 Ostruisci ------------------------------

def test_7_18_macina_mette_le_prime_x_nel_cimitero():
    p = base()
    p.giocatori[0].mazzo = [CARTE["Maiale"], CARTE["Malumaca"], CARTE["Granaio"]]
    keyword.macina(p, 0, 2)
    assert [c.nome for c in p.giocatori[0].cimitero] == ["Granaio", "Malumaca"]
    assert [c.nome for c in p.giocatori[0].mazzo] == ["Maiale"]


def test_7_18_macina_con_meno_carte_non_fa_perdere():
    p = base()
    p.giocatori[0].mazzo = [CARTE["Maiale"]]
    keyword.macina(p, 0, 5)
    assert p.giocatori[0].mazzo == [] and len(p.giocatori[0].cimitero) == 1 and p.esito is None


def test_7_22_osserva_in_fondo_le_scelte_le_altre_restano_in_cima():
    p = base()
    m, a, g, t = (CARTE[n] for n in ("Maiale", "Malumaca", "Granaio", "Praterie"))
    p.giocatori[0].mazzo = [m, a, g, t]               # cima = ultima: Praterie
    visti = []

    def scegli(carte):
        visti.append([c.nome for c in carte])
        return [carte[0]]                              # mette in fondo la prima vista
    keyword.osserva(p, 0, 3, scegli)
    assert visti == [["Praterie", "Granaio", "Malumaca"]]
    assert [c.nome for c in p.giocatori[0].mazzo] == ["Praterie", "Maiale", "Malumaca", "Granaio"]


def test_7_22_osserva_non_si_possono_scegliere_carte_non_viste():
    p = base()
    p.giocatori[0].mazzo = [CARTE["Maiale"], CARTE["Granaio"]]
    with pytest.raises(AzioneIllegale, match="7.22"):
        keyword.osserva(p, 0, 1, lambda carte: [CARTE["Maiale"]])


def test_7_23_ostruisci_scarta_la_carta_scelta():
    p = base()
    p.giocatori[1].mano = [CARTE["Maiale"], CARTE["Granaio"]]
    keyword.ostruisci(p, 0, 1, lambda mano: mano[1])
    assert [c.nome for c in p.giocatori[1].mano] == ["Maiale"]
    assert [c.nome for c in p.giocatori[1].cimitero] == ["Granaio"]


# ---- 7.19 Mantenimento -----------------------------------------------------

def _con_mantenimento(cr, costo, tipo="normale", cumulativo=False):
    cr.dati["mantenimento"] = {"costo": costo, "tipo": tipo, "cumulativo": cumulativo}


def test_7_19_mantenimento_pagato_resta_in_campo():
    p = base()
    cr = crea(p, 0, 0)
    _con_mantenimento(cr, {"vita": 1})
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].vita == 21 and p.trova(cr.uid) is cr


def test_7_19_mantenimento_non_pagato_va_al_cimitero():
    p = base()
    cr = crea(p, 0, 0)
    _con_mantenimento(cr, {"vegetali": 2})
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.trova(cr.uid) is None and CARTE["Maiale"] in p.giocatori[0].cimitero


def test_7_19_mantenimento_si_puo_scegliere_di_non_pagare():
    p = base()
    cr = crea(p, 0, 0)
    _con_mantenimento(cr, {"vita": 1})
    p.sceglie_pagare = lambda p, g, o: False
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.trova(cr.uid) is None and p.giocatori[0].vita == 22


def test_7_19_speciale_e_normale_in_fasi_diverse():
    p = base()
    cr = crea(p, 0, 0)
    _con_mantenimento(cr, {"vita": 1}, tipo="speciale")
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].vita == 22
    emetti(p, Evento("mantenimento_speciale", {"giocatore": 0}))
    assert p.giocatori[0].vita == 21


def test_7_19_mantenimento_solo_nel_proprio_turno():
    p = base()
    cr = crea(p, 1, 0)
    _con_mantenimento(cr, {"vita": 1})
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[1].vita == 22


def test_7_19_cumulativo_raddoppia_a_ogni_turno():
    p = base()
    cr = crea(p, 0, 0)
    _con_mantenimento(cr, {"vegetali": 1}, cumulativo=True)
    p.giocatori[0].vegetali = 7
    for atteso in (6, 4, 0):
        emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
        assert p.giocatori[0].vegetali == atteso
    assert p.trova(cr.uid) is cr
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))   # 8 vegetali: non li ha
    assert p.trova(cr.uid) is None


def test_7_19_mantenimento_in_mana_colorato():
    p = base()
    cr = crea(p, 0, 0)
    _con_mantenimento(cr, {"Luce": 1})
    aggiungi_mana(p, 0, {"Luce": 1})
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.trova(cr.uid) is cr and not any(p.giocatori[0].mana.values())


def test_7_19_terreno_non_pagato_viene_distrutto():
    p = base()
    p.giocatori[0].lane[2].terreno.dati["mantenimento"] = {"costo": {"conoscenza": 1}, "tipo": "normale",
                                                           "cumulativo": False}
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].lane[2].terreno is None


# ---- 7.20 Marino -----------------------------------------------------------

def test_7_20_marina_ignora_l_identita_su_terreno_marino():
    p = base()
    p.metti_terreno(0, 0, CARTE["Lago di ghiacciavite"])
    assert 0 in campo.lane_legali(p, 0, CARTE["Drago marino"])


def test_7_20_terreno_marino_ospita_solo_marine():
    p = base()
    p.metti_terreno(0, 0, CARTE["Lago di ghiacciavite"])
    assert 0 not in campo.lane_legali(p, 0, CARTE["Maiale"])
    with pytest.raises(AzioneIllegale, match="7.20"):
        campo.controlla_lane_creatura(p, 0, CARTE["Maiale"], 0)


def test_7_20_fiume_di_sangue_ospita_entrambe():
    p = base()
    p.metti_terreno(0, 0, CARTE["Fiume di sangue"])
    assert 0 in campo.lane_legali(p, 0, CARTE["Drago marino"])
    assert 0 in campo.lane_legali(p, 0, CARTE["Guerriero disonesto"])


def test_7_20_marino_su_terreno_normale_segue_l_identita():
    p = base()
    assert campo.lane_legali(p, 0, CARTE["Drago marino"]) == []     # Praterie è Botanico: nessuna lane
    p.metti_terreno(0, 2, CARTE["Fiume di sangue"])
    assert campo.lane_legali(p, 0, CARTE["Drago marino"]) == [2]


def test_7_20_marino_non_da_bonus():
    p = base()
    p.metti_terreno(0, 0, CARTE["Lago di ghiacciavite"])
    cr = crea(p, 0, 0, nome="Drago marino")
    assert vita_massima(cr) == CARTE["Drago marino"].vita and campo.attacco(cr) == CARTE["Drago marino"].attacco


# ---- 7.25 Patto di sangue, 7.36 Studia, 7.30 Salute ---------------------------

def _struttura_con(p, g, lane, **dati):
    s = p.metti_struttura(g, lane, CARTE["Granaio"])
    s.dati.update(dati)
    return s


def test_7_25_patto_non_esce_prima_di_3_turni():
    p = base()
    cr = crea(p, 0, 1, vita=4)
    s = _struttura_con(p, 0, 1, patto=True)
    campo.copri(p, 0, cr, s)
    for _ in range(2):
        fine_turno(p, 0)
    p.giocatori[0].spostamento_usato = False
    with pytest.raises(AzioneIllegale, match="7.25"):
        campo.scopri(p, 0, cr)
    fine_turno(p, 0)
    campo.scopri(p, 0, cr)
    assert vita_massima(cr) == 3


def test_7_25_patto_vita_attuale_non_supera_la_nuova_massima():
    p = base()
    cr = crea(p, 0, 1, vita=4)
    s = _struttura_con(p, 0, 1, patto=True)
    campo.copri(p, 0, cr, s)
    for _ in range(3):
        fine_turno(p, 0)
    cr.danno = 1                                      # vita attuale 3
    p.giocatori[0].spostamento_usato = False
    campo.scopri(p, 0, cr)
    assert vita_massima(cr) == 3 and vita_massima(cr) - cr.danno == 3     # 7.25: la vita attuale (3) resta


def test_7_25_patto_minimo_1_e_struttura_caduta_nessuna_riduzione():
    p = base()
    cr = crea(p, 0, 1, vita=1)
    s = _struttura_con(p, 0, 1, patto=True)
    campo.copri(p, 0, cr, s)
    for _ in range(3):
        fine_turno(p, 0)
    p.giocatori[0].spostamento_usato = False
    campo.scopri(p, 0, cr)
    assert vita_massima(cr) == 1
    p.giocatori[0].spostamento_usato = False
    cr2 = crea(p, 0, 2, vita=4)
    s2 = _struttura_con(p, 0, 2, patto=True)
    campo.copri(p, 0, cr2, s2)
    campo.colpisci_struttura(p, s2, None)
    campo.colpisci_struttura(p, s2, None)
    assert cr2.coperta_da is None and vita_massima(cr2) == 4


def test_7_36_studia_dopo_2_turni_esce_studiata_e_il_turno_di_ingresso_conta():
    p = base()
    cr = crea(p, 0, 1)
    s = _struttura_con(p, 0, 1, studia=True)
    campo.copri(p, 0, cr, s)
    fine_turno(p, 0)                                  # il turno in cui entra conta
    p.giocatori[0].spostamento_usato = False
    with pytest.raises(AzioneIllegale, match="7.36"):
        campo.scopri(p, 0, cr)
    fine_turno(p, 0)
    campo.scopri(p, 0, cr)
    assert "Studiata" in cr.stati


def test_7_36_studio_perso_se_la_struttura_cade():
    p = base()
    cr = crea(p, 0, 1)
    s = _struttura_con(p, 0, 1, studia=True)
    campo.copri(p, 0, cr, s)
    campo.colpisci_struttura(p, s, None)
    campo.colpisci_struttura(p, s, None)
    assert cr.coperta_da is None and "Studiata" not in cr.stati


def test_7_30_salute_cura_alla_fine_del_turno_del_controllore():
    p = base()
    cr = crea(p, 0, 1, vita=5)
    s = _struttura_con(p, 0, 1, salute=True)
    campo.copri(p, 0, cr, s)
    cr.danno = 3
    fine_turno(p, 1)
    assert cr.danno == 3
    fine_turno(p, 0)
    assert cr.danno == 0 and vita_massima(cr) == 5


def test_7_30_salute_acquisita_ha_effetto_solo_se_coperta():
    p = base()
    cr = crea(p, 0, 1, vita=5)
    cr.keyword.add("Salute")
    cr.danno = 2
    fine_turno(p, 0)
    assert cr.danno == 2
    s = p.metti_struttura(0, 1, CARTE["Granaio"])
    campo.copri(p, 0, cr, s)
    fine_turno(p, 0)
    assert cr.danno == 0


# ---- 7.29 Risveglio, 7.32 Sigilla, 7.33 Solace, 7.38 Upgrade, 7.39 Viaggiare ----

def _risveglio(p, cr, carta):
    abilita.usa_attivata(p, cr.controllore, cr, "Risveglio", scelte=carta)
    risolvi_cima(p)
    return next((c for c in p.creature(cr.controllore) if c.carta is carta and c is not cr), None)


def test_7_29_risveglio_sacrifica_e_rimette_dal_cimitero_nella_stessa_lane():
    p = base()
    cr = crea(p, 0, 1)
    cr.keyword.add("Risveglio")
    p.giocatori[0].cimitero.append(CARTE["Malumaca"])
    nuova = _risveglio(p, cr, CARTE["Malumaca"])
    assert p.trova(cr.uid) is None and nuova.lane == 1 and nuova.carta.nome == "Malumaca"
    assert CARTE["Malumaca"] not in p.giocatori[0].cimitero


def test_7_29_risveglio_altra_lane_se_la_stessa_non_e_legale():
    p = base()
    p.metti_terreno(0, 1, CARTE["Lago di ghiacciavite"])
    cr = crea(p, 0, 1, nome="Drago marino")
    cr.keyword.add("Risveglio")
    p.giocatori[0].cimitero.append(CARTE["Malumaca"])
    assert _risveglio(p, cr, CARTE["Malumaca"]).lane != 1


def test_7_29_risveglio_solo_nel_proprio_turno_e_con_la_keyword():
    p = base()
    cr = crea(p, 0, 1)
    p.giocatori[0].cimitero.append(CARTE["Malumaca"])
    with pytest.raises(AzioneIllegale, match="Risveglio"):
        _risveglio(p, cr, CARTE["Malumaca"])
    cr.keyword.add("Risveglio")
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale, match="Risveglio"):
        _risveglio(p, cr, CARTE["Malumaca"])


def test_7_29_risveglio_si_paga_all_annuncio_e_l_avversario_puo_rispondere():
    p = base()
    cr = crea(p, 0, 1)
    cr.keyword.add("Risveglio")
    p.giocatori[0].cimitero.append(CARTE["Malumaca"])
    abilita.usa_attivata(p, 0, cr, "Risveglio", scelte=CARTE["Malumaca"])
    assert p.trova(cr.uid) is None and len(p.pila) == 1              # 3.7 e 6.6
    p.giocatori[0].cimitero.remove(CARTE["Malumaca"])                # una risposta la toglie dal cimitero
    risolvi_cima(p)
    assert not [c for c in p.creature(0) if c.carta.nome == "Malumaca"]


def test_7_32_sigilla_rievoca_pagando_2_sangue_e_sacrificando():
    p = base()
    morta = CARTE["Maiale"]
    p.giocatori[0].cimitero.append(morta)
    vittima = crea(p, 0, 2)
    aggiungi_mana(p, 0, {"Sangue": 2})
    nuova = keyword.sigilla(p, 0, morta, 1, vittima)
    assert nuova.lane == 1 and p.trova(vittima.uid) is None
    assert morta not in p.giocatori[0].cimitero or p.giocatori[0].cimitero.count(morta) == 1


def test_7_32_sigilla_senza_mana_non_funziona():
    p = base()
    morta = CARTE["Maiale"]
    p.giocatori[0].cimitero.append(morta)
    vittima = crea(p, 0, 2)
    with pytest.raises(AzioneIllegale):
        keyword.sigilla(p, 0, morta, 1, vittima)
    assert p.trova(vittima.uid) is vittima


def test_7_33_solace_si_usa_dal_cimitero():
    p = base()
    carta = CARTE["Maiale"]
    fatto = []
    with pytest.raises(AzioneIllegale, match="7.33"):
        keyword.solace(p, 0, carta, lambda p, voce: fatto.append(1))
    p.giocatori[0].cimitero.append(carta)
    keyword.solace(p, 0, carta, lambda p, voce: fatto.append(1))
    from paesaggio.regole.pila import risolvi_cima
    risolvi_cima(p)
    assert fatto == [1]


def test_7_38_upgrade_conserva_lane_counter_e_danno():
    p = base()
    cr = crea(p, 0, 1, nome="G.R. Imperfect Machine")
    cr.counter["Scudo"] = 1
    cr.danno = 1
    p.giocatori[0].ingranaggi = 3
    keyword.upgrade(p, 0, cr, CARTE["G.R. Evolving Machine 0.1"], 3)
    assert cr.carta.nome == "G.R. Evolving Machine 0.1" and cr.lane == 1
    assert cr.counter == {"Scudo": 1} and cr.danno == 1 and p.giocatori[0].ingranaggi == 0


def test_7_38_upgrade_senza_ingranaggi_illegale():
    p = base()
    cr = crea(p, 0, 1, nome="G.R. Imperfect Machine")
    with pytest.raises(AzioneIllegale, match="7.38"):
        keyword.upgrade(p, 0, cr, CARTE["G.R. Evolving Machine 0.1"], 3)
    assert cr.carta.nome == "G.R. Imperfect Machine"


def test_7_38_upgrade_ingegnere_richiede_struttura_meccanico():
    p = base()
    cr = crea(p, 0, 1, nome="Ingegnere")
    p.giocatori[0].ingranaggi = 5
    with pytest.raises(AzioneIllegale, match="7.38"):
        keyword.upgrade(p, 0, cr, CARTE["Ingegnere Mk II"], 5, richiede=lambda cr: False)
    keyword.upgrade(p, 0, cr, CARTE["Ingegnere Mk II"], 5, richiede=lambda cr: True)
    assert cr.carta.nome == "Ingegnere Mk II"


def test_7_39_viaggiare_una_volta_per_turno_senza_spostamento():
    p = base()
    cr = crea(p, 0, 0)
    cr.keyword.add("Viaggiare")
    keyword.viaggia(p, 0, cr, 2)
    assert cr.lane == 2 and not p.giocatori[0].spostamento_usato
    with pytest.raises(AzioneIllegale, match="7.39"):
        keyword.viaggia(p, 0, cr, 1)
    p.turno += 2
    keyword.viaggia(p, 0, cr, 1)
    assert cr.lane == 1


def test_7_39_viaggiare_si_scopre_e_serve_la_keyword_e_la_lane_legale():
    p = base()
    cr = crea(p, 0, 0)
    with pytest.raises(AzioneIllegale, match="7.39"):
        keyword.viaggia(p, 0, cr, 1)
    cr.keyword.add("Viaggiare")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    s.coperte.append(cr)
    cr.coperta_da = s.uid
    keyword.viaggia(p, 0, cr, 1)
    assert cr.coperta_da is None and cr in p.giocatori[0].lane[1].creature
    assert cr not in p.giocatori[0].lane[0].creature
    with pytest.raises(AzioneIllegale, match="7.39"):
        keyword.viaggia(p, 0, cr, 1)


def test_7_39_viaggiare_imprigionata_no():
    p = base()
    cr = crea(p, 0, 0)
    cr.keyword.add("Viaggiare")
    cr.stati.add("Imprigionata")
    with pytest.raises(AzioneIllegale, match="7.12"):
        keyword.viaggia(p, 0, cr, 1)
