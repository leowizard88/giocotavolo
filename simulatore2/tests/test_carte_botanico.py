"""Task 10: carte dello starter Botanico. Ogni test riproduce il testo della carta con i numeri del testo."""
import pytest

import paesaggio.carte.botanico  # noqa: F401  (registra)
from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.mana import aggiungi_mana
from paesaggio.regole.pila import annuncia, piazza_trappola, risolvi_cima


def base(terreno="Praterie"):
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            p.metti_terreno(g, i, CARTE[terreno])
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
    for g in (0, 1):
        for t in [ln.terreno for ln in p.giocatori[g].lane]:
            t.dati["entrato_turno"] = 0
    return p


def terreno(p, g, lane, nome):
    t = p.metti_terreno(g, lane, CARTE[nome])
    t.dati["entrato_turno"] = 0
    return t


def cap(p, g=0, veg=20):
    """Un contenitore per i vegetali (3.10)."""
    s = p.metti_struttura(g, 2, CARTE["Sede del seme"])
    s.capacita["vegetali"] = veg
    return s


def crea(p, g, lane, nome):
    cr = p.metti_creatura(g, lane, CARTE[nome])
    cr.mal_evocazione = False
    return cr


def inizio_produzioni(p, g=0):
    p.giocatore_di_turno = g
    emetti(p, Evento("inizio_fase", {"fase": "produzioni", "giocatore": g}))


def produzione(p, g, lane):
    t = p.giocatori[g].lane[lane].terreno
    e = emetti(p, Evento("produzione_terreno", {"giocatore": g, "lane": lane, "terreno": t,
                                                "mana": dict(t.carta.produzione)}))
    return e.dati["mana"]


# ---- Terreni ----------------------------------------------------------------

def test_boschi_di_sempricerna_vegetale_senza_strutture():
    p = base()
    terreno(p, 0, 0, "Boschi di sempricerna")
    cap(p)
    inizio_produzioni(p)
    assert p.giocatori[0].vegetali == 1


def test_boschi_di_sempricerna_niente_vegetale_con_strutture():
    p = base()
    terreno(p, 0, 0, "Boschi di sempricerna")
    cap(p)
    p.metti_struttura(0, 0, CARTE["Granaio"])
    inizio_produzioni(p)
    assert p.giocatori[0].vegetali == 0


def test_boschi_di_sempricerna_un_umano_toglie_un_mana():
    p = base()
    terreno(p, 0, 0, "Boschi di sempricerna")
    assert produzione(p, 0, 0) == {"Botanico": 3}
    crea(p, 0, 0, "Mecenate erbivoro")
    assert produzione(p, 0, 0) == {"Botanico": 2}


def test_campi_giurati_agricoltore_da_un_mana_in_piu():
    p = base()
    terreno(p, 0, 0, "Campi giurati")
    assert produzione(p, 0, 0) == {"Botanico": 2}
    crea(p, 0, 0, "Agricoltore solitario")
    assert produzione(p, 0, 0) == {"Botanico": 3}


def test_campi_giurati_agricoltore_in_un_altra_lane_non_conta():
    p = base()
    terreno(p, 0, 0, "Campi giurati")
    crea(p, 0, 1, "Agricoltore solitario")
    assert produzione(p, 0, 0) == {"Botanico": 2}


def test_campo_agricolo_vegetale_con_agricoltore():
    p = base()
    terreno(p, 0, 0, "Campo agricolo")
    cap(p)
    inizio_produzioni(p)
    assert p.giocatori[0].vegetali == 0
    crea(p, 0, 0, "Agricoltore solitario")
    inizio_produzioni(p)
    assert p.giocatori[0].vegetali == 1


def test_mercato_cura_una_creatura_pagando_un_vegetale():
    p = base()
    t = terreno(p, 0, 0, "Mercato")
    cap(p)
    p.giocatori[0].vegetali = 1
    cr = crea(p, 0, 1, "Blob di liane")
    cr.danno = 3
    abilita.usa_attivata(p, 0, t, "cura", bersagli=[cr])
    risolvi_cima(p)
    assert cr.danno == 2 and p.giocatori[0].vegetali == 0


def test_mercato_un_vegetale_un_mana_botanico_senza_pila():
    p = base()
    t = terreno(p, 0, 0, "Mercato")
    cap(p)
    p.giocatori[0].vegetali = 2
    abilita.usa_attivata(p, 0, t, "mana")
    abilita.usa_attivata(p, 0, t, "mana")
    assert p.pila == [] and p.giocatori[0].mana == {"Botanico": 2} and p.giocatori[0].vegetali == 0


def test_mercato_rimette_un_agricoltore_dal_cimitero_in_questa_lane():
    p = base()
    t = terreno(p, 0, 1, "Mercato")
    cap(p)
    p.giocatori[0].vegetali = 2
    ag = CARTE["Agricoltore solitario"]
    p.giocatori[0].cimitero.append(ag)
    abilita.usa_attivata(p, 0, t, "rimetti", scelte=ag)
    risolvi_cima(p)
    assert p.giocatori[0].cimitero == [] and p.giocatori[0].lane[1].creature[0].carta is ag
    assert p.giocatori[0].vegetali == 0


def test_mercato_non_rimette_chi_costa_piu_di_4():
    p = base()
    t = terreno(p, 0, 1, "Mercato")
    cap(p)
    p.giocatori[0].vegetali = 2
    p.giocatori[0].cimitero.append(CARTE["Maiale"])           # non Agricoltore
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, t, "rimetti", scelte=CARTE["Maiale"])
    assert p.giocatori[0].lane[1].creature == [] and p.giocatori[0].vegetali == 2


def test_praterie_vita_in_piu_solo_con_gli_slot_pieni():
    p = base()
    cr = crea(p, 0, 0, "Maiale")
    emetti(p, Evento("x"))
    assert vita_massima(cr) == 1
    for _ in range(3):
        p.metti_struttura(0, 0, CARTE["Granaio"])
    emetti(p, Evento("x"))
    assert vita_massima(cr) == 2


def test_serra_di_yuva_crea_un_cubo_pagando_vegetale_e_mana():
    p = base()
    terreno(p, 0, 0, "Serra di Yuva")
    cap(p)
    p.giocatori[0].vegetali = 1
    aggiungi_mana(p, 0, {"Botanico": 1})
    campo.entra_creatura(p, 0, CARTE["Maiale"], 0)
    trappole = p.giocatori[0].lane[0].trappole
    assert len(trappole) == 1 and trappole[0].carta.nome == "Cubo di pseudohumus" and trappole[0].dati["token"]
    assert p.giocatori[0].vegetali == 0 and not p.giocatori[0].mana.get("Botanico")


def test_serra_di_yuva_senza_risorse_non_crea():
    p = base()
    terreno(p, 0, 0, "Serra di Yuva")
    campo.entra_creatura(p, 0, CARTE["Maiale"], 0)
    assert p.giocatori[0].lane[0].trappole == []


def test_serra_di_yuva_nessun_limite_ai_token():
    p = base()
    terreno(p, 0, 0, "Serra di Yuva")
    cap(p)
    p.giocatori[0].vegetali = 3
    aggiungi_mana(p, 0, {"Botanico": 3})
    for _ in range(3):
        campo.entra_creatura(p, 0, CARTE["Maiale"], 0)
    assert len(p.giocatori[0].lane[0].trappole) == 3


# ---- Strutture ----------------------------------------------------------------

@pytest.mark.parametrize("nome,costo,danno", [("danno1", 1, 1), ("danno2", 2, 2), ("danno3", 3, 3)])
def test_falciatore_infligge_danno_pagando_vegetali(nome, costo, danno):
    p = base()
    f = p.metti_struttura(1, 0, CARTE["Falciatore per disabilitazioni"])
    cap(p, 1)
    p.giocatori[1].vegetali = 3
    bersaglio = crea(p, 0, 0, "Mecenate erbivoro")
    p.giocatore_di_turno = 0                                   # in qualunque momento: anche nel turno altrui
    abilita.usa_attivata(p, 1, f, nome, bersagli=[bersaglio])
    risolvi_cima(p)
    assert bersaglio.danno == danno and p.giocatori[1].vegetali == 3 - costo


def test_falciatore_da_tre_vegetali_colpisce_anche_un_giocatore():
    p = base()
    f = p.metti_struttura(0, 0, CARTE["Falciatore per disabilitazioni"])
    cap(p)
    p.giocatori[0].vegetali = 3
    abilita.usa_attivata(p, 0, f, "danno3", scelte=("giocatore", 1))
    risolvi_cima(p)
    assert p.giocatori[1].vita == 19


def test_falciatore_da_uno_non_colpisce_i_giocatori_ne_creature_coperte():
    p = base()
    f = p.metti_struttura(0, 0, CARTE["Falciatore per disabilitazioni"])
    cap(p)
    p.giocatori[0].vegetali = 1
    nascosta = crea(p, 1, 0, "Maiale")
    s = p.metti_struttura(1, 0, CARTE["Granaio"])
    s.coperte.append(nascosta)
    nascosta.coperta_da = s.uid
    with pytest.raises(AzioneIllegale, match="8.2"):           # 4.21: non è un bersaglio valido
        abilita.usa_attivata(p, 0, f, "danno1", bersagli=[nascosta])
    assert nascosta.danno == 0


def test_falciatore_e_difensiva():
    assert CARTE["Falciatore per disabilitazioni"].difensiva


def test_fontana_guadagni_vita_quando_una_creatura_entra_nella_struttura():
    p = base()
    fo = p.metti_struttura(0, 0, CARTE["Fontana della beatitudine"])
    cr = crea(p, 0, 0, "Maiale")
    campo.copri(p, 0, cr, fo)
    assert p.giocatori[0].vita == 23


def test_fontana_distrutta_l_avversario_perde_5_vita():
    p = base()
    fo = p.metti_struttura(0, 0, CARTE["Fontana della beatitudine"])
    campo.colpisci_struttura(p, fo, None)
    campo.colpisci_struttura(p, fo, None)
    assert p.giocatori[1].vita == 17 and p.giocatori[0].vita == 22


def test_sede_del_seme_contiene_10_20_30_vegetali():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Sede del seme"], 0)
    assert s.capacita["vegetali"] == 10 and p.capacita(0, "vegetali") == 15      # più i 5 di base (3.10)
    aggiungi_mana(p, 0, {"Botanico": 11})
    abilita.usa_attivata(p, 0, s, "livello2")
    risolvi_cima(p)
    assert p.capacita(0, "vegetali") == 25
    aggiungi_mana(p, 0, {"Botanico": 7})
    abilita.usa_attivata(p, 0, s, "livello3")
    risolvi_cima(p)
    assert p.capacita(0, "vegetali") == 35


def test_sede_del_seme_non_si_torna_indietro_di_livello():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Sede del seme"], 0)
    aggiungi_mana(p, 0, {"Botanico": 11})
    abilita.usa_attivata(p, 0, s, "livello3")
    risolvi_cima(p)
    with pytest.raises(AzioneIllegale, match="6.4"):
        abilita.usa_attivata(p, 0, s, "livello2")


# ---- Creature -----------------------------------------------------------------

def test_agricoltore_solitario_vegetale_solo_se_coperto():
    p = base()
    cap(p)
    ag = crea(p, 0, 0, "Agricoltore solitario")
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert p.giocatori[0].vegetali == 0
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    campo.copri(p, 0, ag, s)
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert p.giocatori[0].vegetali == 1
    emetti(p, Evento("inizio_turno", {"giocatore": 1}))        # non è il suo turno
    assert p.giocatori[0].vegetali == 1


def test_blob_di_liane_muore_un_cristallo_di_mana():
    p = base()
    b = crea(p, 0, 0, "Blob di liane")
    keyword.sacrifica(p, b)
    assert [o.carta.nome for o in p.giocatori[0].reliquiario] == ["Cristallo di mana"]


def test_fantasma_silvestre_furtivo_e_cristallo_pagando_2_vegetali():
    p = base()
    cap(p)
    f = crea(p, 0, 0, "Fantasma silvestre")
    assert keyword.ha_keyword(f, "Furtivo")
    p.giocatori[0].vegetali = 2
    keyword.sacrifica(p, f)
    assert len(p.giocatori[0].reliquiario) == 1 and p.giocatori[0].vegetali == 0


def test_fantasma_silvestre_senza_2_vegetali_niente_cristallo():
    p = base()
    cap(p)
    f = crea(p, 0, 0, "Fantasma silvestre")
    p.giocatori[0].vegetali = 1
    keyword.sacrifica(p, f)
    assert p.giocatori[0].reliquiario == [] and p.giocatori[0].vegetali == 1


def test_fauno_performativo_distrugge_una_trappola_bersaglio():
    p = base()
    p.giocatori[1].lane[0].trappole.append(
        __import__("paesaggio.stato", fromlist=["x"]).CartaInCampo(CARTE["Taglio viperico"], p.uid(), 1, 1))
    campo.entra_creatura(p, 0, CARTE["Fauno performativo"], 0)
    assert p.giocatori[1].lane[0].trappole == [] and CARTE["Taglio viperico"] in p.giocatori[1].cimitero


def test_fauno_performativo_senza_trappole_non_fa_niente():
    p = base()
    campo.entra_creatura(p, 0, CARTE["Fauno performativo"], 0)


def test_fauno_performativo_ciclo_1():
    p = base()
    c = CARTE["Fauno performativo"]
    p.giocatori[0].mano.append(c)
    abilita.ciclo(p, 0, c)
    assert c in p.giocatori[0].cimitero and len(p.giocatori[0].reliquiario) == 1


def test_maiale_nessuna_abilita():
    p = base()
    m = campo.entra_creatura(p, 0, CARTE["Maiale"], 0)
    assert (attacco(m), vita_massima(m)) == (2, 1)


def test_malumaca_muore_cristallo_oppure_vegetale():
    p = base()
    cap(p)
    m = crea(p, 0, 0, "Malumaca")
    keyword.sacrifica(p, m)
    assert len(p.giocatori[0].reliquiario) == 1 and p.giocatori[0].vegetali == 0
    m2 = crea(p, 0, 0, "Malumaca")
    p.scegli = lambda p, g, tema, opz: "vegetale"
    keyword.sacrifica(p, m2)
    assert p.giocatori[0].vegetali == 1 and len(p.giocatori[0].reliquiario) == 1


def test_mecenate_erbivoro_altre_botaniche_scoperte_nella_lane():
    p = base()
    me = crea(p, 0, 0, "Mecenate erbivoro")
    bot = crea(p, 0, 0, "Maiale")
    altra_lane = crea(p, 0, 1, "Maiale")
    emetti(p, Evento("x"))
    assert (attacco(bot), vita_massima(bot)) == (3, 2)
    assert (attacco(me), vita_massima(me)) == (2, 3)           # non se stesso
    assert (attacco(altra_lane), vita_massima(altra_lane)) == (2, 1)


def test_mecenate_erbivoro_non_buffa_le_non_botaniche_ne_le_coperte():
    p = base()
    crea(p, 0, 0, "Mecenate erbivoro")
    coperta = crea(p, 0, 0, "Maiale")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    s.coperte.append(coperta)
    coperta.coperta_da = s.uid
    emetti(p, Evento("x"))
    assert attacco(coperta) == coperta.carta.attacco


def test_negania_dei_fiori_un_mana_in_piu_non_si_cumula():
    p = base()
    crea(p, 0, 0, "Negania dei Fiori")
    assert produzione(p, 0, 0) == {"Botanico": 3}
    crea(p, 0, 0, "Negania dei Fiori")
    assert produzione(p, 0, 0) == {"Botanico": 3}
    assert produzione(p, 0, 1) == {"Botanico": 2}


def test_negania_dei_fiori_solo_su_terreno_solo_botanico():
    p = base()
    p.metti_terreno(0, 0, CARTE["Monastero di W.B."])
    p.giocatori[0].lane[0].terreno.dati["entrato_turno"] = 0
    crea(p, 0, 0, "Negania dei Fiori")
    assert "Botanico" not in produzione(p, 0, 0)


def test_piccolo_uomo_verdura_vegetale_se_c_e_un_agricoltore():
    p = base()
    cap(p)
    campo.entra_creatura(p, 0, CARTE["Piccolo uomo verdura"], 0)
    assert p.giocatori[0].vegetali == 0
    crea(p, 0, 1, "Agricoltore solitario")
    campo.entra_creatura(p, 0, CARTE["Piccolo uomo verdura"], 1)
    assert p.giocatori[0].vegetali == 1


def test_piccolo_uomo_verdura_sacrificio_per_un_vegetale():
    p = base()
    cap(p)
    pv = crea(p, 0, 0, "Piccolo uomo verdura")
    abilita.usa_attivata(p, 0, pv, "sacrifica")
    assert p.trova(pv.uid) is None and p.giocatori[0].vegetali == 0
    risolvi_cima(p)
    assert p.giocatori[0].vegetali == 1


# ---- Magie --------------------------------------------------------------------

def _reliquia_banca(p):
    p.giocatori[0].mano.append(CARTE["Banca della memoria"])
    aggiungi_mana(p, 0, {"Generico": 4})
    abilita.gioca_magia(p, 0, CARTE["Banca della memoria"])
    risolvi_cima(p)
    return p.giocatori[0].reliquiario[0]


def test_banca_della_memoria_conta_le_creature_generiche_morte():
    p = base()
    banca = _reliquia_banca(p)
    keyword.sacrifica(p, crea(p, 0, 0, "Soldato di pietra"))   # generica: nessun elemento nel costo
    keyword.sacrifica(p, crea(p, 0, 0, "Maiale"))              # botanica: non conta
    keyword.sacrifica(p, crea(p, 1, 0, "Soldato di pietra"))   # dell'avversario: non conta
    assert banca.counter.get("Memoria") == 1


def test_banca_della_memoria_conserva_mana_generico_e_lo_restituisce():
    p = base()
    banca = _reliquia_banca(p)
    banca.counter["Memoria"] = 2
    aggiungi_mana(p, 0, {"Generico": 5, "Botanico": 1})
    emetti(p, Evento("prima_di_bruciare", {"giocatore": 1}))          # fine del proprio turno: non brucia, non conserva
    assert p.giocatori[0].mana == {"Generico": 5, "Botanico": 1}
    emetti(p, Evento("prima_di_bruciare", {"giocatore": 0}))          # fine del turno avversario (3.6)
    assert p.giocatori[0].mana == {"Generico": 3, "Botanico": 1} and banca.dati["conservato"] == 2
    inizio_produzioni(p)
    assert p.giocatori[0].mana["Generico"] == 5 and banca.dati["conservato"] == 0


def test_banca_della_memoria_previene_un_danno():
    p = base()
    banca = _reliquia_banca(p)
    banca.counter["Memoria"] = 1
    cr = crea(p, 0, 0, "Mecenate erbivoro")
    abilita.usa_attivata(p, 0, banca, "previeni", bersagli=[cr])
    risolvi_cima(p)
    assert banca.counter.get("Memoria", 0) == 0
    assert keyword.infliggi_danno(p, None, cr, 3) == 2 and cr.danno == 2


def test_banca_della_memoria_senza_counter_non_si_attiva():
    p = base()
    banca = _reliquia_banca(p)
    with pytest.raises(AzioneIllegale, match="6.4"):
        abilita.usa_attivata(p, 0, banca, "previeni", bersagli=[crea(p, 0, 0, "Maiale")])


def test_cubo_d_erba_quattro_vegetali_in_piu():
    p = base()
    p.giocatori[0].mano.append(CARTE["Cubo d'erba"])
    aggiungi_mana(p, 0, {"Botanico": 2})
    abilita.gioca_magia(p, 0, CARTE["Cubo d'erba"])
    risolvi_cima(p)
    assert p.capacita(0, "vegetali") == 9          # 5 di base (3.10) più 4


def test_lilla_oscuro_germoglia_rinvigorisce_e_resta_in_campo():
    p = base()
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    c = CARTE["Lilla oscuro"]
    p.giocatori[0].mano.append(c)
    aggiungi_mana(p, 0, {"Botanico": 4})
    abilita.gioca_magia(p, 0, c)
    risolvi_cima(p)
    assert campo.colpi_necessari(s) == 3 and p.giocatori[0].rinvigorisci == 1
    assert p.giocatori[0].reliquiario[0].carta is c and c not in p.giocatori[0].cimitero


def test_lilla_oscuro_leggendaria_una_sola():
    p = base()
    p.giocatori[0].mano.append(CARTE["Lilla oscuro"])
    aggiungi_mana(p, 0, {"Botanico": 4})
    abilita.gioca_magia(p, 0, CARTE["Lilla oscuro"])
    risolvi_cima(p)
    with pytest.raises(AzioneIllegale, match="7.16"):
        abilita.gioca_magia(p, 0, CARTE["Lilla oscuro"])


def test_ritorno_all_humus_distrugge_tutte_le_reliquie_di_entrambi():
    p = base()
    for g in (0, 1):
        p.giocatori[g].mano.append(CARTE["Cubo d'erba"])
        p.giocatore_di_turno = g
        aggiungi_mana(p, g, {"Botanico": 2})
        abilita.gioca_magia(p, g, CARTE["Cubo d'erba"])
        risolvi_cima(p)
    p.giocatore_di_turno = 0
    p.giocatori[0].mano.append(CARTE["Ritorno all'humus"])
    aggiungi_mana(p, 0, {"Botanico": 4, "Generico": 2})
    abilita.gioca_magia(p, 0, CARTE["Ritorno all'humus"])
    risolvi_cima(p)
    assert p.giocatori[0].reliquiario == [] and p.giocatori[1].reliquiario == []
    assert p.giocatori[1].cimitero == [CARTE["Cubo d'erba"]]


def test_ritorno_all_humus_non_tocca_gli_oggetti():
    p = base()
    p.giocatori[0].mano.append(CARTE["Lilla oscuro"])
    aggiungi_mana(p, 0, {"Botanico": 4})
    abilita.gioca_magia(p, 0, CARTE["Lilla oscuro"])
    risolvi_cima(p)
    p.giocatori[0].mano.append(CARTE["Ritorno all'humus"])
    aggiungi_mana(p, 0, {"Botanico": 4, "Generico": 2})
    abilita.gioca_magia(p, 0, CARTE["Ritorno all'humus"])
    risolvi_cima(p)
    assert len(p.giocatori[0].reliquiario) == 1


def _con_taglio(p, veg):
    p.giocatore_di_turno = 1
    aggiungi_mana(p, 1, {"Botanico": 2})
    piazza_trappola(p, 1, CARTE["Taglio viperico"], 0)
    p.giocatori[1].vegetali = veg


def _gioca_magia_avversaria(p):
    p.giocatore_di_turno = 0
    p.giocatori[0].mano.append(CARTE["Cubo d'erba"])
    aggiungi_mana(p, 0, {"Botanico": 2})
    abilita.gioca_magia(p, 0, CARTE["Cubo d'erba"])


def test_taglio_viperico_annulla_la_magia_e_pagando_1_vegetale_pesca():
    p = base()
    cap(p, 1)
    p.giocatore_di_turno = 1
    _con_taglio(p, 1)
    p.giocatori[1].mazzo = [CARTE["Maiale"]]
    p.scegli = lambda p, g, tema, opz: 1
    _gioca_magia_avversaria(p)
    risolvi_cima(p)
    assert p.giocatori[0].reliquiario == [] and CARTE["Cubo d'erba"] in p.giocatori[0].cimitero
    assert p.giocatori[1].vegetali == 0 and CARTE["Taglio viperico"] in p.giocatori[1].cimitero
    assert p.giocatori[1].lane[0].trappole == [] and p.giocatori[1].mano == [CARTE["Maiale"]]


def test_taglio_viperico_puo_non_pagare_e_non_pesca():
    p = base()
    cap(p, 1)
    p.giocatore_di_turno = 1
    _con_taglio(p, 2)
    p.giocatori[1].mazzo = [CARTE["Maiale"]]
    p.scegli = lambda p, g, tema, opz: 0
    _gioca_magia_avversaria(p)
    risolvi_cima(p)
    assert p.giocatori[1].vegetali == 2 and p.giocatori[1].mano == []
    assert CARTE["Cubo d'erba"] in p.giocatori[0].cimitero


def test_taglio_viperico_annulla_anche_senza_vegetali():
    p = base()
    _con_taglio(p, 0)
    _gioca_magia_avversaria(p)
    risolvi_cima(p)
    assert p.giocatori[1].lane[0].trappole == [] and CARTE["Cubo d'erba"] in p.giocatori[0].cimitero


def test_taglio_viperico_ignora_le_magie_del_proprio_controllore():
    p = base()
    cap(p, 1)
    _con_taglio(p, 2)
    p.giocatore_di_turno = 1
    p.giocatori[1].mano.append(CARTE["Cubo d'erba"])
    aggiungi_mana(p, 1, {"Botanico": 2})
    abilita.gioca_magia(p, 1, CARTE["Cubo d'erba"])
    assert p.pila[-1].annullata is False and p.giocatori[1].vegetali == 2


# ---- Token ----------------------------------------------------------------------

def test_cristallo_di_mana_sacrificio_per_un_mana_di_un_colore():
    p = base()
    t = abilita.crea_token_oggetto(p, 0, CARTE["Cristallo di mana"])
    abilita.usa_attivata(p, 0, t, "mana", scelte="Luce")
    assert p.giocatori[0].mana == {"Luce": 1} and p.giocatori[0].reliquiario == []


def test_cubo_di_pseudohumus_annulla_un_abilita_avversaria_e_da_un_vegetale():
    p = base()
    cap(p, 1)
    piazza_trappola(p, 1, CARTE["Cubo di pseudohumus"], 0, token=True)
    p.giocatore_di_turno = 0
    pv = crea(p, 0, 0, "Piccolo uomo verdura")
    abilita.usa_attivata(p, 0, pv, "sacrifica")
    assert p.pila[-1].annullata and p.giocatori[1].vegetali == 1
    assert p.giocatori[1].lane[0].trappole == [] and p.giocatori[1].cimitero == []     # un token scompare


def test_cubo_di_pseudohumus_non_scatta_per_abilita_proprie():
    p = base()
    piazza_trappola(p, 1, CARTE["Cubo di pseudohumus"], 0, token=True)
    p.giocatore_di_turno = 1
    pv = crea(p, 1, 0, "Piccolo uomo verdura")
    abilita.usa_attivata(p, 1, pv, "sacrifica")
    assert not p.pila[-1].annullata and len(p.giocatori[1].lane[0].trappole) == 1


# ---- Lo starter intero -----------------------------------------------------------------


def test_lo_starter_botanico_e_legale_e_implementato():
    from paesaggio.carte.registro import verifica_mazzo
    from paesaggio.config import FormatoPartita
    from paesaggio.esperimenti.mazzi import mazzo_starter
    from paesaggio.regole.preparazione import valida_mazzo
    nomi, _ = mazzo_starter("Botanico")
    assert len(nomi) == 30
    valida_mazzo(nomi, CARTE, FormatoPartita())
    verifica_mazzo(nomi + ["Cristallo di mana", "Cubo di pseudohumus"], CARTE)
