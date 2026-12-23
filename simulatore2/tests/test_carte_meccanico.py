"""Task 14: carte dello starter Meccanico."""
import pytest

import paesaggio.carte.botanico  # noqa: F401
import paesaggio.carte.luce  # noqa: F401
import paesaggio.carte.meccanico as meccanico
import paesaggio.carte.mente  # noqa: F401
import paesaggio.carte.sangue  # noqa: F401
from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.mana import aggiungi_mana
from paesaggio.regole.pila import piazza_trappola, risolvi_cima

YORK = "Yorkweather City"


def base(terreno=YORK):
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


def struttura(p, g, lane, nome):
    s = campo.entra_struttura(p, g, CARTE[nome], lane)
    return s


def copri(p, cr, s):
    s.coperte.append(cr)
    cr.coperta_da = s.uid


def gioca(p, g, nome, bersagli=(), **kw):
    c = CARTE[nome]
    p.giocatori[g].mano.append(c)
    aggiungi_mana(p, g, dict(c.costo))
    return abilita.gioca_magia(p, g, c, bersagli=bersagli, **kw)


def inizio_turno(p, g=0):
    p.giocatore_di_turno = g
    emetti(p, Evento("inizio_turno", {"giocatore": g}))


def fine_turno(p, g=0):
    emetti(p, Evento("fine_turno", {"giocatore": g}))


def trappola_avversaria(p, nome, lane):
    p.giocatore_di_turno = 1
    aggiungi_mana(p, 1, dict(CARTE[nome].costo))
    t = piazza_trappola(p, 1, CARTE[nome], lane)
    p.giocatore_di_turno = 0
    return t


# ---- Terreni -------------------------------------------------------------------------------------

def forte(cr):
    """Attacco 4, sopra la soglia di Big EB 7600."""
    cr.attacco_perm = 4 - cr.carta.attacco
    return cr


def test_big_eb_7600_da_piu_uno_piu_uno_alle_scoperte_proprie_della_sua_lane():
    p = base("Praterie")
    terreno(p, 0, 1, "Big EB 7600")
    mio = crea(p, 0, 1, "Maiale")
    suo = crea(p, 1, 1, "Maiale")
    coperta = crea(p, 0, 1, "Maiale")
    copri(p, coperta, struttura(p, 0, 1, "Granaio"))
    emetti(p, Evento("inizio_fase", {"fase": "x", "giocatore": 0}))
    assert (attacco(mio), vita_massima(mio)) == (mio.carta.attacco + 1, mio.carta.vita + 1)
    assert attacco(suo) == suo.carta.attacco and attacco(coperta) == coperta.carta.attacco


def test_big_eb_7600_a_fine_turno_distrugge_oppure_fa_perdere_3_vita_per_creatura_con_attacco_sopra_3():
    p = base("Praterie")
    terreno(p, 0, 1, "Big EB 7600")
    a = forte(crea(p, 0, 0, "Cannibale di pietra"))            # la punizione guarda tutte le lane
    b = forte(crea(p, 0, 2, "Urlatore onesto"))
    p.scegli = lambda p, g, tema, opzioni: "distruggi"
    fine_turno(p, 0)
    assert p.trova(a.uid) is None and p.trova(b.uid) is None
    p2 = base("Praterie")
    terreno(p2, 0, 1, "Big EB 7600")
    forte(crea(p2, 0, 0, "Cannibale di pietra"))
    forte(crea(p2, 0, 2, "Urlatore onesto"))
    p2.scegli = lambda p, g, tema, opzioni: "vita"
    vita = p2.giocatori[0].vita
    fine_turno(p2, 0)
    assert p2.giocatori[0].vita == vita - 6 and len(list(p2.creature(0))) == 2


def test_big_eb_7600_distruggile_tutte_le_distrugge_tutte():
    p = base("Praterie")
    terreno(p, 0, 1, "Big EB 7600")
    forte(crea(p, 0, 0, "Cannibale di pietra"))
    forte(crea(p, 0, 2, "Urlatore onesto"))
    pic = crea(p, 0, 1, "Maiale")                              # 2 + 1 = 3: non supera 3
    p.scegli = lambda p, g, tema, opzioni: "distruggi"
    fine_turno(p, 0)
    assert [c.carta.nome for c in p.creature(0)] == ["Maiale"] and p.trova(pic.uid) is pic


def test_big_eb_7600_senza_creature_forti_o_nel_turno_avversario_non_fa_nulla():
    p = base("Praterie")
    terreno(p, 0, 1, "Big EB 7600")
    forte(crea(p, 0, 0, "Cannibale di pietra"))
    vita = p.giocatori[0].vita
    p.scegli = lambda p, g, tema, opzioni: "vita"
    fine_turno(p, 1)
    assert p.giocatori[0].vita == vita
    crea(p, 1, 0, "Maiale")
    p2 = base("Praterie")
    terreno(p2, 0, 1, "Big EB 7600")
    crea(p2, 0, 0, "Maiale")
    fine_turno(p2, 0)
    assert p2.giocatori[0].vita == p2.formato.vita


def test_yorkweather_city_piu_uno_se_tutti_gli_slot_struttura_sono_pieni():
    p = base("Praterie")
    terreno(p, 0, 1, YORK)
    a = crea(p, 0, 0, "Maiale")
    for _ in range(2):
        struttura(p, 0, 1, "Granaio")
    emetti(p, Evento("inizio_fase", {"fase": "x", "giocatore": 0}))
    assert attacco(a) == a.carta.attacco
    struttura(p, 0, 1, "Granaio")
    emetti(p, Evento("inizio_fase", {"fase": "x", "giocatore": 0}))
    assert attacco(a) == a.carta.attacco + 1 and vita_massima(a) == a.carta.vita + 1


def test_stazione_ferroviaria_adiacente_attacca_anche_le_lane_laterali():
    p = base("Praterie")
    terreno(p, 0, 1, "Stazione ferroviaria adiacente")
    att = crea(p, 0, 1, "Maiale")
    lontano = crea(p, 0, 0, "Maiale")
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 2)], {})
    assert p.giocatori[1].vita == p.formato.vita - attacco(att)
    p.usi_turno.discard((p.turno, "combattimento"))
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(lontano.uid, 2)], {})


def test_stazione_ferroviaria_adiacente_non_permette_la_lane_non_adiacente():
    p = base("Praterie")
    terreno(p, 0, 0, "Stazione ferroviaria adiacente")
    att = crea(p, 0, 0, "Maiale")
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 2)], {})


def test_centrale_di_produzione_r13_sacrifica_coperte_per_pagare_meno_e_entrare_potenziata():
    p = base("Praterie")
    terreno(p, 0, 1, "Centrale di produzione R-13")
    cop = [crea(p, 0, 0, "Maiale"), crea(p, 0, 2, "Maiale")]
    for c in cop:
        copri(p, c, struttura(p, 0, c.lane, "Granaio"))
    carta = CARTE["V.C. 34 Il Vagabondo"]                       # Robot, 3 Meccanico + 1 generico
    p.giocatori[0].mano.append(carta)
    aggiungi_mana(p, 0, {"Meccanico": 1, "Generico": 1})        # 3 Meccanico meno 2
    meccanico.gioca_robot_con_centrale(p, 0, carta, 1, cop)
    risolvi_cima(p)
    vc = next(c for c in p.creature(0) if c.carta is carta)
    assert all(p.trova(c.uid) is None for c in cop)
    assert (vc.attacco_perm, vc.vita_perm) == (2, 2)
    assert p.giocatori[0].mana == {}


def test_centrale_di_produzione_r13_non_vale_per_creature_non_robot_o_non_coperte():
    p = base("Praterie")
    terreno(p, 0, 1, "Centrale di produzione R-13")
    scoperta = crea(p, 0, 0, "Maiale")
    carta = CARTE["Ingegnere"]
    p.giocatori[0].mano.append(carta)
    aggiungi_mana(p, 0, {"Meccanico": 1})
    with pytest.raises(AzioneIllegale):
        meccanico.gioca_robot_con_centrale(p, 0, carta, 1, [])         # Ingegnere non è Robot
    robot = CARTE["Serie R.Z. Modello d'assalto base"]
    p.giocatori[0].mano.append(robot)
    aggiungi_mana(p, 0, {"Generico": 1})
    with pytest.raises(AzioneIllegale):
        meccanico.gioca_robot_con_centrale(p, 0, robot, 1, [scoperta])  # non è coperta
    assert p.trova(scoperta.uid) is scoperta


# ---- Strutture ----------------------------------------------------------------------------------------

def test_fonderia_biotech_un_ingranaggio_a_turno_due_con_ingegnere_coperto_e_ne_contiene_altri_10():
    p = base("Praterie")
    f = struttura(p, 0, 0, "Fonderia BioTech")
    assert p.capacita(0, "ingranaggi") == 15              # 3.11: i 5 di tutti più 10
    inizio_turno(p, 0)
    assert p.giocatori[0].ingranaggi == 1
    ing = crea(p, 0, 0, "Ingegnere")
    copri(p, ing, f)
    inizio_turno(p, 0)
    assert p.giocatori[0].ingranaggi == 3
    inizio_turno(p, 1)
    assert p.giocatori[0].ingranaggi == 3


def test_fonderia_biotech_con_un_ingegnere_non_coperto_da_lei_ne_ottiene_uno():
    p = base("Praterie")
    struttura(p, 0, 0, "Fonderia BioTech")
    altra = struttura(p, 0, 0, "Granaio")
    ing = crea(p, 0, 0, "Ingegnere")
    copri(p, ing, altra)
    inizio_turno(p, 0)
    assert p.giocatori[0].ingranaggi == 1


def test_raffinamento_biotech_contiene_altri_20_e_da_un_counter_a_robot_coperto_da_due_turni_per_3_ingranaggi():
    p = base("Praterie")
    r = struttura(p, 0, 0, "Raffinamento BioTech")
    assert p.capacita(0, "ingranaggi") == 25              # 3.11: i 5 di tutti più 20
    robot = crea(p, 0, 0, "Serie R.Z. Modello d'assalto base")
    copri(p, robot, r)
    p.giocatori[0].ingranaggi = 5
    robot.dati["turni_coperta"] = 1
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, r, "counter", scelte=robot)
    robot.dati["turni_coperta"] = 2
    abilita.usa_attivata(p, 0, r, "counter", scelte=robot)
    risolvi_cima(p)
    assert (robot.attacco_perm, robot.vita_perm) == (1, 1) and p.giocatori[0].ingranaggi == 2


def test_raffinamento_biotech_non_vale_per_una_creatura_che_non_e_robot_o_bioguerriero():
    p = base("Praterie")
    r = struttura(p, 0, 0, "Raffinamento BioTech")
    mai = crea(p, 0, 0, "Maiale")
    copri(p, mai, r)
    mai.dati["turni_coperta"] = 3
    p.giocatori[0].ingranaggi = 5
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, r, "counter", scelte=mai)


# ---- Creature ---------------------------------------------------------------------------------------

def test_creature_senza_abilita_dello_starter_meccanico_hanno_solo_statistiche():
    p = base()
    rz = crea(p, 0, 0, "Serie R.Z. Modello d'assalto base")
    vol = crea(p, 0, 0, "Volontario Esperimento BioLib")
    sz = crea(p, 0, 0, "Serie S.Z. Modello di supporto tecnico")
    assert (attacco(rz), vita_massima(rz)) == (2, 1)
    assert (attacco(vol), vita_massima(vol)) == (1, 2)
    assert "Ingegnere" in sz.carta.sottotipi


def test_imperfect_machine_upgrade_paga_3_ingranaggi_e_conserva_counter_e_danni():
    p = base()
    m = crea(p, 0, 0, "G.R. Imperfect Machine")
    m.counter["Scudo"] = 1
    m.danno = 0
    p.giocatori[0].ingranaggi = 4
    abilita.usa_attivata(p, 0, m, "upgrade")
    risolvi_cima(p)
    assert m.carta.nome == "G.R. Evolving Machine 0.1" and p.giocatori[0].ingranaggi == 1
    assert m.counter.get("Scudo") == 1


def test_imperfect_machine_senza_ingranaggi_non_fa_upgrade():
    p = base()
    m = crea(p, 0, 0, "G.R. Imperfect Machine")
    p.giocatori[0].ingranaggi = 2
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, m, "upgrade")


def test_ingegnere_upgrade_solo_se_coperto_da_una_struttura_meccanico_paga_5():
    p = base("Praterie")
    ing = crea(p, 0, 0, "Ingegnere")
    p.giocatori[0].ingranaggi = 5
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, ing, "upgrade")              # scoperto
    copri(p, ing, struttura(p, 0, 0, "Granaio"))                  # Granaio non è Meccanico
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, ing, "upgrade")
    ing2 = crea(p, 0, 1, "Ingegnere")
    copri(p, ing2, struttura(p, 0, 1, "Fonderia BioTech"))
    abilita.usa_attivata(p, 0, ing2, "upgrade")
    risolvi_cima(p)
    assert ing2.carta.nome == "Ingegnere Mk II" and p.giocatori[0].ingranaggi == 0


def test_serie_sz_non_ha_upgrade():
    p = base()
    sz = crea(p, 0, 0, "Serie S.Z. Modello di supporto tecnico")
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, sz, "upgrade")


def test_vc34_scambia_attacco_e_vita_massima_contro_una_creatura_mai_incontrata_fino_a_fine_combattimento():
    p = base()
    vc = crea(p, 0, 0, "V.C. 34 Il Vagabondo")                    # 2/1
    dif = crea(p, 1, 0, "Muro di carne")                          # 0/4
    p.giocatore_di_turno, p.fase = 0, "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(vc.uid, 0)], {vc.uid: dif})
    assert dif.danno == 1                                         # ha colpito con la sua vita massima (1)
    assert (attacco(vc), vita_massima(vc)) == (2, 1)              # tornati normali a fine combattimento


def test_vc34_non_scambia_contro_una_creatura_gia_incontrata():
    p = base()
    vc = crea(p, 0, 0, "V.C. 34 Il Vagabondo")
    dif = crea(p, 1, 0, "Muro di carne")
    for _ in range(2):
        p.usi_turno.discard((p.turno, "combattimento"))
        p.giocatore_di_turno, p.fase = 0, "combattimento"
        dif.danno = 0
        svolgi_combattimento(p, [DichiarazioneAttacco(vc.uid, 0)], {vc.uid: dif})
    assert dif.danno == 2                                         # il secondo scontro è senza scambio


def test_vc34_attaccato_da_solo_nella_lane_prende_2_2_e_a_fine_del_suo_prossimo_turno_va_al_cimitero_con_rottami():
    p = base()
    vc = crea(p, 0, 0, "V.C. 34 Il Vagabondo")
    att = crea(p, 1, 0, "Maiale")
    p.giocatore_di_turno, p.fase = 1, "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 0)], {att.uid: vc})
    assert (attacco(vc), vita_massima(vc)) == (4, 3)
    fine_turno(p, 1)
    assert p.trova(vc.uid) is vc
    fine_turno(p, 0)
    assert p.trova(vc.uid) is None
    rott = [c for c in p.giocatori[0].lane[0].creature if c.carta.nome == "Rottami"]
    assert len(rott) == 1 and rott[0].token


def test_vc34_non_scatta_se_non_e_l_unica_creatura_scoperta_della_lane():
    p = base()
    vc = crea(p, 0, 0, "V.C. 34 Il Vagabondo")
    crea(p, 0, 0, "Maiale")
    att = crea(p, 1, 0, "Maiale")
    p.giocatore_di_turno, p.fase = 1, "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 0)], {att.uid: vc})
    assert (attacco(vc), vita_massima(vc)) == (2, 1)


# ---- Magie ------------------------------------------------------------------------------------------

def test_olio_per_guarnizioni_ripara_una_struttura_difensiva():
    p = base()
    s = struttura(p, 0, 0, "Sede del seme")
    s.colpi = 1
    p.scegli = lambda p, g, tema, opzioni: opzioni[0]
    gioca(p, 0, "Olio per guarnizioni", bersagli=[s])
    risolvi_cima(p)
    assert s.colpi == 0


def test_olio_per_guarnizioni_da_a_un_robot_piu_uno_piu_uno_e_doppio_colpo_fino_a_fine_turno():
    p = base()
    r = crea(p, 0, 0, "Serie R.Z. Modello d'assalto base")
    gioca(p, 0, "Olio per guarnizioni", bersagli=[r])
    risolvi_cima(p)
    assert (attacco(r), vita_massima(r)) == (3, 2) and keyword.ha_keyword(r, "Doppio colpo")
    fine_turno(p, 0)
    assert (attacco(r), vita_massima(r)) == (2, 1) and not keyword.ha_keyword(r, "Doppio colpo")


def test_olio_per_guarnizioni_su_un_non_robot_non_ha_effetto():
    p = base()
    m = crea(p, 0, 0, "Maiale")
    gioca(p, 0, "Olio per guarnizioni", bersagli=[m])
    risolvi_cima(p)
    assert attacco(m) == m.carta.attacco


def test_kit_di_disassemblaggio_distrugge_robot_con_vita_attuale_sotto_2_e_crea_rottami():
    p = base()
    r = crea(p, 1, 0, "Serie R.Z. Modello d'assalto base")        # vita 1
    gioca(p, 0, "Kit di disassemblaggio", bersagli=[r])
    risolvi_cima(p)
    assert p.trova(r.uid) is None
    assert any(c.carta.nome == "Rottami" for c in p.creature(0))
    # 6.11: una Magia oggetto non resta nel Reliquiario, va al cimitero dopo l'effetto
    assert p.giocatori[0].reliquiario == [] and p.giocatori[0].cimitero == [CARTE["Kit di disassemblaggio"]]


def test_kit_di_disassemblaggio_non_distrugge_robot_con_vita_attuale_2_o_piu_o_non_robot():
    p = base()
    sano = crea(p, 1, 0, "G.R. Imperfect Machine")
    sano.danno = 0
    sano.vita_perm = 1                                            # vita attuale 2
    gioca(p, 0, "Kit di disassemblaggio", bersagli=[sano])
    risolvi_cima(p)
    assert p.trova(sano.uid) is sano
    non_robot = crea(p, 1, 1, "Maiale")
    gioca(p, 0, "Kit di disassemblaggio", bersagli=[non_robot])
    risolvi_cima(p)
    assert p.trova(non_robot.uid) is non_robot


def test_kit_di_disassemblaggio_con_scudo_non_distrugge():
    p = base()
    r = crea(p, 1, 0, "Serie R.Z. Modello d'assalto base")
    r.counter["Scudo"] = 1
    gioca(p, 0, "Kit di disassemblaggio", bersagli=[r])
    risolvi_cima(p)
    assert p.trova(r.uid) is r and "Scudo" not in r.counter


def test_kit_di_disassemblaggio_un_colpo_a_una_struttura_e_rottami():
    p = base()
    s = struttura(p, 1, 0, "Granaio")
    gioca(p, 0, "Kit di disassemblaggio", bersagli=[s])
    risolvi_cima(p)
    assert s.colpi == 1
    assert any(c.carta.nome == "Rottami" for c in p.creature(0))


def test_mina_a_elettroni_zap_danno_1_sospende_per_2_turni_e_annulla_l_attacco():
    p = base()
    trappola_avversaria(p, "Mina a elettroni Zap", 0)
    att = crea(p, 0, 0, "Paladino di Combrance")
    att.counter.pop("Scudo", None)
    p.fase = "combattimento"
    vita = p.giocatori[1].vita
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 0)], {})
    assert att.danno == 1 and "Sospesa" in att.stati and att.counter.get("Sospensione") == 2
    assert p.giocatori[1].vita == vita
    assert CARTE["Mina a elettroni Zap"] in p.giocatori[1].cimitero


def test_mina_a_elettroni_zap_sospende_anche_se_lo_scudo_previene_il_danno():
    p = base()
    trappola_avversaria(p, "Mina a elettroni Zap", 0)
    att = crea(p, 0, 0, "Paladino di Combrance")                  # entra con Scudo
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 0)], {})
    assert att.danno == 0 and "Sospesa" in att.stati


def test_mina_a_elettroni_zap_non_scatta_per_sorpassare_ne_per_altre_lane():
    p = base()
    t = trappola_avversaria(p, "Mina a elettroni Zap", 0)
    att = crea(p, 0, 1, "Maiale")
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 1)], {})
    assert "Sospesa" not in att.stati and t in p.giocatori[1].lane[0].trappole
    p.usi_turno.discard((p.turno, "combattimento"))
    sor = crea(p, 0, 0, "Maiale")
    sor.keyword.add("Sorpassare")
    svolgi_combattimento(p, [DichiarazioneAttacco(sor.uid, 0)], {})
    assert "Sospesa" not in sor.stati and t in p.giocatori[1].lane[0].trappole


def test_lo_starter_meccanico_completo_passa_la_verifica_del_mazzo():
    import json
    import paesaggio.esperimenti.mazzi                       # carica gli effetti di tutte le carte: il mazzo ne usa anche di altri elementi
    from paesaggio.carte.registro import verifica_mazzo
    carte = json.load(open("paesaggio/esperimenti/starter.json"))["Meccanico"]["carte"]
    assert sum(carte.values()) == 30
    verifica_mazzo(list(carte), CARTE)
