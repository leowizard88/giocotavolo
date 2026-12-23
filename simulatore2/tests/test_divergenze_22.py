"""Task 53: i 5 punti della scheda "Divergenze con il codice" del regolamento (22 dicembre) e i mattoni che servono alle
carte nuove: 3.11, 6.4, 7.40, 8.4, più un costo in vita che decide la partita mentre si paga."""
import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.carte import tutte  # noqa: F401
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import iscrivi
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.mana import aggiungi_ingranaggi, aggiungi_mana, perdi_vita
from paesaggio.regole.preparazione import pesca

VC = "Viadotto qualunque"


def tavolo(terreno=VC):
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            p.metti_terreno(g, i, CARTE[terreno]).dati["entrato_turno"] = 0
        p.giocatori[g].mazzo = [CARTE["Maiale"]] * 12
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
    return p


def crea(p, g, lane, nome, **kw):
    cr = campo.entra_creatura(p, g, CARTE[nome], lane, **kw)
    cr.mal_evocazione = False
    return cr


def eventi(p, tipo):
    visti = []
    for g in (0, 1):
        iscrivi(p, tipo, g, lambda p, e, g=g: visti.append(e.dati) if g == 0 else None)
    return visti


# ---- 3.11 Ingranaggi ----------------------------------------------------------------------------------------------------

def test_3_11_cinque_ingranaggi_senza_contenitori():
    p = tavolo()
    assert p.capacita(0, "ingranaggi") == 5 and p.capacita(0, "vegetali") == 5   # 3.10, dal 23 dicembre
    aggiungi_ingranaggi(p, 0, 3)
    aggiungi_ingranaggi(p, 0, 4)
    assert p.giocatori[0].ingranaggi == 5


def test_3_11_la_capacita_e_5_piu_i_contenitori_e_scende_con_loro():
    p = tavolo()
    s = campo.entra_struttura(p, 0, CARTE["Fonderia BioTech"], 0)
    campo.entra_struttura(p, 0, CARTE["Raffinamento BioTech"], 1)
    assert p.capacita(0, "ingranaggi") == 35
    aggiungi_ingranaggi(p, 0, 40)
    assert p.giocatori[0].ingranaggi == 35
    campo._cade(p, s)
    assert p.giocatori[0].ingranaggi == 25                       # 3.12


def test_3_11_gli_ingranaggi_oltre_la_capacita_non_contano_come_ottenuti():
    """L'esempio del regolamento: Anna ha 4 ingranaggi e ne riceve 3, ne tiene 1."""
    p = tavolo()
    p.giocatori[0].ingranaggi = 4
    visti = eventi(p, "ingranaggi_ottenuti")
    aggiungi_ingranaggi(p, 0, 3)
    aggiungi_ingranaggi(p, 0, 3)
    assert [(d["giocatore"], d["quantita"]) for d in visti] == [(0, 1)] and p.giocatori[0].ingranaggi == 5


# ---- 6.4 La prima volta in un turno ----------------------------------------------------------------------------------------

def test_6_4_anziano_entrato_dopo_la_prima_pesca_non_scatta():
    """L'esempio del regolamento: Anna pesca nella fase Pesca, poi gioca Anziano e pesca di nuovo."""
    p = tavolo()
    chieste = []
    p.scegli = lambda p, g, tema, o: chieste.append(tema) or o[0]
    pesca(p, 0)
    crea(p, 0, 0, "Anziano")
    pesca(p, 0)
    assert chieste == []
    p.turno += 1                                                 # turno avversario: è la prima pesca di quel turno
    pesca(p, 0)
    pesca(p, 0)
    assert chieste == ["osserva_in_fondo"]


def test_6_4_le_pesche_dell_altro_non_contano():
    p = tavolo()
    chieste = []
    p.scegli = lambda p, g, tema, o: chieste.append(g) or o[0]
    crea(p, 0, 0, "Anziano")
    pesca(p, 1)
    pesca(p, 0)
    assert chieste == [0]


def test_6_4_stregone_entrato_dopo_la_prima_pesca_non_scatta():
    p = tavolo()
    chieste = []
    p.scegli = lambda p, g, tema, o: chieste.append(tema) or o[0]
    campo.entra_struttura(p, 0, CARTE["Granaio"], 1)
    crea(p, 0, 1, "Maiale")
    pesca(p, 0)
    crea(p, 0, 0, "Stregone della solitudine")                   # da solo nella lane: pesca, ed è la seconda pesca
    assert "stregone" not in chieste


# ---- 7.40 Educazione ---------------------------------------------------------------------------------------------------------

def assalto(p, *attaccanti, difese=None):
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(c.uid, c.lane) for c in attaccanti], difese or {})


def educata(p, nome="Maiale", lane=0):
    cr = crea(p, 0, lane, nome)
    cr.keyword.add("Educazione")
    return cr


def test_7_40_chi_e_attaccato_puo_pagare_2_mana_qualsiasi_per_annullare():
    p = tavolo()
    cr, vita = educata(p), p.giocatori[1].vita
    aggiungi_mana(p, 1, {"Mente": 1, "Botanico": 2})
    chiesto = []
    p.sceglie_pagare = lambda p, g, o: chiesto.append((g, o)) or True
    assalto(p, cr)
    assert chiesto == [(1, cr)] and p.giocatori[1].vita == vita and sum(p.giocatori[1].mana.values()) == 1


def test_7_40_senza_mana_o_senza_voglia_l_attacco_continua():
    for mana, voglia in (({"Mente": 1}, True), ({"Mente": 2}, False)):
        p = tavolo()
        cr, vita = educata(p), p.giocatori[1].vita
        aggiungi_mana(p, 1, mana)
        p.sceglie_pagare = lambda p, g, o, v=voglia: v
        assalto(p, cr)
        assert p.giocatori[1].vita == vita - campo.attacco(cr) and p.giocatori[1].mana == mana


def test_7_40_si_decide_prima_dei_difensori():
    p = tavolo()
    cr = educata(p)
    crea(p, 1, 0, "Maiale")
    aggiungi_mana(p, 1, {"Mente": 2})
    chieste = []
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(cr.uid, 0)], lambda p, attacchi: chieste.append(attacchi) or {})
    assert chieste == []                                        # nessun attacco rimasto da difendere


def test_7_40_chi_paga_annulla_anche_il_secondo_attacco_di_doppio_colpo():
    p = tavolo()
    cr, vita = educata(p), p.giocatori[1].vita
    cr.keyword.add("Doppio colpo")
    aggiungi_mana(p, 1, {"Mente": 5})
    chiesto = []
    p.sceglie_pagare = lambda p, g, o: chiesto.append(g) or True
    assalto(p, cr)
    assert chiesto == [1] and p.giocatori[1].vita == vita and p.giocatori[1].mana == {"Mente": 3}


def test_7_40_chi_non_paga_il_primo_attacco_puo_annullare_il_secondo():
    p = tavolo()
    cr, vita = educata(p), p.giocatori[1].vita
    cr.keyword.add("Doppio colpo")
    aggiungi_mana(p, 1, {"Mente": 5})
    risposte = [False, True]
    p.sceglie_pagare = lambda p, g, o: risposte.pop(0)
    assalto(p, cr)
    assert risposte == [] and p.giocatori[1].vita == vita - campo.attacco(cr)


def test_5_7_un_attacco_annullato_non_ha_un_secondo_attacco():
    p = tavolo()
    cr = crea(p, 0, 0, "Maiale")
    cr.keyword.add("Doppio colpo")
    visti = eventi(p, "attacco_dichiarato")
    iscrivi(p, "attacco_dichiarato", 1, lambda p, e: setattr(e.dati["attacco"], "annullato", True))
    assalto(p, cr)
    assert [d["secondo"] for d in visti] == [False]


# ---- 8.4 Colpi ---------------------------------------------------------------------------------------------------------------

def test_8_4_il_testo_di_landa_laida_parla_di_colpi():
    testo = CARTE["Landa Laida"].testo
    assert "cadono con 1 colpo in meno" in testo and "punto difesa" not in testo


def test_8_4_nessuna_carta_usa_punto_difesa():
    assert [c.nome for c in CARTE.values() if "punto difesa" in c.testo or "punti difesa" in c.testo] == []


# ---- 3.8 e 1.10: la partita può finire mentre si paga ----------------------------------------------------------------------------

def test_1_10_se_si_perde_pagando_i_costi_l_abilita_non_parte():
    """Chi va sotto 0 vita mentre paga (un sacrificio che fa scattare una perdita di vita) ha già perso: l'abilità non si
    annuncia e non è un'azione illegale."""
    p = tavolo()
    p.giocatori[0].vita = 2
    o = abilita.crea_token_oggetto(p, 0, CARTE["Miracolo"])
    p.giocatori[0].cimitero.append(CARTE["Maiale"])
    from paesaggio.carte.registro import Attivata
    o.dati["attivate_extra"] = [Attivata("prova", lambda p, o, voce, s: pytest.fail("non doveva risolversi"),
                                         costo_extra=lambda p, g, o, s, esegui: not esegui or perdi_vita(p, 0, 4) or True)]
    assert abilita.usa_attivata(p, 0, o, "prova") is None
    assert p.esito is not None and p.esito.vincitore == 1 and p.pila == []


def test_1_10_se_si_perde_sacrificando_per_la_centrale_il_robot_non_viene_annunciato():
    from paesaggio.carte.meccanico import gioca_robot_con_centrale
    p = tavolo()
    p.giocatori[0].vita = 2
    p.metti_terreno(0, 2, CARTE["Centrale di produzione R-13"])
    s, vittima = campo.entra_struttura(p, 0, CARTE["Granaio"], 0), crea(p, 0, 0, "Maiale")
    campo.copri(p, 0, vittima, s, gratis=True)
    iscrivi(p, "creatura_al_cimitero", 0, lambda p, e: perdi_vita(p, 0, 4))
    robot = next(c for c in CARTE.values() if "Robot" in c.sottotipi and c.costo.get("Meccanico") and not c.leggendaria)
    p.giocatori[0].mano.append(robot)
    aggiungi_mana(p, 0, dict(robot.costo))
    assert gioca_robot_con_centrale(p, 0, robot, 0, [vittima]) is None
    assert p.esito.vincitore == 1 and p.pila == []


def test_1_10_se_si_perde_facendo_il_mana_l_azione_si_ferma():
    from paesaggio.azioni import Azione, applica
    p = tavolo()
    p.giocatori[0].vita = 1
    o = abilita.crea_token_oggetto(p, 0, CARTE["Cristallo di mana"])
    c = CARTE["Maiale"]
    p.giocatori[0].mano.append(c)
    from paesaggio.carte.registro import Attivata
    o.dati["attivate_extra"] = [Attivata("sangue", lambda p, o, voce, s: perdi_vita(p, 0, 3), di_mana=True)]
    applica(p, Azione("gioca", carta="Maiale", lane=0, mana=(Azione("attivata", uid=o.uid, nome="sangue"),)))
    assert p.esito.vincitore == 1 and c in p.giocatori[0].mano


# ---- 7.8 e 8.9: che cosa è una distruzione per la Fede -------------------------------------------------------------------------------

def con_fede(p, stadio=2):
    a, b = crea(p, 0, 1, "Maiale"), crea(p, 0, 1, "Maiale")
    keyword.dai_fede(p, 0, 1)
    p.giocatori[0].lane[1].fede["stadio"] = stadio
    return a, b


def fine_turno(p, g=0):
    from paesaggio.eventi import Evento, emetti
    emetti(p, Evento("fine_turno", {"giocatore": g}))


@pytest.mark.parametrize("come, atteso", [(keyword.sacrifica, "Devoto"), (keyword.manda_al_cimitero, "Devoto"),
                                          (campo.esilia, "Devoto"), (keyword.distruggi, "Agnostico")])
def test_7_8_solo_una_distruzione_riporta_ad_agnostico(come, atteso):
    p = tavolo()
    a, _ = con_fede(p)
    come(p, a)
    fine_turno(p)
    assert keyword.stadio_fede(p, 0, 1) == atteso


def test_7_8_una_creatura_uccisa_dai_danni_e_distrutta():
    p = tavolo()
    a, _ = con_fede(p)
    keyword.infliggi_danno(p, None, a, 9)
    campo.controlla_morti(p)
    fine_turno(p)
    assert keyword.stadio_fede(p, 0, 1) == "Agnostico"


def test_7_8_la_fede_scompare_subito_se_non_restano_creature():
    p = tavolo()
    a, b = con_fede(p)
    campo.esilia(p, a)
    assert keyword.stadio_fede(p, 0, 1) == "Credente"
    campo.esilia(p, b)
    assert keyword.stadio_fede(p, 0, 1) is None


# ---- mattoni: un fatto, una funzione, un evento ----------------------------------------------------------------------------------------

def test_8_13_mettere_un_counter_piu_uno_e_un_fatto_solo():
    p = tavolo()
    cr = crea(p, 0, 0, "Maiale")
    a, v = campo.attacco(cr), campo.vita_massima(cr)
    visti = eventi(p, "counter_messi")
    campo.metti_counter(p, cr, 2)
    assert (campo.attacco(cr), campo.vita_massima(cr)) == (a + 2, v + 2)
    assert [(d["creatura"], d["quantita"]) for d in visti] == [(cr, 2)]


def test_8_7_una_cura_conta_solo_se_toglie_danno():
    p = tavolo()
    cr = crea(p, 0, 0, "Maiale")
    visti = eventi(p, "creatura_curata")
    assert campo.cura_creatura(p, cr) == 0 and visti == []
    cr.danno = 1
    assert campo.cura_creatura(p, cr, 3) == 1 and cr.danno == 0
    assert [(d["creatura"], d["quantita"]) for d in visti] == [(cr, 1)]


def test_7_30_salute_e_una_cura():
    p = tavolo()
    s, cr = campo.entra_struttura(p, 0, CARTE["Granaio"], 0), crea(p, 0, 0, "Maiale")
    campo.copri(p, 0, cr, s, gratis=True)
    cr.keyword.add("Salute")
    cr.danno = 1
    visti = eventi(p, "creatura_curata")
    fine_turno(p)
    assert cr.danno == 0 and len(visti) == 1


@pytest.mark.parametrize("come", [keyword.sacrifica, campo.esilia, campo.torna_in_mano])
def test_lasciare_il_campo_e_cimitero_esilio_o_mano(come):
    from paesaggio.carte.registro import _EFFETTI, EffettiCarta
    p = tavolo()
    cr = crea(p, 0, 0, "Maiale")
    crea(p, 0, 1, "Mecenate erbivoro")
    visti, vecchio, vecchio2 = [], _EFFETTI.get("Maiale"), _EFFETTI.get("Mecenate erbivoro")
    _EFFETTI["Maiale"] = EffettiCarta(lascia=lambda p, c: visti.append(("io", c)))
    _EFFETTI["Mecenate erbivoro"] = EffettiCarta(inneschi={"lascia_campo": lambda p, o, e: visti.append(("altro", e.dati["creatura"]))})
    try:
        come(p, cr)
    finally:
        for n, e in (("Maiale", vecchio), ("Mecenate erbivoro", vecchio2)):
            if e is None:
                del _EFFETTI[n]
            else:
                _EFFETTI[n] = e
    assert sorted(x for x, _ in visti) == ["altro", "io"] and all(c is cr for _, c in visti)


def test_7_21_il_ritorno_di_ossessione_non_e_lasciare_il_campo():
    p = tavolo()
    cr = crea(p, 0, 0, "Maiale")
    cr.keyword.add("Ossessione")
    cr.attacco_perm = 5
    visti = eventi(p, "creatura_al_cimitero")
    keyword.sacrifica(p, cr)
    assert visti == [] and p.trova(cr.uid) is cr


def test_5_7_gli_attacchi_a_una_lane_sono_un_fatto_solo():
    p = tavolo()
    a, b, c = crea(p, 0, 0, "Maiale"), crea(p, 0, 0, "Maiale"), crea(p, 0, 1, "Maiale")
    b.keyword.add("Sorpassare")
    visti = eventi(p, "lane_attaccata")
    assalto(p, a, b, c)
    assert [(d["lane"], [x.attaccante_uid for x in d["attacchi"]]) for d in visti] == [(0, [a.uid]), (1, [c.uid])]


def test_una_creatura_che_un_effetto_esilia_invece_di_morire():
    p = tavolo()
    cr = crea(p, 1, 0, "Maiale")
    cr.keyword.add("Ossessione")
    cr.attacco_perm = 5
    keyword.danno_che_esilia(p, None, cr, 10)
    campo.controlla_morti(p)
    assert p.trova(cr.uid) is None and [c.nome for c in p.giocatori[1].esilio] == ["Maiale"]
    assert p.giocatori[1].cimitero == []


def test_una_creatura_che_sopravvive_al_danno_che_esilia_poi_muore_normalmente():
    p = tavolo()
    cr = crea(p, 1, 0, "Maiale")
    cr.vita_perm = 20
    keyword.danno_che_esilia(p, None, cr, 10)
    campo.controlla_morti(p)
    keyword.sacrifica(p, cr)
    assert [c.nome for c in p.giocatori[1].cimitero] == ["Maiale"]


def test_4_9_un_abilita_illegale_resta_illegale():
    p = tavolo()
    o = abilita.crea_token_oggetto(p, 0, CARTE["Miracolo"])
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, o, "rianima")


# ---- l'IA --------------------------------------------------------------------------------------------------------------------------

def _difende(p, attaccante, g=1):
    from paesaggio.ia.scelte import paga_predefinito
    return paga_predefinito(p, g, attaccante)


def test_ia_educazione_si_paga_perche_il_mana_avanzato_brucia():
    p = tavolo()
    aggiungi_mana(p, 1, {"Mente": 2})
    assert _difende(p, educata(p))
    p.giocatori[1].vita = 2                                      # con poca vita conviene ancora di più
    assert _difende(p, educata(p))


def test_ia_educazione_non_si_paga_se_un_difensore_vince_lo_scambio_o_se_l_attacco_e_zero():
    p = tavolo()
    aggiungi_mana(p, 1, {"Mente": 2})
    cr = educata(p)
    grosso = crea(p, 1, 0, "Maiale")
    grosso.attacco_perm = grosso.vita_perm = 9
    assert not _difende(p, cr)
    grosso.stati.add("Sospesa")
    assert _difende(p, cr)
    cr.attacco_perm = -9
    assert not _difende(p, cr)


def test_ia_educazione_abbassa_il_valore_di_chi_la_subisce():
    from paesaggio.ia.valutazione import valuta
    from paesaggio.ia.vista import vista_di
    p = tavolo()
    cr = crea(p, 0, 0, "Maiale")
    prima = valuta(vista_di(p, 1))
    cr.keyword.add("Educazione")
    assert valuta(vista_di(p, 1)) > prima


def test_ia_una_creatura_che_non_si_potra_mantenere_in_ingranaggi_vale_meno():
    from paesaggio.ia.valutazione import valuta
    from paesaggio.ia.vista import vista_di
    p = tavolo()
    for i in range(2):
        crea(p, 0, i, "Maiale").dati["mantenimento"] = {"costo": {"ingranaggi": 1}, "tipo": "normale", "cumulativo": False}
    p.giocatori[0].ingranaggi = 2
    pieno = valuta(vista_di(p, 0))
    p.giocatori[0].ingranaggi = 1
    uno = valuta(vista_di(p, 0))
    p.giocatori[0].ingranaggi = 0
    zero = valuta(vista_di(p, 0))
    assert pieno - uno > 1 and uno - zero > 1                    # più del valore dell'ingranaggio stesso (0,15)


def test_ia_attacca_sapendo_che_l_altro_puo_annullare():
    """Provando un attacco l'IA vede che chi si difende ha 2 mana per annullarlo."""
    from paesaggio.azioni import Azione
    from paesaggio.ia.rapida import IARapida
    p = tavolo()
    cr = educata(p)
    p.fase = "combattimento"
    ia = IARapida(1, 0, ["Maiale"] * 30)
    a = Azione("attacco", dati=((cr.uid, 0, "giocatore"),))
    libero = ia.valore_dopo(p, a)
    aggiungi_mana(p, 1, {"Mente": 2})
    assert ia.valore_dopo(p, a) < libero


def test_7_22_anziano_fa_vedere_la_carta_che_si_puo_mettere_in_fondo():
    p = tavolo()
    crea(p, 0, 0, "Anziano")
    viste = []
    p.scegli = lambda p, g, tema, o: viste.append(list(o)) or o[1]
    p.giocatori[0].mazzo[-2:] = [CARTE["Emorragia"], CARTE["Maiale"]]
    pesca(p, 0)
    assert viste == [[None, CARTE["Emorragia"]]] and p.giocatori[0].mazzo[0] is CARTE["Emorragia"]
