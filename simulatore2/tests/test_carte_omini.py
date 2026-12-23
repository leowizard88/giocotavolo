"""Task 15: carte dello starter Omini."""
import pytest

import paesaggio.carte.botanico  # noqa: F401
import paesaggio.carte.luce  # noqa: F401
import paesaggio.carte.meccanico  # noqa: F401
import paesaggio.carte.mente  # noqa: F401
import paesaggio.carte.omini  # noqa: F401
import paesaggio.carte.sangue  # noqa: F401
from aiuti import CARTE, partita_vuota, viaggia
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.mana import aggiungi_mana
from paesaggio.regole.pila import annuncia, risolvi_cima

OPOLI = "Ominopoli"


def base(terreno=OPOLI):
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
    return campo.entra_struttura(p, g, CARTE[nome], lane)


def copri(p, cr, s):
    s.coperte.append(cr)
    cr.coperta_da = s.uid
    emetti(p, Evento("creatura_coperta", {"creatura": cr, "struttura": s}))


def gioca(p, g, nome, bersagli=(), **kw):
    c = CARTE[nome]
    p.giocatori[g].mano.append(c)
    aggiungi_mana(p, g, dict(c.costo))
    return abilita.gioca_magia(p, g, c, bersagli=bersagli, **kw)


def reliquia(p, g, nome):
    gioca(p, g, nome)
    risolvi_cima(p)
    return p.giocatori[g].reliquiario[-1]


def fine_turno(p, g=0):
    emetti(p, Evento("fine_turno", {"giocatore": g}))


def nomi(p, g, lane=None):
    return sorted(c.carta.nome for c in p.creature(g) if lane is None or c.lane == lane)


def cristalli(p, g):
    return sum(1 for o in p.giocatori[g].reliquiario if o.carta.nome == "Cristallo di mana")


# ---- Terreni -------------------------------------------------------------------------------------

def test_ominopoli_piu_uno_attacco_agli_omini_scoperti_della_lane():
    p = base("Praterie")
    terreno(p, 0, 1, OPOLI)
    o = crea(p, 0, 1, "Omino rosso")
    altra = crea(p, 0, 0, "Omino rosso")
    mai = crea(p, 0, 1, "Maiale")
    assert attacco(o) == 2 and attacco(altra) == 1 and attacco(mai) == mai.carta.attacco


def test_cava_di_cristalli_crea_un_cristallo_nella_fase_produzioni_e_le_creature_non_attaccano():
    p = base("Praterie")
    terreno(p, 0, 1, "Cava di cristalli")
    emetti(p, Evento("produzioni", {"giocatore": 0}))
    assert cristalli(p, 0) == 1
    emetti(p, Evento("produzioni", {"giocatore": 1}))
    assert cristalli(p, 0) == 1
    att = crea(p, 0, 1, "Maiale")
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(att.uid, 1)], {})


def test_cava_di_cristalli_un_cristallo_in_piu_per_gli_effetti_degli_altri_e_non_per_se_stessa():
    p = base("Praterie")
    terreno(p, 0, 1, "Cava di cristalli")
    carta = CARTE["Accumulatore"]
    abilita.crea_cristalli(p, 0, 2, "altro")
    assert cristalli(p, 0) == 3                              # 2 + 1 per l'evento di creazione
    abilita.crea_cristalli(p, 1, 1, "altro")
    assert cristalli(p, 1) == 1                              # solo i miei cristalli


def test_cava_di_cristalli_ospita_creature_di_qualsiasi_identita_di_mana():
    """Decisione di Leonardo del 21 dicembre 2026, scritta sul testo della carta."""
    p = base("Praterie")
    terreno(p, 0, 1, "Cava di cristalli")
    for nome in ("Cavaliere di Dyo", "Omino vampiro", "Agricoltore solitario", "Plasmic"):
        assert 1 in campo.lane_legali(p, 0, CARTE[nome]), nome


def test_cava_di_cristalli_unica_in_campo_anche_se_e_dell_avversario():
    p = base("Praterie")
    p.metti_terreno(1, 0, CARTE["Cava di cristalli"])
    p.giocatori[0].mano.append(CARTE["Cava di cristalli"])
    with pytest.raises(AzioneIllegale):
        campo.sostituisci_terreno(p, 0, CARTE["Cava di cristalli"], 0)


# ---- Strutture ------------------------------------------------------------------------------------

def test_casa_di_cura_ripristina_la_vita_a_fine_turno_e_trasforma_omino_pazzo_in_omino_per_bene():
    p = base("Praterie")
    s = struttura(p, 0, 0, "Casa di cura")
    pazzo = crea(p, 0, 0, "Omino pazzo")
    pazzo.danno = 0
    copri(p, pazzo, s)
    assert pazzo.carta.nome == "Omino per bene"
    pazzo.danno = 1
    fine_turno(p, 0)
    assert pazzo.danno == 0


def test_casa_di_cura_non_trasforma_gli_altri_omini():
    p = base("Praterie")
    s = struttura(p, 0, 0, "Casa di cura")
    o = crea(p, 0, 0, "Omino rosso")
    copri(p, o, s)
    assert o.carta.nome == "Omino rosso"


def test_bordello_immane_ospita_due_omini_e_nessun_altro():
    p = base("Praterie")
    s = struttura(p, 0, 0, "Bordello immane")
    a, b, c = (crea(p, 0, 0, "Omino rosso") for _ in range(3))
    mai = crea(p, 0, 0, "Maiale")
    campo.copri(p, 0, a, s, gratis=True)
    campo.copri(p, 0, b, s, gratis=True)
    with pytest.raises(AzioneIllegale):
        campo.copri(p, 0, c, s, gratis=True)
    s.coperte.clear()
    with pytest.raises(AzioneIllegale):
        campo.copri(p, 0, mai, s, gratis=True)


def test_bordello_immane_dopo_due_turni_escono_e_l_ultimo_crea_un_omino_bianco():
    p = base("Praterie")
    s = struttura(p, 0, 0, "Bordello immane")
    a = crea(p, 0, 0, "Omino rosso")
    campo.copri(p, 0, a, s, gratis=True)
    fine_turno(p, 0)
    assert a.coperta_da == s.uid
    fine_turno(p, 0)
    assert a.coperta_da is None and a.lane == 0
    bianchi = [c for c in p.creature(0) if c.carta.nome == "Omino bianco"]
    assert len(bianchi) == 1 and bianchi[0].token and bianchi[0].lane == 0


def test_bordello_immane_il_token_arriva_solo_quando_esce_l_ultimo_omino_del_soggiorno():
    p = base("Praterie")
    s = struttura(p, 0, 0, "Bordello immane")
    a, b = crea(p, 0, 0, "Omino rosso"), crea(p, 0, 0, "Omino rosso")
    campo.copri(p, 0, a, s, gratis=True)
    fine_turno(p, 0)
    campo.copri(p, 0, b, s, gratis=True)
    fine_turno(p, 0)                                         # a esce (2 turni), b è coperto da 1
    assert a.coperta_da is None and b.coperta_da == s.uid
    assert not [c for c in p.creature(0) if c.carta.nome == "Omino bianco"]
    fine_turno(p, 0)
    assert b.coperta_da is None
    assert len([c for c in p.creature(0) if c.carta.nome == "Omino bianco"]) == 1


# ---- Omini ------------------------------------------------------------------------------------

def _tre(p, lane=0):
    return [crea(p, 0, lane, n) for n in ("Omino rosso", "Omino verde", "Omino blu")]


def test_omino_rosso_verde_blu_sacrificati_insieme_evocano_ominidi_nel_terreno():
    p = base("Praterie")
    r, v, b = _tre(p, 1)
    abilita.usa_attivata(p, 0, r, "ominidi")
    risolvi_cima(p)
    assert nomi(p, 0) == ["Ominidi"] and next(p.creature(0)).lane == 1


def test_omini_rgb_senza_i_tre_sullo_stesso_terreno_non_evocano():
    p = base("Praterie")
    r = crea(p, 0, 0, "Omino rosso")
    crea(p, 0, 0, "Omino verde")
    crea(p, 0, 1, "Omino blu")
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, r, "ominidi")
    assert len(nomi(p, 0)) == 3


def test_ominidi_incorruttibile_ossessione_e_cristallo_quando_danneggia_una_creatura():
    p = base("Praterie")
    om = crea(p, 0, 0, "Ominidi")
    assert keyword.ha_keyword(om, "Incorruttibile") and keyword.ha_keyword(om, "Ossessione")
    nem = crea(p, 1, 0, "Maiale")
    keyword.infliggi_danno(p, om, nem, 1)
    assert cristalli(p, 0) == 1


def test_omino_divertente_indistruttibile_a_un_omino():
    p = base("Praterie")
    altro = crea(p, 0, 0, "Omino rosso")
    p.scegli = lambda p, g, tema, opz: "indistruttibile" if tema == "omino_divertente" else opz[0]
    div = crea(p, 0, 1, "Omino divertente")
    assert keyword.ha_keyword(altro, "Indistruttibile") and not keyword.ha_keyword(div, "Indistruttibile")


def test_omino_divertente_counter_a_tutti_gli_omini_scoperti_della_sua_lane():
    p = base("Praterie")
    a, b = crea(p, 0, 1, "Omino rosso"), crea(p, 0, 1, "Omino rosso")
    mai = crea(p, 0, 1, "Maiale")
    coperto = crea(p, 0, 1, "Omino rosso")
    copri(p, coperto, struttura(p, 0, 1, "Granaio"))
    p.scegli = lambda p, g, tema, opz: "counter" if tema == "omino_divertente" else opz[0]
    div = crea(p, 0, 1, "Omino divertente")
    assert (a.attacco_perm, a.vita_perm) == (1, 1) and (b.attacco_perm, b.vita_perm) == (1, 1)
    assert (div.attacco_perm, div.vita_perm) == (1, 1)
    assert mai.attacco_perm == 0 and coperto.attacco_perm == 0


def test_omino_divertente_rianima_un_omino_dal_cimitero():
    p = base()
    p.giocatori[0].cimitero.append(CARTE["Omino blu"])
    p.scegli = lambda p, g, tema, opz: "rianima" if tema == "omino_divertente" else opz[0]
    crea(p, 0, 1, "Omino divertente")
    assert "Omino blu" in nomi(p, 0) and CARTE["Omino blu"] not in p.giocatori[0].cimitero


def test_omino_nero_alla_morte_mette_in_campo_un_omino_dal_mazzo_e_mischia():
    p = base("Praterie")
    p.giocatori[0].mazzo[:] = [CARTE["Maiale"], CARTE["Omino verde"], CARTE["Omino blu"]]
    nero = crea(p, 0, 0, "Omino nero")
    keyword.manda_al_cimitero(p, nero)
    assert len([n for n in nomi(p, 0) if n.startswith("Omino")]) == 1
    assert len(p.giocatori[0].mazzo) == 2 and CARTE["Maiale"] in p.giocatori[0].mazzo


def test_omino_nero_senza_omini_nel_mazzo_non_mette_nulla():
    p = base("Praterie")
    p.giocatori[0].mazzo[:] = [CARTE["Maiale"]]
    nero = crea(p, 0, 0, "Omino nero")
    keyword.manda_al_cimitero(p, nero)
    assert nomi(p, 0) == []


def test_omino_pazzo_all_attacco_con_dado_dispari_una_tua_creatura_scoperta_perde_1_vita():
    p = base("Praterie")
    pazzo = crea(p, 0, 0, "Omino pazzo")
    altro = crea(p, 0, 1, "Maiale")

    class Dado:
        def randint(self, a, b):
            return 3

        def choice(self, seq):
            return altro
    p.rng = Dado()
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(pazzo.uid, 0)], {})
    assert altro.danno == 1 or p.trova(altro.uid) is None


def test_omino_pazzo_con_dado_pari_non_succede_nulla():
    p = base("Praterie")
    pazzo = crea(p, 0, 0, "Omino pazzo")
    altro = crea(p, 0, 1, "Maiale")

    class Dado:
        def randint(self, a, b):
            return 4
    p.rng = Dado()
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(pazzo.uid, 0)], {})
    assert altro.danno == 0


def test_omino_del_bene_mantenimento_1_vita_trascendenza_e_alla_morte_cerca_omino_del_male():
    p = base("Praterie")
    bene = crea(p, 0, 0, "Omino del bene")
    assert keyword.ha_keyword(bene, "Trascendenza")
    vita = p.giocatori[0].vita
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].vita == vita - 1
    p.giocatori[0].mazzo[:] = [CARTE["Omino del male"], CARTE["Maiale"]]
    keyword.manda_al_cimitero(p, bene)
    assert nomi(p, 0) == ["Omino del male"] and p.giocatori[0].mazzo == [CARTE["Maiale"]]


def test_re_omino_non_si_gioca_se_controlli_omino_del_male():
    p = base("Praterie")
    crea(p, 0, 0, "Omino del male")
    with pytest.raises(AzioneIllegale):
        _gioca_creatura(p, "Re omino", 0)


def test_re_omino_si_gioca_se_non_controlli_omino_del_male():
    p = base()
    _gioca_creatura(p, "Re omino", 0)
    risolvi_cima(p)
    assert nomi(p, 0) == ["Re omino"]


def _gioca_creatura(p, nome, lane):
    c = CARTE[nome]
    p.giocatori[0].mano.append(c)
    aggiungi_mana(p, 0, dict(c.costo))
    return annuncia(p, 0, c, lane=lane)


def test_re_omino_manda_al_cimitero_omino_del_male_che_entra_dopo():
    p = base("Praterie")
    crea(p, 0, 0, "Re omino")
    male = crea(p, 0, 1, "Omino del male")
    assert p.trova(male.uid) is None


def test_re_omino_forma_il_comitato_di_tre_creature_con_un_tipo_in_comune():
    p = base("Praterie")
    tre = [crea(p, 0, i, "Omino rosso") for i in (1, 2, 1)]
    re = crea(p, 0, 0, "Re omino")
    assert {c.lane for c in tre} == {0} and len(re.dati["comitato"]) == 3


def test_omino_di_cristallo_sacrifica_per_un_cristallo_quando_muore_un_altro_omino():
    p = base("Praterie")
    cr = crea(p, 0, 0, "Omino di cristallo")
    altro = crea(p, 0, 1, "Omino rosso")
    keyword.manda_al_cimitero(p, altro)
    assert p.trova(cr.uid) is None and cristalli(p, 0) == 1


def test_omino_di_cristallo_se_rifiuti_non_sacrifica_e_non_vale_per_non_omini():
    p = base("Praterie")
    cr = crea(p, 0, 0, "Omino di cristallo")
    mai = crea(p, 0, 1, "Maiale")
    keyword.manda_al_cimitero(p, mai)
    assert p.trova(cr.uid) is cr and cristalli(p, 0) == 0
    p.sceglie_pagare = lambda p, g, o: False
    altro = crea(p, 0, 1, "Omino rosso")
    keyword.manda_al_cimitero(p, altro)
    assert p.trova(cr.uid) is cr and cristalli(p, 0) == 0


def test_omino_fantasma_viaggia():
    p = base("Praterie")
    f = crea(p, 0, 0, "Omino fantasma")
    viaggia(p, 0, f, 2)
    assert f.lane == 2


def test_omino_amore_primo_colpo_agli_altri_omini_scoperti_propri():
    p = base("Praterie")
    amore = crea(p, 0, 0, "Omino amore")
    o = crea(p, 0, 0, "Omino rosso")
    mai = crea(p, 0, 0, "Maiale")
    nem = crea(p, 1, 0, "Omino rosso")
    emetti(p, Evento("inizio_fase", {"fase": "x", "giocatore": 0}))
    assert keyword.ha_keyword(o, "Primo colpo")
    assert not keyword.ha_keyword(amore, "Primo colpo")
    assert not keyword.ha_keyword(mai, "Primo colpo") and not keyword.ha_keyword(nem, "Primo colpo")


def test_omino_triste_scudo_agli_omini_che_entrano_dopo_e_a_quelli_presenti_alla_sua_entrata():
    p = base("Praterie")
    prima = crea(p, 0, 0, "Omino rosso")
    triste = crea(p, 0, 1, "Omino triste")
    assert prima.counter.get("Scudo") == 1 and "Scudo" not in triste.counter
    dopo = crea(p, 0, 2, "Omino rosso")
    assert dopo.counter.get("Scudo") == 1
    mai = crea(p, 0, 2, "Maiale")
    assert "Scudo" not in mai.counter
    nem = crea(p, 1, 0, "Omino rosso")
    assert "Scudo" not in nem.counter


def test_omino_triste_non_da_un_secondo_scudo_a_chi_lo_ha_gia_da_quell_abilita():
    p = base("Praterie")
    prima = crea(p, 0, 0, "Omino rosso")
    crea(p, 0, 1, "Omino triste")
    crea(p, 0, 2, "Omino triste")
    assert prima.counter.get("Scudo") == 1


# ---- Reliquie e magie -------------------------------------------------------------------------

def test_regolatore_mkultra_prende_il_controllo_fino_a_fine_turno_poi_torna():
    p = base("Praterie")
    r = reliquia(p, 0, "Regolatore MKULTRA")
    nem = crea(p, 1, 2, "Omino fantasma")
    abilita.usa_attivata(p, 0, r, "controllo", bersagli=[nem])
    risolvi_cima(p)
    assert nem.controllore == 0 and r not in p.giocatori[0].reliquiario
    fine_turno(p, 0)
    assert nem.controllore == 1 and nem.lane == 2


def test_macina_omini_sacrifica_un_omino_e_crea_un_cubo_di_carne_nel_suo_terreno_una_volta_per_turno():
    p = base("Praterie")
    m = reliquia(p, 0, "Macina omini")
    o = crea(p, 0, 1, "Omino rosso")
    abilita.usa_attivata(p, 0, m, "macina", scelte=o)
    risolvi_cima(p)
    assert p.trova(o.uid) is None
    cubo = [c for c in p.creature(0) if c.carta.nome == "Cubo di carne"]
    assert len(cubo) == 1 and cubo[0].lane == 1 and cubo[0].token
    o2 = crea(p, 0, 1, "Omino rosso")
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, m, "macina", scelte=o2)


def test_macina_omini_non_sacrifica_chi_non_e_un_omino():
    p = base("Praterie")
    m = reliquia(p, 0, "Macina omini")
    mai = crea(p, 0, 1, "Maiale")
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, m, "macina", scelte=mai)
    assert p.trova(mai.uid) is mai


def test_cubo_di_carne_sacrificato_da_2_vita():
    p = base("Praterie")
    cubo = crea(p, 0, 0, "Cubo di carne")
    vita = p.giocatori[0].vita
    abilita.usa_attivata(p, 0, cubo, "vita")
    risolvi_cima(p)
    assert p.giocatori[0].vita == vita + 2 and p.trova(cubo.uid) is None


def test_stampante_di_omini_paga_3_vita_e_crea_un_omino_bianco():
    p = base("Praterie")
    s = reliquia(p, 0, "Stampante di omini")
    vita = p.giocatori[0].vita
    abilita.usa_attivata(p, 0, s, "stampa")
    risolvi_cima(p)
    bianchi = [c for c in p.creature(0) if c.carta.nome == "Omino bianco"]
    assert len(bianchi) == 1 and p.giocatori[0].vita == vita - 3 and (attacco(bianchi[0]), vita_massima(bianchi[0])) == (1, 2)
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, s, "stampa")


def test_duplicazione_sospende_per_2_turni_e_poi_crea_una_copia_token():
    p = base("Praterie")
    cr = crea(p, 0, 1, "Maiale")
    gioca(p, 0, "Duplicazione", bersagli=[cr])
    risolvi_cima(p)
    assert "Sospesa" in cr.stati and cr.counter.get("Sospensione") == 2
    assert nomi(p, 0) == ["Maiale"]
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert nomi(p, 0) == ["Maiale"]
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert nomi(p, 0) == ["Maiale", "Maiale"]
    copia = next(c for c in p.creature(0) if c.token)
    assert copia.lane == 1 and copia.carta is cr.carta


def test_duplicazione_non_vale_per_creature_con_costo_totale_maggiore_di_3_o_avversarie():
    p = base("Praterie")
    grosso = crea(p, 0, 0, "Cannibale di pietra")
    nem = crea(p, 1, 0, "Maiale")
    gioca(p, 0, "Duplicazione", bersagli=[grosso])
    risolvi_cima(p)
    gioca(p, 0, "Duplicazione", bersagli=[nem])
    risolvi_cima(p)
    assert "Sospesa" not in grosso.stati and "Sospesa" not in nem.stati


def test_affetto_reciproco_piu_due_al_bersaglio_e_piu_uno_a_chi_condivide_un_tipo():
    p = base("Praterie")
    a = crea(p, 0, 0, "Omino rosso")
    b = crea(p, 0, 1, "Omino blu")
    mai = crea(p, 0, 2, "Maiale")
    nem = crea(p, 1, 0, "Omino rosso")
    gioca(p, 0, "Affetto reciproco", bersagli=[a])
    risolvi_cima(p)
    assert a.attacco_temp == 2 and a.vita_temp == 2
    assert b.attacco_temp == 1 and b.vita_temp == 1
    assert mai.attacco_temp == 0 and nem.attacco_temp == 0


def test_lo_starter_omini_completo_passa_la_verifica_del_mazzo():
    import json
    import paesaggio.esperimenti.mazzi                       # carica gli effetti di tutte le carte: il mazzo ne usa anche di altri elementi
    from paesaggio.carte.registro import verifica_mazzo
    carte = json.load(open("paesaggio/esperimenti/starter.json"))["Omini"]["carte"]
    assert sum(carte.values()) == 30
    verifica_mazzo(list(carte), CARTE)
