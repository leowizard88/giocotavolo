"""Regola 4.17: le creature a 0 vita vanno al cimitero insieme; gli effetti scattano dopo. Regola 6.2: i costi prima."""
import pytest

from aiuti import CARTE
from paesaggio.eventi import iscrivi
from paesaggio.regole import abilita, campo
from paesaggio.regole.campo import attacco, vita_massima
from test_seconda import combatti, cr, tavolo


def vita(c):
    return vita_massima(c) - c.danno


def test_4_17_il_counter_di_chi_muore_non_salva_chi_muore_con_lui():
    p = tavolo()
    a, b, c = (cr(p, 0, 0, n) for n in ("Omino di cioccolata", "Omino di cioccolata", "Omino rosso"))
    a.danno = b.danno = 1
    campo.controlla_morti(p)
    assert list(p.creature()) == [c] and p.giocatori[0].ingranaggi == 5         # 3 + 3, ma se ne tengono 5 (3.11)
    assert (attacco(c), vita(c)) == (c.carta.attacco + 2, c.carta.vita + 2)


@pytest.mark.parametrize("mio", [0, 1])
def test_4_17_quando_si_sceglie_una_lane_non_c_e_nessuno_a_0_vita(mio):
    """Omino del bene e Omino di cioccolata si uccidono a vicenda: la domanda per Omino del male arriva a tavolo pulito."""
    p = tavolo()
    p.giocatori[mio].mazzo = [CARTE["Omino del male"]] + [CARTE["Maiale"]] * 9
    p.giocatore_di_turno = 1 - mio
    attaccante, difensore = cr(p, 1 - mio, 2, "Omino di cioccolata"), cr(p, mio, 2, "Omino del bene")
    visti = []

    def lane(q, g, carta, legali):
        visti.append([(x.carta.nome, vita(x)) for x in q.creature()])
        return legali[0]
    p.scegli_lane = lane
    combatti(p, (attaccante, 2), difesa={attaccante.uid: difensore})
    assert visti == [[]] and [x.carta.nome for x in p.creature()] == ["Omino del male"]


@pytest.mark.parametrize("turno", [0, 1])
def test_2_3_gli_effetti_di_chi_muore_insieme_cominciano_dal_giocatore_di_turno(turno):
    p = tavolo()
    p.giocatore_di_turno = turno
    for g in (0, 1):
        cr(p, g, 0, "Omino di cioccolata").danno = 1
    ordine = []
    iscrivi(p, "creatura_al_cimitero", 0, lambda q, ev: ordine.append(ev.dati["creatura"].controllore))
    campo.controlla_morti(p)
    assert ordine == [turno, 1 - turno]


def test_6_2_i_costi_si_pagano_prima_che_scatti_qualunque_effetto():
    p = tavolo()
    a, b, c = CARTE["Maiale"], CARTE["Cervo felice"], CARTE["Cristallo di Botan"]
    gio = p.giocatori[0]
    gio.mano, gio.mana = [c, a, b], {"Generico": 9, "Mente": 9}
    visto = []
    iscrivi(p, "magia_giocata", 0, lambda q, ev: visto.append(list(gio.mano)))
    abilita.gioca_magia(p, 0, c, extra=[a, b])
    assert visto == [[]] and a in gio.cimitero and b in gio.cimitero


def _domande(p):
    """A ogni scelta segna le creature ancora in campo."""
    morti = []

    def guarda(*_):
        morti.extend(x.carta.nome for x in p.creature())

    def scegli(q, g, tema, opzioni):
        guarda()
        return opzioni[0]
    p.scegli = scegli
    p.sceglie_pagare = lambda q, g, c: guarda() or True
    p.scegli_lane = lambda q, g, c, legali: guarda() or legali[0]
    return morti


def test_5_10_con_letale_il_danno_di_risposta_arriva_prima_degli_effetti_di_chi_muore():
    p = tavolo()
    attaccante, difensore = cr(p, 0, 1, "Omino soldato"), cr(p, 1, 1, "Omino del bene")
    attaccante.keyword.add("Letale")
    attaccante.danno = vita_massima(attaccante) - 1
    p.giocatori[1].mazzo = [CARTE["Omino del male"]] + [CARTE["Maiale"]] * 9
    p.fase, morti = "combattimento", _domande(p)
    combatti(p, (attaccante, 1), difesa={attaccante.uid: difensore})
    assert morti == [] and [x.carta.nome for x in p.creature()] == ["Omino del male"]


def test_5_10_gli_effetti_del_danno_partono_quando_chi_e_morto_ha_lasciato_il_campo():
    """Testuggine temporale pesca quando subisce danno, anche se quel danno la uccide insieme all'attaccante."""
    p = tavolo()
    attaccante, difensore = cr(p, 0, 1, "Maiale"), cr(p, 1, 1, "Testuggine temporale")
    attaccante.danno, difensore.danno = vita_massima(attaccante) - 1, vita_massima(difensore) - 1
    difensore.attacco_perm = 1 - difensore.carta.attacco
    p.giocatori[1].mazzo, p.giocatori[1].mano = [CARTE["Maiale"]] * 9, []
    visti = []
    iscrivi(p, "danno_inflitto", 0, lambda q, ev: visti.append(len(list(q.creature()))))
    combatti(p, (attaccante, 1), difesa={attaccante.uid: difensore})
    assert visti == [0, 0] and len(p.giocatori[1].mano) == 1


def test_7_17_letale_nello_scambio_non_supera_le_protezioni():
    for keyword_sua, resta in (("Indistruttibile", True), ("Liminale", False)):
        p = tavolo()
        attaccante, difensore = cr(p, 0, 1, "Maiale"), cr(p, 1, 1, "Omino obeso")
        attaccante.keyword.add("Letale")
        attaccante.attacco_perm = 1 - attaccante.carta.attacco
        difensore.vita_perm = 9
        difensore.keyword.add(keyword_sua)
        combatti(p, (attaccante, 1), difesa={attaccante.uid: difensore})
        assert (difensore in list(p.creature())) is resta
        assert (CARTE["Omino obeso"] in p.giocatori[1].cimitero) is not resta


def test_4_17_jorren_non_salva_chi_muore_insieme_a_lui():
    p = tavolo()
    altro, j = cr(p, 0, 0, "Maiale"), cr(p, 0, 0, "Jorren di Mira")
    j.danno, altro.danno = vita_massima(j), vita_massima(altro)
    p.scegli = lambda q, g, tema, opzioni: opzioni[-1]
    campo.controlla_morti(p)
    assert not list(p.creature()) and CARTE["Maiale"] in p.giocatori[0].cimitero


def test_8_16_chi_perde_il_bonus_a_fine_turno_muore_prima_delle_scelte_di_fine_turno():
    from paesaggio.regole.turno import svolgi_fase
    p = tavolo("Radura", "Rovine proibite")
    c = cr(p, 0, 0, "Maiale")
    c.vita_temp, c.danno = 1, vita_massima(c)
    morti = _domande(p)
    svolgi_fase(p, "finale", lambda *_: None)
    assert morti == [] and CARTE["Maiale"] in p.giocatori[0].cimitero


def test_coppia_di_omini_ha_gia_i_suoi_valori_quando_scatta_qualcosa():
    p = tavolo()
    a, b, coppia = cr(p, 0, 0, "Omino rosso"), cr(p, 0, 0, "Omino soldato"), CARTE["Coppia di omini"]
    attesi = attacco(a) + attacco(b), vita(a) + vita(b)
    p.giocatori[0].mano, p.giocatori[0].mana = [coppia], {n: 9 for n in ("Generico", "Sangue", "Mente")}
    visti = []
    iscrivi(p, "creatura_entrata", 0, lambda q, ev: visti.append((attacco(ev.dati["creatura"]), vita(ev.dati["creatura"]))))
    abilita.gioca_magia(p, 0, coppia, extra=[a, b], lane=0)
    from paesaggio.regole.pila import risolvi_cima
    risolvi_cima(p)
    assert visti == [attesi]


def test_4_17_chi_entra_con_0_vita_muore_prima_degli_effetti_dell_entrata():
    p = tavolo()
    p.giocatori[0].vegetali = 0
    visti = []
    iscrivi(p, "creatura_entrata", 0, lambda q, ev: visti.append(len(list(q.creature()))))
    campo.entra_creatura(p, 0, CARTE["Florastasia Papvonka"], 0)
    assert visti == [0] and CARTE["Florastasia Papvonka"] in p.giocatori[0].cimitero


def test_florastasia_entra_gia_con_attacco_e_vita_pari_ai_vegetali():
    p = tavolo()
    p.giocatori[0].vegetali, visti = 4, []
    iscrivi(p, "creatura_entrata", 0, lambda q, ev: visti.append((attacco(ev.dati["creatura"]), vita(ev.dati["creatura"]))))
    campo.entra_creatura(p, 0, CARTE["Florastasia Papvonka"], 0)
    assert visti == [(4, 4)]


def test_4_17_fra_un_effetto_di_inizio_turno_e_il_successivo_si_tolgono_i_morti():
    from paesaggio.regole import keyword
    from paesaggio.regole.turno import svolgi_fase
    p = tavolo()
    c, visti = cr(p, 0, 0, "Maiale"), []
    c.danno = vita_massima(c) - 1
    iscrivi(p, "inizio_turno", 0, lambda q, ev: keyword.infliggi_danno(q, None, c, 1))
    iscrivi(p, "inizio_turno", 0, lambda q, ev: visti.append(len(list(q.creature()))))
    svolgi_fase(p, "inizio", lambda *_: None)
    assert visti == [0]


def test_4_17_chi_perde_l_aura_di_chi_muore_lascia_il_campo_prima_degli_effetti():
    p = tavolo()
    aura = next(n for n, x in CARTE.items() if x.tipo == "Creatura" and "Le altre creature" in x.testo and "+1/+1" in x.testo)
    f, m = cr(p, 0, 0, aura), cr(p, 0, 0, "Maiale")
    from paesaggio.eventi import aggiorna
    aggiorna(p)
    assert vita_massima(m) == m.carta.vita + 1
    m.danno, f.danno, visti = m.carta.vita, vita_massima(f), []
    iscrivi(p, "creatura_al_cimitero", 0, lambda q, ev: visti.append(len(list(q.creature()))))
    campo.controlla_morti(p)
    assert visti == [0, 0]


def test_7_8_chi_da_fede_entrando_e_muore_subito_non_blocca_la_mossa():
    from paesaggio.regole import keyword
    p = tavolo()
    iscrivi(p, "creatura_entrata", 0, lambda q, ev: keyword.distruggi(q, ev.dati["creatura"]))
    campo.entra_creatura(p, 0, CARTE["Predicatore"], 0)
    assert not list(p.creature()) and p.giocatori[0].lane[0].fede is None


def test_4_21_florastasia_coperta_muore_prima_degli_effetti_della_copertura():
    p = tavolo()
    p.giocatori[0].vegetali, visti = 4, []
    f = cr(p, 0, 0, "Florastasia Papvonka")
    s = p.metti_struttura(0, 0, CARTE["Sala studi"])
    iscrivi(p, "creatura_coperta", 0, lambda q, ev: visti.append(len(list(q.creature()))))
    campo.copri(p, 0, f, s, gratis=True)
    assert visti == [0] and f.carta in p.giocatori[0].cimitero


def test_1_3_organigramma_non_mette_creature_in_una_struttura_che_non_puo_coprirne():
    p = tavolo()
    campo.gioca_struttura(p, 0, _in_mano(p, "Torre di controllo"), 0)
    m = cr(p, 0, 0, "Maiale")
    p.scegli = lambda q, g, tema, opzioni: opzioni[0]
    o = CARTE["Organigramma della disperazione"]
    p.giocatori[0].mano, p.giocatori[0].mana = [o], {n: 9 for n in ("Generico", *o.costo)}
    abilita.gioca_magia(p, 0, o)
    from paesaggio.regole.pila import risolvi_cima
    risolvi_cima(p)
    assert m not in list(p.creature()) and not p.giocatori[0].lane[0].strutture[0].coperte


def _in_mano(p, nome):
    c = CARTE[nome]
    p.giocatori[0].mano.append(c)
    p.giocatori[0].mana.update({n: 9 for n in ("Generico", *c.costo)})
    return c
