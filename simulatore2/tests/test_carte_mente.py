"""Task 11: carte dello starter Mente."""
import pytest

import paesaggio.carte.botanico  # noqa: F401
import paesaggio.carte.mente  # noqa: F401
from aiuti import CARTE, partita_vuota
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.mana import aggiungi_mana
from paesaggio.regole.pila import annuncia, risolvi_cima
from paesaggio.regole.preparazione import pesca


def base(terreno="Citta del risentimento"):
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            t = p.metti_terreno(g, i, CARTE[terreno])
            t.dati["entrato_turno"] = 0
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
    for g in (0, 1):
        p.giocatori[g].mazzo = [CARTE["Maiale"]] * 10
    return p


def terreno(p, g, lane, nome):
    t = p.metti_terreno(g, lane, CARTE[nome])
    t.dati["entrato_turno"] = 0
    return t


def crea(p, g, lane, nome):
    cr = campo.entra_creatura(p, g, CARTE[nome], lane)
    cr.mal_evocazione = False
    return cr


def gioca(p, g, nome, bersagli=(), mana=None):
    """Una Magia dalla mano, con il mana del costo."""
    c = CARTE[nome]
    p.giocatori[g].mano.append(c)
    aggiungi_mana(p, g, dict(c.costo))
    return abilita.gioca_magia(p, g, c, bersagli=bersagli)


def reliquia(p, g, nome):
    gioca(p, g, nome)
    risolvi_cima(p)
    return p.giocatori[g].zona_destra[-1]


def inizio_produzioni(p, g=0):
    emetti(p, Evento("inizio_fase", {"fase": "produzioni", "giocatore": g}))


def produzione(p, g, lane):
    t = p.giocatori[g].lane[lane].terreno
    return emetti(p, Evento("produzione_terreno", {"giocatore": g, "lane": lane, "terreno": t,
                                                   "mana": dict(t.carta.produzione)})).dati["mana"]


# ---- Terreni ---------------------------------------------------------------------

def test_agora_dell_agape_un_mana_mente_per_ogni_studio_completato():
    p = base()
    terreno(p, 0, 0, "Agorà dell'agape")
    assert produzione(p, 0, 0) == {"Mente": 2}
    a, b = crea(p, 0, 0, "Anziano"), crea(p, 0, 0, "Anziano")
    a.stati.add("Studiata")
    b.stati.add("Studiata")
    assert produzione(p, 0, 0) == {"Mente": 4}


def test_cava_di_cristalloidi_pesca_se_l_avversario_pesca_pagando_2_conoscenze():
    p = base()
    terreno(p, 0, 0, "Cava di cristalloidi")
    p.giocatori[0].conoscenza = 2
    pesca(p, 1)
    assert len(p.giocatori[0].mano) == 1 and p.giocatori[0].conoscenza == 0


def test_cava_di_cristalloidi_senza_conoscenza_non_pesca():
    p = base()
    terreno(p, 0, 0, "Cava di cristalloidi")
    pesca(p, 1)
    assert p.giocatori[0].mano == []


def test_cava_di_cristalloidi_la_pesca_non_innesca_altre_cave():
    p = base()
    terreno(p, 0, 0, "Cava di cristalloidi")
    terreno(p, 1, 0, "Cava di cristalloidi")
    p.giocatori[0].conoscenza = p.giocatori[1].conoscenza = 10
    pesca(p, 1)
    assert len(p.giocatori[0].mano) == 1 and p.giocatori[0].conoscenza == 8
    assert len(p.giocatori[1].mano) == 1 and p.giocatori[1].conoscenza == 10   # la pesca della Cava non innesca


def test_cava_di_cristalloidi_non_pesca_per_le_pesche_del_proprio_controllore():
    p = base()
    terreno(p, 0, 0, "Cava di cristalloidi")
    p.giocatori[0].conoscenza = 2
    pesca(p, 0)
    assert len(p.giocatori[0].mano) == 1 and p.giocatori[0].conoscenza == 2


def test_citta_del_risentimento_espande_se_una_creatura_studia():
    p = base()
    crea(p, 0, 0, "Anziano")
    s = p.metti_struttura(0, 0, CARTE["Sala studi"])
    p.giocatori[0].lane[0].creature[0].coperta_da = None
    pesca(p, 0)
    assert p.giocatori[0].conoscenza == 0                       # nessuna sta studiando
    campo.entra_struttura(p, 0, CARTE["Sala studi"], 1)
    s2 = p.giocatori[0].lane[1].strutture[0]
    cr = crea(p, 0, 1, "Anziano")
    campo.copri(p, 0, cr, s2)
    pesca(p, 0)
    assert p.giocatori[0].espansioni == 1 and p.giocatori[0].conoscenza == 1


def test_lago_di_ghiacciavite_si_trasforma_a_20_conoscenza_e_conserva_il_contenuto():
    p = base()
    terreno(p, 0, 1, "Lago di ghiacciavite")
    cr = crea(p, 0, 1, "Drago volante dei novi pensieri") if False else crea(p, 0, 1, "Anziano")
    p.giocatori[0].conoscenza = 19
    from paesaggio.regole.mana import espandi_conoscenza
    p.giocatori[0].espansioni = 0
    espandi_conoscenza(p, 0)                                   # +1: 20
    assert p.giocatori[0].lane[1].terreno.carta.nome == "Fossa Aberrante"
    assert cr in p.giocatori[0].lane[1].creature


def test_lago_di_ghiacciavite_sotto_20_resta_lago():
    p = base()
    terreno(p, 0, 1, "Lago di ghiacciavite")
    from paesaggio.regole.mana import espandi_conoscenza
    espandi_conoscenza(p, 0)
    assert p.giocatori[0].lane[1].terreno.carta.nome == "Lago di ghiacciavite"


def test_fossa_aberrante_l_avversario_subisce_1_danno_quando_peschi():
    p = base()
    terreno(p, 0, 1, "Fossa Aberrante")
    pesca(p, 0)
    assert p.giocatori[1].vita == 21 and p.giocatori[0].vita == 22


def _oggetto_giocato(p, nome):
    c = CARTE[nome]
    p.giocatori[0].mano.append(c)
    aggiungi_mana(p, 0, dict(c.costo))
    voce = annuncia(p, 0, c)
    risolvi_cima(p)
    p.giocatori[0].zona_destra.clear()                          # per poter rigiocare la Leggendaria
    return voce


def _oggetto_luce_o_mente():
    return next(n for n, c in CARTE.items() if c.tipo == "Magia oggetto" and c.identita & {"Luce", "Mente"})


def test_monti_dei_miracoli_dopo_la_quinta_magia_oggetto_la_prossima_si_risolve_due_volte():
    p = base()
    t = terreno(p, 0, 0, "Monti dei miracoli")
    p.metti_struttura(0, 0, CARTE["Granaio"])
    for _ in range(5):
        assert _oggetto_giocato(p, "Lilla oscuro").dati.get("ripeti", 0) == 0
    assert t.dati["oggetti"] == 5
    assert _oggetto_giocato(p, "Lilla oscuro").dati["ripeti"] == 1       # Botanico: una seconda volta
    assert _oggetto_giocato(p, "Lilla oscuro").dati.get("ripeti", 0) == 0    # poi si ricomincia


def test_monti_dei_miracoli_luce_o_mente_si_risolve_una_terza_volta():
    p = base()
    terreno(p, 0, 0, "Monti dei miracoli")
    p.metti_struttura(0, 0, CARTE["Granaio"])
    for _ in range(5):
        _oggetto_giocato(p, "Lilla oscuro")
    assert _oggetto_giocato(p, _oggetto_luce_o_mente()).dati["ripeti"] == 2


def test_monti_dei_miracoli_la_ripetizione_esegue_l_effetto_piu_volte():
    p = base()
    visti = []
    terreno(p, 0, 0, "Monti dei miracoli").dati.update(oggetti=5, raddoppia=True)
    p.metti_struttura(0, 0, CARTE["Granaio"])
    p.giocatori[0].mano.append(CARTE["Lilla oscuro"])
    aggiungi_mana(p, 0, {"Botanico": 4})
    voce = annuncia(p, 0, CARTE["Lilla oscuro"], effetto=lambda p, v: visti.append(1))
    risolvi_cima(p)
    assert len(visti) == 2


def test_monti_dei_miracoli_senza_strutture_non_conta():
    p = base()
    t = terreno(p, 0, 0, "Monti dei miracoli")
    gioca(p, 0, "Pietra di Pulsar")
    risolvi_cima(p)
    assert t.dati.get("oggetti", 0) == 0


def test_neroinina_di_gulliver_mantenimento_di_conoscenza_o_viene_distrutta():
    p = base()
    t = terreno(p, 0, 0, "Neroinina di Gulliver")
    from paesaggio.carte import registro
    registro._EFFETTI["Neroinina di Gulliver"].entra(p, t)
    p.giocatori[0].conoscenza = 1
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].conoscenza == 0 and p.giocatori[0].lane[0].terreno is t
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].lane[0].terreno is None


def test_viadotto_qualunque_ospita_ogni_identita():
    p = base()
    p.metti_terreno(0, 0, CARTE["Viadotto qualunque"])
    assert 0 in campo.lane_legali(p, 0, CARTE["Guerriero disonesto"])
    assert 0 in campo.lane_legali(p, 0, CARTE["Maiale"])


# ---- Strutture -----------------------------------------------------------------------

def test_sala_studi_trascendenza_e_dolore_dopo_2_turni():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Sala studi"], 0)
    cr = crea(p, 0, 0, "Anziano")
    campo.copri(p, 0, cr, s)
    for _ in range(2):
        emetti(p, Evento("fine_turno", {"giocatore": 0}))
    p.giocatori[0].spostamento_usato = False
    campo.scopri(p, 0, cr)
    assert keyword.ha_keyword(cr, "Trascendenza") and keyword.ha_keyword(cr, "Dolore")
    assert "Studiata" in cr.stati and (attacco(cr), vita_massima(cr)) == (1, 1)


def test_sala_studi_lo_studioso_ottiene_anche_un_counter():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Sala studi"], 0)
    cr = crea(p, 0, 0, "Studioso generico")
    campo.copri(p, 0, cr, s)
    for _ in range(2):
        emetti(p, Evento("fine_turno", {"giocatore": 0}))
    p.giocatori[0].spostamento_usato = False
    campo.scopri(p, 0, cr)
    assert (attacco(cr), vita_massima(cr)) == (2, 2)


def test_sala_studi_non_esce_prima_di_2_turni():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Sala studi"], 0)
    cr = crea(p, 0, 0, "Anziano")
    campo.copri(p, 0, cr, s)
    p.giocatori[0].spostamento_usato = False
    with pytest.raises(AzioneIllegale, match="7.36"):
        campo.scopri(p, 0, cr)


def test_torre_di_controllo_non_copre_e_conta_le_magie():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Torre di controllo"], 0)
    cr = crea(p, 0, 0, "Anziano")
    with pytest.raises(AzioneIllegale, match="4.11"):
        campo.copri(p, 0, cr, s)
    gioca(p, 0, "Pietra di Pulsar")
    risolvi_cima(p)
    p.giocatore_di_turno = 1
    gioca(p, 1, "Pietra di Pulsar")                             # la Magia avversaria non conta
    assert s.counter == {"Controllo": 1}


def test_torre_di_controllo_5_counter_rubano_una_creatura_avversaria():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Torre di controllo"], 1)
    s.counter["Controllo"] = 5
    nemica = crea(p, 1, 2, "Anziano")
    abilita.usa_attivata(p, 0, s, "controllo", bersagli=[nemica])
    risolvi_cima(p)
    assert nemica.controllore == 0 and nemica.lane == 1 and nemica.coperta_da is None
    assert s.counter.get("Controllo", 0) == 0


def test_torre_di_controllo_con_meno_di_5_counter_no():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Torre di controllo"], 1)
    s.counter["Controllo"] = 4
    with pytest.raises(AzioneIllegale, match="6.4"):
        abilita.usa_attivata(p, 0, s, "controllo", bersagli=[crea(p, 1, 2, "Anziano")])


# ---- Creature --------------------------------------------------------------------------

def test_anziano_osserva_1_alla_prima_pesca_di_ogni_turno():
    p = base()
    crea(p, 0, 0, "Anziano")
    p.giocatori[0].mazzo = [CARTE["Granaio"], CARTE["Maiale"], CARTE["Malumaca"]]   # cima: Malumaca
    scelte = []
    p.scegli = lambda p, g, tema, opz: scelte.append(tema) or True    # mette in fondo la carta guardata
    pesca(p, 0)                                                 # pesca Malumaca, poi osserva Maiale
    assert [c.nome for c in p.giocatori[0].mazzo] == ["Maiale", "Granaio"]
    pesca(p, 0)                                                 # seconda pesca del turno: niente Osserva
    assert len(scelte) == 1


def test_anziano_non_osserva_per_la_pesca_avversaria():
    p = base()
    crea(p, 0, 0, "Anziano")
    p.giocatori[0].mazzo = [CARTE["Granaio"], CARTE["Maiale"]]
    p.scegli = lambda p, g, tema, opz: True
    pesca(p, 1)
    assert [c.nome for c in p.giocatori[0].mazzo] == ["Granaio", "Maiale"]


def test_drago_volante_piu_1_piu_1_per_ogni_magia_fino_a_fine_turno():
    p = base()
    d = crea(p, 0, 0, "Drago volante dei novi pensieri")
    gioca(p, 0, "Pietra di Pulsar")
    risolvi_cima(p)
    gioca(p, 0, "Pietra di Howller")
    risolvi_cima(p)
    assert (attacco(d), vita_massima(d)) == (5, 4) and keyword.ha_keyword(d, "Trascendenza")
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert (attacco(d), vita_massima(d)) == (3, 2)


def test_fantamasma_dopo_uno_studio_incorruttibile_e_reliquie_piu_economiche():
    p = base()
    f = crea(p, 0, 0, "Fantamasma")
    emetti(p, Evento("x"))
    assert not keyword.ha_keyword(f, "Incorruttibile")
    f.stati.add("Studiata")
    emetti(p, Evento("x"))
    assert keyword.ha_keyword(f, "Incorruttibile")
    c = CARTE["Pietra di Pulsar"]                               # costo 3 generico
    p.giocatori[0].mano.append(c)
    aggiungi_mana(p, 0, {"Generico": 2})
    abilita.gioca_magia(p, 0, c)
    assert p.giocatori[0].mana.get("Generico", 0) == 0


def test_fantamasma_lo_sconto_si_cumula_e_non_scende_sotto_zero():
    p = base()
    for _ in range(4):
        f = crea(p, 0, 0, "Fantamasma")
        f.stati.add("Studiata")
    c = CARTE["Pietra di Pulsar"]
    p.giocatori[0].mano.append(c)
    abilita.gioca_magia(p, 0, c)                                # costo 3, sconto 4: gratis
    assert len(p.pila) == 1


def test_fantamasma_senza_studio_nessuno_sconto():
    p = base()
    crea(p, 0, 0, "Fantamasma")
    p.giocatori[0].mano.append(CARTE["Pietra di Pulsar"])
    with pytest.raises(AzioneIllegale):
        abilita.gioca_magia(p, 0, CARTE["Pietra di Pulsar"])


def test_fantasma_della_spazzatura_attacco_fino_a_piu_3():
    p = base()
    f = crea(p, 0, 0, "Fantasma della spazzatura")
    for _ in range(5):
        gioca(p, 0, "Pietra di Pulsar")
        risolvi_cima(p)
    assert attacco(f) == 4                                      # 1 + 3, non di più


def test_fantasma_della_spazzatura_non_conta_le_magie_avversarie():
    p = base()
    f = crea(p, 0, 0, "Fantasma della spazzatura")
    p.giocatore_di_turno = 1
    gioca(p, 1, "Pietra di Pulsar")
    assert attacco(f) == 1


def test_soldato_di_pietra_incorruttibile_e_cristallo_alla_morte():
    p = base()
    s = crea(p, 0, 0, "Soldato di pietra")
    assert keyword.ha_keyword(s, "Incorruttibile")
    keyword.sacrifica(p, s)
    assert [o.carta.nome for o in p.giocatori[0].zona_destra] == ["Cristallo di mana"]


def test_stregone_della_solitudine_pesca_se_e_l_unica_creatura_in_lane():
    p = base()
    crea(p, 0, 0, "Stregone della solitudine")
    assert len(p.giocatori[0].mano) == 1
    crea(p, 0, 1, "Anziano")
    crea(p, 0, 1, "Stregone della solitudine")
    assert len(p.giocatori[0].mano) == 1


def _scegli_soldato(p, g, tema, opz):
    if tema != "stregone":
        return opz[0]
    return next(o for o in opz if o and o[0].carta.nome == "Soldato di pietra")


def test_stregone_della_solitudine_alla_prima_pesca_sposta_e_copre_senza_spostamento():
    p = base()
    s = campo.entra_struttura(p, 0, CARTE["Granaio"], 0)
    cr = crea(p, 0, 1, "Soldato di pietra")
    p.scegli = _scegli_soldato
    crea(p, 0, 2, "Stregone della solitudine")                  # entra da solo: pesca, e quella è la prima pesca
    assert cr.coperta_da == s.uid and cr.lane == 0 and not p.giocatori[0].spostamento_usato


def test_stregone_della_solitudine_puo_rifiutare():
    p = base()
    campo.entra_struttura(p, 0, CARTE["Granaio"], 0)
    cr = crea(p, 0, 1, "Soldato di pietra")
    crea(p, 0, 2, "Stregone della solitudine")                  # scelta predefinita: non farlo
    assert cr.coperta_da is None and cr.lane == 1


def test_stregone_della_solitudine_solo_la_prima_pesca_del_turno():
    p = base()
    campo.entra_struttura(p, 0, CARTE["Granaio"], 0)
    crea(p, 0, 2, "Stregone della solitudine")
    cr = crea(p, 0, 1, "Soldato di pietra")
    p.scegli = _scegli_soldato
    pesca(p, 0)
    assert cr.coperta_da is None


def test_studioso_generico_viaggiare_una_volta_per_turno():
    p = base()
    cr = crea(p, 0, 0, "Studioso generico")
    abilita.usa_attivata(p, 0, cr, "viaggia", scelte=2)
    risolvi_cima(p)
    assert cr.lane == 2
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, cr, "viaggia", scelte=1)


# ---- Magie -------------------------------------------------------------------------------

def test_bomba_mentale_scambia_attacco_e_vita_massima():
    p = base()
    cr = crea(p, 0, 0, "Guerriero disonesto")                   # 3/2
    cr.danno = 1                                                # vita attuale 1
    gioca(p, 0, "Bomba mentale", bersagli=[cr])
    risolvi_cima(p)
    assert (attacco(cr), vita_massima(cr)) == (2, 3)
    assert vita_massima(cr) - cr.danno == 1                      # la vita attuale non supera la nuova massima, né cresce


def test_bomba_mentale_attacco_zero_uccide():
    p = base()
    cr = crea(p, 0, 0, "Sismocronimetro alato")                  # 0/1
    gioca(p, 0, "Bomba mentale", bersagli=[cr])
    risolvi_cima(p)
    campo.controlla_morti(p)
    assert p.trova(cr.uid) is None


def test_bomba_mentale_solo_creature_proprie():
    p = base()
    nemica = crea(p, 1, 0, "Anziano")
    gioca(p, 0, "Bomba mentale", bersagli=[nemica])
    risolvi_cima(p)
    assert (attacco(nemica), vita_massima(nemica)) == (1, 1) and nemica.danno == 0
    assert nemica.attacco_perm == 0 and nemica.vita_perm == 0


def test_endocanalizzatore_paga_mente_e_infligge_2_danni():
    p = base()
    reliquia(p, 0, "Endocanalizzatore")
    aggiungi_mana(p, 0, {"Mente": 1})
    pesca(p, 0)
    assert p.giocatori[1].vita == 20 and not p.giocatori[0].mana.get("Mente")


def test_endocanalizzatore_senza_mente_non_fa_niente():
    p = base()
    reliquia(p, 0, "Endocanalizzatore")
    pesca(p, 0)
    assert p.giocatori[1].vita == 22


def test_endocanalizzatore_prima_delle_produzioni_scala_il_mana_dalle_produzioni():
    p = base()
    reliquia(p, 0, "Endocanalizzatore")
    p.fase = "pesca"
    pesca(p, 0)
    assert p.giocatori[1].vita == 20
    p.fase = "produzioni"
    aggiungi_mana(p, 0, {"Mente": 3})
    emetti(p, Evento("produzioni", {"giocatore": 0}))
    assert p.giocatori[0].mana["Mente"] == 2


def test_inciampare_manda_al_cimitero_senza_danno():
    p = base()
    nemica = crea(p, 1, 0, "Anziano")
    gioca(p, 0, "Inciampare", bersagli=[nemica])
    risolvi_cima(p)
    assert p.trova(nemica.uid) is None and CARTE["Anziano"] in p.giocatori[1].cimitero


def test_inciampare_non_puo_bersagliare_un_incorruttibile():
    p = base()
    sasso = crea(p, 1, 0, "Soldato di pietra")
    gioca(p, 0, "Inciampare", bersagli=[sasso])
    risolvi_cima(p)
    assert p.trova(sasso.uid) is sasso


def test_inciampare_indistruttibile_non_lo_ferma():
    p = base()
    nemica = crea(p, 1, 0, "Anziano")
    nemica.keyword.add("Indistruttibile")
    gioca(p, 0, "Inciampare", bersagli=[nemica])
    risolvi_cima(p)
    assert p.trova(nemica.uid) is None


def test_manipolazione_annulla_una_magia_avversaria():
    p = base()
    p.giocatore_di_turno = 1
    voce = gioca(p, 1, "Pietra di Pulsar")
    p.giocatore_di_turno = 0
    gioca(p, 0, "Manipolazione", bersagli=[voce])
    risolvi_cima(p)
    assert voce.annullata
    risolvi_cima(p)
    assert p.giocatori[1].zona_destra == [] and CARTE["Pietra di Pulsar"] in p.giocatori[1].cimitero


def test_manipolazione_annulla_una_creatura_avversaria_mentre_viene_giocata():
    p = base()
    p.giocatore_di_turno = 1
    c = CARTE["Anziano"]
    p.giocatori[1].mano.append(c)
    aggiungi_mana(p, 1, dict(c.costo))
    voce = annuncia(p, 1, c, lane=0)
    p.giocatore_di_turno = 0
    gioca(p, 0, "Manipolazione", bersagli=[voce])
    risolvi_cima(p)
    risolvi_cima(p)
    assert p.giocatori[1].lane[0].creature == [] and c in p.giocatori[1].cimitero


def test_manipolazione_non_annulla_le_proprie_magie():
    p = base()
    voce = gioca(p, 0, "Pietra di Pulsar")
    gioca(p, 0, "Manipolazione", bersagli=[voce])
    risolvi_cima(p)
    assert not voce.annullata


def test_multa_mentale_paga_1_vita_o_viene_distrutta():
    p = base()
    m = reliquia(p, 0, "Multa mentale")
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].vita == 21 and m in p.giocatori[0].zona_destra
    p.sceglie_pagare = lambda p, g, o: False
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].zona_destra == []


def test_multa_mentale_se_l_avversario_non_paga_guadagni_1_vita():
    p = base()
    reliquia(p, 0, "Multa mentale")
    pesca(p, 1)                                                 # l'avversario non ha mana: non può pagare
    assert p.giocatori[0].vita == 23


def test_multa_mentale_se_l_avversario_paga_non_guadagni():
    p = base()
    reliquia(p, 0, "Multa mentale")
    aggiungi_mana(p, 1, {"Luce": 1})
    pesca(p, 1)
    assert p.giocatori[0].vita == 22 and not p.giocatori[1].mana.get("Luce")


def test_pietra_di_howller_un_mana_mente_a_ogni_produzione():
    p = base()
    reliquia(p, 0, "Pietra di Howller")
    inizio_produzioni(p)
    assert p.giocatori[0].mana == {"Mente": 1}


def test_pietra_di_pulsar_due_mana_generico_una_volta_per_turno():
    p = base()
    pietra = reliquia(p, 0, "Pietra di Pulsar")
    abilita.usa_attivata(p, 0, pietra, "mana")
    assert p.giocatori[0].mana == {"Generico": 2}
    with pytest.raises(AzioneIllegale, match="6.4"):
        abilita.usa_attivata(p, 0, pietra, "mana")


def test_porta_sul_futuro_con_il_mazzo_finito_vinci():
    p = base()
    reliquia(p, 0, "Porta sul futuro")
    p.giocatori[0].mazzo = []
    from paesaggio.regole.preparazione import controlla_fine
    esito = controlla_fine(p)
    assert esito.vincitore == 0 and "1.2" in esito.motivo


def test_porta_sul_futuro_con_il_mazzo_non_finito_non_vinci():
    p = base()
    reliquia(p, 0, "Porta sul futuro")
    from paesaggio.regole.preparazione import controlla_fine
    assert controlla_fine(p) is None


# ---- Lo starter intero -----------------------------------------------------------------------

STARTER = {"Agorà dell'agape": 1, "Cava di cristalloidi": 1, "Citta del risentimento": 1,
           "Lago di ghiacciavite": 1, "Monti dei miracoli": 1, "Neroinina di Gulliver": 1,
           "Viadotto qualunque": 1, "Sala studi": 1, "Torre di controllo": 1, "Anziano": 1,
           "Drago volante dei novi pensieri": 2, "Fantamasma": 3, "Fantasma della spazzatura": 3,
           "Soldato di pietra": 1, "Stregone della solitudine": 1, "Studioso generico": 2, "Bomba mentale": 1,
           "Endocanalizzatore": 1, "Inciampare": 1, "Manipolazione": 1, "Multa mentale": 1,
           "Pietra di Howller": 1, "Pietra di Pulsar": 1, "Porta sul futuro": 1}


def test_lo_starter_mente_e_legale_e_implementato():
    from paesaggio.carte.registro import verifica_mazzo
    from paesaggio.config import FormatoPartita
    from paesaggio.regole.preparazione import valida_mazzo
    nomi = [n for n, k in STARTER.items() for _ in range(k)]
    assert len(nomi) == 30
    valida_mazzo(nomi, CARTE, FormatoPartita())
    verifica_mazzo(nomi + ["Fossa Aberrante", "Cristallo di mana"], CARTE)
