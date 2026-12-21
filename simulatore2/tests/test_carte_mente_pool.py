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
from test_carte_botanico_pool import base, crea, gioca, mana, struttura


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
