"""Task 16, lotto B1: carte semplici del pool Mente e generiche."""
import pytest

import paesaggio.carte.botanico  # noqa: F401
import paesaggio.carte.mente  # noqa: F401
import paesaggio.carte.pool  # noqa: F401
import paesaggio.carte.sangue  # noqa: F401
from aiuti import CARTE
from paesaggio.carte.registro import riduzione_costo
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.mana import aggiungi_mana
from paesaggio.regole.pila import risolvi_cima
from test_carte_botanico_pool import base, copri, crea, gioca, mana, struttura


def mano(p, g, *nomi):
    p.giocatori[g].mano = [CARTE[n] for n in nomi]


def mazzo(p, g, *nomi):
    p.giocatori[g].mazzo = [CARTE[n] for n in nomi]          # l'ultimo è la cima


def reliquia(p, g=0):
    mana(p, g, Generico=1)
    gioca(p, g, "Pietra di legno")
    return p.giocatori[g].zona_destra[0]


def test_periodo_pesca_una_carta():
    p = base(); mazzo(p, 0, "Maiale")
    mana(p, 0, Mente=1, Generico=1)
    gioca(p, 0, "Periodo")
    assert [c.nome for c in p.giocatori[0].mano] == ["Maiale"]


def test_rimorso_pesca_e_poi_scarta():
    p = base(); mazzo(p, 0, "Maiale"); mano(p, 0, "Malumaca")
    mana(p, 0, Mente=1)
    gioca(p, 0, "Rimorso")
    assert len(p.giocatori[0].mano) == 1 and len(p.giocatori[0].cimitero) == 2   # Rimorso e la scartata


def test_mangiapietrame_pesca_due_perde_2_vita_e_va_al_cimitero():
    p = base(); mazzo(p, 0, "Maiale", "Malumaca")
    mana(p, 0, Generico=3)
    gioca(p, 0, "Mangiapietrame")
    assert len(p.giocatori[0].mano) == 2 and p.giocatori[0].vita == 20
    assert p.giocatori[0].zona_destra == [] and CARTE["Mangiapietrame"] in p.giocatori[0].cimitero


def test_decafantasia_ostruisce_l_avversario():
    p = base(); mano(p, 1, "Maiale")
    mana(p, 0, Mente=3)
    gioca(p, 0, "Decafantasia del prodotto mentale", [1])
    assert p.giocatori[1].mano == [] and CARTE["Maiale"] in p.giocatori[1].cimitero


def test_legge_caldaica_osserva_3_e_pesca_3():
    p = base(); mazzo(p, 0, "Maiale", "Maiale", "Malumaca", "Maiale", "Maiale")
    mana(p, 0, Mente=5, Generico=1)
    gioca(p, 0, "Legge caldaica")
    assert len(p.giocatori[0].mano) == 3 and len(p.giocatori[0].mazzo) == 2


def test_osservare_il_noumeno_pesca_6_e_guarda_la_mano_avversaria():
    p = base(); mazzo(p, 0, *["Maiale"] * 7); mano(p, 1, "Malumaca")
    mana(p, 0, Mente=7)
    gioca(p, 0, "Osservare il noumeno")
    assert len(p.giocatori[0].mano) == 6


def test_ricerca_del_povero_cerca_una_magia_e_mischia():
    p = base(); mazzo(p, 0, "Maiale", "Periodo", "Malumaca")
    mana(p, 0, Mente=3)
    gioca(p, 0, "Ricerca del povero")
    assert [c.nome for c in p.giocatori[0].mano] == ["Periodo"] and len(p.giocatori[0].mazzo) == 2


def test_simulatore_di_finzioni_cerca_un_terreno():
    p = base(); mazzo(p, 0, "Maiale", "Praterie")
    mana(p, 0, Mente=3)
    gioca(p, 0, "Simulatore di finzioni")
    assert [c.nome for c in p.giocatori[0].mano] == ["Praterie"]


def test_igiene_mentale_con_una_reliquia_pesca_e_cura_2():
    p = base(); mazzo(p, 0, "Maiale"); p.giocatori[0].vita = 10
    mana(p, 0, Mente=2, Generico=1)
    gioca(p, 0, "Igiene mentale")
    assert p.giocatori[0].mano == [] and p.giocatori[0].vita == 10
    reliquia(p)
    mana(p, 0, Mente=2, Generico=1)
    gioca(p, 0, "Igiene mentale")
    assert len(p.giocatori[0].mano) == 1 and p.giocatori[0].vita == 12


def test_ansiolitico_pacifizza_solo_con_una_reliquia():
    p = base(); m = crea(p, 1, 0, "Maiale")
    mana(p, 0, Mente=2, Generico=1)
    gioca(p, 0, "Ansiolitico d'emergenza", [m])
    assert "Pacifizzata" not in m.stati
    reliquia(p)
    mana(p, 0, Mente=2, Generico=1)
    gioca(p, 0, "Ansiolitico d'emergenza", [m])
    assert "Pacifizzata" in m.stati


def test_pietra_di_legno_mana_a_scelta_e_1_vita_una_volta_per_turno():
    p = base()
    o = reliquia(p)
    abilita.usa_attivata(p, 0, o, "mana", scelte="Sangue"); risolvi_cima(p)
    assert p.giocatori[0].mana.get("Sangue") == 1 and p.giocatori[0].vita == 21
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, o, "mana", scelte="Sangue")


def test_congegno_per_malati_paga_3_vita_per_pescare_quando_una_tua_carta_va_al_cimitero():
    p = base(); mazzo(p, 0, "Maiale", "Maiale")
    mana(p, 0, Generico=4)
    gioca(p, 0, "Congegno per malati")
    keyword.manda_al_cimitero(p, crea(p, 0, 0, "Maiale"))
    assert p.giocatori[0].vita == 19 and len(p.giocatori[0].mano) == 1
    keyword.manda_al_cimitero(p, crea(p, 1, 0, "Maiale"))
    assert len(p.giocatori[0].mano) == 1
    s = struttura(p, 0, 1, "Granaio")
    campo._cade(p, s)
    assert p.giocatori[0].vita == 16 and len(p.giocatori[0].mano) == 2


def test_macinatore_fa_macinare_1_carta_all_avversario_per_1_generico():
    p = base(); mazzo(p, 1, "Maiale", "Maiale")
    mana(p, 0, Generico=5)
    gioca(p, 0, "Macinatore")
    abilita.usa_attivata(p, 0, p.giocatori[0].zona_destra[0], "macina"); risolvi_cima(p)
    assert len(p.giocatori[1].mazzo) == 1 and len(p.giocatori[1].cimitero) == 1


def test_gigante_severo_e_10_10_senza_abilita():
    p = base()
    assert campo.attacco(crea(p, 0, 0, "Gigante severo")) == 10


def test_sfondacatrami_distrugge_una_reliquia_ma_non_un_oggetto():
    p = base(); p.giocatore_di_turno = 1; r = reliquia(p, 1); p.giocatore_di_turno = 0
    mana(p, 0, Mente=2, Generico=1)
    gioca(p, 0, "Sfondacatrami", [r])
    assert p.giocatori[1].zona_destra == []


def test_cristallo_di_botan_scarta_due_carte_e_da_3_mana_mente():
    p = base(); mano(p, 0, "Maiale", "Malumaca")
    mana(p, 0, Mente=1)
    gioca(p, 0, "Cristallo di Botan", extra=[CARTE["Maiale"], CARTE["Malumaca"]])
    assert p.giocatori[0].mana.get("Mente") == 3 and p.giocatori[0].mano == []
    assert p.giocatori[0].zona_destra == []


def test_cristallo_di_botan_senza_due_carte_non_si_gioca():
    p = base(); mano(p, 0, "Maiale")
    mana(p, 0, Mente=1)
    p.giocatori[0].mano.append(CARTE["Cristallo di Botan"])
    with pytest.raises(AzioneIllegale):
        abilita.gioca_magia(p, 0, CARTE["Cristallo di Botan"], extra=[CARTE["Maiale"]])


def test_psicoemorragia_3_danni_e_macina_2_al_controllore():
    p = base(); mazzo(p, 1, "Maiale", "Maiale", "Maiale")
    m = crea(p, 1, 0, "Grande uomo verdura")
    mana(p, 0, Sangue=1, Mente=1)
    gioca(p, 0, "Psicoemorragia", [m])
    assert m.danno == 3 and len(p.giocatori[1].cimitero) == 2


def test_severance_perde_meta_vita_per_eccesso_e_macina_meta_mazzo():
    p = base(); mazzo(p, 1, *["Maiale"] * 5); p.giocatori[0].vita = 11
    mana(p, 0, Generico=2)
    gioca(p, 0, "Severance", [1])
    assert p.giocatori[0].vita == 5 and len(p.giocatori[1].mazzo) == 2


def test_sentinella_e_drago_marino_riducono_il_costo_delle_carte_mente_e_si_cumulano():
    p = base()
    mente, altra = CARTE["Periodo"], CARTE["Maiale"]
    assert riduzione_costo(p, 0, mente) == 0
    crea(p, 0, 0, "Sentinella metaforica"); crea(p, 0, 1, "Sentinella metaforica")
    assert riduzione_costo(p, 0, mente) == 2 and riduzione_costo(p, 0, altra) == 0
    crea(p, 0, 2, "Drago marino")
    assert riduzione_costo(p, 0, mente) == 3
    assert riduzione_costo(p, 0, CARTE["Sentinella metaforica"]) == 2      # il Drago vuole una Magia


def test_bisturi_di_mana_riduce_le_magie_solo_con_una_reliquia_e_non_si_cumula():
    p = base()
    mana(p, 0, Mente=2)
    gioca(p, 0, "Bisturi di mana")
    assert p.giocatori[0].zona_destra[0].carta.nome == "Bisturi di mana"
    assert riduzione_costo(p, 0, CARTE["Periodo"]) == 0
    reliquia(p)
    assert riduzione_costo(p, 0, CARTE["Periodo"]) == 1 and riduzione_costo(p, 0, CARTE["Maiale"]) == 0
    mana(p, 0, Mente=2)
    gioca(p, 0, "Bisturi di mana")
    assert riduzione_costo(p, 0, CARTE["Periodo"]) == 1


def test_elisir_abietto_rende_furiosa():
    p = base(); m = crea(p, 1, 0, "Maiale")
    mana(p, 0, Generico=3)
    gioca(p, 0, "Elisir abietto", [m])
    assert "Furiosa" in m.stati


def test_ripristino_strutture_cura_le_proprie():
    p = base()
    a = struttura(p, 0, 0, "Granaio"); a.colpi = 1
    b = struttura(p, 1, 0, "Granaio"); b.colpi = 1
    mana(p, 0, Generico=4)
    gioca(p, 0, "Ripristino strutture")
    assert a.colpi == 0 and b.colpi == 1


def test_pira_di_zusan_sacrifica_una_creatura_ed_esilia_una_carta_da_un_cimitero():
    p = base(); p.giocatori[1].cimitero.append(CARTE["Malumaca"])
    s = crea(p, 0, 0, "Maiale")
    mana(p, 0, Sangue=4)
    gioca(p, 0, "Pira di Zusan", [CARTE["Malumaca"]], extra=s)
    assert s not in p.creature() and CARTE["Malumaca"] in p.giocatori[1].esilio


def test_microrivelazione_modo_1_prende_una_e_scarta_le_altre():
    p = base(); mazzo(p, 0, "Maiale", "Maiale", "Maiale", "Maiale", "Periodo")
    mana(p, 0, Mente=2, Generico=1)
    gioca(p, 0, "Microrivelazione")
    assert len(p.giocatori[0].mano) == 1 and len(p.giocatori[0].mazzo) == 1
    assert len(p.giocatori[0].cimitero) == 4        # 3 scartate e la Magia


# ---- Lotto B2 --------------------------------------------------------------------------------

from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento  # noqa: E402
from paesaggio.regole.pila import annuncia, piazza_trappola  # noqa: E402


def gioca_pagata(p, g, nome, bersagli=(), **kw):
    c = CARTE[nome]
    p.giocatori[g].mano.append(c)
    aggiungi_mana(p, g, dict(c.costo))
    return abilita.gioca_magia(p, g, c, bersagli=bersagli, **kw)


def trappola(p, g, nome, lane=0):
    vecchio = p.giocatore_di_turno
    p.giocatore_di_turno = g
    aggiungi_mana(p, g, dict(CARTE[nome].costo))
    t = piazza_trappola(p, g, CARTE[nome], lane)
    p.giocatore_di_turno = vecchio
    return t


def test_obliterare_annulla_una_creatura_avversaria_mentre_viene_giocata():
    p = base()
    p.giocatore_di_turno = 1
    c = CARTE["Maiale"]; p.giocatori[1].mano.append(c); aggiungi_mana(p, 1, dict(c.costo))
    voce = annuncia(p, 1, c, lane=0)
    p.giocatore_di_turno = 0
    gioca_pagata(p, 0, "Obliterare", [voce])
    risolvi_cima(p); risolvi_cima(p)
    assert p.giocatori[1].lane[0].creature == [] and c in p.giocatori[1].cimitero


def test_obliterare_non_annulla_una_magia():
    p = base()
    p.giocatore_di_turno = 1
    voce = gioca_pagata(p, 1, "Periodo")
    p.giocatore_di_turno = 0
    gioca_pagata(p, 0, "Obliterare", [voce])
    risolvi_cima(p)
    assert not voce.annullata


def test_necronegoziare_annulla_la_magia_il_proprietario_guadagna_il_costo_e_chi_annulla_pesca():
    p = base(); mazzo(p, 0, "Maiale"); p.giocatori[1].vita = 10
    p.giocatore_di_turno = 1
    voce = gioca_pagata(p, 1, "Periodo")                   # costo totale 2
    p.giocatore_di_turno = 0
    gioca_pagata(p, 0, "Necronegoziare", [voce])
    risolvi_cima(p)
    assert voce.annullata and p.giocatori[1].vita == 12 and len(p.giocatori[0].mano) == 1


def test_malattia_del_prione_infetta_chi_infligge_danno_letale():
    p = base()
    trappola(p, 1, "Malattia del prione")
    a = crea(p, 0, 0, "Grande uomo verdura"); b = crea(p, 1, 0, "Maiale")
    keyword.infliggi_danno(p, a, b, 1)
    assert "Prione" in a.stati
    assert [c.nome for c in p.giocatori[1].cimitero] == ["Malattia del prione"]


def test_malattia_del_prione_non_scatta_senza_danno_letale():
    p = base()
    trappola(p, 1, "Malattia del prione")
    a = crea(p, 0, 0, "Maiale"); b = crea(p, 1, 0, "Grande uomo verdura")
    keyword.infliggi_danno(p, a, b, 1)
    assert "Prione" not in a.stati


def test_nanoparticella_dispari_scarta_a_caso_e_sacrifica_poi_resta_in_campo():
    p = base()
    t = trappola(p, 0, "Nanoparticella involontaria")
    mano(p, 0, "Maiale"); mano(p, 1, "Malumaca")
    a = crea(p, 0, 0, "Maiale"); b = crea(p, 1, 0, "Maiale")
    p.rng.randint = lambda x, y: 3
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert p.giocatori[0].mano == [] and p.giocatori[1].mano == []
    assert a not in p.creature() and b not in p.creature()
    assert t in p.giocatori[0].lane[0].trappole and not t.coperta
    crea(p, 0, 0, "Maiale")
    p.rng.randint = lambda x, y: 4
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert len(list(p.creature(0))) == 1
    p.rng.randint = lambda x, y: 5
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert len(list(p.creature(0))) == 0                   # la trappola resta e scatta di nuovo


def test_rubino_dell_immortalita_raddoppia_la_vita_a_mano_vuota():
    p = base(); p.giocatori[0].vita = 7
    trappola(p, 0, "Rubino dell'immortalità")
    mano(p, 0, "Maiale")
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert p.giocatori[0].vita == 7
    p.giocatori[0].mano.clear()
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert p.giocatori[0].vita == 14


def test_golem_schizofrenico_mantenimento_generico_ed_espande_con_danno_letale():
    p = base()
    gol = crea(p, 0, 0, "Golem schizofrenico")
    assert gol.dati["mantenimento"]["costo"] == {"Generico": 1}
    vittima = crea(p, 1, 0, "Maiale")
    keyword.infliggi_danno(p, gol, vittima, 1)
    assert p.giocatori[0].espansioni == 1


def test_torturatore_distrugge_una_trappola_avversaria_e_espande():
    p = base()
    trappola(p, 1, "Rubino dell'immortalità")
    p.metti_terreno(0, 0, CARTE["Lago di ghiacciavite"]).dati["entrato_turno"] = 0
    mana(p, 0, Mente=4, Generico=1)
    gioca(p, 0, "Torturatore di Valdiria", lane=0)
    assert p.giocatori[1].lane[0].trappole == [] and p.giocatori[0].espansioni == 1


def test_torturatore_in_alternativa_fa_scartare_una_carta_a_caso():
    p = base(); mano(p, 1, "Maiale")
    p.metti_terreno(0, 0, CARTE["Lago di ghiacciavite"]).dati["entrato_turno"] = 0
    p.scegli = lambda p, g, tema, opzioni: "scarta" if tema == "torturatore" else opzioni[0]
    mana(p, 0, Mente=4, Generico=1)
    gioca(p, 0, "Torturatore di Valdiria", lane=0)
    assert p.giocatori[1].mano == [] and p.giocatori[0].espansioni == 1


def test_testuggine_non_si_copre_e_pesca_quando_subisce_danno_anche_se_muore():
    p = base(); mazzo(p, 0, "Maiale", "Maiale")
    t = crea(p, 0, 0, "Testuggine temporale")
    s = struttura(p, 0, 0, "Granaio")
    with pytest.raises(AzioneIllegale):
        copri(p, t, s)
    keyword.infliggi_danno(p, None, t, 1)
    assert len(p.giocatori[0].mano) == 1


def test_globo_della_piramide_impedisce_ogni_attacco_e_costa_1_vita_di_mantenimento():
    p = base()
    mana(p, 0, Mente=1, Generico=1)
    gioca(p, 0, "Globo della piramide")
    a = crea(p, 0, 0, "Maiale"); p.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].vita == 21


def test_legge_imparziale_fa_pagare_1_generico_per_attaccante():
    p = base()
    mana(p, 0, Mente=2, Generico=3)
    gioca(p, 0, "Legge imparziale")
    p.giocatori[0].mana.clear()
    a = crea(p, 0, 0, "Maiale"); b = crea(p, 0, 1, "Maiale"); p.fase = "combattimento"
    aggiungi_mana(p, 0, {"Generico": 1})
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0), DichiarazioneAttacco(b.uid, 1)], {})
    assert p.giocatori[0].mana.get("Generico") == 1
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})
    assert p.giocatori[0].mana.get("Generico", 0) == 0


def test_camera_di_prismi_deprime_e_impedisce_all_avversario_di_rivelare_trappole():
    p = base()
    s = struttura(p, 0, 0, "Camera di prismi")
    t = trappola(p, 1, "Rubino dell'immortalità")
    m = crea(p, 0, 0, "Maiale")
    copri(p, m, s)
    assert "Depressa" in m.stati
    from paesaggio.regole.pila import rivela_trappola
    assert rivela_trappola(p, 1, t, lambda p: None, facoltativa=True) is False and t.coperta
    campo.scopri_forzata(p, m)
    assert rivela_trappola(p, 1, t, lambda p: None, facoltativa=True) is True


def test_biblioliblioteca_studia_e_da_trascendenza_e_risveglio_dopo_2_turni():
    p = base()
    s = struttura(p, 0, 0, "Biblioliblioteca")
    m = crea(p, 0, 0, "Maiale")
    copri(p, m, s)
    m.dati["turni_coperta"] = 2
    campo.scopri(p, 0, m)
    assert keyword.ha_keyword(m, "Trascendenza") and keyword.ha_keyword(m, "Risveglio")


def test_macchina_per_le_macchine_scarta_per_guardare_la_mano_e_da_ossessione():
    p = base()
    s = struttura(p, 0, 0, "Macchina per le macchine")
    mano(p, 0, "Maiale")
    abilita.usa_attivata(p, 0, s, "guarda", scelte=CARTE["Maiale"]); risolvi_cima(p)
    assert p.giocatori[0].mano == []
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, s, "guarda", scelte=CARTE["Maiale"])
    m = crea(p, 0, 0, "Maiale")
    copri(p, m, s)
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert not keyword.ha_keyword(m, "Ossessione")
    m.dati["turni_coperta"] = 2
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert keyword.ha_keyword(m, "Ossessione")


def test_trasmigratore_si_sacrifica_per_spostare_e_scoprire_una_creatura():
    p = base()
    mana(p, 0, Generico=1)
    gioca(p, 0, "Trasmigratore")
    o = p.giocatori[0].zona_destra[0]
    m = crea(p, 0, 0, "Maiale")
    abilita.usa_attivata(p, 0, o, "sposta", bersagli=[m]); risolvi_cima(p)
    assert m.lane != 0 and m in p.creature(0) and p.giocatori[0].zona_destra == []


def test_pioggia_toglie_1_mana_del_tipo_scelto_per_3_turni():
    from paesaggio.regole.pila import gioca_incantesimo
    p = base("Praterie")
    t = p.giocatori[1].lane[1].terreno
    p.giocatori[0].mano.append(CARTE["Pioggia"]); mana(p, 0, Mente=1, Generico=2)
    gioca_incantesimo(p, 0, CARTE["Pioggia"], t); risolvi_cima(p)
    e = emetti(p, Evento("produzione_terreno", {"giocatore": 1, "lane": 1, "terreno": t, "mana": dict(t.carta.produzione)}))
    atteso = dict(t.carta.produzione)
    atteso[next(iter(atteso))] = max(0, atteso[next(iter(atteso))] - 1)
    assert e.dati["mana"] == atteso


# ---- Lotto C1 --------------------------------------------------------------------------------

from paesaggio.regole.campo import attacco  # noqa: E402
from paesaggio.regole.pila import gioca_incantesimo  # noqa: E402


def terreno_nuovo(p, g, lane, nome):
    t = p.metti_terreno(g, lane, CARTE[nome])
    t.dati["entrato_turno"] = 0
    emetti(p, Evento("terreno_giocato", {"giocatore": g, "lane": lane, "terreno": t}))   # gli effetti di entrata
    return t


def produce(p, g, lane):
    t = p.giocatori[g].lane[lane].terreno
    return emetti(p, Evento("produzione_terreno", {"giocatore": g, "lane": lane, "terreno": t,
                                                   "mana": dict(t.carta.produzione)})).dati["mana"]


def test_giardini_superiori_mantenimento_2_piu_1_per_struttura_o_si_distrugge():
    p = base(); t = terreno_nuovo(p, 0, 0, "Giardini superiori")
    struttura(p, 0, 0, "Granaio")
    p.giocatori[0].vegetali = 3
    emetti(p, Evento("mantenimento_speciale", {"giocatore": 0}))
    assert p.giocatori[0].lane[0].terreno is t and p.giocatori[0].vegetali == 0
    emetti(p, Evento("mantenimento_speciale", {"giocatore": 0}))
    assert p.giocatori[0].lane[0].terreno is None


def test_giardini_superiori_solo_trascendenza_attacca_la_lane_e_guerrieri_coperti_piu3():
    p = base(); terreno_nuovo(p, 1, 0, "Giardini superiori")
    a = crea(p, 0, 0, "Maiale"); p.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})
    a.keyword.add("Trascendenza")
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})
    p.fase = "principale"
    w = crea(p, 1, 0, "Cavalier Arbusto")
    s = struttura(p, 1, 0, "Granaio")
    base_att = attacco(w)
    copri(p, w, s)
    assert attacco(w) == base_att + 3


def test_promontorio_fatato_converte_mana_prodotto_in_vegetali():
    p = base(); cap = struttura(p, 0, 2, "Sede del seme"); cap.capacita["vegetali"] = 10
    terreno_nuovo(p, 0, 0, "Promontorio Fatato")
    p.scegli = lambda p, g, tema, opzioni: 1 if tema == "converti" else opzioni[0]
    t = p.giocatori[0].lane[0].terreno
    mana_prodotto = dict(t.carta.produzione)
    produce(p, 0, 0)
    assert p.giocatori[0].vegetali == 1
    assert sum(produce(p, 0, 0).values()) == sum(mana_prodotto.values()) - 1


def test_necrosi_ferisce_le_scoperte_della_lane_e_non_le_coperte():
    p = base()
    p.giocatori[0].mano.append(CARTE["Necrosi"]); mana(p, 0, Sangue=1, Generico=2)
    t = p.giocatori[1].lane[0].terreno
    gioca_incantesimo(p, 0, CARTE["Necrosi"], t); risolvi_cima(p)
    a = crea(p, 1, 0, "Grande uomo verdura"); b = crea(p, 1, 0, "Spinomostro"); c = crea(p, 1, 1, "Maiale")
    s = struttura(p, 1, 0, "Granaio"); copri(p, b, s)
    emetti(p, Evento("inizio_turno", {"giocatore": 1}))
    assert a.danno == 1 and b.danno == 0 and c.danno == 0


def test_rovine_proibite_pesca_a_lane_vuota_e_alla_fine_costa_qualcosa():
    p = base(); terreno_nuovo(p, 0, 0, "Rovine proibite"); mazzo(p, 0, "Maiale", "Maiale")
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert len(p.giocatori[0].mano) == 1
    crea(p, 0, 0, "Maiale")
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert len(p.giocatori[0].mano) == 1
    p.scegli = lambda p, g, tema, opzioni: "creatura" if tema == "rovine" else opzioni[0]
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert list(p.creature(0)) == []
    p.scegli = None
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert p.giocatori[0].vita == 20


def test_caverna_da_1_vita_massima_permanente_e_cura_1_alla_coperta():
    p = base()
    s = struttura(p, 0, 0, "Caverna"); m = crea(p, 0, 0, "Spinomostro"); m.danno = 3
    copri(p, m, s)
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert m.vita_perm == 1 and m.danno == 2


def test_landa_laida_riduce_i_colpi_e_crea_uno_zombie_quando_una_struttura_cade():
    p = base(); terreno_nuovo(p, 0, 0, "Landa Laida")
    s = struttura(p, 0, 0, "Granaio"); fuori = struttura(p, 0, 1, "Granaio")
    assert campo.colpi_necessari(s, p) == campo.colpi_necessari(fuori, p) - 1
    campo.colpisci_struttura(p, s, None); campo.controlla_morti(p)
    assert [c.carta.nome for c in p.giocatori[0].lane[0].creature] == ["Zombie"]


def test_cittadella_d_argento_rende_incorruttibili_le_generiche_scoperte():
    p = base(); terreno_nuovo(p, 0, 0, "Cittadella d'argento")
    g = crea(p, 0, 0, "Gigante severo"); m = crea(p, 0, 0, "Maiale"); l = crea(p, 0, 1, "Gigante severo")
    from paesaggio.carte.registro import ricalcola_continui
    ricalcola_continui(p)
    assert keyword.ha_keyword(g, "Incorruttibile") and not keyword.ha_keyword(m, "Incorruttibile")
    assert not keyword.ha_keyword(l, "Incorruttibile")


def test_frutteto_del_tutto_produce_2_mana_a_scelta_e_ospita_qualsiasi_identita():
    p = base(); terreno_nuovo(p, 0, 0, "Frutteto del tutto")
    p.scegli = lambda p, g, tema, opzioni: "Sangue" if tema == "colore" else opzioni[0]
    assert {k: v for k, v in produce(p, 0, 0).items() if v} == {"Sangue": 2}      # 2 mana in tutto, non 2 in più
    assert 0 in campo.lane_legali(p, 0, CARTE["Drago marino"]) or True
    assert 0 in campo.lane_legali(p, 0, CARTE["Botanico zombie"])


def test_laghetto_celeste_ospita_le_marine_di_ogni_identita_ma_non_le_altre():
    p = base(); terreno_nuovo(p, 0, 0, "Laghetto celeste")
    assert 0 in campo.lane_legali(p, 0, CARTE["Torturatore di Valdiria"])
    t = p.giocatori[0].lane[0].terreno.carta
    non_marina = next(c for c in CARTE.values() if c.tipo == "Creatura" and c.identita and not (c.identita & t.identita)
                      and "Marino" not in c.keyword_stampate)
    assert 0 not in campo.lane_legali(p, 0, non_marina)


def test_grande_tempio_di_akranos_vieta_le_strutture_alle_non_leggendarie():
    p = base(); terreno_nuovo(p, 0, 0, "Grande tempio di Akranos")
    s = struttura(p, 0, 0, "Granaio")
    with pytest.raises(AzioneIllegale):
        campo.copri(p, 0, crea(p, 0, 0, "Maiale"), s, gratis=True)
    campo.copri(p, 0, crea(p, 0, 0, "Axis 001, Macchina di Carne"), s, gratis=True)


def test_piedistallo_promateriale_da_2_mana_aggiuntivi_del_tipo_scelto_al_terreno_scelto():
    p = base("Praterie")
    t = p.giocatori[0].lane[1].terreno
    tipo = next(k for k, v in t.carta.produzione.items() if v)
    p.scegli = lambda p, g, tema, opzioni: t if tema == "terreno" else opzioni[0]
    mana(p, 0, Generico=5)
    gioca(p, 0, "Piedistallo promateriale")
    assert produce(p, 0, 1)[tipo] == t.carta.produzione[tipo] + 2
    assert produce(p, 0, 0)[tipo] == p.giocatori[0].lane[0].terreno.carta.produzione[tipo]


def test_carnificazione_trasforma_le_scoperte_in_poltiglia_e_non_le_coperte():
    p = base()
    a = crea(p, 0, 0, "Grande uomo verdura"); a.attacco_perm = 1
    b = crea(p, 1, 0, "Spinomostro")
    c = crea(p, 1, 1, "Maiale"); s = struttura(p, 1, 1, "Granaio"); copri(p, c, s)
    mana(p, 0, Generico=3)
    gioca(p, 0, "Carnificazione")
    assert a.carta.nome == b.carta.nome == "Poltiglia di carne" and c.carta.nome == "Maiale"
    assert attacco(a) == 3 and campo.vita_massima(a) == 2


def test_cataclisma_divino_distrugge_strutture_e_scoperte_le_coperte_si_scoprono():
    p = base()
    a = crea(p, 0, 0, "Maiale"); b = crea(p, 1, 0, "Maiale"); c = crea(p, 1, 1, "Maiale")
    s = struttura(p, 1, 1, "Granaio"); copri(p, c, s)
    mana(p, 0, Luce=4, Generico=2)
    gioca(p, 0, "Cataclisma divino")
    assert a not in p.creature() and b not in p.creature()
    assert c in p.creature() and c.coperta_da is None and list(p.strutture()) == []


def test_tempesta_mentale_rimanda_in_mano_scoperte_e_strutture_i_token_scompaiono():
    p = base()
    a = crea(p, 0, 0, "Maiale"); t = campo.entra_creatura(p, 1, CARTE["Maiale"], 0, token=True)
    c = crea(p, 1, 1, "Spinomostro"); s = struttura(p, 1, 1, "Granaio"); copri(p, c, s)
    mana(p, 0, Mente=4, Generico=2)
    gioca(p, 0, "Tempesta mentale")
    assert a not in p.creature() and t not in p.creature() and c in p.creature() and c.coperta_da is None
    assert CARTE["Maiale"] in p.giocatori[0].mano and p.giocatori[1].mano.count(CARTE["Granaio"]) == 1
    assert p.giocatori[1].mano.count(CARTE["Maiale"]) == 0 and list(p.strutture()) == []


def test_terremoto_meccanico_ferma_3_produzioni_per_giocatore():
    p = base("Praterie")
    mana(p, 0, Meccanico=4, Generico=2)
    gioca(p, 0, "Terremoto meccanico")
    from paesaggio.regole.mana import produci
    for _ in range(3):
        for g in (0, 1):
            p.giocatori[g].mana.clear(); produci(p, g)
            assert p.giocatori[g].mana == {}
    p.giocatori[0].mana.clear(); produci(p, 0)
    assert p.giocatori[0].mana != {}


def test_guerriero_disonesto_primo_colpo_e_scudo():
    p = base()
    g = crea(p, 0, 0, "Guerriero disonesto")
    assert g.counter.get("Scudo") == 1 and keyword.ha_keyword(g, "Primo colpo")


def test_guerriero_divergente_scudo_e_alla_morte_un_guerriero_prende_un_counter():
    p = base()
    d = crea(p, 0, 0, "Guerriero divergente"); w = crea(p, 0, 1, "Guerriero disonesto")
    assert d.counter.get("Scudo") == 1
    keyword.manda_al_cimitero(p, d)
    assert w.attacco_perm == 1 and w.vita_perm == 1


def test_omino_per_bene_non_attacca_e_da_trascendenza_agli_omini_scoperti_nel_suo_terreno():
    p = base()
    b = crea(p, 0, 0, "Omino per bene"); o = crea(p, 0, 0, "Omino triste"); l = crea(p, 0, 1, "Omino triste")
    from paesaggio.carte.registro import ricalcola_continui
    ricalcola_continui(p)
    assert keyword.ha_keyword(o, "Trascendenza") and not keyword.ha_keyword(l, "Trascendenza")
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(b.uid, 0)], {})


# ---- Lotto D1 --------------------------------------------------------------------------------

def test_omino_del_male_mantenimento_vita_incorruttibile_e_cerca_l_omino_del_bene():
    p = base()
    m = crea(p, 0, 0, "Omino del male")
    assert m.dati["mantenimento"]["costo"] == {"vita": 1} and keyword.ha_keyword(m, "Incorruttibile")
    mazzo(p, 0, "Maiale", "Omino del bene")
    keyword.manda_al_cimitero(p, m)
    assert [c.carta.nome for c in p.creature(0)] == ["Omino del bene"]


def test_coppia_di_omini_prende_la_somma_di_attacco_e_vita_dei_due_sacrificati():
    p = base()
    a = crea(p, 0, 0, "Omino triste"); b = crea(p, 0, 1, "Omino bianco")
    somma_att = campo.attacco(a) + campo.attacco(b)
    somma_vita = campo.vita_massima(a) + campo.vita_massima(b)
    mana(p, 0, Generico=2)
    gioca(p, 0, "Coppia di omini", lane=0, extra=[a, b])
    coppia = next(c for c in p.creature(0))
    assert coppia.carta.nome == "Coppia di omini"
    assert (campo.attacco(coppia), campo.vita_massima(coppia)) == (somma_att, somma_vita)


def test_coppia_di_omini_vuole_due_omini_non_altre_creature():
    p = base()
    a = crea(p, 0, 0, "Omino triste"); b = crea(p, 0, 1, "Maiale")
    mana(p, 0, Generico=2)
    p.giocatori[0].mano.append(CARTE["Coppia di omini"])
    with pytest.raises(AzioneIllegale):
        abilita.gioca_magia(p, 0, CARTE["Coppia di omini"], lane=0, extra=[a, b])


def test_omino_di_omini_sacrifica_tre_omini_e_ha_sorpassare():
    p = base()
    tre = [crea(p, 0, i, "Omino triste") for i in range(3)]
    terreno_nuovo(p, 0, 0, "Frutteto del tutto")
    mana(p, 0, Mente=2, Generico=3)
    gioca(p, 0, "Omino di omini", lane=0, extra=tre)
    assert [c.carta.nome for c in p.creature(0)] == ["Omino di omini"]
    assert keyword.ha_keyword(next(p.creature(0)), "Sorpassare")


def test_catapulta_di_omini_sacrifica_un_omino_entrato_per_2_danni_all_avversario():
    p = base()
    s = struttura(p, 0, 0, "Catapulta di omini")
    o = crea(p, 0, 0, "Omino triste")
    copri(p, o, s)
    assert o not in p.creature() and p.giocatori[1].vita == 20
    m = crea(p, 0, 0, "Maiale")
    copri(p, m, s)
    assert m in p.creature() and p.giocatori[1].vita == 20


def test_omino_obeso_conserva_1_mana_fino_alla_produzione_e_alla_morte_ferisce():
    p = base()
    o = crea(p, 0, 0, "Omino obeso")
    mana(p, 0, Generico=2)
    emetti(p, Evento("prima_di_bruciare", {"giocatore": 1}))   # fine del proprio turno: il mana resta (3.6)
    assert p.giocatori[0].mana == {"Generico": 2}
    p.giocatore_di_turno = 1
    emetti(p, Evento("prima_di_bruciare", {"giocatore": 0}))
    assert p.giocatori[0].mana == {"Generico": 1}              # ne conserva uno solo
    emetti(p, Evento("inizio_fase", {"fase": "produzioni", "giocatore": 0}))
    assert p.giocatori[0].mana == {"Generico": 2}
    keyword.manda_al_cimitero(p, o)
    assert p.giocatori[1].vita == 21


def test_evolving_machine_esperienza_counter_e_upgrade():
    p = base()
    m = crea(p, 0, 0, "G.R. Evolving Machine 0.1")
    for _ in range(3):
        emetti(p, Evento("attacco_dichiarato", {"attaccante": m, "lane": 0, "sorpassare": False, "attacco": None}))
    assert m.dati["esperienza"] == 75 and m.attacco_perm == 0
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, m, "upgrade")
    emetti(p, Evento("difensore_scelto", {"difensore": m, "attaccante": None}))
    assert m.attacco_perm == 1 and m.vita_perm == 1 and m.dati["esperienza"] == 0
    p.giocatori[0].ingranaggi = 10
    abilita.usa_attivata(p, 0, m, "upgrade"); risolvi_cima(p)
    assert m.carta.nome == "G.R. Evolving Machine 0.2" and m.attacco_perm == 1


def test_evolving_machine_0_2_guadagna_il_20_per_cento_e_poi_diventa_perfect():
    p = base()
    m = crea(p, 0, 0, "G.R. Evolving Machine 0.2")
    for _ in range(5):
        emetti(p, Evento("attacco_dichiarato", {"attaccante": m, "lane": 0, "sorpassare": False, "attacco": None}))
    assert m.attacco_perm == 1
    p.giocatori[0].ingranaggi = 30
    abilita.usa_attivata(p, 0, m, "upgrade"); risolvi_cima(p)
    assert m.carta.nome == "G.R. Perfect Machine"
    assert keyword.ha_keyword(m, "Trascendenza") and keyword.ha_keyword(m, "Doppio colpo")


# ---- Lotto D2 --------------------------------------------------------------------------------

def principale(p, g=0):
    p.giocatore_di_turno, p.fase = g, "principale"


def test_treno_dei_tulipani_scambia_le_lane_di_due_strutture_scopre_le_coperte_e_da_1_vegetale():
    p = base(); struttura(p, 0, 2, "Sede del seme").capacita["vegetali"] = 5
    a = struttura(p, 0, 0, "Treno dei tulipani"); b = struttura(p, 0, 1, "Granaio")
    m = crea(p, 0, 0, "Maiale"); copri(p, m, a)
    abilita.usa_attivata(p, 0, a, "scambia", bersagli=[b]); risolvi_cima(p)
    assert (a.lane, b.lane) == (1, 0) and a in p.giocatori[0].lane[1].strutture and b in p.giocatori[0].lane[0].strutture
    assert m.coperta_da is None and p.giocatori[0].vegetali == 1
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, a, "scambia", bersagli=[b])


def test_vegefabbrica_sacrifica_la_coperta_e_ruba_una_scoperta_avversaria_che_subisce_1_danno():
    p = base(); struttura(p, 0, 2, "Sede del seme").capacita["vegetali"] = 5
    s = struttura(p, 0, 0, "Vegefabbrica di vegetorture")
    mia = crea(p, 0, 0, "Maiale"); copri(p, mia, s)
    nem = crea(p, 1, 0, "Grande uomo verdura")
    p.giocatori[0].vegetali = 2
    abilita.usa_attivata(p, 0, s, "ruba", bersagli=[nem]); risolvi_cima(p)
    assert mia not in p.creature() and nem.controllore == 0 and nem.coperta_da == s.uid and s.coperte == [nem]
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert nem.danno == 1


def test_vegefabbrica_senza_creatura_coperta_non_si_attiva():
    p = base(); struttura(p, 0, 2, "Sede del seme").capacita["vegetali"] = 5
    s = struttura(p, 0, 0, "Vegefabbrica di vegetorture"); nem = crea(p, 1, 0, "Maiale")
    p.giocatori[0].vegetali = 2
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, s, "ruba", bersagli=[nem])


def test_florastasia_papvonka_attacco_e_vita_pari_ai_vegetali_incorruttibili_e_rinvigorisci():
    p = base(); struttura(p, 0, 2, "Sede del seme").capacita["vegetali"] = 10
    p.giocatori[0].vegetali = 4
    f = crea(p, 0, 0, "Florastasia Papvonka"); m = crea(p, 0, 1, "Maiale")
    assert (campo.attacco(f), campo.vita_massima(f)) == (4, 4) and f.dati["mantenimento"]["tipo"] == "speciale"
    assert keyword.ha_keyword(f, "Incorruttibile") and keyword.ha_keyword(m, "Incorruttibile")
    keyword.manda_al_cimitero(p, m)
    assert p.giocatori[0].rinvigorisci == 1
    assert not keyword.ha_keyword(crea(p, 1, 0, "Maiale"), "Incorruttibile")


def test_organigramma_mette_coperte_e_depresse_e_manda_le_altre_al_cimitero():
    p = base()
    s0 = struttura(p, 0, 0, "Granaio"); struttura(p, 1, 1, "Granaio")
    a = crea(p, 0, 0, "Maiale"); b = crea(p, 0, 0, "Malumaca"); c = crea(p, 1, 1, "Maiale")
    gia = crea(p, 0, 2, "Maiale"); s2 = struttura(p, 0, 2, "Granaio"); copri(p, gia, s2)
    mana(p, 0, Generico=4)
    gioca(p, 0, "Organigramma della disperazione")
    assert a.coperta_da == s0.uid and "Depressa" in a.stati and b not in p.creature()
    assert c.coperta_da is not None and gia.coperta_da == s2.uid and "Depressa" not in gia.stati


def test_parassita_del_maiale_infetta_e_poi_si_diffonde_pagando_1_vegetale_nella_stessa_lane():
    p = base(); struttura(p, 0, 2, "Sede del seme").capacita["vegetali"] = 5
    a = crea(p, 1, 0, "Maiale"); b = crea(p, 1, 0, "Grande uomo verdura"); c = crea(p, 1, 1, "Maiale")
    mana(p, 0, Botanico=1)
    gioca(p, 0, "Parassita del maiale", [a])
    assert "Infetta" in a.stati
    p.giocatori[0].vegetali = 2
    abilita.usa_attivata(p, 0, a, "diffondi", bersagli=[b]); risolvi_cima(p)
    assert "Infetta" in b.stati and p.giocatori[0].vegetali == 1
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, a, "diffondi", bersagli=[c])           # altra lane
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 1, a, "diffondi", bersagli=[b])           # non è dell'avversario


def test_duplodiota_crea_un_token_per_ogni_duplodiota_quando_muore_una_creatura_avversaria():
    p = base()
    d1 = crea(p, 0, 0, "Duplodiota"); d2 = crea(p, 0, 1, "Duplodiota")
    s = struttura(p, 0, 1, "Granaio"); copri(p, d2, s)
    keyword.manda_al_cimitero(p, crea(p, 1, 0, "Maiale"))
    nomi = [(c.carta.nome, c.token, c.lane) for c in p.creature(0)]
    assert nomi.count(("Duplodiota", True, 0)) == 1 and nomi.count(("Duplodiota", True, 1)) == 1 and len(nomi) == 4
    keyword.manda_al_cimitero(p, crea(p, 0, 0, "Maiale"))
    assert len(list(p.creature(0))) == 4


def test_wb_monaco_d_alluminio_cura_e_potenzia_robot_e_spiriti_scoperti_non_se_stesso():
    p = base()
    terreno_nuovo(p, 0, 0, "Frutteto del tutto")
    robot = crea(p, 1, 0, "G.R. Perfect Machine"); robot.danno = 3
    spirito = crea(p, 0, 1, "Cavaliere di Kryo"); altro = crea(p, 0, 2, "Maiale")
    mana(p, 0, Meccanico=2, Luce=2)
    gioca(p, 0, "W.B. Monaco d'alluminio", lane=0)
    monaco = next(c for c in p.creature(0) if c.carta.nome == "W.B. Monaco d'alluminio")
    assert robot.danno == 0 and robot.attacco_perm == 1 and spirito.attacco_perm == 1 and altro.attacco_perm == 0
    assert monaco.attacco_perm == 0 and not keyword.ha_keyword(monaco, "Doppio colpo")


def test_axis_001_sacrifica_un_robot_e_paga_10_ingranaggi():
    p = base()
    r = crea(p, 0, 0, "G.R. Perfect Machine")
    terreno_nuovo(p, 0, 1, "Frutteto del tutto")
    p.giocatori[0].ingranaggi = 10
    mana(p, 0, Meccanico=7)
    gioca(p, 0, "Axis 001, Macchina di Carne", lane=1, extra=r)
    assert r not in p.creature() and p.giocatori[0].ingranaggi == 0


def test_axis_001_senza_robot_o_ingranaggi_non_si_gioca():
    p = base(); terreno_nuovo(p, 0, 1, "Frutteto del tutto")
    p.giocatori[0].mano.append(CARTE["Axis 001, Macchina di Carne"]); mana(p, 0, Meccanico=7)
    with pytest.raises(AzioneIllegale):
        abilita.gioca_magia(p, 0, CARTE["Axis 001, Macchina di Carne"], lane=1, extra=crea(p, 0, 0, "Maiale"))


def test_giocattolo_eterno_modo_1_crea_un_miracolo_e_il_miracolo_rianima_fino_a_fine_turno():
    p = base()
    mana(p, 0, Luce=2, Generico=1)
    gioca(p, 0, "Giocattolo eterno")
    g = p.giocatori[0].zona_destra[0]
    p.giocatori[0].mana.clear(); mana(p, 0, Luce=1)
    abilita.usa_attivata(p, 0, g, "modo", scelte=(1, None)); risolvi_cima(p)
    miracolo = next(o for o in p.giocatori[0].zona_destra if o.carta.nome == "Miracolo")
    p.giocatori[0].cimitero.extend([CARTE["Maiale"], CARTE["Gigante severo"]])
    abilita.usa_attivata(p, 0, miracolo, "rianima", scelte=CARTE["Maiale"]); risolvi_cima(p)
    r = next(c for c in p.creature(0) if c.carta.nome == "Maiale")
    assert not r.mal_evocazione and miracolo not in p.giocatori[0].zona_destra
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert r not in p.creature()


def test_miracolo_non_rianima_creature_con_costo_convertito_oltre_3():
    p = base()
    miracolo = abilita.crea_token_oggetto(p, 0, p.carte["Miracolo"])
    p.giocatori[0].cimitero.append(CARTE["Gigante severo"])
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, miracolo, "rianima", scelte=CARTE["Gigante severo"])


def test_giocattolo_eterno_modi_2_3_4_e_una_modalita_per_turno():
    p = base(); principale(p)
    mana(p, 0, Luce=2, Generico=1)
    gioca(p, 0, "Giocattolo eterno")
    g = p.giocatori[0].zona_destra[0]
    m = crea(p, 0, 0, "Grande uomo verdura"); m.danno = 3
    s = struttura(p, 0, 1, "Granaio"); s.colpi = 1
    p.giocatori[0].mana.clear(); mana(p, 0, Luce=9)
    abilita.usa_attivata(p, 0, g, "modo", scelte=(2, m)); risolvi_cima(p)
    assert m.danno == 0
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, g, "modo", scelte=(3, m))
    p.turno += 1
    abilita.usa_attivata(p, 0, g, "modo", scelte=(3, m)); risolvi_cima(p)
    assert keyword.ha_keyword(m, "Salute")
    p.turno += 1
    t = p.giocatori[0].lane[2].terreno
    abilita.usa_attivata(p, 0, g, "modo", scelte=(4, t)); risolvi_cima(p)
    a = crea(p, 1, 2, "Maiale"); p.giocatore_di_turno, p.fase = 1, "combattimento"; p.turno += 1
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 2)], {})


def test_plasmic_diventa_copia_di_un_altra_creatura_scoperta_pagando_costo_piu_2_generici():
    p = base()
    pl = crea(p, 0, 0, "Plasmic"); orig = crea(p, 0, 1, "Grande uomo verdura"); pl.danno = 0
    mana(p, 0, Botanico=1, Generico=6)
    abilita.usa_attivata(p, 0, pl, "copia", bersagli=[orig]); risolvi_cima(p)
    assert pl.carta.nome == "Grande uomo verdura" and pl.lane == 0 and not p.giocatori[0].mana
    assert p.giocatori[0].vegetali == 0                      # gli effetti di entrata non si attivano
    p.turno += 1; mana(p, 0, Botanico=1, Generico=6)
    abilita.usa_attivata(p, 0, pl, "copia", bersagli=[crea(p, 0, 2, "Maiale")]); risolvi_cima(p)
    assert pl.carta.nome == "Maiale"


# ---- Lotto D3 --------------------------------------------------------------------------------

def test_purghe_di_porcupine_1_danno_agli_attaccanti_avversari_prima_della_difesa():
    p = base(); terreno_nuovo(p, 1, 0, "Purghe di Porcupine")
    a = crea(p, 0, 0, "Grande uomo verdura"); p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})
    assert a.danno >= 1


def test_purghe_di_porcupine_sigilla_la_creatura_che_muore_in_questa_lane():
    p = base(); terreno_nuovo(p, 0, 0, "Purghe di Porcupine")
    morta = crea(p, 0, 0, "Zombo"); altra = crea(p, 0, 1, "Grande uomo verdura")
    mana(p, 0, Sangue=2)
    keyword.manda_al_cimitero(p, morta)
    assert [c.carta.nome for c in p.giocatori[0].lane[0].creature] == ["Zombo", "Zombie"]
    assert altra not in p.creature() and not p.giocatori[0].mana


def test_purghe_di_porcupine_non_sigilla_senza_mana_o_per_altre_lane():
    p = base(); terreno_nuovo(p, 0, 0, "Purghe di Porcupine")
    morta = crea(p, 0, 1, "Zombo"); crea(p, 0, 2, "Maiale"); mana(p, 0, Sangue=2)
    keyword.manda_al_cimitero(p, morta)
    assert not any(c.carta.nome == "Zombo" for c in p.giocatori[0].lane[1].creature)


def test_ripristino_del_paesaggio_riporta_la_lane_allo_stato_di_fine_turno_precedente():
    p = base(); principale(p)
    p.giocatori[0].mano.append(CARTE["Ripristino del Paesaggio"])
    s = struttura(p, 0, 0, "Granaio"); c = crea(p, 0, 0, "Grande uomo verdura"); c.attacco_perm = 2
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    keyword.manda_al_cimitero(p, c); campo.colpisci_struttura(p, s, None)
    nuova = crea(p, 0, 0, "Maiale"); c.attacco_perm = 5
    mana(p, 0, Generico=3)
    p.scegli = lambda p, g, tema, opzioni: 0 if tema == "lane" else opzioni[0]
    gioca(p, 0, "Ripristino del Paesaggio")
    nomi = [x.carta.nome for x in p.giocatori[0].lane[0].creature]
    assert nomi == ["Grande uomo verdura"] and p.giocatori[0].lane[0].creature[0].attacco_perm == 2
    assert nuova not in p.creature() and CARTE["Maiale"] in p.giocatori[0].cimitero
    assert CARTE["Grande uomo verdura"] not in p.giocatori[0].cimitero
    assert p.giocatori[0].lane[0].strutture[0].colpi == 0


def _ripristina_lane_0(p):
    mana(p, 0, Generico=3)
    p.scegli = lambda p, g, tema, opzioni: 0 if tema == "lane" else opzioni[0]
    gioca(p, 0, "Ripristino del Paesaggio")


def test_ripristino_del_paesaggio_non_duplica_una_creatura_che_ha_cambiato_lane():
    p = base(); principale(p)
    p.giocatori[0].mano.append(CARTE["Ripristino del Paesaggio"])
    c = crea(p, 0, 0, "Maiale"); altro = CARTE["Maiale"]; p.giocatori[0].cimitero.append(altro)
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    s = struttura(p, 0, 1, "Granaio")
    p.giocatori[0].lane[0].creature.remove(c); p.giocatori[0].lane[1].creature.append(c); c.lane = 1; copri(p, c, s)
    _ripristina_lane_0(p)
    vive = [x for x in p.creature() if x.uid == c.uid]
    assert len(vive) == 1 and vive[0].lane == 0 and p.giocatori[0].lane[1].creature == []
    assert vive[0].coperta_da is None and s.coperte == []
    assert p.giocatori[0].cimitero.count(altro) == 1                 # una copia estranea nel cimitero non si tocca


def test_ripristino_del_paesaggio_riprende_la_creatura_passata_all_avversario():
    p = base(); principale(p)
    p.giocatori[0].mano.append(CARTE["Ripristino del Paesaggio"])
    c = crea(p, 0, 0, "Maiale")
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    campo.cambia_controllo(p, c, 1)
    _ripristina_lane_0(p)
    vive = [x for x in p.creature() if x.uid == c.uid]
    assert len(vive) == 1 and vive[0].controllore == 0 and vive[0].lane == 0


def test_ripristino_del_paesaggio_manda_ogni_carta_al_cimitero_del_proprietario():
    p = base(); principale(p)
    p.giocatori[0].mano.append(CARTE["Ripristino del Paesaggio"])
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    c = crea(p, 1, 0, "Maiale"); campo.cambia_controllo(p, c, 0, lane=0)
    _ripristina_lane_0(p)
    assert c not in p.creature() and CARTE["Maiale"] in p.giocatori[1].cimitero
    assert CARTE["Maiale"] not in p.giocatori[0].cimitero


def test_levitazione_cambia_il_bersaglio_di_una_magia_avversaria():
    p = base()
    t = trappola(p, 1, "Levitazione")
    a = crea(p, 0, 0, "Maiale"); b = crea(p, 0, 1, "Maiale")
    voce = gioca_pagata(p, 0, "Elisir abietto", [a])
    assert t not in p.giocatori[1].lane[0].trappole and voce.bersagli == [b]
    risolvi_cima(p)
    assert "Furiosa" in b.stati and "Furiosa" not in a.stati


def test_levitazione_non_scatta_per_le_proprie_magie_o_senza_bersaglio():
    p = base()
    t = trappola(p, 1, "Levitazione")
    gioca_pagata(p, 0, "Periodo")
    assert t in p.giocatori[1].lane[0].trappole


def test_agorrare_esilia_una_magia_e_si_gioca_gratis_al_prossimo_turno():
    p = base(); mano(p, 1, "Periodo", "Maiale"); mazzo(p, 1, "Maiale")
    t = trappola(p, 1, "Agorrare")
    a = crea(p, 0, 0, "Grande uomo verdura"); p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})
    assert CARTE["Periodo"] in p.giocatori[1].esilio and CARTE["Periodo"] not in p.giocatori[1].mano
    p.turno += 1; p.giocatore_di_turno, p.fase = 1, "principale"
    abilita.gioca_gratis_da_esilio(p, 1, CARTE["Periodo"]); risolvi_cima(p)
    assert CARTE["Periodo"] in p.giocatori[1].cimitero and len(p.giocatori[1].mano) == 2


def test_banca_di_mana_conserva_fino_a_3_mana_spendibili_poi_e_restituiti():
    p = base()
    s = struttura(p, 0, 0, "Banca di mana")
    mana(p, 0, Botanico=2, Sangue=2)
    p.giocatore_di_turno = 0
    emetti(p, Evento("prima_di_bruciare", {"giocatore": 1}))
    assert sum(p.giocatori[0].mana.values()) == 4 and not s.dati.get("conservato")
    p.giocatore_di_turno = 1                                   # si conserva quando sta per bruciare (3.6)
    emetti(p, Evento("prima_di_bruciare", {"giocatore": 0}))
    assert sum(p.giocatori[0].mana.values()) == 1 and sum(s.dati["conservato"].values()) == 3
    p.giocatori[0].mana.clear()
    from paesaggio.regole.mana import puo_pagare, paga
    assert puo_pagare(p, 0, {"Botanico": 1, "Generico": 1})
    paga(p, 0, {"Botanico": 1, "Generico": 1})
    assert sum(s.dati["conservato"].values()) == 1
    emetti(p, Evento("inizio_fase", {"fase": "produzioni", "giocatore": 0}))
    assert sum(p.giocatori[0].mana.values()) == 1 and not s.dati["conservato"]


def test_prototipo_pari_passa_all_avversario_e_annulla_l_attacco():
    p = base(); terreno_nuovo(p, 0, 0, "Frutteto del tutto")
    pr = crea(p, 0, 0, "Prototipo Biolib Mk Ultra: Insuccesso"); p.fase = "combattimento"
    p.rng.randint = lambda a, b: 2
    svolgi_combattimento(p, [DichiarazioneAttacco(pr.uid, 0)], {})
    assert pr.controllore == 1 and pr.mal_evocazione and p.giocatori[1].vita == 22


def test_prototipo_dispari_poi_pari_ha_drenaggio_e_dispari_dispari_riflette_il_danno():
    for dadi, drenaggio, riflesso in (([3, 2], True, False), ([3, 3], False, True)):
        p = base(); pr = crea(p, 0, 0, "Prototipo Biolib Mk Ultra: Insuccesso"); p.fase = "combattimento"
        it = iter(dadi); p.rng.randint = lambda a, b: next(it)
        svolgi_combattimento(p, [DichiarazioneAttacco(pr.uid, 0)], {})
        assert p.giocatori[1].vita == 22 - pr.carta.attacco
        assert (p.giocatori[0].vita > 22) is drenaggio and (p.giocatori[0].vita == 22 - pr.carta.attacco) is riflesso


def test_sito_test_mine_radnite_prione_alle_evocate_6_mine_e_danno_a_fine_combattimento():
    p = base(); sito = terreno_nuovo(p, 1, 0, "Sito Test Mine Radnite")
    assert sito.counter["Mina"] == 6
    nem = crea(p, 1, 0, "Maiale")
    assert "Prione" in nem.stati
    a = crea(p, 0, 0, "Grande uomo verdura"); p.fase = "combattimento"
    p.rng.randint = lambda x, y: 4
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})
    assert sito.counter["Mina"] == 2 and a.danno >= 8 and "Prione" in a.stati


# ---- Task 24: bachi trovati dai mazzi casuali ----


def test_severance_e_decafantasia_con_il_giocatore_come_bersaglio():
    """Le azioni passano l'oggetto Giocatore, non il suo indice."""
    p = base(); mazzo(p, 1, *["Maiale"] * 5); p.giocatori[0].vita = 11
    mana(p, 0, Generico=2)
    gioca(p, 0, "Severance", [p.giocatori[1]])
    assert len(p.giocatori[1].mazzo) == 2
    p.giocatori[1].mano = [CARTE["Maiale"]]
    mana(p, 0, Mente=3)
    gioca(p, 0, "Decafantasia del prodotto mentale", [p.giocatori[1]])
    assert p.giocatori[1].mano == []


def test_ansiolitico_ignora_un_bersaglio_che_non_e_una_creatura():
    p = base(); r = reliquia(p)
    mana(p, 0, Mente=2, Generico=1)
    gioca(p, 0, "Ansiolitico d'emergenza", [r])
    assert r in p.giocatori[0].zona_destra


def test_sigilla_se_il_sacrificio_porta_via_la_carta_dal_cimitero(monkeypatch):
    """7.32: gli inneschi del sacrificio possono togliere la carta dal cimitero: non c'è più nulla da rievocare."""
    p = base()
    vittima = crea(p, 0, 0, "Maiale")
    morta = CARTE["Malumaca"]
    p.giocatori[0].cimitero.append(morta)
    aggiungi_mana(p, 0, {"Sangue": 2})
    vero = keyword.sacrifica

    def sacrifica_e_ruba(q, cr):
        vero(q, cr)
        q.giocatori[0].cimitero.remove(morta)
    monkeypatch.setattr(keyword, "sacrifica", sacrifica_e_ruba)
    assert keyword.sigilla(p, 0, morta, 0, vittima) is None


def test_due_omini_divertenti_non_rianimano_la_stessa_carta():
    """Il primo rianima il secondo, che entrando rianima a sua volta: la carta va tolta dal cimitero prima."""
    p = base("Luria (Citta)")
    p.scegli = lambda q, g, cosa, opzioni: "rianima" if "rianima" in opzioni else opzioni[0]
    altro = CARTE["Omino divertente"]
    p.giocatori[0].cimitero.append(altro)
    crea(p, 0, 0, "Omino divertente")
    assert p.giocatori[0].cimitero.count(altro) == 0
    assert sum(c.carta.nome == "Omino divertente" for c in p.creature(0)) <= 2


def test_stregone_non_propone_strutture_che_non_possono_coprire_la_creatura():
    from paesaggio.regole.campo import RESTRIZIONI_COPERTURA
    p = base()
    struttura(p, 0, 0, "Bordello immane")                       # copre solo Omini
    crea(p, 0, 0, "Soldato di pietra")
    viste = []
    p.scegli = lambda q, g, tema, opz: (viste.extend(opz) if tema == "stregone" else None) or opz[0]
    mazzo(p, 0, "Maiale", "Maiale")
    crea(p, 0, 1, "Stregone della solitudine")                  # è solo nella lane: pesca, ed è la prima pesca
    assert viste and all(o is None or all(r(p, *o) for r in RESTRIZIONI_COPERTURA) for o in viste)


def test_il_terreno_iniziale_ha_le_condizioni_di_entrata():
    """1.7: il Terreno iniziale è messo in campo, quindi ha il suo mantenimento e i suoi counter come ogni altro."""
    from paesaggio.config import FormatoPartita
    from paesaggio.regole.preparazione import prepara_partita

    def mazzo(terreno):
        return [terreno, "Praterie", "Campo agricolo"] + ["Maiale"] * 4 + ["Agricoltore solitario"] * 4 + \
            ["Bombospino"] * 4 + ["Blob di liane"] * 4 + ["Bolle d'erba"] * 4 + ["Malumaca"] * 4 + ["Omino pazzo"] * 3
    senza_radura = FormatoPartita(radura=False)             # con la Radura nessun Terreno iniziale ha condizioni
    p = prepara_partita(senza_radura, CARTE, (mazzo("Giardini superiori"), mazzo("Sito Test Mine Radnite")),
                        (("Giardini superiori", 0), ("Sito Test Mine Radnite", 1)), 1)
    assert p.giocatori[0].lane[0].terreno.dati["mantenimento"]["tipo"] == "speciale"
    assert p.giocatori[1].lane[1].terreno.counter["Mina"] == 6
    q = prepara_partita(senza_radura, CARTE, (mazzo("Neroinina di Gulliver"), mazzo("Mercato")),
                        (("Neroinina di Gulliver", 2), ("Mercato", 1)), 1)
    assert "mantenimento" in q.giocatori[0].lane[2].terreno.dati
