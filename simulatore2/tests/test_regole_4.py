import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.carte import tutte  # noqa: F401
from paesaggio.errori import AzioneIllegale
from paesaggio.eventi import iscrivi
from paesaggio.regole.campo import (cambia_controllo, colpi_necessari, colpisci_struttura, controlla_morti,
                                    copri, creature_scoperte, cura_creatura, cura_struttura, entra_creatura, entra_struttura, gioca_creatura,
                                    gioca_struttura, gioca_terreno, lane_legali, rimuovi_terreno,
                                    scopri, sostituisci_terreno, vita_massima)
from paesaggio.regole.keyword import infliggi_danno
from paesaggio.regole.mana import aggiungi_mana, produci
from paesaggio.regole.turno import svolgi_fase


def in_principale(p, g=0):
    p.turno = 3
    p.giocatore_di_turno = g
    p.fase = "principale"
    return p


def terreno(p, g, lane, nome):
    return p.metti_terreno(g, lane, CARTE[nome])


# ---- Terreni -------------------------------------------------------------

def test_4_2_un_terreno_per_turno():
    p = in_principale(partita_vuota())
    p.giocatori[0].mano = [CARTE["Praterie"], CARTE["Campo agricolo"]]
    gioca_terreno(p, 0, CARTE["Praterie"], 0)
    with pytest.raises(AzioneIllegale, match="4.2"):
        gioca_terreno(p, 0, CARTE["Campo agricolo"], 1)


def test_4_2_il_terreno_iniziale_non_conta():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    gioca_terreno(p, 0, CARTE["Campo agricolo"], 1)
    assert p.giocatori[0].lane[1].terreno.carta.nome == "Campo agricolo"


def test_4_2_costo_zero_anche_ominopoli():
    p = in_principale(partita_vuota())
    gioca_terreno(p, 0, CARTE["Ominopoli"], 0)
    assert p.giocatori[0].mana == {}


def test_4_2_solo_nel_proprio_turno_e_in_fase_principale_o_secondaria():
    p = in_principale(partita_vuota(), g=1)
    with pytest.raises(AzioneIllegale, match="4.2"):
        gioca_terreno(p, 0, CARTE["Praterie"], 0)
    p = in_principale(partita_vuota())
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale, match="4.2"):
        gioca_terreno(p, 0, CARTE["Praterie"], 0)


def test_4_1_una_lane_un_terreno():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    with pytest.raises(AzioneIllegale, match="4.1"):
        gioca_terreno(p, 0, CARTE["Campo agricolo"], 0)


def test_4_2_il_terreno_deve_essere_un_terreno():
    p = in_principale(partita_vuota())
    with pytest.raises(AzioneIllegale, match="4.2"):
        gioca_terreno(p, 0, CARTE["Maiale"], 0)


def test_4_3_produce_dal_turno_dopo():
    p = in_principale(partita_vuota())
    gioca_terreno(p, 0, CARTE["Praterie"], 0)
    produci(p, 0)
    assert p.giocatori[0].mana == {}
    p.turno += 2
    produci(p, 0)
    assert p.giocatori[0].mana == {"Botanico": 2}


def test_4_4_sostituzione():
    p = in_principale(partita_vuota())
    vecchio = terreno(p, 0, 0, "Praterie")
    sostituisci_terreno(p, 0, CARTE["Campo agricolo"], 0)
    lane = p.giocatori[0].lane[0]
    assert lane.terreno.carta.nome == "Campo agricolo"
    assert vecchio.carta in p.giocatori[0].cimitero
    assert p.giocatori[0].terreno_giocato  # conta come il Terreno del turno


def test_4_4_sostituzione_conta_come_terreno_del_turno():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 0, 1, "Praterie")
    sostituisci_terreno(p, 0, CARTE["Campo agricolo"], 0)
    with pytest.raises(AzioneIllegale, match="4.2"):
        gioca_terreno(p, 0, CARTE["Campo agricolo"], 2)
    with pytest.raises(AzioneIllegale, match="4.2"):
        sostituisci_terreno(p, 0, CARTE["Campo agricolo"], 1)


def lane_occupata():
    """L'esempio di 4.4: una lane con 2 Strutture e un Maiale (Botanico) su Campo agricolo."""
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Campo agricolo")
    s1, s2 = p.metti_struttura(0, 0, CARTE["Granaio"]), p.metti_struttura(0, 0, CARTE["Caverna"])
    m = p.metti_creatura(0, 0, CARTE["Maiale"])
    m.danno, m.vita_perm, s1.colpi = 1, 1, 1               # ferito ma vivo: un Maiale ha 1 vita
    copri(p, 0, m, s1)
    return p, s1, s2, m


def test_4_4_esempio_del_regolamento_praterie_si_mercato_e_landa_laida_no():
    p, s1, s2, m = lane_occupata()
    p.giocatori[0].mano = [CARTE["Praterie"], CARTE["Mercato"], CARTE["Landa Laida"]]
    with pytest.raises(AzioneIllegale, match="4.4.*slot"):
        sostituisci_terreno(p, 0, CARTE["Mercato"], 0)
    with pytest.raises(AzioneIllegale, match="4.4.*Maiale"):
        sostituisci_terreno(p, 0, CARTE["Landa Laida"], 0)          # anche se il Maiale è coperto
    assert len(p.giocatori[0].mano) == 3 and not p.giocatori[0].terreno_giocato
    sostituisci_terreno(p, 0, CARTE["Praterie"], 0)
    ln = p.giocatori[0].lane[0]
    assert ln.terreno.carta.nome == "Praterie"
    assert ln.strutture == [s1, s2] and ln.creature == [m]           # tutto resta com'era
    assert m.coperta_da == s1.uid and s1.coperte == [m] and m.danno == 1 and s1.colpi == 1
    assert p.giocatori[0].cimitero == [CARTE["Campo agricolo"]] and p.giocatori[0].terreno_giocato


def test_4_4_la_radura_si_sostituisce_e_il_nuovo_terreno_produce_dal_turno_dopo():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Radura")
    p.metti_creatura(0, 0, CARTE["Maiale"])
    p.giocatori[0].lane[0].counter["Prova"] = 2
    p.giocatori[0].lane[0].fede = {"stadio": 2, "distrutto": False}
    sostituisci_terreno(p, 0, CARTE["Praterie"], 0)
    assert p.giocatori[0].lane[0].counter == {} and p.giocatori[0].lane[0].fede is None
    produci(p, 0)
    assert p.giocatori[0].mana == {}
    p.turno += 2
    produci(p, 0)
    assert p.giocatori[0].mana == {"Botanico": 2}


def test_4_4_con_una_trappola_il_nuovo_terreno_non_puo_essere_aperto():
    from paesaggio.stato import CartaInCampo
    for token in (False, True):
        p = in_principale(partita_vuota())
        terreno(p, 0, 0, "Praterie")
        t = CartaInCampo(CARTE["Confinamento"], p.uid(), 0, 0, coperta=True, dati={"token": token})
        p.giocatori[0].lane[0].trappole.append(t)
        with pytest.raises(AzioneIllegale, match="4.4.*Aperto"):
            sostituisci_terreno(p, 0, CARTE["Laghetto celeste"], 0)
        sostituisci_terreno(p, 0, CARTE["Campo agricolo"], 0)
        assert p.giocatori[0].lane[0].trappole == [t] and t.coperta


def test_4_4_monastero_accetta_una_sola_creatura_scoperta():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Radura")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    a, b = p.metti_creatura(0, 0, CARTE["Soldato di pietra"]), p.metti_creatura(0, 0, CARTE["Soldato di pietra"])
    with pytest.raises(AzioneIllegale, match="4.4"):
        sostituisci_terreno(p, 0, CARTE["Monastero di W.B."], 0)
    copri(p, 0, a, s)
    sostituisci_terreno(p, 0, CARTE["Monastero di W.B."], 0)
    assert p.giocatori[0].lane[0].creature == [a, b]


def test_4_4_le_azioni_legali_propongono_le_stesse_sostituzioni_che_il_motore_accetta():
    from paesaggio.azioni import azioni_legali
    from paesaggio.carte import tutte  # noqa: F401
    p, *_ = lane_occupata()
    terreno(p, 0, 1, "Mercato")
    p.giocatori[0].mano = [CARTE["Praterie"], CARTE["Mercato"], CARTE["Landa Laida"]]
    proposte = {(a.carta, a.lane) for a in azioni_legali(p, 0) if a.tipo == "terreno"}
    assert proposte == {("Praterie", 0), ("Praterie", 1), ("Praterie", 2), ("Mercato", 1), ("Mercato", 2),
                        ("Landa Laida", 1), ("Landa Laida", 2)}


def test_4_4_incantesimi_vanno_al_cimitero_col_terreno_vecchio():
    from paesaggio.stato import CartaInCampo
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    inc = CartaInCampo(CARTE["Praterie"], p.uid(), 0, 0)
    p.giocatori[0].lane[0].incantesimi.append(inc)
    sostituisci_terreno(p, 0, CARTE["Campo agricolo"], 0)
    assert p.giocatori[0].lane[0].incantesimi == []
    assert len(p.giocatori[0].cimitero) == 2


def test_4_5_terreno_via():
    from paesaggio.stato import CartaInCampo
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 0, 1, "Praterie")
    terreno(p, 0, 2, "Luria")
    ln = p.giocatori[0].lane[0]
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    ln.trappole.append(CartaInCampo(CARTE["Praterie"], p.uid(), 0, 0))
    ln.incantesimi.append(CartaInCampo(CARTE["Praterie"], p.uid(), 0, 0))
    ln.terreno.counter["x"] = 2
    ln.fede = "Credente"
    coperta = p.metti_creatura(0, 0, CARTE["Maiale"])
    copri(p, 0, coperta, s)
    libera = p.metti_creatura(0, 0, CARTE["Maiale"])
    rimuovi_terreno(p, 0, 0)
    assert ln.terreno is None and ln.strutture == [] and ln.trappole == [] and ln.incantesimi == []
    assert ln.creature == [] and ln.fede is None and ln.counter == {}
    assert len(p.giocatori[0].cimitero) == 4  # Terreno, Struttura, trappola, Incantesimo
    assert coperta.coperta_da is None
    moved = [c for i in (1, 2) for c in p.giocatori[0].lane[i].creature]
    assert coperta in moved and libera in moved


def test_4_5_senza_lane_legale_la_creatura_va_al_cimitero():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 0, 1, "Luria")  # Luce: non legale per Botanico
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    rimuovi_terreno(p, 0, 0)
    assert cr not in list(p.creature(0))
    assert CARTE["Maiale"] in p.giocatori[0].cimitero


def test_4_5_durante_la_rimozione_chi_aspetta_non_viola_gli_invarianti():
    from paesaggio.invarianti import controlla_invarianti
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 0, 1, "Luria")
    p.metti_creatura(0, 0, CARTE["Maiale"])                  # Botanico: nessuna lane legale, muore per prima
    attende = p.metti_creatura(0, 0, CARTE["Cannibale di pietra"])    # generica: si sposta dopo
    visti = []
    p.verifica = lambda p: visti.append((attende.lane, controlla_invarianti(p)))
    rimuovi_terreno(p, 0, 0)
    assert (0, []) in visti                                  # un innesco è scattato mentre aspettava
    assert all(v == [] for _, v in visti) and attende.lane == 1
    p.metti_creatura(0, 0, CARTE["Cannibale di pietra"])     # finita la rimozione, l'eccezione non vale più
    assert any(v.startswith("4.5") for v in controlla_invarianti(p))


def test_4_5_la_scelta_della_lane_spetta_al_controllore():
    p = in_principale(partita_vuota())
    for i in range(3):
        terreno(p, 0, i, "Praterie")
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    p.scegli_lane = lambda p, g, carta, legali: legali[-1]
    rimuovi_terreno(p, 0, 0)
    assert cr in p.giocatori[0].lane[2].creature and cr.lane == 2


def test_4_5_creatura_spostata_senza_mal_evocazione_nuovo():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 0, 1, "Praterie")
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    cr.mal_evocazione = False
    rimuovi_terreno(p, 0, 0)
    assert cr.lane == 1 and cr.mal_evocazione is False  # lo spostamento non è un'entrata in campo


# ---- Strutture -----------------------------------------------------------

def test_4_7_gioca_struttura_paga_e_occupa_slot():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Campo agricolo")  # 2 slot
    aggiungi_mana(p, 0, {"Luce": 1})
    s = gioca_struttura(p, 0, CARTE["Granaio"], 0)
    assert s in p.giocatori[0].lane[0].strutture
    assert p.giocatori[0].mana == {}


def test_4_6_slot_esauriti():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Mercato")  # 1 slot
    aggiungi_mana(p, 0, {"Luce": 2})
    gioca_struttura(p, 0, CARTE["Granaio"], 0)
    with pytest.raises(AzioneIllegale, match="4.6"):
        gioca_struttura(p, 0, CARTE["Granaio"], 0)


def test_4_7_senza_terreno_o_senza_mana_illegale():
    p = in_principale(partita_vuota())
    aggiungi_mana(p, 0, {"Generico": 1})
    with pytest.raises(AzioneIllegale, match="4.7"):
        gioca_struttura(p, 0, CARTE["Granaio"], 0)
    terreno(p, 0, 0, "Campo agricolo")
    p.giocatori[0].mana = {}
    with pytest.raises(AzioneIllegale, match="3.2"):
        gioca_struttura(p, 0, CARTE["Granaio"], 0)


def test_4_8_due_colpi_tre_difensiva():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    assert colpi_necessari(s) == 2
    colpisci_struttura(p, s, None)
    assert s in p.giocatori[0].lane[0].strutture
    colpisci_struttura(p, s, None)
    assert s not in p.giocatori[0].lane[0].strutture
    d = p.metti_struttura(0, 0, CARTE["Sede del seme"])
    assert colpi_necessari(d) == 3
    colpisci_struttura(p, d, None)
    colpisci_struttura(p, d, None)
    assert d in p.giocatori[0].lane[0].strutture
    colpisci_struttura(p, d, None)
    assert d not in p.giocatori[0].lane[0].strutture


def test_4_9_germoglia_landa_minimo_1():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    s.colpi_extra = 1
    assert colpi_necessari(s) == 3
    s.colpi_extra = -1
    assert colpi_necessari(s) == 1
    s.colpi_extra = -5
    assert colpi_necessari(s) == 1


def test_4_9_curare_toglie_tutti_i_colpi():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    colpisci_struttura(p, s, None)
    cura_struttura(p, s)
    assert s.colpi == 0
    colpisci_struttura(p, s, None)
    assert s in p.giocatori[0].lane[0].strutture


def test_4_10_scopre():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    copri(p, 0, cr, s)
    colpisci_struttura(p, s, None)
    colpisci_struttura(p, s, None)
    assert cr.coperta_da is None and cr in p.giocatori[0].lane[0].creature
    assert CARTE["Granaio"] in p.giocatori[0].cimitero


def test_4_10_evento_struttura_caduta():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    viste = []
    iscrivi(p, "struttura_caduta", 0, lambda p, e: viste.append(e.dati["struttura"]))
    colpisci_struttura(p, s, None)
    colpisci_struttura(p, s, None)
    assert viste == [s]


def test_4_11_una_creatura_per_struttura():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    a = p.metti_creatura(0, 0, CARTE["Maiale"])
    b = p.metti_creatura(0, 0, CARTE["Maiale"])
    copri(p, 0, a, s)
    with pytest.raises(AzioneIllegale, match="4.11"):
        copri(p, 0, b, s)


# ---- Creature ------------------------------------------------------------

def test_4_13_gioca_creatura_paga_e_entra_scoperta():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    aggiungi_mana(p, 0, {"Botanico": 1, "Generico": 1})
    cr = gioca_creatura(p, 0, CARTE["Maiale"], 0)
    assert cr in p.giocatori[0].lane[0].creature
    assert cr.coperta_da is None  # 4.14
    assert p.giocatori[0].mana == {}


def test_4_13_identita():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Cittadella d'argento")
    terreno(p, 0, 1, "Fiume di sangue")
    terreno(p, 0, 2, "Praterie")
    # Cittadella d'argento produce solo Generico: nessuna creatura con identità elementale
    assert lane_legali(p, 0, CARTE["Maiale"]) == [2]
    assert lane_legali(p, 0, CARTE["Maiale"]) != [0]


def test_4_13_creatura_generica_in_qualunque_lane_con_terreno():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Cittadella d'argento")
    terreno(p, 0, 2, "Praterie")
    generiche = [c for c in CARTE.values() if c.tipo == "Creatura" and not c.identita]
    assert generiche, "serve almeno una creatura generica nel pool"
    assert lane_legali(p, 0, generiche[0]) == [0, 2]


def test_4_13_creatura_a_due_elementi_su_terreno_di_uno_solo():
    """Esempio della regola: Sangue e Mente su un Terreno che produce Sangue, anche se non produce Mente."""
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Fiume di sangue")   # produce solo Sangue
    terreno(p, 0, 1, "Praterie")
    guerriero = CARTE["Guerriero disonesto"]  # Luce e Sangue
    assert guerriero.identita == {"Luce", "Sangue"}
    assert lane_legali(p, 0, guerriero) == [0]


def test_4_13_lane_senza_terreno_illegale_per_tutte():
    p = in_principale(partita_vuota())
    generiche = [c for c in CARTE.values() if c.tipo == "Creatura" and not c.identita]
    assert lane_legali(p, 0, CARTE["Maiale"]) == []
    assert lane_legali(p, 0, generiche[0]) == []
    with pytest.raises(AzioneIllegale, match="4.13"):
        gioca_creatura(p, 0, CARTE["Maiale"], 0)


def test_4_13_lane_non_legale_rifiutata_senza_spendere_mana():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Luria")
    aggiungi_mana(p, 0, {"Botanico": 1, "Generico": 1})
    with pytest.raises(AzioneIllegale, match="4.13"):
        gioca_creatura(p, 0, CARTE["Maiale"], 0)
    assert p.giocatori[0].mana == {"Botanico": 1, "Generico": 1}


def test_4_15_mal_evocazione():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    aggiungi_mana(p, 0, {"Botanico": 1, "Generico": 1})
    cr = gioca_creatura(p, 0, CARTE["Maiale"], 0)
    assert cr.mal_evocazione  # non attacca (5.2); può difendere (5.8)
    copri(p, 0, cr, s)       # può entrare in una Struttura
    assert cr.coperta_da == s.uid


def test_4_16_danno_resta():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    cr = p.metti_creatura(0, 0, CARTE["Bombospino"])  # 1/3
    cr.danno = 2
    controlla_morti(p)
    assert cr.danno == 2 and cr in p.giocatori[0].lane[0].creature
    cura_creatura(p, cr, 5)
    assert cr.danno == 0  # non va sotto zero, quindi non supera la vita massima


def test_4_17_vita_zero_va_al_cimitero():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    cr.danno = 1
    controlla_morti(p)
    assert cr not in p.giocatori[0].lane[0].creature
    assert CARTE["Maiale"] in p.giocatori[0].cimitero


def test_4_17_vita_modificata_conta():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    cr.vita_temp = -1
    controlla_morti(p)
    assert cr not in p.giocatori[0].lane[0].creature


def test_4_17_la_morte_emette_evento():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    cr.danno = 1
    viste = []
    iscrivi(p, "creatura_al_cimitero", 0, lambda p, e: viste.append(e.dati["creatura"]))
    controlla_morti(p)
    assert viste == [cr]


def test_4_19_cambio_controllo_senza_terreni():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    assert cambia_controllo(p, cr, 1) is False
    assert cr in p.giocatori[0].lane[0].creature and cr.controllore == 0


def test_4_19_cambio_controllo_lane_legale_e_mal_evocazione():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 1, 0, "Luria")
    terreno(p, 1, 2, "Praterie")
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    cr.mal_evocazione = False
    assert cambia_controllo(p, cr, 1) is True
    assert cr in p.giocatori[1].lane[2].creature
    assert cr.controllore == 1 and cr.proprietario == 0 and cr.lane == 2
    assert cr.mal_evocazione and cr.coperta_da is None


def test_4_19_senza_lane_legale_ripiega_su_qualunque_lane_con_terreno():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 1, 1, "Luria")
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    assert cambia_controllo(p, cr, 1) is True
    assert cr in p.giocatori[1].lane[1].creature


def test_4_19_coperta_si_scopre_al_cambio_di_controllo():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 1, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    copri(p, 0, cr, s)
    cambia_controllo(p, cr, 1)
    assert cr.coperta_da is None and s.coperte == []


# ---- Copertura -----------------------------------------------------------

def test_4_20_copertura_costa_spostamento_non_mana():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    aggiungi_mana(p, 0, {"Generico": 2})
    copri(p, 0, cr, s)
    assert p.giocatori[0].spostamento_usato
    assert p.giocatori[0].mana == {"Generico": 2}
    with pytest.raises(AzioneIllegale, match="2.4"):
        scopri(p, 0, cr)
    assert cr.coperta_da == s.uid


def test_4_20_uscire_scoperta_nella_stessa_lane():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    copri(p, 0, cr, s)
    p.giocatori[0].spostamento_usato = False
    scopri(p, 0, cr)
    assert cr.coperta_da is None and s.coperte == [] and cr in p.giocatori[0].lane[0].creature


def test_4_20_solo_stessa_lane_proprio_turno_fase_principale_o_secondaria():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 0, 1, "Praterie")
    s = p.metti_struttura(0, 1, CARTE["Granaio"])
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    with pytest.raises(AzioneIllegale, match="4.20"):
        copri(p, 0, cr, s)
    s2 = p.metti_struttura(0, 0, CARTE["Granaio"])
    p.fase = "combattimento"
    with pytest.raises(AzioneIllegale, match="4.20"):
        copri(p, 0, cr, s2)
    p.fase = "principale"
    p.giocatore_di_turno = 1
    with pytest.raises(AzioneIllegale, match="4.20"):
        copri(p, 0, cr, s2)


def test_4_20_solo_proprie_strutture_e_creature():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    terreno(p, 1, 0, "Praterie")
    s_altrui = p.metti_struttura(1, 0, CARTE["Granaio"])
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    with pytest.raises(AzioneIllegale, match="4.20"):
        copri(p, 0, cr, s_altrui)


def test_4_21_coperta_immune():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    a = p.metti_creatura(0, 0, CARTE["Maiale"])
    b = p.metti_creatura(0, 0, CARTE["Maiale"])
    copri(p, 0, a, s)
    assert creature_scoperte(p, 0) == [b]
    assert creature_scoperte(p) == [b]


def test_4_21_coperta_non_e_bersaglio():
    from paesaggio.regole.campo import bersagliabile
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    a = p.metti_creatura(0, 0, CARTE["Maiale"])
    assert bersagliabile(a)
    copri(p, 0, a, s)
    assert not bersagliabile(a)


# ---- Token ---------------------------------------------------------------

def test_4_22_token_scompare():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    tok = p.metti_creatura(0, 0, CARTE["Maiale"], token=True)
    tok.danno = 1
    viste = []
    iscrivi(p, "creatura_al_cimitero", 0, lambda p, e: viste.append(e.dati["creatura"]))
    controlla_morti(p)
    assert viste == [tok]                       # gli effetti "va al cimitero" scattano
    assert tok not in p.giocatori[0].lane[0].creature
    assert p.giocatori[0].cimitero == []        # ... poi scompare


def test_4_9_riduzione_dopo_i_colpi_fa_cadere():
    p = in_principale(partita_vuota())
    terreno(p, 0, 0, "Praterie")
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    colpisci_struttura(p, s, None)
    s.colpi_extra = -1          # Landa Laida: ora basta 1 colpo, e ne ha già subito 1
    controlla_morti(p)
    assert s not in p.giocatori[0].lane[0].strutture


def test_4_13_in_una_lane_senza_terreno_non_entra_niente():
    """Il Terreno può sparire mentre la carta aspetta nella pila, o mentre se ne vanno le creature (4.5)."""
    p = partita_vuota()
    maiale, struttura = CARTE["Maiale"], CARTE["Sede del seme"]
    assert entra_creatura(p, 0, maiale, 1) is None and entra_creatura(p, 0, maiale, 1, token=True) is None
    assert entra_struttura(p, 0, struttura, 1) is None
    assert not p.giocatori[0].lane[1].creature and not p.giocatori[0].lane[1].strutture
    assert p.giocatori[0].cimitero == [maiale, struttura]          # le carte al cimitero, il token da nessuna parte


# ---- 8.16: bonus momentanei e danno --------------------------------------

@pytest.mark.parametrize("danno, viva", [(0, True), (1, False)])
def test_8_16_quando_finisce_un_piu_uno_momentaneo_il_danno_resta(danno, viva):
    """Una 1/1 con +1/+1 fino alla fine del turno che subisce 1 danno muore quando il bonus finisce."""
    p = in_principale(partita_vuota())
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    cr.vita_perm = 1 - cr.carta.vita
    cr.attacco_temp = cr.vita_temp = 1
    if danno:
        infliggi_danno(p, None, cr, danno)
    assert p.trova(cr.uid) is cr and vita_massima(cr) - cr.danno == 2 - danno
    svolgi_fase(p, "finale", lambda p, fase: None)
    assert (p.trova(cr.uid) is cr) == viva
    assert (cr.carta in p.giocatori[0].cimitero) == (not viva)


def test_8_16_chi_guarisce_prima_che_il_bonus_finisca_sopravvive():
    p = in_principale(partita_vuota())
    cr = p.metti_creatura(0, 0, CARTE["Maiale"])
    cr.vita_perm = 1 - cr.carta.vita
    cr.vita_temp = 1
    infliggi_danno(p, None, cr, 1)
    cura_creatura(p, cr)
    svolgi_fase(p, "finale", lambda p, fase: None)
    assert p.trova(cr.uid) is cr and vita_massima(cr) == 1 and cr.danno == 0
