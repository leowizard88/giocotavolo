"""Gli effetti cambiati dall'autore il 23 dicembre 2026 (batch per la 1.1.0, con mazzi da 40 carte)."""
import pytest

from aiuti import CARTE, viaggia
from paesaggio.azioni import applica, azioni_legali
from paesaggio.config import FormatoPartita
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import abilita, campo, keyword
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.pila import piazza_trappola, risolvi_cima
from paesaggio.regole.preparazione import pesca
from paesaggio.stato import CartaInCampo
from test_carte_nuove import ELEMENTI, crea, nomi, oggetti, struttura, tavolo
from test_carte_sangue_23 import assalto, rispondi


def ricco(p, g=0):
    p.giocatori[g].mana = {e: 12 for e in ELEMENTI}


def gioca(p, nome, g=0, **filtro):
    p.giocatori[g].mano.append(CARTE[nome])
    ricco(p, g)
    az = [a for a in azioni_legali(p, g) if a.carta == nome and a.tipo != "ciclo"
          and all(getattr(a, k) == v for k, v in filtro.items())]
    applica(p, az[0], g=g)
    while p.pila:
        risolvi_cima(p)


def usa(p, cr, chiave=None, g=0, **filtro):
    az = [a for a in azioni_legali(p, g) if a.tipo == "attivata" and a.uid == cr.uid and (chiave is None or a.nome == chiave)
          and all(getattr(a, k) == v for k, v in filtro.items())]
    applica(p, az[0], g=g)
    while p.pila:
        risolvi_cima(p)


def reliquia(p, nome, g=0):
    o = CartaInCampo(CARTE[nome], p.uid(), g, g, coperta=False)
    p.giocatori[g].reliquiario.append(o)
    return o


def test_1_4_il_mazzo_ha_40_carte():
    assert FormatoPartita().carte_mazzo == 40


def test_villa_morte_patto_di_2_turni_poi_trascendenza_e_1_attacco():
    p = tavolo()
    cr = crea(p, 0, 0, "Drugo")
    a, v = attacco(cr), vita_massima(cr)
    struttura(p, 0, 0, "Villa Morte", cr)
    cr.dati["turni_coperta"] = 1
    assert campo.perche_non_esce(p, cr)
    cr.dati["turni_coperta"] = 2
    assert campo.perche_non_esce(p, cr) is None
    campo.scopri(p, 0, cr)
    assert keyword.ha_keyword(cr, "Trascendenza") and (attacco(cr), vita_massima(cr)) == (a + 1, max(1, v - 1))


def test_villa_morte_distrutta_prima_non_da_niente():
    p = tavolo()
    cr = crea(p, 0, 0, "Drugo")
    a = attacco(cr)
    struttura(p, 0, 0, "Villa Morte", cr)
    campo.scopri_forzata(p, cr)
    assert not keyword.ha_keyword(cr, "Trascendenza") and attacco(cr) == a


def test_giocattolo_1_salute_3_miracolo():
    p = tavolo()
    cr = crea(p, 0, 0, "Drugo")
    o = reliquia(p, "Giocattolo eterno")
    p.giocatori[0].mana = {"Luce": 1}
    usa(p, o, scelte=(1, ("uid", cr.uid)))
    assert "Salute" in cr.keyword and p.giocatori[0].mana.get("Luce", 0) == 0
    p.usi_turno.clear()
    p.giocatori[0].mana = {"Luce": 3}
    usa(p, o, scelte=(3, None))
    assert "Miracolo" in oggetti(p, 0) and p.giocatori[0].mana.get("Luce", 0) == 0


def test_kit_distrugge_una_creatura_di_identita_meccanico_con_1_vita():
    p = tavolo()
    meccanica, altra, sana = crea(p, 1, 0, "Areoplanino di carta di lame"), crea(p, 1, 1, "Maiale"), crea(p, 1, 2, "Drugo")
    meccanica.danno = vita_massima(meccanica) - 1
    sana.vita_perm = 3
    p.giocatori[0].mano = [CARTE["Kit di disassemblaggio"]]
    ricco(p)
    b = {a.bersagli for a in azioni_legali(p, 0) if a.carta == "Kit di disassemblaggio"}
    assert b == {(meccanica.uid,)}
    gioca(p, "Kit di disassemblaggio", bersagli=(meccanica.uid,))
    assert p.trova(meccanica.uid) is None and "Rottami" in nomi(p, 0)


def test_axis_sacrifica_una_creatura_da_3_e_paga_10_ingranaggi():
    assert CARTE["Axis 001, Macchina di Carne"].costo == {"Meccanico": 4, "Sangue": 3}
    p = tavolo()
    piccola, grande = crea(p, 0, 0, "Maiale"), crea(p, 0, 1, "Don Gately")
    p.giocatori[0].mano = [CARTE["Axis 001, Macchina di Carne"]]
    p.giocatori[0].ingranaggi = 10
    ricco(p)
    az = [a for a in azioni_legali(p, 0) if a.carta == "Axis 001, Macchina di Carne"]
    assert az and piccola.uid not in {getattr(a, "extra", None) for a in az}
    applica(p, az[0], g=0)
    while p.pila:
        risolvi_cima(p)
    assert p.trova(grande.uid) is None and p.trova(piccola.uid) is piccola and p.giocatori[0].ingranaggi == 0


def test_multa_mentale_dalla_seconda_carta_del_turno_e_senza_mantenimento():
    p = tavolo()
    gioca(p, "Multa mentale")
    assert all("mantenimento" not in o.dati for o in p.giocatori[0].reliquiario) and oggetti(p, 0) == ["Multa mentale"]
    vita = p.giocatori[0].vita
    p.giocatori[1].mana = {}
    pesca(p, 1)
    assert p.giocatori[0].vita == vita
    pesca(p, 1, 2)
    assert p.giocatori[0].vita == vita + 2
    p.turno += 1
    pesca(p, 1)
    assert p.giocatori[0].vita == vita + 2


def test_bomba_mentale_scambia_attacco_e_vita_attuale_anche_di_un_avversaria():
    p = tavolo()
    cr = crea(p, 1, 0, "Babbo Natale Metallizzato")                       # 3/5
    cr.danno = 3
    gioca(p, "Bomba mentale", bersagli=(cr.uid,))
    assert (attacco(cr), vita_massima(cr) - cr.danno) == (2, 3)
    muro = crea(p, 1, 1, "Ombra del notturno")                           # 0/3
    gioca(p, "Bomba mentale", bersagli=(muro.uid,))
    assert p.trova(muro.uid) is None


@pytest.mark.parametrize("dado,resta", [(2, True), (5, False)])
def test_nanoparticella_resta_finche_non_esce_un_dispari(dado, resta):
    p = tavolo()
    ricco(p)
    t = piazza_trappola(p, 0, CARTE["Nanoparticella involontaria"], 0)
    p.rng.randint = lambda a, b: dado
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert (t in p.giocatori[0].lane[0].trappole) is resta
    assert (CARTE["Nanoparticella involontaria"] in p.giocatori[0].cimitero) is not resta
    if resta:
        p.rng.randint = lambda a, b: 1
        emetti(p, Evento("inizio_turno", {"giocatore": 0}))
        assert t not in p.giocatori[0].lane[0].trappole and CARTE["Nanoparticella involontaria"] in p.giocatori[0].cimitero


def _costa(p, nome, **mana):
    p.giocatori[0].mana = dict(mana)
    return any(a.carta == nome for a in azioni_legali(p, 0))


def test_bisturi_sconta_le_magie_in_mano_in_quel_momento_finche_ci_restano():
    p = tavolo()
    reliquia(p, "Macinatore")
    p.giocatori[0].mano = [CARTE["Legge caldaica"], CARTE["Bisturi di mana"]]
    p.giocatori[0].mana = {"Mente": 2}
    applica(p, next(a for a in azioni_legali(p, 0) if a.carta == "Bisturi di mana"), g=0)
    while p.pila:
        risolvi_cima(p)
    assert oggetti(p, 0) == ["Macinatore"] and CARTE["Bisturi di mana"] in p.giocatori[0].cimitero
    assert _costa(p, "Legge caldaica", Mente=3)
    p.turno += 2                                                          # non scade a fine turno
    assert _costa(p, "Legge caldaica", Mente=3)
    p.giocatori[0].reliquiario.clear()                                    # la reliquia serviva solo prima
    applica(p, next(a for a in azioni_legali(p, 0) if a.carta == "Legge caldaica"), g=0)
    while p.pila:
        risolvi_cima(p)
    p.giocatori[0].mano = [CARTE["Legge caldaica"]]
    assert not _costa(p, "Legge caldaica", Mente=3) and _costa(p, "Legge caldaica", Mente=3, Generico=1)


def test_bisturi_non_vale_senza_reliquia_ne_per_le_carte_pescate_dopo():
    p = tavolo()
    p.giocatori[0].mano = [CARTE["Legge caldaica"]]
    gioca(p, "Bisturi di mana")
    assert not _costa(p, "Legge caldaica", Mente=3)
    reliquia(p, "Macinatore")
    p.giocatori[0].mano = [CARTE["Legge caldaica"]]
    gioca(p, "Bisturi di mana")
    p.giocatori[0].mano.clear()                                           # scartata: lo sconto se ne va con lei
    p.giocatori[0].mazzo.append(CARTE["Legge caldaica"])
    pesca(p, 0)
    assert not _costa(p, "Legge caldaica", Mente=3)


def test_necronegoziare_non_pesca_piu_e_lilla_non_resta():
    assert "Pesca" not in CARTE["Necronegoziare"].testo
    p = tavolo()
    r = p.giocatori[0].rinvigorisci
    gioca(p, "Lillà oscuro")
    assert oggetti(p, 0) == [] and CARTE["Lillà oscuro"] in p.giocatori[0].cimitero
    assert p.giocatori[0].rinvigorisci == r + 1 and p.giocatori[0].germoglia == 1


def test_vegefabbrica_il_danno_lo_prende_chi_controlla_la_struttura():
    p = tavolo()
    sua = crea(p, 1, 0, "Drugo")
    vittima = crea(p, 0, 0, "Maiale")
    s = struttura(p, 0, 0, "Vegefabbrica di vegetorture", vittima)
    p.giocatori[0].vegetali = 2
    usa(p, s, bersagli=(sua.uid,))
    vita = p.giocatori[0].vita
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert sua.danno == 0 and p.giocatori[0].vita == vita - 1


def test_mercato_cura_mana_e_creatura_per_un_turno():
    p = tavolo()
    t = p.metti_terreno(0, 0, CARTE["Mercato"])
    ferita = crea(p, 0, 1, "Babbo Natale Metallizzato")
    ferita.danno = 4
    p.giocatori[0].vegetali = 5
    usa(p, t, "cura", bersagli=(ferita.uid,))
    assert ferita.danno == 0 and p.giocatori[0].vegetali == 4
    p.giocatori[0].mana = {}
    usa(p, t, "mana")
    assert p.giocatori[0].mana.get("Botanico") == 1 and p.giocatori[0].vegetali == 2
    p.giocatori[0].vegetali = 3
    p.giocatori[0].cimitero = [CARTE["Drugo"], CARTE["Bonosmaitropekia"], CARTE["Maiale"]]
    az = [a for a in azioni_legali(p, 0) if a.uid == t.uid and a.nome == "rimetti"]
    assert [a.scelte for a in az] == [("carta", "Maiale")]
    usa(p, t, "rimetti")
    m = next(c for c in p.creature(0) if c.carta.nome == "Maiale")
    assert m.lane == 0 and not m.mal_evocazione and p.giocatori[0].vegetali == 0
    p.fase = "finale"
    from paesaggio.regole.turno import svolgi_fase
    svolgi_fase(p, "finale", None)
    assert p.trova(m.uid) is None and CARTE["Maiale"] in p.giocatori[0].esilio


def test_giardini_chi_viene_coperto_acquisisce_incorruttibile_e_salute():
    p = tavolo()
    p.metti_terreno(0, 0, CARTE["Giardini superiori"])
    cr, altrove = crea(p, 0, 0, "Maiale"), crea(p, 0, 1, "Maiale")
    s, s2 = campo.entra_struttura(p, 0, CARTE["Caverna"], 0), campo.entra_struttura(p, 0, CARTE["Caverna"], 1)
    campo.copri(p, 0, cr, s, gratis=True)
    campo.copri(p, 0, altrove, s2, gratis=True)
    campo.scopri_forzata(p, cr)
    assert {"Incorruttibile", "Salute"} <= cr.keyword and not {"Incorruttibile", "Salute"} & altrove.keyword


@pytest.mark.parametrize("nome,cura", [("Cervo felice", True), ("Cavaliere di Kryo", True), ("Maiale", False)])
def test_foresta_cura_per_un_animale_o_uno_spirito(nome, cura):
    p = tavolo()
    p.metti_terreno(0, 2, CARTE["Foresta degli spiriti animali"])
    p.giocatori[0].vita = 10
    cr = crea(p, 0, 0, nome)
    n = attacco(cr)
    assalto(p, cr)
    assert p.giocatori[0].vita == 10 + (n if cura else 0)


def test_carnificazione_toglie_i_counter():
    p = tavolo()
    cr = crea(p, 1, 0, "Drugo")
    campo.metti_counter(p, cr, 2)
    cr.counter["Scudo"] = 1
    gioca(p, "Carnificazione")
    assert (attacco(cr), vita_massima(cr)) == (2, 2) and not {k: v for k, v in cr.counter.items() if v}


def test_kryo_puo_togliere_l_ultimo_punto_vita():
    p = tavolo()
    p.giocatori[1].vita = 1
    assalto(p, crea(p, 0, 0, "Cavaliere di Kryo"))
    assert p.giocatori[1].vita <= 0


def test_cava_di_cristalli_una_per_giocatore():
    p = tavolo()
    p.metti_terreno(1, 0, CARTE["Cava di cristalli"])
    p.giocatori[0].mano = [CARTE["Cava di cristalli"]]
    assert any(a.carta == "Cava di cristalli" for a in azioni_legali(p, 0))
    p.metti_terreno(0, 0, CARTE["Cava di cristalli"])
    assert not any(a.carta == "Cava di cristalli" for a in azioni_legali(p, 0))


def test_frutteto_tre_mana_dello_stesso_elemento_e_babbo_3_ingranaggi():
    assert CARTE["Frutteto del tutto"].produzione == {"Generico": 3} and CARTE["Frutteto del tutto"].slot == 0
    p = tavolo()
    p.giocatori[0].mano = [CARTE["Maiale"]]
    rispondi(p, babbo_natale=lambda o: o[-1])
    assalto(p, crea(p, 0, 0, "Babbo Natale Metallizzato"))
    assert p.giocatori[0].ingranaggi == 3


def test_i_nomi_vecchi_valgono_ancora():
    for vecchio, nuovo in (("Luria (Citta)", "Luria"), ("Citta del risentimento", "Città del risentimento"), ("Lilla oscuro", "Lillà oscuro")):
        assert CARTE[vecchio] is CARTE[nuovo] and CARTE[nuovo].nome == nuovo


# ---- costi e valori scritti dall'autore, carta per carta --------------------------------------------------------

S, L, M, E, B, G = "Sangue", "Luce", "Meccanico", "Mente", "Botanico", "Generico"
COSTI = {
    "Pira di Zusan": {S: 1}, "Valanga di sangue": {S: 3, G: 2}, "Statua di sangue": {S: 2}, "Villa Morte": {S: 2},
    "Castello soffrire": {S: 3}, "Cataclisma divino": {L: 4, G: 1}, "Cattedrale di Golash": {L: 3, G: 1}, "Chiesa diroccata": {L: 1, G: 1},
    "Akranos sovrano dei cieli": {L: 3, G: 1}, "Urlatore onesto": {L: 2, G: 1}, "Angelus Novus": {L: 3}, "Terremoto meccanico": {M: 4, G: 1},
    "Olio per guarnizioni": {M: 1, G: 2}, "Bulloni a sorpresa": {M: 2}, "Addio!": {L: 1, M: 1, G: 1}, "Ascensore tubolare": {M: 3},
    "Raffinamento BioTech": {M: 2, G: 1}, "Guerriero divergente": {L: 1, M: 1, G: 1}, "Osservare il noumeno": {E: 6}, "Legge caldaica": {E: 3, G: 1},
    "Multa mentale": {E: 3}, "Simulatore di finzioni": {E: 2}, "Levitazione": {E: 2, G: 1}, "Bisturi di mana": {E: 2}, "Obliterare": {E: 1, G: 1},
    "Camera di prismi": {E: 3}, "Drago marino": {E: 2, G: 2}, "Sentinella metaforica": {E: 1, G: 1}, "Ritorno all'humus": {B: 4, G: 1},
    "Florealizzazione": {B: 2, G: 1}, "Parassita del maiale": {B: 1, G: 1}, "Florastasia Papvonka": {B: 4, G: 1}, "Stampante di omini": {G: 4},
    "Macinatore": {G: 2}, "Macina omini": {G: 3}, "Ripristino del Paesaggio": {G: 4}, "Elisir abietto": {G: 2}, "Caverna": {G: 2}, "Granaio": {L: 1},
    "Cannibale di pietra": {G: 4}, "Coppia di omini": {}}
CORPI = {"Cavaliere di Dyo": (4, 2), "Guerriero disonesto": (3, 1), "Fante luriano": (1, 2), "Singolo bestione frammentario": (4, 4), "Arciere di mais": (2, 2)}
TERRENI = {"Campi di fango": ({S: 3}, 1), "Luria": ({L: 2}, 3), "Laghetto celeste": ({L: 3}, 2), "Serra di Yuva": ({B: 2}, 1), "Grande tundra piangente": ({B: 4}, 1)}


def test_costi_valori_e_terreni_della_lista():
    assert {n: CARTE[n].costo for n in COSTI} == COSTI
    assert {n: (CARTE[n].attacco, CARTE[n].vita) for n in CORPI} == CORPI
    assert {n: (CARTE[n].produzione, CARTE[n].slot) for n in TERRENI} == TERRENI
    assert CARTE["Paura"].tipo == "Magia normale" and "Rapida" not in CARTE["Paura"].testo


# ---- casi del regolamento non coperti dalle prove di sopra ----

def _in_villa_morte(p, turni):
    cr = crea(p, 0, 0, "Drugo")
    s = struttura(p, 0, 0, "Villa Morte", cr)
    cr.dati["turni_coperta"] = turni
    return cr, s, attacco(cr), vita_massima(cr)


def test_7_25_il_patto_si_completa_anche_uscendo_con_viaggiare():
    p = tavolo()
    cr, _, a, v = _in_villa_morte(p, 2)
    cr.keyword.add("Viaggiare")
    viaggia(p, 0, cr, 1)
    assert cr.coperta_da is None and cr.lane == 1
    assert keyword.ha_keyword(cr, "Trascendenza") and (attacco(cr), vita_massima(cr)) == (a + 1, max(1, v - 1))


def test_7_25_se_villa_morte_cade_dopo_i_2_turni_niente_riduzione_e_niente_premio():
    p = tavolo()
    cr, s, a, v = _in_villa_morte(p, 2)
    campo._cade(p, s)
    assert cr.coperta_da is None and not keyword.ha_keyword(cr, "Trascendenza")
    assert (attacco(cr), vita_massima(cr)) == (a, v)


def test_3_5_due_bisturi_non_si_cumulano_e_non_toccano_chi_non_ha_generico():
    p = tavolo()
    reliquia(p, "Macinatore")
    p.giocatori[0].mano = [CARTE["Legge caldaica"], CARTE["Osservare il noumeno"]]         # 3 Mente 1 Generico, 6 Mente
    gioca(p, "Bisturi di mana")
    gioca(p, "Bisturi di mana")
    assert _costa(p, "Legge caldaica", Mente=3) and not _costa(p, "Legge caldaica", Mente=2)
    assert not _costa(p, "Osservare il noumeno", Mente=5)


def test_8_13_carnificazione_toglie_anche_la_sospensione():
    p = tavolo()
    cr = crea(p, 1, 0, "Drugo")
    keyword.sospendi(p, cr, 2)
    assert "Sospesa" in cr.stati
    gioca(p, "Carnificazione")
    assert "Sospesa" not in cr.stati and not cr.counter.get("Sospensione")
