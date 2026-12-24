"""Task 16, lotto A1: carte del pool Botanico. Ogni test riproduce il testo della carta."""
import pytest

import paesaggio.carte.botanico  # noqa: F401
from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.mana import aggiungi_mana, aggiungi_vegetali
from paesaggio.regole.pila import piazza_trappola, risolvi_cima


def base(terreno="Praterie"):
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            t = p.metti_terreno(g, i, CARTE[terreno])
            t.dati["entrato_turno"] = 0
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
    return p


def cap(p, g=0, veg=30):
    s = p.metti_struttura(g, 2, CARTE["Sede del seme"])
    s.capacita["vegetali"] = veg
    return s


def crea(p, g, lane, nome):
    cr = campo.entra_creatura(p, g, CARTE[nome], lane)
    cr.mal_evocazione = False
    return cr


def gioca(p, g, nome, bersagli=(), **kw):
    c = CARTE[nome]
    p.giocatori[g].mano.append(c)
    v = abilita.gioca_magia(p, g, c, bersagli=bersagli, **kw)
    risolvi_cima(p)
    return v


def mana(p, g, **m):
    aggiungi_mana(p, g, m)


def test_grande_uomo_verdura_da_3_vegetali_al_cimitero():
    p = base(); cap(p)
    cr = crea(p, 0, 0, "Grande uomo verdura")
    keyword.manda_al_cimitero(p, cr)
    assert p.giocatori[0].vegetali == 3


def test_bombospino_contiene_5_vegetali():
    p = base()
    crea(p, 0, 0, "Bombospino")
    assert p.capacita(0, "vegetali") == 10                    # 5 di base (3.10) più 5
    aggiungi_vegetali(p, 0, 10)
    assert p.giocatori[0].vegetali == 10


def test_bombospino_muore_se_i_vegetali_superano_la_capacita_e_li_perde():
    p = base(); s = cap(p, veg=2)
    b = crea(p, 0, 0, "Bombospino")
    aggiungi_vegetali(p, 0, 15)
    assert b not in p.creature()
    assert p.giocatori[0].vegetali == 7          # restano solo quelli che entrano nella capacità rimasta


def test_draghetto_ha_mantenimento_speciale_1_vegetale():
    p = base(); cap(p)
    d = crea(p, 0, 0, "Draghetto del frutteto")
    assert d.dati["mantenimento"] == {"costo": {"vegetali": 1}, "tipo": "speciale", "cumulativo": False}
    p.giocatori[0].vegetali = 0
    emetti(p, Evento("mantenimento_speciale", {"giocatore": 0}))
    assert d not in p.creature()


def test_draghetto_fa_produrre_1_mana_botanico_in_piu_al_terreno_della_sua_lane():
    p = base()
    crea(p, 0, 1, "Draghetto del frutteto")
    for lane, atteso in ((0, 0), (1, 1)):
        t = p.giocatori[0].lane[lane].terreno
        e = emetti(p, Evento("produzione_terreno", {"giocatore": 0, "lane": lane, "terreno": t, "mana": {}}))
        assert e.dati["mana"].get("Botanico", 0) == atteso


def test_spinomostro_mantenimento_1_vegetale_o_muore():
    p = base(); cap(p)
    s = crea(p, 0, 0, "Spinomostro")
    assert s.dati["mantenimento"]["costo"] == {"vegetali": 1}
    p.giocatori[0].vegetali = 1
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert s in p.creature() and p.giocatori[0].vegetali == 0
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert s not in p.creature()


def test_florucertola_paga_2_vegetali_per_un_attacco_in_piu_anche_piu_volte():
    p = base(); cap(p)
    f = crea(p, 0, 0, "Florucertola")
    p.giocatori[0].vegetali = 4
    abilita.usa_attivata(p, 0, f, "attacco"); risolvi_cima(p)
    abilita.usa_attivata(p, 0, f, "attacco"); risolvi_cima(p)
    assert attacco(f) == 4 and p.giocatori[0].vegetali == 0
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, f, "attacco")


def test_botanico_zombie_pesca_e_scarta_pagando_un_vegetale():
    p = base(); cap(p)
    z = crea(p, 0, 0, "Botanico zombie")
    a, b = CARTE["Maiale"], CARTE["Malumaca"]
    p.giocatori[0].mazzo = [a]
    p.giocatori[0].mano = [b]
    p.giocatori[0].vegetali = 1
    abilita.usa_attivata(p, 0, z, "pesca"); risolvi_cima(p)
    assert p.giocatori[0].vegetali == 0
    assert len(p.giocatori[0].mano) == 1 and len(p.giocatori[0].cimitero) == 1


def test_botanico_zombie_paga_3_vita_per_1_vegetale():
    p = base(); cap(p)
    z = crea(p, 0, 0, "Botanico zombie")
    abilita.usa_attivata(p, 0, z, "vegetale"); risolvi_cima(p)
    assert p.giocatori[0].vita == 19 and p.giocatori[0].vegetali == 1


def test_crescita_disumana_da_piu3_piu3_fino_a_fine_turno():
    p = base()
    m = crea(p, 1, 0, "Maiale")
    mana(p, 0, Botanico=2)
    gioca(p, 0, "Crescita disumana", [m])
    assert (attacco(m), vita_massima(m)) == (m.carta.attacco + 3, m.carta.vita + 3)


def test_deformazione_innaturale_piu3_attacco_e_vita_attuale_1():
    p = base()
    m = crea(p, 1, 0, "Grande uomo verdura")
    mana(p, 0, Botanico=2)
    gioca(p, 0, "Deformazione innaturale", [m])
    assert attacco(m) == 6 and vita_massima(m) - m.danno == 1


def test_sacca_di_poter_cura_completamente_una_creatura():
    p = base()
    m = crea(p, 1, 0, "Grande uomo verdura"); m.danno = 3
    mana(p, 0, Botanico=1, Generico=1)
    gioca(p, 0, "Sacca di Poter", [m])
    assert m.danno == 0


def test_sacca_di_poter_con_1_vegetale_cura_anche_una_seconda_creatura():
    p = base(); cap(p)
    a = crea(p, 1, 0, "Grande uomo verdura"); a.danno = 3
    b = crea(p, 1, 1, "Bombospino"); b.danno = 2
    p.giocatori[0].vegetali = 1
    mana(p, 0, Botanico=1, Generico=1)
    gioca(p, 0, "Sacca di Poter", [a, b], extra=True)
    assert a.danno == 0 and b.danno == 0 and p.giocatori[0].vegetali == 0


def test_sacca_di_poter_senza_il_vegetale_cura_solo_la_prima():
    p = base()
    a = crea(p, 1, 0, "Grande uomo verdura"); a.danno = 3
    b = crea(p, 1, 1, "Bombospino"); b.danno = 2
    mana(p, 0, Botanico=1, Generico=1)
    gioca(p, 0, "Sacca di Poter", [a, b])
    assert a.danno == 0 and b.danno == 2


def test_clessidra_vegetale_da_rinvigorisci_e_cura_2_vita_per_2_vegetali():
    p = base(); cap(p)
    mana(p, 0, Botanico=2, Generico=1)
    gioca(p, 0, "Clessidra vegetale")
    assert p.giocatori[0].rinvigorisci == 1
    o = p.giocatori[0].reliquiario[0]
    p.giocatori[0].vegetali = 2; p.giocatori[0].vita = 10
    abilita.usa_attivata(p, 0, o, "vita"); risolvi_cima(p)
    assert p.giocatori[0].vita == 12 and p.giocatori[0].vegetali == 0


def test_lapide_animale_1_vita_per_ogni_bestia_che_va_al_cimitero():
    p = base()
    mana(p, 0, Botanico=3)
    gioca(p, 0, "Lapide animale")
    p.giocatori[0].vita = 10
    keyword.manda_al_cimitero(p, crea(p, 0, 0, "Maiale"))
    assert p.giocatori[0].vita == 11
    keyword.manda_al_cimitero(p, crea(p, 0, 1, "Botanico zombie"))
    assert p.giocatori[0].vita == 11
    keyword.manda_al_cimitero(p, crea(p, 1, 1, "Maiale"))
    assert p.giocatori[0].vita == 11


def test_pietra_di_shekara_1_mana_botanico_o_2_con_10_vegetali():
    p = base(); cap(p)
    mana(p, 0, Botanico=2)
    gioca(p, 0, "Pietra di Shekara")
    for veg, atteso in ((9, 1), (10, 2)):
        p.giocatori[0].mana.clear(); p.giocatori[0].vegetali = veg
        emetti(p, Evento("inizio_fase", {"fase": "produzioni", "giocatore": 0}))
        assert p.giocatori[0].mana.get("Botanico", 0) == atteso


def test_bolle_d_erba_al_cimitero_da_mana_botanico_e_un_token_bollicine():
    p = base()
    b = crea(p, 0, 1, "Bolle d'erba")
    keyword.manda_al_cimitero(p, b)
    assert p.giocatori[0].mana.get("Botanico", 0) == 1
    ln = p.giocatori[0].lane[1]
    assert [c.carta.nome for c in ln.creature] == ["Bollicine d'erba"]


def test_cubo_convertitore_verde_4_vegetali_per_1_mana_botanico_piu_volte():
    p = base(); cap(p)
    mana(p, 0, Botanico=1, Generico=1)
    gioca(p, 0, "Cubo convertitore verde")
    o = p.giocatori[0].reliquiario[0]
    p.giocatori[0].vegetali = 8; p.giocatori[0].mana.clear()
    abilita.usa_attivata(p, 0, o, "mana"); abilita.usa_attivata(p, 0, o, "mana")
    assert p.giocatori[0].mana.get("Botanico", 0) == 2 and p.giocatori[0].vegetali == 0


def test_cubo_convertitore_verde_sparisce_a_fine_turno():
    p = base()
    mana(p, 0, Botanico=1, Generico=1)
    gioca(p, 0, "Cubo convertitore verde")
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert p.giocatori[0].reliquiario == []


def test_aggrovigliare_sospende_per_3_turni():
    p = base()
    m = crea(p, 1, 0, "Maiale")
    mana(p, 0, Botanico=1, Generico=1)
    gioca(p, 0, "Aggrovigliare", [m])
    assert "Sospesa" in m.stati


def test_semitrappola_infligge_alla_attaccante_danni_pari_alla_vita_attuale():
    from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
    p = base()
    p.giocatore_di_turno = 1; mana(p, 1, Botanico=3)
    piazza_trappola(p, 1, CARTE["Semitrappola"], 0)
    p.giocatore_di_turno = 0
    a = crea(p, 0, 0, "Grande uomo verdura")
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})
    assert a not in p.creature()
    assert p.giocatori[1].rinvigorisci == 1
    assert [c.nome for c in p.giocatori[1].cimitero] == ["Semitrappola"]


def test_richiamo_della_natura_da_3_3_alle_scoperte_anche_pagando_4_vegetali():
    p = base(); cap(p)
    a = crea(p, 0, 0, "Maiale")
    c = crea(p, 0, 1, "Maiale"); c.coperta_da = 99
    o = crea(p, 1, 0, "Maiale")
    p.giocatori[0].vegetali = 4
    gioca(p, 0, "Richiamo della natura", alternativo=True)
    assert attacco(a) == a.carta.attacco + 3 and attacco(o) == o.carta.attacco and attacco(c) == c.carta.attacco
    assert p.giocatori[0].vegetali == 0


# ---- Lotto A2 --------------------------------------------------------------------------------

def struttura(p, g, lane, nome):
    s = campo.entra_struttura(p, g, CARTE[nome], lane)
    return s


def copri(p, cr, s):
    vecchio = (p.giocatore_di_turno, p.fase)
    p.giocatore_di_turno, p.fase = cr.controllore, "principale"
    try:
        campo.copri(p, cr.controllore, cr, s, gratis=True)
    finally:
        p.giocatore_di_turno, p.fase = vecchio


def test_arciere_di_mais_e_una_carta_senza_effetti_propri():
    p = base()
    a = crea(p, 0, 0, "Arciere di mais")
    assert a in p.creature()


def test_grande_tundra_piangente_non_ha_trappole():
    p = base()
    p.giocatori[0].lane[0].terreno = None
    p.metti_terreno(0, 0, CARTE["Grande tundra piangente"])
    p.giocatori[0].mano.append(CARTE["Semitrappola"]); mana(p, 0, Botanico=3)
    with pytest.raises(AzioneIllegale):
        piazza_trappola(p, 0, CARTE["Semitrappola"], 0)


def test_casa_fungo_copre_solo_bestie():
    p = base()
    s = struttura(p, 0, 0, "Casa fungo")
    with pytest.raises(AzioneIllegale):
        copri(p, crea(p, 0, 0, "Botanico zombie"), s)
    copri(p, crea(p, 0, 0, "Grande uomo verdura"), s)


def test_casa_fungo_la_bestia_uscita_puo_copiarsi_pagando_1_vegetale_fino_a_fine_turno():
    p = base(); cap(p)
    s = struttura(p, 0, 0, "Casa fungo")
    b = crea(p, 0, 0, "Grande uomo verdura")
    copri(p, b, s)
    p.giocatori[0].mano.clear()
    campo.scopri_forzata(p, b)
    p.giocatori[0].vegetali = 1
    abilita.usa_attivata(p, 0, b, "copia"); risolvi_cima(p)
    nomi = [c.carta.nome for c in p.giocatori[0].lane[0].creature]
    assert nomi == ["Grande uomo verdura"] * 2
    assert p.giocatori[0].lane[0].creature[1].token and p.giocatori[0].vegetali == 0
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, b, "copia")


def test_casa_fungo_una_sola_copia_per_turno_anche_se_la_copia_ridà_i_vegetali_spesi():
    """Draghetto del frutteto, entrando, dà 2 vegetali: senza limite le copie non finivano mai."""
    p = base(); cap(p)
    s = struttura(p, 0, 0, "Casa fungo")
    b = crea(p, 0, 0, "Draghetto del frutteto")
    copri(p, b, s)
    campo.scopri_forzata(p, b)
    p.giocatori[0].vegetali = 1
    abilita.usa_attivata(p, 0, b, "copia")
    while p.pila:
        risolvi_cima(p)
    assert len(p.giocatori[0].lane[0].creature) == 2 and p.giocatori[0].vegetali == 2
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, b, "copia")


def test_triste_castello_rende_depressa_chi_viene_coperta_e_dopo_incorruttibile_e_rinvigorisci():
    p = base()
    s = struttura(p, 0, 0, "Triste castello di Caroto")
    m = crea(p, 0, 0, "Maiale")
    copri(p, m, s)
    assert "Depressa" in m.stati
    campo.scopri_forzata(p, m)
    assert keyword.ha_keyword(m, "Incorruttibile") and p.giocatori[0].rinvigorisci == 1


def test_cavalier_arbusto_sacrificato_previene_la_distruzione_di_una_struttura_nella_lane():
    p = base()
    s = struttura(p, 0, 0, "Granaio")
    cav = crea(p, 0, 0, "Cavalier Arbusto")
    for _ in range(campo.colpi_necessari(s)):
        campo.colpisci_struttura(p, s, None)
    campo.controlla_morti(p)
    assert s in p.giocatori[0].lane[0].strutture and cav not in p.creature()


def test_cavalier_arbusto_di_un_altra_lane_non_protegge():
    p = base()
    s = struttura(p, 0, 0, "Granaio")
    cav = crea(p, 0, 1, "Cavalier Arbusto")
    for _ in range(campo.colpi_necessari(s)):
        campo.colpisci_struttura(p, s, None)
    campo.controlla_morti(p)
    assert s not in p.giocatori[0].lane[0].strutture and cav in p.creature()


def test_cavalier_arbusto_solace_torna_in_campo_con_4_vegetali():
    p = base(); cap(p)
    cav = crea(p, 0, 0, "Cavalier Arbusto")
    keyword.manda_al_cimitero(p, cav)
    carta = CARTE["Cavalier Arbusto"]
    assert carta in p.giocatori[0].cimitero
    p.giocatori[0].vegetali = 4
    abilita.usa_solace(p, 0, carta, "solace"); risolvi_cima(p)
    assert carta not in p.giocatori[0].cimitero and p.giocatori[0].vegetali == 0
    assert [c.carta.nome for c in p.creature(0)] == ["Cavalier Arbusto"]


def test_frassino_paga_il_mantenimento_delle_creature_della_lane_con_1_vegetale():
    p = base(); cap(p)
    struttura(p, 0, 0, "Frassino dell'impiccato")
    cr = crea(p, 0, 0, "Maiale")
    cr.dati["mantenimento"] = {"costo": {"vita": 99}, "tipo": "normale", "cumulativo": False}
    lontano = crea(p, 0, 1, "Maiale")
    lontano.dati["mantenimento"] = {"costo": {"vita": 99}, "tipo": "normale", "cumulativo": False}
    p.giocatori[0].vegetali = 1
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert cr in p.creature() and lontano not in p.creature() and p.giocatori[0].vegetali == 0


def test_frassino_a_inizio_turno_da_1_vegetale_o_trasforma_chi_e_coperta_da_piu_di_3_turni():
    p = base(); cap(p)
    s = struttura(p, 0, 0, "Frassino dell'impiccato")
    m = crea(p, 0, 0, "Maiale"); copri(p, m, s)
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert p.giocatori[0].vegetali == 1 and m.carta.nome == "Maiale"
    m.dati["turni_coperta"] = 4
    for esito, trasformata in ((6, True), (2, False)):
        p.rng.randint = lambda a, b, e=esito: e
        m.carta = CARTE["Maiale"]; p.giocatori[0].vegetali = 0
        emetti(p, Evento("inizio_turno", {"giocatore": 0}))
        assert (m.carta.nome == "Aberrazione filiforme") is trasformata
        assert p.giocatori[0].vegetali == (0 if trasformata else 1)


def test_tempio_del_girasole_aggiunge_un_vegetale_agli_effetti_e_ferisce_la_coperta():
    p = base(); cap(p)
    s = struttura(p, 0, 0, "Tempio del sacrificio del girasole")
    aggiungi_vegetali(p, 0, 1)
    assert p.giocatori[0].vegetali == 1
    m = crea(p, 0, 0, "Grande uomo verdura"); copri(p, m, s)
    p.giocatori[0].vegetali = 0
    aggiungi_vegetali(p, 0, 1)
    assert p.giocatori[0].vegetali == 2
    aggiungi_vegetali(p, 0, 1, da_effetto=False)
    assert p.giocatori[0].vegetali == 3
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert m.danno == 1


def test_bonosmaitropekia_costa_1_vegetale_in_piu_e_si_gioca_su_ogni_terreno():
    p = base("Fiume di sangue")
    cap(p)
    p.giocatori[0].vegetali = 0
    mana(p, 0, Botanico=2, Generico=2)
    c = CARTE["Bonosmaitropekia"]
    p.giocatori[0].mano.append(c)
    with pytest.raises(AzioneIllegale):
        abilita.gioca_magia(p, 0, c, lane=0)
    p.giocatori[0].vegetali = 1
    abilita.gioca_magia(p, 0, c, lane=0); risolvi_cima(p)
    assert p.giocatori[0].vegetali == 0
    assert [x.carta.nome for x in p.creature(0)] == ["Bonosmaitropekia"]


def test_bonosmaitropekia_copia_le_attivate_pagate_con_vegetali_e_lascia_un_piccolo_uomo():
    p = base(); cap(p)
    bono = crea(p, 0, 0, "Bonosmaitropekia")
    f = crea(p, 0, 1, "Florucertola")
    p.giocatori[0].vegetali = 2
    abilita.usa_attivata(p, 0, f, "attacco")
    while p.pila:
        risolvi_cima(p)
    assert attacco(f) == 4
    keyword.manda_al_cimitero(p, bono)
    assert [c.carta.nome for c in p.giocatori[0].lane[0].creature] == ["Piccolo uomo verdura"]


def test_florealizzazione_trasforma_in_fiore_di_pietra_1_1_e_i_counter_restano():
    p = base()
    m = crea(p, 1, 0, "Grande uomo verdura"); m.attacco_perm = 2
    mana(p, 0, Botanico=3, Generico=1)
    gioca(p, 0, "Florealizzazione", [m])
    assert m.carta.nome == "Fiore di pietra" and (attacco(m), vita_massima(m)) == (3, 1)
    keyword.manda_al_cimitero(p, m)
    assert p.giocatori[1].vegetali == 0           # ha perso l'innesco di Grande uomo verdura


def test_naturalizzare_fa_produrre_1_botanico_in_piu_al_terreno_per_3_turni():
    p = base()
    mana(p, 0, Botanico=1, Generico=2)
    c = CARTE["Naturalizzare"]; p.giocatori[0].mano.append(c)
    t = p.giocatori[0].lane[1].terreno
    from paesaggio.regole.pila import gioca_incantesimo
    gioca_incantesimo(p, 0, c, t); risolvi_cima(p)
    for lane, atteso in ((0, 0), (1, 1)):
        tt = p.giocatori[0].lane[lane].terreno
        e = emetti(p, Evento("produzione_terreno", {"giocatore": 0, "lane": lane, "terreno": tt, "mana": {}}))
        assert e.dati["mana"].get("Botanico", 0) == atteso
