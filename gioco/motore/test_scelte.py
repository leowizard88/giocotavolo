"""Le scelte che il regolamento lascia alla persona e i momenti in cui può agire, attraverso la sessione: 2.3, 3.2, 5.10,
6.2, 6.3, 6.6. La domanda arriva solo se cambia qualcosa; con "Chiedimi sempre" arriva comunque."""
import json
import random

import pytest
from paesaggio.stato import CartaInCampo
from paesaggio.regole import abilita
from paesaggio.dati import carica_carte, percorso_carte_predefinito
from sessione import FASI, Sessione, costi_scritti
from test_sessione import MAZZI, fino_ad_azione, risposta_a_caso, umani


def tavolo(fase, seme=1, **config):
    """Una partita fra due persone portata all'inizio di una fase, senza carte in mano né in campo: (sessione, chi è di turno)."""
    s = umani(seme)
    g = fino_ad_azione(s)["domanda"]["g"]
    for gio in s.p.giocatori:
        gio.mano, gio.mana = [], {}
        for i, ln in enumerate(gio.lane):
            if ln.terreno is None:
                s.p.metti_terreno(gio.idx, i, s.carte["Praterie"])
            ln.creature.clear()
    s.p.turno, s.p.fase = 7, fase
    s.sempre.update(config.get("sempre", {}))
    s.fase_i, s.dentro = FASI.index(fase), False
    return s, g


def parti(s):
    s.domanda = None
    s._istantanea()
    return s.avanza()["domanda"]


def fino(s, d, tipo, massimo=40):
    """Passa finché arriva una domanda di quel tipo; restituisce (domanda, quelle passate)."""
    viste = []
    for _ in range(massimo):
        if d is None or d["tipo"] == tipo:
            return d, viste
        viste.append(d)
        s.rispondi(d["n"], {"passa": True})
        d = s.avanza()["domanda"]
    return None, viste


def copri(p, cr, struttura):
    cr.coperta_da = struttura.uid
    struttura.coperte.append(cr)


# ---- 2.3 ----------------------------------------------------------------------------------------------------------------

def due_effetti(vegetali):
    """Campo agricolo dà 1 vegetale; Pietra di Shekara dà 1 mana, o 2 con 10 vegetali: con 9 vegetali l'ordine conta."""
    from paesaggio.stato import CartaInCampo
    s, g = tavolo("produzioni")
    p = s.p
    p.giocatori[g].lane[0].terreno = None
    p.metti_terreno(g, 0, s.carte["Campo agricolo"])
    p.metti_creatura(g, 0, s.carte["Agricoltore solitario"])
    for i in range(2):
        p.metti_struttura(g, i, s.carte["Sede del seme"]).capacita["vegetali"] = 10
    p.giocatori[g].reliquiario.append(CartaInCampo(s.carte["Pietra di Shekara"], p.uid(), g, g, coperta=False))
    p.giocatori[g].vegetali = vegetali
    return s, g


@pytest.mark.parametrize("prima,mana", [("Campo agricolo", 2), ("Pietra di Shekara", 1)])
def test_2_3_la_persona_ordina_i_suoi_effetti_simultanei(prima, mana):
    s, g = due_effetti(9)
    d = parti(s)
    assert (d["tipo"], d["tema"], d["g"]) == ("ordina", "inneschi", g)
    nomi = [v["carta"] for v in d["voci"]]
    assert sorted(nomi) == ["Campo agricolo", "Pietra di Shekara"] and all(v["uid"] for v in d["voci"])
    i = nomi.index(prima)
    s.rispondi(d["n"], {"ordine": [i, 1 - i]})
    passi = s.avanza()["passi"]
    dai_terreni = sum(x["dati"][g]["mana"].get("Botanico", 0) for x in passi if x["tipo"] == "produzione_terreno")
    assert s.p.giocatori[g].mana["Botanico"] - dai_terreni == mana


def test_2_3_se_l_ordine_non_cambia_niente_non_si_chiede():
    s, g = due_effetti(3)
    assert parti(s)["tipo"] != "ordina"


# ---- 5.10 ---------------------------------------------------------------------------------------------------------------

def scambi():
    """Chi muore per primo dà +1/+1 all'altro Guerriero: se il suo scambio viene prima, l'altro sopravvive."""
    s, g = tavolo("combattimento")
    p = s.p
    a = p.metti_creatura(g, 0, s.carte["Guerriero divergente"])
    b = p.metti_creatura(g, 1, s.carte["Urlatore onesto"])
    for cr in (a, b):
        cr.mal_evocazione = False
        cr.counter.clear()
        cr.dati.clear()
    dif = [p.metti_creatura(1 - g, i, s.carte["Maiale"]) for i in (0, 1)]
    dif[0].attacco_perm = 20
    dif[1].attacco_perm = b.carta.vita - dif[1].carta.attacco             # lo uccide, se non ha ancora il +1/+1
    return s, g, a, b, dif


@pytest.mark.parametrize("prima_a", [True, False])
def test_5_10_chi_attacca_ordina_gli_scambi(prima_a):
    s, g, a, b, dif = scambi()
    d = parti(s)
    assert d["tipo"] == "attacco"
    s.rispondi(d["n"], {"attacchi": [[cr.uid, *d["attaccanti"][str(cr.uid)][0]] for cr in (a, b)]})
    d = s.avanza()["domanda"]
    assert d["tipo"] == "difesa"
    s.rispondi(d["n"], {"difese": {str(a.uid): dif[0].uid, str(b.uid): dif[1].uid}})
    d, _ = fino(s, s.avanza()["domanda"], "ordina")
    assert (d["tema"], d["g"]) == ("scambi", g) and {v["uid"] for v in d["voci"]} == {a.uid, b.uid}
    i = next(i for i, v in enumerate(d["voci"]) if v["uid"] == (a.uid if prima_a else b.uid))
    s.rispondi(d["n"], {"ordine": [i, 1 - i]})
    s.avanza()
    assert (s.p.trova(b.uid) is not None) == prima_a


# ---- 3.2 ----------------------------------------------------------------------------------------------------------------

def paga_generico(mano, sempre=False):
    s, g = tavolo("principale")
    s.sempre[g] = sempre
    generica = next(c for c in sorted(s.carte.values(), key=lambda c: c.nome) if c.tipo == "Creatura" and not c.fuori_mazzo
                    and c.costo == {"Generico": 2} and "Costo aggiuntivo" not in c.testo)
    s.p.giocatori[g].mano = [generica, *[s.carte[n] for n in mano]]
    s.p.giocatori[g].mana = {"Luce": 2, "Sangue": 2}
    d = parti(s)
    s.rispondi(d["n"], {"azione": next(a["i"] for a in d["azioni"] if a["carta"] == generica.nome)})
    return s, g, s.avanza()["domanda"]


def carte_da(s_carte, elemento):
    return next(n for n, c in sorted(s_carte.items()) if c.costo.get(elemento, 0) >= 2 and not c.fuori_mazzo
                and set(c.costo) <= {elemento, "Generico"})


def test_3_2_la_persona_sceglie_con_quale_mana_pagare_se_le_serve():
    carte = umani(1).carte
    luce, sangue = carte_da(carte, "Luce"), carte_da(carte, "Sangue")
    s, g, d = paga_generico([luce, sangue])
    assert (d["tipo"], d["tema"], d["g"]) == ("scelta", "pagamento", g)
    i = next(i for i, o in enumerate(d["opzioni"]) if o["mana"] == {"Luce": 2})
    s.rispondi(d["n"], {"scelta": i})
    s.avanza()
    assert s.p.giocatori[g].mana == {"Luce": 2}


def test_3_2_se_serve_un_solo_elemento_se_lo_tiene_da_se():
    sangue = carte_da(umani(1).carte, "Sangue")
    s, g, d = paga_generico([sangue])
    assert d["tipo"] == "azione" and s.p.giocatori[g].mana == {"Sangue": 2}


def test_3_2_chiedimi_sempre_chiede_anche_allora():
    s, g, d = paga_generico([carte_da(umani(1).carte, "Sangue")], sempre=True)
    assert d["tema"] == "pagamento"


# ---- 4.3: l'elemento della Radura -----------------------------------------------------------------------------------------

def radura(elementi, sempre=False, altro=None):
    """Fase Produzioni di chi ha la Radura e un mazzo di quegli elementi: (sessione, chi è di turno, prima domanda)."""
    s, g = tavolo("produzioni")
    p = s.p
    s.sempre[g] = sempre
    for i, nome in enumerate(["Radura", altro, None]):
        p.giocatori[g].lane[i].terreno = None
        if nome:
            p.metti_terreno(g, i, s.carte[nome]).dati["entrato_turno"] = 0
    p.giocatori[g].mazzo = [s.carte[carte_da(s.carte, e)] for e in elementi for _ in range(4)]
    p.giocatori[g].cimitero = []
    return s, g, parti(s)


def test_4_3_con_un_mazzo_di_due_elementi_la_persona_sceglie_a_ogni_turno():
    s, g, d = radura(["Luce", "Mente"])
    assert (d["tipo"], d["tema"], d["g"], d["carta"], d["lane"]) == ("scelta", "produce", g, "Radura", 0)
    assert d["titolo"] == "Radura: che mana produce?"
    assert [o["testo"] for o in d["opzioni"]] == ["Sangue", "Luce", "Meccanico", "Mente", "Botanico"]
    assert [o["testo"] for o in d["opzioni"] if o["serve"]] == ["Luce", "Mente"]
    s.rispondi(d["n"], {"scelta": 3})
    s.avanza()
    assert s.p.giocatori[g].mana == {"Mente": 2}


def test_4_3_se_serve_un_elemento_solo_lo_produce_da_se():
    s, g, d = radura(["Meccanico"])
    assert d.get("tema") != "produce"
    assert s.p.giocatori[g].mana == {"Meccanico": 2}


def test_4_3_chiedimi_sempre_chiede_anche_allora():
    s, g, d = radura(["Meccanico"], sempre=True)
    while d["tipo"] == "risposta":
        s.rispondi(d["n"], {"passa": True})
        d = s.avanza()["domanda"]
    assert d["tema"] == "produce" and [o["testo"] for o in d["opzioni"] if o["serve"]] == ["Meccanico"]


def test_4_3_ogni_terreno_a_scelta_ha_la_sua_domanda_con_il_suo_nome():
    s, g, d = radura(["Luce", "Mente"], altro="Frutteto del tutto")
    assert (d["carta"], d["lane"]) == ("Radura", 0)
    s.rispondi(d["n"], {"scelta": 1})
    d = s.avanza()["domanda"]
    assert (d["tema"], d["carta"], d["lane"]) == ("produce", "Frutteto del tutto", 1)
    assert d["vista"]["giocatori"][g]["mana"] == {"Luce": 2}            # si sceglie sapendo il mana che c'è già


# ---- 6.3 ----------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("fa_mana", [True, False])
def test_6_3_davanti_a_un_mantenimento_la_persona_puo_fare_mana(fa_mana):
    from paesaggio.regole import abilita, campo
    s, g = tavolo("mantenimenti_normali")
    golem = campo.entra_creatura(s.p, g, s.carte["Golem schizofrenico"], 0)
    abilita.crea_cristalli(s.p, g, 1, "prova")
    d = parti(s)
    assert (d["tipo"], d["tema"], d["carta"]) == ("scelta", "mana", "Golem schizofrenico")
    assert d["opzioni"][-1] == {"testo": "Non pagare"} and d["costo"] == {"Generico": 1}
    s.rispondi(d["n"], {"scelta": 0 if fa_mana else len(d["opzioni"]) - 1})
    s.avanza()
    assert (s.p.trova(golem.uid) is not None) == fa_mana


# ---- 6.2: i momenti in cui si può agire a pila vuota -------------------------------------------------------------------


def test_6_3_l_ia_usa_un_cristallo_e_la_persona_lo_vede():
    """L'avversario fa mana per giocare una creatura: prima si vede il Cristallo usato, poi la carta giocata."""
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": "sangue"}, {"tipo": "ia", "mazzo": "botanico", "livello": "normale"}], "seme": 3})
    fino_ad_azione(s)
    p = s.p
    for gio in p.giocatori:
        gio.mano, gio.mana, gio.reliquiario = [], {}, []
        for i, ln in enumerate(gio.lane):
            ln.creature.clear()
            if ln.terreno is None:
                p.metti_terreno(gio.idx, i, s.carte["Praterie"])
            ln.terreno.carta = s.carte["Praterie"]
    p.turno, p.fase, p.giocatore_di_turno = 8, "secondaria", 1
    p.giocatori[1].mano, p.giocatori[1].mana = [s.carte["Bombospino"]], {"Meccanico": 1}
    abilita.crea_cristalli(p, 1, 1, "prova")
    s.fase_i, s.dentro, s.domanda = FASI.index("secondaria"), False, None
    s._istantanea()
    passi = [x for x in s.pacchetto(s.avanza(), 0)["passi"] if x["tipo"] == "mossa"]
    assert [x["dati"]["carta"] for x in passi][:2] == ["Cristallo di mana", "Bombospino"]
    assert s.p.giocatori[1].reliquiario == [] and s.p.giocatori[1].mana == {}


def con_una_rapida(sempre=False):
    s, g = tavolo("principale")
    s.p.giocatori[1 - g].mano = [s.carte["Emorragia"]]
    s.p.giocatori[1 - g].mana = {"Sangue": 3}
    s.p.metti_creatura(g, 0, s.carte["Maiale"])
    s.sempre[1 - g] = sempre
    return s, g


def test_6_2_a_fine_turno_l_avversario_puo_giocare_una_rapida():
    s, g = con_una_rapida()
    s.p.giocatori[g].mano, s.p.giocatori[g].mana = [s.carte["Maiale"]], {"Botanico": 9}
    d = parti(s)
    s.rispondi(d["n"], {"fine_turno": True})
    d = s.avanza()["domanda"]
    assert (d["tipo"], d["g"], d["vista"]["fase"], d["pila"]) == ("risposta", 1 - g, "secondaria", [])
    s.rispondi(d["n"], {"azione": next(a["i"] for a in d["azioni"] if a["carta"] == "Emorragia")})
    d = s.avanza()["domanda"]
    assert not s.p.giocatori[g].lane[0].creature                        # il danno è arrivato
    assert d["g"] == g and d["tipo"] == "azione" and d["fase"] == "secondaria"      # e la Secondaria continua


def test_6_2_con_un_attaccante_pronto_si_puo_agire_prima_del_combattimento():
    s, g = con_una_rapida()
    s.p.giocatori[g].lane[0].creature[0].mal_evocazione = False
    d = parti(s)
    s.rispondi(d["n"], {"fine_turno": True})
    d = s.avanza()["domanda"]
    assert (d["tipo"], d["g"], d["vista"]["fase"]) == ("risposta", 1 - g, "principale")


def test_6_2_chiedimi_sempre_si_ferma_anche_all_inizio_del_turno():
    for sempre in (False, True):
        s, g = con_una_rapida(sempre)
        s.fase_i = -1                                                  # il turno nuovo è di chi ha la rapida
        s.p.giocatori[1 - g].mano = [s.carte["Emorragia"]]
        s.p.giocatore_di_turno = g
        d = parti(s)
        momenti = [(x["tipo"], x["vista"]["fase"]) for x in (d,) if x]
        assert (("risposta", "inizio") in momenti) == sempre, momenti


def test_chiedimi_sempre_si_accende_da_una_risposta_senza_perdere_il_filo():
    s, g = con_una_rapida()
    d = parti(s)
    s.rispondi(d["n"], {"sempre": True, "passa": True})
    assert s.sempre[g] is True
    s.avanza()
    assert s.vista(g)["sempre"] is True and s.vista(1 - g)["sempre"] is False


# ---- 6.6: rispondere a un Innesco ----------------------------------------------------------------------------------------

def test_6_6_l_innesco_di_una_carta_coperta_si_vede_senza_nome():
    s, g = tavolo("inizio")
    p = s.p
    cr = p.metti_creatura(g, 0, s.carte["Agricoltore solitario"])
    casa = p.metti_struttura(g, 0, s.carte["Sede del seme"])
    casa.capacita["vegetali"] = 10
    copri(p, cr, casa)
    p.giocatori[1 - g].mano, p.giocatori[1 - g].mana = [s.carte["Emorragia"]], {"Sangue": 3}
    p.metti_creatura(g, 1, s.carte["Maiale"])
    p.giocatore_di_turno = g
    d = parti(s)
    assert (d["tipo"], d["g"]) == ("risposta", 1 - g) and d["pila"][-1]["tipo"] == "innesco"
    assert d["pila"][-1]["carta"] is None and "Agricoltore solitario" not in json.dumps(d)
    assert s.p.giocatori[g].vegetali == 0
    s.rispondi(d["n"], {"passa": True})
    s.avanza()
    assert s.p.giocatori[g].vegetali == 1


# ---- la partita intera ---------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("seme", range(6))
def test_con_chiedimi_sempre_la_partita_arriva_in_fondo(seme):
    rng = random.Random(seme)
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": MAZZI[seme], "sempre": True},
                                {"tipo": "ia", "mazzo": MAZZI[(seme + 1) % 6], "livello": "facile"}], "seme": seme})
    tipi = set()
    for _ in range(4000):
        r = s.avanza()
        json.dumps(r)
        if r["fine"]:
            break
        assert not r.get("errore"), r["errore"]
        d = r["domanda"]
        tipi.add((d["tipo"], d.get("tema")))
        a = risposta_a_caso(d, rng)
        if rng.random() < 0.05:
            a["sempre"] = rng.random() < 0.7
        s.rispondi(d["n"], a)
    assert r["fine"] and len(tipi) >= 4


# ---- 7.40 Educazione ------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("paga", [True, False])
def test_7_40_chi_e_attaccato_da_una_creatura_educata_sceglie_se_annullare(paga):
    from paesaggio.regole import campo
    from paesaggio.regole.mana import aggiungi_mana
    s, g = tavolo("combattimento")
    cr = campo.entra_creatura(s.p, g, s.carte["Maiale"], 1)
    cr.mal_evocazione = False
    cr.keyword.add("Educazione")
    aggiungi_mana(s.p, 1 - g, {"Mente": 3})
    d = parti(s)
    assert (d["g"], d["tipo"]) == (g, "attacco")
    s.rispondi(d["n"], {"attacchi": [[cr.uid, 1, "giocatore"]]})
    d = s.avanza()["domanda"]
    assert (d["g"], d["tema"], d["perche"], d["uid"], d["costo"]) == (1 - g, "paga", "educazione", cr.uid, {"Generico": 2})
    assert [o["testo"] for o in d["opzioni"]] == ["Annulla l'attacco", "Lascia passare"]
    s.rispondi(d["n"], {"scelta": 0 if paga else 1})
    tipi = [x["tipo"] for x in s.pacchetto(s.avanza(), g)["passi"]]
    assert ("attacco_annullato" in tipi, "danno_diretto" in tipi) == (paga, not paga)


def test_un_pagamento_che_non_e_un_mantenimento_lo_dice():
    """Multa mentale chiede 1 mana a chi pesca una seconda carta nel turno: non è il suo mantenimento, e se non si paga non va al cimitero."""
    from paesaggio.regole.mana import aggiungi_mana
    s, g = tavolo("secondaria")
    o = abilita.crea_token_oggetto(s.p, 1 - g, s.carte["Multa mentale"])
    aggiungi_mana(s.p, g, {"Mente": 5})
    s.p.giocatori[g].pescate_turno = (s.p.turno, 1)                     # la prima carta di ogni turno è libera
    d = parti(s)
    a = next(a for a in d["azioni"] if a["tipo"] == "pesca_pagata")
    s.rispondi(d["n"], {"azione": a["i"]})
    d = s.avanza()["domanda"]
    assert (d["g"], d["tema"], d["perche"], d["uid"]) == (g, "paga", "effetto", o.uid)
    assert d["costo"] is None


def test_i_costi_scritti_comprendono_la_sigilla():
    """7.32: la carta dice solo "Sigilla", ma pagarla costa 2 mana Sangue. Serve a scegliere quale mana tenere (3.2, 4.3)."""
    carte = carica_carte(percorso_carte_predefinito())
    assert costi_scritti(carte["Purghe di Porcupine"]) == [("2", "Sangue")]
    assert costi_scritti(carte["Prigioni di Saegan"]) == [("3", "Sangue")]
    assert costi_scritti(carte["Maiale"]) == []


def test_la_risposta_dell_avversario_dice_su_chi_va():
    s, g = con_una_rapida()
    maiale = next(iter(s.p.creature(g))).uid
    for _ in range(12):
        r = s.avanza()
        passi = [x["dati"] for x in s.pacchetto(r, g)["passi"] if x["tipo"] == "risposta"]
        if passi:
            break
        d = r["domanda"]
        su = [a["i"] for a in d.get("azioni", []) if a["carta"] == "Emorragia"]
        s.rispondi(d["n"], {"azione": su[0]} if su else {"passa": True})
    assert passi == [{"g": 1 - g, "carta": "Emorragia", "bersagli": [{"uid": maiale, "nome": "Maiale"}]}]


def test_due_trappole_nello_stesso_attacco_scattano_una_volta_e_vanno_al_cimitero():
    """6.16: ogni trappola scatta una volta e va al cimitero; il passo dice se resta in campo (solo le permanenti), così chi guarda la vede uscire."""
    s, g = tavolo("combattimento")
    p, C = s.p, s.carte
    for i in (0, 1):
        p.giocatori[1 - g].lane[i].trappole.append(CartaInCampo(C["Confinamento"], p.uid(), 1 - g, 1 - g, coperta=True))
        p.metti_creatura(g, i, C["Maiale"]).mal_evocazione = False
    s.domanda = None
    s._istantanea()
    r = s.avanza()
    d = r["domanda"]
    assert d["tipo"] == "attacco"
    s.rispondi(d["n"], {"attacchi": [[int(u), *v[0]] for u, v in d["attaccanti"].items()]})
    scatti = []
    for _ in range(8):
        r = s.avanza()
        scatti += [x["dati"][1 - g] for x in r["passi"] if x["tipo"] == "trappola_rivelata"]
        for q in (0, 1):
            assert not {x["trappola"]["uid"] for x in scatti} & {t["uid"] for ln in s.pacchetto(r, q)["vista"]["giocatori"][1 - g]["lane"] for t in ln["trappole"]}
        if r["domanda"] is None or r["domanda"]["tipo"] == "azione":
            break
        s.rispondi(r["domanda"]["n"], {"difese": {}} if r["domanda"]["tipo"] == "difesa" else {"ordine": [0, 1]} if r["domanda"]["tipo"] == "ordina" else {"passa": True})
    assert len(scatti) == 2 and len({x["trappola"]["uid"] for x in scatti}) == 2
    assert [x["permanente"] for x in scatti] == [False, False]
    assert [c.nome for c in s.p.giocatori[1 - g].cimitero].count("Confinamento") == 2


def test_il_conteggio_di_una_creatura_che_conta_gli_attacchi_si_vede():
    from paesaggio.eventi import Evento, emetti
    from sessione import _vista_creatura
    s, g = tavolo("principale")
    m = s.p.metti_creatura(g, 0, s.carte["G.R. Evolving Machine 0.1"])
    assert "conteggio" not in _vista_creatura(s.p, m, False)
    emetti(s.p, Evento("attacco_dichiarato", {"attaccante": m, "lane": 0, "sorpassare": False, "attacco": None}))
    assert _vista_creatura(s.p, m, False)["conteggio"] == [1, 4]


def test_nuclearizzazione_radiazioni_e_carte_in_attesa_si_vedono():
    """7.52, 7.56 e 7.57: senza una carta in campo che li mostri, chi gioca deve comunque sapere che cosa è attivo."""
    from paesaggio.regole.keyword import inizia_nuclearizzazione
    s, g = tavolo("principale")
    p = s.p
    assert s.vista(g)["nucleare"] is None and s.vista(g)["giocatori"][g]["stati"] == []
    inizia_nuclearizzazione(p)
    assert s.vista(g)["nucleare"] == {"attiva": False, "turni": 4}
    p.turno += 1
    assert s.vista(1 - g)["nucleare"] == {"attiva": True, "turni": 4}
    p.turno += 3
    assert s.vista(g)["nucleare"] == {"attiva": True, "turni": 1}
    p.turno += 1
    assert s.vista(g)["nucleare"] is None
    p.effetti["radiazioni"] = {g}
    p.effetti["temporalizzate"] = [[g, "Antivigilia del massacro", 2]]
    p.effetti["non_perde"] = {1 - g: p.turno}
    p.effetti["nascere"] = {g: 1}
    assert s.vista(1 - g)["giocatori"][g]["stati"] == [
        {"tipo": "radiazioni"}, {"tipo": "nascere", "n": 1}, {"tipo": "temporalizzata", "carta": "Antivigilia del massacro", "n": 2}]
    assert s.vista(g)["giocatori"][1 - g]["stati"] == [{"tipo": "non_perde"}]
