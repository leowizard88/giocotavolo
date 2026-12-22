"""Le scelte che il regolamento lascia ai giocatori e i momenti in cui possono agire: 2.3, 2.5, 3.2, 5.10, 6.2, 6.3, 6.6."""
import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.azioni import applica, azioni_legali, risposte_utili
from paesaggio.carte import tutte  # noqa: F401  (registra gli effetti)
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import Evento, Innesco, emetti
from paesaggio.regole import campo, keyword
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.mana import aggiungi_mana, paga, pagamenti
from paesaggio.regole.pila import finestra_risposte
from paesaggio.regole.turno import gioca_turno


def in_campo(p, g, lane, nome, terreno="Praterie", mal=False):
    if p.giocatori[g].lane[lane].terreno is None:
        p.metti_terreno(g, lane, CARTE[terreno])
    cr = p.metti_creatura(g, lane, CARTE[nome])
    cr.mal_evocazione = mal
    return cr


def in_fase(p, fase="principale", g=0):
    p.turno, p.giocatore_di_turno, p.fase = 3, g, fase
    return p


# ---- 6.2 e 2.5: le rapide si giocano in qualunque momento, anche a pila vuota -------------------------------

def test_6_2_si_puo_agire_a_pila_vuota_all_inizio_e_prima_di_ogni_cambio_di_fase():
    p = partita_vuota()
    p.giocatori[0].mazzo = [CARTE["Maiale"]] * 5
    chiesto = []
    p.rispondi = lambda p, g: chiesto.append((p.fase, g))          # tutti passano sempre
    gioca_turno(p, azioni_fase=lambda p, fase: None)
    # all'inizio del turno, prima dei mantenimenti e delle Produzioni, possono agire tutti e due; alla fine della
    # Principale e della Secondaria chi è di turno ha già passato: tocca all'avversario
    assert chiesto == [("inizio", 0), ("inizio", 1), ("principale", 1), ("secondaria", 1)]


def test_6_2_se_l_avversario_agisce_a_fine_fase_la_fase_continua():
    p = partita_vuota()
    p.giocatori[0].mazzo = [CARTE["Maiale"]] * 5
    cr = in_campo(p, 0, 0, "Maiale")
    p.giocatori[1].mano = [CARTE["Emorragia"]]
    fasi, mana_dato = [], []

    def rispondi(p, g):
        if g != 1 or p.fase != "principale" or p.pila or not p.giocatori[1].mano:
            return False
        aggiungi_mana(p, 1, {"Sangue": 2})
        mana_dato.append(1)
        az = next(a for a in azioni_legali(p, 1, risposta=True) if a.carta == "Emorragia" and a.bersagli == (cr.uid,))
        applica(p, az, g=1, risolvi=False)
        return True
    p.rispondi = rispondi
    gioca_turno(p, azioni_fase=lambda p, fase: fasi.append(fase))
    assert p.trova(cr.uid) is None and mana_dato == [1]
    assert fasi == ["principale", "principale", "combattimento", "secondaria"]     # la Principale è ricominciata


def test_6_3_un_abilita_di_solo_mana_non_e_una_risposta_utile():
    from paesaggio.regole import abilita
    p = in_fase(partita_vuota(), g=1)
    abilita.crea_cristalli(p, 0, 1, "prova")
    assert len(azioni_legali(p, 0, risposta=True)) > 1 and risposte_utili(p, 0) == []


# ---- 6.6: si può rispondere anche a un Innesco ----------------------------------------------------------------

def test_6_6_un_innesco_va_nella_pila_e_si_puo_rispondere():
    p = in_fase(partita_vuota())
    cr, altra = in_campo(p, 0, 0, "Grande uomo verdura"), in_campo(p, 0, 1, "Maiale")
    p.giocatori[0].lane[0].terreno.capacita["vegetali"] = 10
    contenitore = p.metti_struttura(0, 0, CARTE["Sede del seme"])
    contenitore.capacita["vegetali"] = 10
    p.giocatori[1].mano = [CARTE["Emorragia"]]
    aggiungi_mana(p, 1, {"Sangue": 2})
    visto = []

    def rispondi(p, g):
        if g == 1 and p.pila and p.pila[-1].tipo == "innesco" and p.giocatori[1].mano:
            visto.append((p.pila[-1].carta.nome, p.pila[-1].g, p.giocatori[0].vegetali))
            applica(p, next(a for a in azioni_legali(p, 1, risposta=True) if a.bersagli == (altra.uid,)), g=1, risolvi=False)
            return True
        return False
    p.rispondi = rispondi
    keyword.manda_al_cimitero(p, cr)
    assert visto == [("Grande uomo verdura", 0, 0)]                # l'effetto non era ancora avvenuto
    assert p.trova(altra.uid) is None                              # la risposta si è risolta prima
    assert p.giocatori[0].vegetali == 3 and p.pila == []           # poi l'Innesco
    assert [c.nome for c in p.giocatori[0].cimitero].count("Grande uomo verdura") == 1    # la voce non è una carta


def test_6_6_un_innesco_che_non_fa_niente_non_apre_una_finestra():
    p = in_fase(partita_vuota())
    in_campo(p, 0, 0, "Piccolo uomo verdura")                      # il suo Innesco vuole un Agricoltore nella lane
    p.giocatori[1].mano = [CARTE["Emorragia"]]
    aggiungi_mana(p, 1, {"Sangue": 2})
    chiesto = []
    p.rispondi = lambda p, g: chiesto.append(g)
    campo.entra_creatura(p, 0, CARTE["Piccolo uomo verdura"], 0)
    assert chiesto == []


def test_6_7_a_una_trappola_che_si_rivela_non_si_risponde():
    p = in_fase(partita_vuota(), "combattimento")
    cr = in_campo(p, 0, 0, "Maiale")
    in_campo(p, 1, 0, "Maiale")
    from paesaggio.regole.pila import piazza_trappola
    aggiungi_mana(p, 1, {"Meccanico": 2})
    trappola = piazza_trappola(p, 1, CARTE["Mina a elettroni Zap"], 0, token=True)
    p.giocatori[0].mano = [CARTE["Emorragia"]]
    aggiungi_mana(p, 0, {"Sangue": 2})
    pile = []
    p.rispondi = lambda p, g: pile.append([v.tipo for v in p.pila])
    svolgi_combattimento(p, [DichiarazioneAttacco(cr.uid, 0, "giocatore")], {})
    assert not trappola.coperta and ["innesco"] not in pile


def test_6_5_ogni_innesco_scritto_su_una_carta_puo_ricevere_una_risposta():
    from paesaggio.carte.registro import _EFFETTI, e_innesco
    mancano = [n for n, e in _EFFETTI.items() if "Innesco —" in CARTE[n].testo and CARTE[n].tipo != "Magia trappola"
               and not any(e_innesco(CARTE[n], m) for m in ("entra", "muore", "lascia", *e.inneschi) if m in e.inneschi or getattr(e, m, 0))]
    # il suo effetto sostituisce la distruzione di una Struttura: si decide in quel momento, non è un effetto che aspetta
    assert mancano == ["Cavalier Arbusto"]


def test_6_8_il_bersaglio_di_un_innesco_si_sceglie_quando_scatta():
    p = in_fase(partita_vuota())
    div, uno = in_campo(p, 0, 0, "Guerriero divergente"), in_campo(p, 0, 1, "Guerriero disonesto")
    p.giocatori[1].mano = [CARTE["Emorragia"]]
    aggiungi_mana(p, 1, {"Sangue": 2})
    p.metti_creatura(0, 1, CARTE["Guerriero disonesto"])
    scelti = []

    def scegli(p, g, tema, opzioni):
        scelti.append((tema, len(p.pila)))
        return uno
    p.scegli = scegli

    def rispondi(p, g):
        if g == 1 and p.pila and p.pila[-1].tipo == "innesco" and p.giocatori[1].mano:
            applica(p, next(a for a in azioni_legali(p, 1, risposta=True) if a.bersagli == (uno.uid,)), g=1, risolvi=False)
            return True
        return False
    p.rispondi = rispondi
    uno.counter.clear()
    keyword.manda_al_cimitero(p, div)
    assert scelti == [("guerriero", 0)]                            # prima delle risposte, e una volta sola
    assert p.trova(uno.uid) is None                                # il bersaglio è morto: l'effetto non passa a un altro
    assert all(c.attacco_perm == 0 for c in p.creature(0))


def test_6_6_l_innesco_resta_giusto_in_una_copia_della_partita():
    p = in_fase(partita_vuota())
    cr = in_campo(p, 0, 0, "Omino nero", "Ominopoli")
    in_campo(p, 0, 1, "Muro di carne", "Pianura lancinante")
    muro = p.giocatori[0].lane[1].creature[0]
    p.giocatori[1].mano = [CARTE["Emorragia"]]
    aggiungi_mana(p, 1, {"Sangue": 2})
    copie = []

    def rispondi(p, g):
        if not copie:
            w = p.copia_nuda()
            finestra_risposte(w)
            copie.append((w.giocatori[0].vita, p.giocatori[0].vita))
        return False
    p.rispondi = rispondi
    prima = p.giocatori[0].vita
    keyword.manda_al_cimitero(p, muro)
    assert copie == [(prima + 2, prima)] and p.giocatori[0].vita == prima + 2 and cr in p.creature(0)


def test_cubo_di_pseudohumus_annulla_anche_un_innesco_di_una_creatura():
    from paesaggio.regole.pila import piazza_trappola
    p = in_fase(partita_vuota())
    muro = in_campo(p, 0, 0, "Muro di carne", "Pianura lancinante")
    p.metti_terreno(1, 0, CARTE["Praterie"])
    p.metti_struttura(1, 0, CARTE["Sede del seme"]).capacita["vegetali"] = 10
    piazza_trappola(p, 1, CARTE["Cubo di pseudohumus"], 0, token=True)
    p.rispondi = lambda p, g: False
    prima = p.giocatori[0].vita
    keyword.manda_al_cimitero(p, muro)
    assert p.giocatori[0].vita == prima                            # i 2 punti vita non arrivano
    assert p.giocatori[1].vegetali == 1 and not p.giocatori[1].lane[0].trappole


def test_cubo_di_pseudohumus_non_annulla_l_innesco_di_un_terreno():
    from paesaggio.regole.pila import piazza_trappola
    p = in_fase(partita_vuota())
    cr = in_campo(p, 0, 0, "Muro di carne", "Pianura lancinante")
    p.metti_terreno(1, 0, CARTE["Praterie"])
    piazza_trappola(p, 1, CARTE["Cubo di pseudohumus"], 0, token=True)
    p.rispondi = lambda p, g: False
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert cr.danno == 1 and p.giocatori[1].lane[0].trappole


# ---- 2.3: l'ordine dei propri effetti simultanei ---------------------------------------------------------------

def test_2_3_chi_ordina_sa_da_quale_carta_viene_ogni_innesco():
    p = in_fase(partita_vuota())
    in_campo(p, 0, 0, "Maiale", "Luria (Citta)")
    in_campo(p, 0, 1, "Maiale", "Pianura lancinante")
    visti = []

    def ordina(p, g, lista):
        visti.append([f.oggetto.carta.nome for f in lista if isinstance(f, Innesco)])
        return lista
    p.ordina_inneschi = ordina
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert ["Luria (Citta)", "Pianura lancinante"] in visti


# ---- 5.10: l'ordine degli scambi si sceglie quando si danno i danni ---------------------------------------------

def _due_attaccanti(p, primo="Maiale", secondo="Maiale"):
    a, b = in_campo(p, 0, 0, primo), in_campo(p, 0, 1, secondo)
    p.metti_terreno(1, 0, CARTE["Praterie"])
    p.metti_terreno(1, 1, CARTE["Praterie"])
    return a, b, [DichiarazioneAttacco(a.uid, 0, "giocatore"), DichiarazioneAttacco(b.uid, 1, "giocatore")]


def test_5_10_l_ordine_si_chiede_al_momento_dei_danni():
    p = in_fase(partita_vuota(), "combattimento")
    a, b, attacchi = _due_attaccanti(p)
    momenti, colpi = [], []
    p.rispondi = lambda p, g: momenti.append("risposte")

    def ordina(p, g, ordine, prova):
        momenti.append("ordine")
        w = prova([b.uid, a.uid])
        assert w is not p and w.giocatori[1].vita < p.giocatori[1].vita == p.formato.vita       # la prova è su una copia
        return [b.uid, a.uid]
    p.ordina_scambi = ordina
    p.osservatore = lambda p, ev: colpi.append(ev.dati["fonte"].uid) if ev.tipo == "danno_diretto" else None
    svolgi_combattimento(p, attacchi, {})
    assert momenti[-1] == "ordine" and "risposte" in momenti       # dopo difese e risposte (passi 3 e 4)
    assert colpi == [b.uid, a.uid]


def test_5_10_l_ordine_scelto_rispetta_chi_deve_attaccare_prima():
    p = in_fase(partita_vuota(), "combattimento")
    a, b, attacchi = _due_attaccanti(p, "Maiale", "Florucertola")
    p.ordina_scambi = lambda p, g, ordine, prova: [a.uid, b.uid]
    with pytest.raises(AzioneIllegale, match="5.10"):
        svolgi_combattimento(p, attacchi, {})


# ---- 3.2: con quale mana si paga la parte generica ---------------------------------------------------------------

def test_3_2_la_parte_generica_si_paga_con_il_mana_che_si_vuole():
    p = in_fase(partita_vuota())
    aggiungi_mana(p, 0, {"Luce": 3, "Sangue": 2, "Generico": 1})
    modi = pagamenti({"Luce": 3, "Sangue": 2, "Generico": 1}, {"Luce": 1, "Generico": 2})
    # il Generico paga solo la parte generica (3.3): si usa per primo. Resta da pagare 1, con Luce o con Sangue
    assert sorted(modi, key=repr) == sorted([{"Luce": 1, "Sangue": 2}, {"Luce": 2, "Sangue": 1}], key=repr)
    chiesti = []

    def scegli(p, g, modi, per):
        chiesti.append((modi, per))
        return next(m for m in modi if m == {"Luce": 2, "Sangue": 1})
    p.scegli_pagamento = scegli
    paga(p, 0, {"Luce": 1, "Generico": 2})
    assert p.giocatori[0].mana == {"Luce": 2, "Sangue": 1} and len(chiesti) == 1


def test_3_2_non_si_chiede_se_c_e_un_modo_solo():
    p = in_fase(partita_vuota())
    aggiungi_mana(p, 0, {"Luce": 3})
    p.scegli_pagamento = lambda *a: pytest.fail("non c'è niente da scegliere")
    paga(p, 0, {"Luce": 1, "Generico": 2})
    assert p.giocatori[0].mana == {}


def test_3_2_il_primo_modo_e_quello_di_chi_non_sceglie():
    for pool, costo in (({"Luce": 3, "Sangue": 2}, {"Generico": 2}), ({"Mente": 2, "Botanico": 2, "Generico": 1}, {"Generico": 3})):
        p = partita_vuota()
        aggiungi_mana(p, 0, pool)
        paga(p, 0, costo)
        assert pagamenti(pool, costo)[0] == p.giocatori[0].mana


def test_multa_mentale_si_paga_con_un_mana_qualsiasi():
    from paesaggio.regole.preparazione import pesca
    from paesaggio.stato import CartaInCampo
    p = in_fase(partita_vuota(), g=1)
    p.giocatori[0].reliquiario.append(CartaInCampo(CARTE["Multa mentale"], p.uid(), 0, 0, coperta=False))
    p.giocatori[1].mazzo = [CARTE["Maiale"]] * 3
    aggiungi_mana(p, 1, {"Luce": 1, "Sangue": 2})
    p.scegli_pagamento = lambda p, g, modi, per: next(m for m in modi if m.get("Luce"))
    pesca(p, 1)
    assert p.giocatori[1].mana == {"Luce": 1, "Sangue": 1}


# ---- 6.3: le abilità di mana si usano quando c'è un costo da pagare -------------------------------------------------

def test_6_3_prima_di_un_mantenimento_si_puo_fare_mana():
    p = in_fase(partita_vuota(), "mantenimenti_normali")
    golem = campo.entra_creatura(in_terreno(p), 0, CARTE["Golem schizofrenico"], 0)
    chieste = []

    def prima(p, g, costi, per):
        chieste.append((g, costi, per))
        aggiungi_mana(p, g, {"Luce": 1})
    p.prima_di_pagare = prima
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert chieste == [(0, [{"Generico": 1}], golem)] and p.trova(golem.uid) is golem and p.giocatori[0].mana == {}


def in_terreno(p):
    p.metti_terreno(0, 0, CARTE["Praterie"])
    return p


def test_6_3_un_puoi_pagare_lascia_fare_mana_prima():
    p = in_fase(partita_vuota())
    in_campo(p, 0, 0, "Maiale", "Serra di Yuva")
    p.metti_struttura(0, 0, CARTE["Sede del seme"]).capacita["vegetali"] = 10
    p.giocatori[0].vegetali = 1
    p.prima_di_pagare = lambda p, g, costi, per: aggiungi_mana(p, g, {"Botanico": 1})
    campo.entra_creatura(p, 0, CARTE["Maiale"], 0)
    assert [t.carta.nome for t in p.giocatori[0].lane[0].trappole] == ["Cubo di pseudohumus"]


def test_6_3_se_si_puo_gia_pagare_non_si_chiede_niente():
    p = in_fase(partita_vuota(), "mantenimenti_normali")
    campo.entra_creatura(in_terreno(p), 0, CARTE["Golem schizofrenico"], 0)
    aggiungi_mana(p, 0, {"Luce": 1})
    p.prima_di_pagare = lambda *a: pytest.fail("il mana c'è già")
    emetti(p, Evento("mantenimento_normale", {"giocatore": 0}))
    assert p.giocatori[0].mana == {}


def test_6_6_se_il_costo_toglie_il_bersaglio_l_abilita_va_a_vuoto_ma_resta_legale():
    """Prima si scelgono i bersagli, poi si pagano i costi: il bersaglio che sparisce pagando segue la 6.8."""
    from paesaggio.carte.registro import Attivata
    from paesaggio.regole import abilita
    p = in_fase(partita_vuota())
    cr, vittima = in_campo(p, 0, 0, "Maiale"), in_campo(p, 1, 0, "Maiale")
    colpiti = []

    def costo(p, g, o, scelte, esegui):
        if esegui:
            keyword.manda_al_cimitero(p, vittima)
        return True
    cr.dati["attivate_extra"] = [Attivata("prova", lambda p, o, voce, sc: colpiti.extend(voce.validi), costo_extra=costo)]
    abilita.usa_attivata(p, 0, cr, "prova", [vittima])
    finestra_risposte(p)
    assert colpiti == [] and p.pila == []


# ---- carte il cui testo dà una scelta che prima non si poteva fare ---------------------------------------------------

def test_centrale_r13_si_puo_usare_giocando_un_robot():
    p = in_fase(partita_vuota())
    coperta = in_campo(p, 0, 0, "Maiale", "Centrale di produzione R-13")
    casa = p.metti_struttura(0, 0, CARTE["Sede del seme"])
    coperta.coperta_da, casa.coperte = casa.uid, [coperta]
    robot = next(c for c in dict.fromkeys(CARTE.values()) if c.tipo == "Creatura" and "Robot" in c.sottotipi
                 and c.costo.get("Meccanico", 0) >= 2 and not c.fuori_mazzo and "Costo aggiuntivo" not in c.testo)
    p.giocatori[0].mano = [robot]
    aggiungi_mana(p, 0, {**robot.costo, "Meccanico": robot.costo["Meccanico"] - 1})           # uno in meno del costo
    modi = [a for a in azioni_legali(p, 0) if a.tipo == "gioca"]
    assert [a.extra for a in modi] == [(("uid", coperta.uid),)]
    applica(p, modi[0])
    nuovo = next(c for c in p.creature(0) if c.carta is robot)
    assert p.trova(coperta.uid) is None and p.giocatori[0].mana == {} and (nuovo.attacco_perm, nuovo.vita_perm) == (1, 1)


@pytest.mark.parametrize("copia", [True, False])
def test_bonosmaitropekia_puoi_copiare_lo_decide_chi_paga(copia):
    p = in_fase(partita_vuota())
    in_campo(p, 0, 0, "Bonosmaitropekia")
    p.metti_struttura(0, 0, CARTE["Sede del seme"]).capacita["vegetali"] = 10
    from paesaggio.stato import CartaInCampo
    o = CartaInCampo(CARTE["Clessidra vegetale"], p.uid(), 0, 0, coperta=False)
    p.giocatori[0].reliquiario.append(o)
    p.giocatori[0].vegetali = 2
    chieste = []

    def scegli(p, g, tema, opzioni):
        chieste.append((tema, list(opzioni)))
        return copia
    p.scegli = scegli
    prima = p.giocatori[0].vita
    applica(p, next(a for a in azioni_legali(p, 0) if a.tipo == "attivata" and a.uid == o.uid))
    assert chieste == [("copia", [True, False])]
    assert p.giocatori[0].vita - prima == (4 if copia else 2)          # l'abilità dà 2 punti vita
