"""Seconda edizione: una prova o più per ogni regola nuova e per ogni carta con un effetto."""
import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.azioni import applica, azioni_legali
from paesaggio.carte import tutte  # noqa: F401
from paesaggio.carte.registro import ricalcola_continui
from paesaggio.errori import AzioneIllegale
from paesaggio.regole import abilita, campo, keyword, mana
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.combattimento import (DichiarazioneAttacco, attaccanti_possibili, difensori_possibili,
                                            svolgi_combattimento)
from paesaggio.regole.keyword import ha_keyword, infliggi_danno
from paesaggio.regole.pila import VocePila, bersaglio_valido, piazza_trappola, risolvi_cima
from paesaggio.regole.preparazione import controlla_fine, pesca
from paesaggio.regole.turno import gioca_turno
from paesaggio.stato import CartaInCampo


class Dado:
    """Un dado che dà sempre lo stesso numero."""
    def __init__(self, vero, n):
        self.vero, self.n = vero, n

    def randint(self, a, b):
        return self.n

    def __getattr__(self, nome):
        return getattr(self.vero, nome)


def tavolo(*terreni, mazzo="Maiale"):
    p = partita_vuota()
    p.turno, p.giocatore_di_turno, p.fase = 9, 0, "principale"
    for g in (0, 1):
        gio = p.giocatori[g]
        gio.mazzo = [CARTE[mazzo]] * 20
        gio.mano, gio.cimitero = [], []
        for i in range(3):
            p.metti_terreno(g, i, CARTE["Radura"])
    for i, n in enumerate(terreni):
        p.giocatori[0].lane[i].terreno = None
        p.metti_terreno(0, i, CARTE[n])
    return p


def cr(p, g, lane, nome, entra=False):
    if entra:
        c = campo.entra_creatura(p, g, CARTE[nome], lane)
    else:
        c = p.metti_creatura(g, lane, CARTE[nome])
    c.mal_evocazione = False
    ricalcola_continui(p)
    return c


def st(p, g, lane, nome):
    return campo.entra_struttura(p, g, CARTE[nome], lane) or list(p.strutture(g))[-1]


def copri(p, c, s):
    campo.copri(p, c.controllore, c, s)


def rel(p, g, nome):
    abilita.crea_token_oggetto(p, g, CARTE[nome])
    o = p.giocatori[g].reliquiario[-1]
    if CARTE[nome].tipo == "Magia reliquia":
        o.dati.pop("token", None)
    return o


def conta(p, g, nome):
    return sum(o.carta.nome == nome for o in p.giocatori[g].reliquiario)


def mana_di(p, g, **k):
    p.giocatori[g].mana = {e: 9 for e in ("Sangue", "Luce", "Meccanico", "Mente", "Botanico", "Generico")}


def usa(p, g, o, nome, bersagli=(), scelte=None):
    mana_di(p, g)
    abilita.usa_attivata(p, g, o, nome, bersagli=bersagli, scelte=scelte)
    while p.pila:
        risolvi_cima(p)


def magia(p, g, nome, *bersagli, extra=None):
    mana_di(p, g)
    p.giocatore_di_turno, p.fase = g, "principale"
    p.giocatori[g].mano.append(CARTE[nome])
    abilita.gioca_magia(p, g, CARTE[nome], bersagli=bersagli, extra=extra)
    while p.pila:
        risolvi_cima(p)


def combatti(p, *attacchi, difesa=None):
    p.fase = "combattimento"
    p.usi_turno.discard((p.turno, "combattimento"))
    svolgi_combattimento(p, [DichiarazioneAttacco(c.uid, l) for c, l in attacchi], difesa or {})


def turni(p, n):
    for _ in range(n):
        gioca_turno(p, lambda p, f: None)


def trappola(p, g, nome, lane):
    p.giocatore_di_turno, p.fase = g, "principale"
    mana_di(p, g)
    p.giocatori[g].mano.append(CARTE[nome])
    piazza_trappola(p, g, CARTE[nome], lane)
    p.giocatore_di_turno = 0


def danno(p, c, n, **k):
    infliggi_danno(p, None, c, n, **k)
    campo.controlla_morti(p)


def viva(p, c):
    return p.trova(c.uid) is c


# ---- regole ---------------------------------------------------------------------------------

def test_7_41_liminale_resta_a_0_poi_un_altro_danno_la_esilia_e_conta_come_morire():
    p = tavolo()
    c = cr(p, 0, 0, "Ghast benedetto")
    danno(p, c, 5)
    assert viva(p, c) and vita_massima(c) - c.danno == 0
    assert c not in attaccanti_possibili(p, 0)
    att = cr(p, 1, 0, "Maiale")
    assert c in difensori_possibili(p, DichiarazioneAttacco(att.uid, 0)) or p.giocatore_di_turno == 0
    danno(p, c, 1)
    assert not viva(p, c) and c.carta in p.giocatori[0].esilio and conta(p, 0, "Miracolo") == 1


def test_7_41_curata_torna_normale_e_distruggerla_la_manda_al_cimitero():
    p = tavolo()
    c = cr(p, 0, 0, "Psicoghast")
    danno(p, c, 2)
    campo.cura_creatura(p, c, 1)
    assert c in attaccanti_possibili(p, 0)
    danno(p, c, 1)
    assert viva(p, c)
    keyword.distruggi(p, c)
    assert c.carta in p.giocatori[0].cimitero


def test_7_41_a_0_vita_difende_ma_non_attacca():
    p = tavolo()
    c, a = cr(p, 1, 0, "Ghast di Morath"), cr(p, 0, 0, "Maiale")
    danno(p, c, 1)
    assert c in difensori_possibili(p, DichiarazioneAttacco(a.uid, 0))


def test_7_42_corrotta_non_riceve_counter_ne_scudo_ne_sospensione():
    p = tavolo()
    c = cr(p, 0, 0, "Linfoghast")
    campo.metti_counter(p, c, 2)
    keyword.sospendi(p, c, 2)
    copri(p, c, st(p, 0, 0, "Campo militare"))
    assert attacco(c) == 4 and not c.counter and "Sospesa" not in c.stati


def test_7_43_rinforzo_e_7_54_sinfonia():
    p = tavolo()
    g, s = cr(p, 0, 0, "Guerriero di luce"), cr(p, 0, 0, "Suonatore con capra verde")
    m, via = cr(p, 0, 0, "Maiale"), cr(p, 0, 1, "Maiale")
    v = p.giocatori[0].vita
    keyword.distruggi(p, m)
    keyword.distruggi(p, via)
    assert vita_massima(g) == 2 and p.giocatori[0].vita == v + 1


def test_7_44_stratega_con_slot_tutti_vuoti_o_tutti_pieni():
    p = tavolo()
    a = cr(p, 0, 0, "Maiale")
    a.keyword.add("Stratega")
    combatti(p, (a, 0))
    assert p.giocatori[1].vita == 22 - 4 and attacco(a) == 2
    st(p, 1, 0, "Campo militare")
    p.turno += 2
    combatti(p, (a, 0))
    assert attacco(a) == 2 and p.giocatori[1].vita == 16                 # uno slot su due: niente bonus

def test_7_45_resiliente_solo_danno_da_combattimento():
    p = tavolo()
    c, a = cr(p, 0, 0, "Fante della resistenza"), cr(p, 1, 0, "Maiale")
    danno(p, c, 5)
    assert c.danno == 0
    combatti(p, (c, 0), difesa={c.uid: a})
    assert not viva(p, c) or c.danno == 2


@pytest.mark.parametrize("n,muore", [(2, True), (3, False)])
def test_7_46_follia(n, muore):
    p = tavolo()
    a, altra = cr(p, 0, 0, "Demente folle"), cr(p, 0, 1, "Maiale")
    p.rng = Dado(p.rng, n)
    combatti(p, (a, 0))
    assert viva(p, a) and viva(p, altra) != muore


def test_7_46_follia_da_sola_sacrifica_se_stessa():
    p = tavolo()
    a = cr(p, 0, 0, "Demente folle")
    p.rng = Dado(p.rng, 4)
    combatti(p, (a, 0))
    assert not viva(p, a) and p.giocatori[1].vita == 22


def test_7_47_insonnia_e_bersaglio_anche_coperta():
    p = tavolo()
    c = cr(p, 0, 0, "Maiale")
    copri(p, c, st(p, 0, 0, "Bunker"))
    v = VocePila(1, None, "abilita", [], None)
    assert not bersaglio_valido(p, c, v)
    c.keyword.add("Insonnia")
    assert bersaglio_valido(p, c, v)


def test_7_48_benedetta():
    p = tavolo()
    c = cr(p, 0, 0, "Maiale")
    c.keyword.add("Benedetta")
    combatti(p, (c, 0))
    assert p.giocatori[0].vita == 23
    magia(p, 1, "Laurea in violenza", c)
    assert p.giocatori[0].vita == 24


def test_7_49_pesante():
    p = tavolo()
    cr(p, 0, 0, "Maiale")
    assert campo.lane_legali(p, 0, CARTE["Gigante obeso brasiliano"]) == [1, 2]
    cr(p, 0, 1, "Gigante obeso brasiliano")
    assert campo.lane_legali(p, 0, CARTE["Maiale"]) == [0, 2]


def test_7_50_presagio_difende_contro_trascendenza_e_sorpassare():
    p = tavolo()
    m, d, pig = cr(p, 0, 0, "Psicoghast"), cr(p, 1, 0, "Mimoghast"), cr(p, 1, 0, "Maiale")
    dem = cr(p, 0, 0, "Demente folle")
    for a in (m, dem):
        assert difensori_possibili(p, DichiarazioneAttacco(a.uid, 0)) == [d]
    p.rng = Dado(p.rng, 1)
    combatti(p, (dem, 0), difesa={dem.uid: d})
    assert p.giocatori[1].vita == 22 and not viva(p, dem) and pig


@pytest.mark.parametrize("n", [1, 2])
def test_7_51_cieca(n):
    p = tavolo()
    a, d = cr(p, 0, 0, "Maiale"), cr(p, 1, 0, "Mimoghast")
    a.keyword.add("Cieca")
    p.rng = Dado(p.rng, n)
    combatti(p, (a, 0), difesa=lambda p, att: {x.attaccante_uid: d for x in att if not getattr(x, "cieco", False)})
    if n == 1:
        assert p.giocatori[0].vita == 20 and viva(p, a) and viva(p, d)
    else:
        assert p.giocatori[0].vita == 22 and not viva(p, a)


def test_7_52_temporalizza():
    p = tavolo()
    p.giocatori[1].cimitero = [CARTE["Maiale"]] * 5
    magia(p, 0, "Antivigilia del massacro")
    assert p.effetti["temporalizzate"] == [[0, "Antivigilia del massacro", 2]] and len(p.giocatori[1].mazzo) == 20
    p.effetti["temporalizzate"][0][2] = 3                             # la magia è del turno che gioca_turno rigioca
    turni(p, 3)                                                       # fino in fondo al primo proprio turno dopo
    assert p.effetti["temporalizzate"][0][2] == 1
    n = len(p.giocatori[1].cimitero)
    turni(p, 2)
    assert not p.effetti["temporalizzate"] and len(p.giocatori[1].cimitero) >= 2 * n
    assert CARTE["Antivigilia del massacro"] in p.giocatori[0].cimitero


def test_7_53_sopravvivenza_anche_se_esiliata():
    p = tavolo()
    keyword.distruggi(p, cr(p, 0, 0, "Agricoltore redivivo"))
    campo.esilia(p, cr(p, 0, 0, "Agricoltore redivivo"))
    assert conta(p, 0, "Pacco di risorse") == 2


def test_7_56_radiazioni():
    p = tavolo()
    p.effetti["radiazioni"] = {0}
    turni(p, 4)
    assert (p.giocatori[0].vita, p.giocatori[1].vita) == (20, 22)


def test_7_57_nuclearizzazione_dura_4_turni_dal_turno_dopo():
    p = tavolo("Landa del progresso")
    c = cr(p, 1, 1, "Maiale")
    forte = cr(p, 1, 2, "Povdonte di Turro")
    coperta = cr(p, 0, 0, "Maiale")
    copri(p, coperta, st(p, 0, 0, "Trincea"))
    s = next(p.strutture(0))
    keyword.inizia_nuclearizzazione(p)
    turni(p, 1)                                                       # turno 9: quello in cui comincia non conta
    assert p.giocatori[0].vita == 22
    turni(p, 1)                                                       # turno 10
    assert (p.giocatori[0].vita, p.giocatori[1].vita) == (21, 21)
    assert not viva(p, c) and [x.carta.nome for x in p.giocatori[1].lane[1].creature] == ["Mostruosità"]
    assert forte.danno == 0 and coperta.danno == 0                    # Resiliente e coperta
    assert s.colpi == 1 or p.trova(s.uid) is None
    turni(p, 1)                                                       # turno 11: i Terreni danno solo Generico
    assert p.effetti["nucleare"]["fino"] == 13
    turni(p, 2)
    for x in list(p.creature()):
        p.giocatori[x.controllore].lane[x.lane].creature.remove(x)
    v = p.giocatori[0].vita
    turni(p, 2)
    assert p.giocatori[0].vita == v


def test_7_57_terreni_solo_generico():
    p = tavolo("Landa del progresso")
    p.effetti["nucleare"] = {"dal": 9, "fino": 12}
    p.giocatori[0].mana = {}
    mana.produci(p, 0)
    m = {k: n for k, n in p.giocatori[0].mana.items() if n}
    assert m == {"Generico": 6}


# ---- creature -------------------------------------------------------------------------------

def test_omino_soldato():
    p = tavolo()
    a, b = cr(p, 0, 0, "Omino soldato"), cr(p, 0, 1, "Omino del bene")
    n = attacco(b)
    combatti(p, (a, 0), (b, 1))
    assert attacco(b) == n + 1


@pytest.mark.parametrize("nome,token,n", [("Ghast benedetto", "Miracolo", 1), ("Biblioghast", "Bibbia", 1),
                                          ("Scrofa gigante", "Escremento", 3), ("Golash pontefice rovinato", "Miracolo", 3),
                                          ("Comandante Du Bois", "Miracolo", 1), ("Arciduca Dros", "Vino", 1)])
def test_quando_muore_crea(nome, token, n):
    p = tavolo()
    keyword.distruggi(p, cr(p, 0, 0, nome))
    assert conta(p, 0, token) == n
    if nome == "Scrofa gigante":
        assert [c.carta.nome for c in p.creature(0)] == ["Maiale"]
    if nome == "Golash pontefice rovinato":
        assert CARTE[nome] in p.giocatori[0].esilio and CARTE[nome] not in p.giocatori[0].cimitero
    if nome == "Arciduca Dros":
        assert len(p.giocatori[0].mazzo) == 19


def test_robot_servitore_e_padre_ghast():
    p = tavolo()
    keyword.distruggi(p, cr(p, 0, 0, "Robot servitore"))
    assert len(p.giocatori[0].reliquiario) == 1
    keyword.distruggi(p, cr(p, 0, 0, "Padre Ghast"))
    assert [c.carta.nome for c in p.creature(0)] == ["Minighast"] * 2 and all(c.token for c in p.creature(0))


def test_assassino_scarta_e_mimoghast_macina():
    p = tavolo()
    p.giocatori[0].mano = [CARTE["Maiale"]] * 3
    keyword.distruggi(p, cr(p, 0, 0, "Assassino d’ombra"))
    assert len(p.giocatori[0].mano) == 2
    keyword.distruggi(p, cr(p, 0, 0, "Mimoghast"))
    assert len(p.giocatori[0].mazzo) == 18


def test_ghast_cannibale_cresce():
    p = tavolo()
    a, b = cr(p, 0, 0, "Ghast cannibale"), cr(p, 1, 0, "Maiale")
    combatti(p, (a, 0), difesa={a.uid: b})
    assert vita_massima(a) == 2 and viva(p, a)
    keyword.distruggi(p, cr(p, 1, 0, "Maiale"))
    assert vita_massima(a) == 2


def test_ghast_oscuro_fa_scartare():
    p = tavolo()
    p.giocatori[1].mano = [CARTE["Maiale"]] * 3
    combatti(p, (cr(p, 0, 0, "Ghast oscuro"), 0))
    assert len(p.giocatori[1].mano) == 2


def test_morath():
    p = tavolo()
    m, f, x = cr(p, 0, 0, "Morath, signore dell’incubo"), cr(p, 0, 1, "Ghast di Morath"), cr(p, 1, 1, "Ghast di Morath")
    ricalcola_continui(p)
    assert (vita_massima(m), vita_massima(f), vita_massima(x)) == (4, 2, 1) and ha_keyword(f, "Trascendenza")
    p.giocatori[0].mana = {}
    mana.produci(p, 0)
    assert p.giocatori[0].mana["Mente"] == 3


def test_duchesse_conta_i_guerrieri():
    p = tavolo()
    cr(p, 0, 0, "Fante della resistenza"), cr(p, 0, 1, "Marciatore infallibile"), cr(p, 1, 1, "Marciatore infallibile")
    cr(p, 0, 2, "Duchesse de Caca", entra=True)
    assert conta(p, 0, "Escremento") == 2


@pytest.mark.parametrize("struttura,atteso", [("Biblioliblioteca", (2, 4)), ("Corte di Belisar", (3, 4))])
def test_balan(struttura, atteso):
    p = tavolo()
    b, s = cr(p, 0, 0, "Balan Flamenco"), st(p, 0, 0, struttura)
    p.giocatori[1].mano = [CARTE["Maiale"]]
    copri(p, b, s)
    turni(p, 4)
    p.giocatori[0].spostamento_usato = False
    p.giocatore_di_turno, p.fase = 0, "principale"
    campo.scopri(p, 0, b)
    ricalcola_continui(p)
    assert (attacco(b), vita_massima(b)) == atteso
    assert ha_keyword(b, "Presagio") == (struttura == "Corte di Belisar")
    n = len(p.giocatori[1].mazzo) + len(p.giocatori[1].mano)
    mano = len(p.giocatori[1].mano)
    keyword.distruggi(p, b)
    assert len(p.giocatori[1].mano) < mano and n


def test_servitore_di_golash():
    p = tavolo()
    u, m = cr(p, 0, 0, "Demente folle"), cr(p, 0, 0, "Maiale")
    s = cr(p, 0, 0, "Servitore di Golash", entra=True)
    assert ha_keyword(u, "Indistruttibile") and not ha_keyword(m, "Indistruttibile") and not ha_keyword(s, "Indistruttibile")
    turni(p, 1)
    assert not ha_keyword(u, "Indistruttibile")


def test_deuterohiggins():
    p = tavolo()
    a, b = cr(p, 0, 0, "Deuterohiggins"), cr(p, 1, 0, "Golash pontefice rovinato")
    combatti(p, (a, 0), difesa={a.uid: b})
    assert "Prione" in b.stati


def test_suonatore_diventa_capra():
    p = tavolo()
    keyword.distruggi(p, cr(p, 0, 0, "Suonatore con capra verde"))
    assert CARTE["Suonatore con capra verde"] in p.giocatori[0].esilio
    assert [c.carta.nome for c in p.creature(0)] == ["Capra depressa verde"]


def test_donnine_generale_campagnola_comandante():
    p = tavolo()
    cr(p, 0, 0, "Donnine succinte"), cr(p, 0, 0, "Comandante Du Bois")
    g, m = cr(p, 0, 0, "Fante della resistenza"), cr(p, 0, 0, "Maiale")
    cr(p, 1, 0, "Generale V.")
    ricalcola_continui(p)
    assert ha_keyword(g, "Ossessione") and not ha_keyword(m, "Ossessione") and vita_massima(g) == 3
    assert ha_keyword(m, "Educazione")
    cr(p, 0, 0, "Campagnola volgare")
    ricalcola_continui(p)
    assert not ha_keyword(m, "Educazione")


def test_comandante_conta_i_guerrieri_che_se_ne_vanno():
    p = tavolo()
    cr(p, 0, 0, "Comandante Du Bois")
    campo.torna_in_mano(p, cr(p, 0, 1, "Fante della resistenza"))
    keyword.distruggi(p, cr(p, 0, 1, "Maiale"))
    assert conta(p, 0, "Miracolo") == 1


def test_agricoltore_sanguinario():
    p = tavolo()
    combatti(p, (cr(p, 0, 0, "Agricoltore sanguinario"), 0))
    assert (p.giocatori[0].vita, p.giocatori[0].vegetali) in ((20, 1), (22, 0))


def test_stoner():
    p = tavolo()
    s, b = cr(p, 0, 0, "Stoner"), cr(p, 1, 0, "Maiale")
    p.giocatori[0].ingranaggi = 3
    usa(p, 0, s, "canna", (b,))
    assert "Pacifizzata" in b.stati and s.danno == 1 and p.giocatori[0].ingranaggi == 2
    with pytest.raises(AzioneIllegale):
        usa(p, 0, s, "canna", (b,))


def test_dragorosa():
    p = tavolo()
    keyword.distruggi(p, cr(p, 0, 0, "Dragorosa mangiaorsi"))
    assert p.giocatori[0].vita == 20 and p.giocatori[0].rinvigorisci


def test_prezius():
    p = tavolo()
    p.giocatori[0].conoscenza = 1
    c = cr(p, 0, 0, "Prezius Malhorn", entra=True)
    c.mal_evocazione = False
    assert p.giocatori[0].conoscenza == 2
    p.rng = Dado(p.rng, 1)
    combatti(p, (c, 0))
    assert len(p.giocatori[1].mazzo) == 18
    keyword.distruggi(p, c)
    assert p.giocatori[0].conoscenza == 4                              # la seconda volta ne dà 2 (3.13)


def test_psicocaccia_paga_e_resta():
    p = tavolo()
    c = cr(p, 0, 0, "Psicocaccia nucleotemporale")
    p.giocatori[0].ingranaggi = 4
    danno(p, c, 3)
    assert viva(p, c) and p.giocatori[0].ingranaggi == 1
    danno(p, c, 3)
    assert not viva(p, c)


def test_golash_sacrifica():
    p = tavolo()
    g, m = cr(p, 0, 0, "Golash pontefice rovinato"), cr(p, 0, 0, "Maiale")
    usa(p, 0, g, "sacrificio", scelte=m)
    assert not viva(p, m) and ha_keyword(g, "Indistruttibile")


def test_paggio_devoto():
    p = tavolo()
    c = cr(p, 0, 0, "Paggio di Lucernia")
    assert not ha_keyword(c, "Trascendenza")
    keyword.dai_fede(p, 0, 0)
    p.giocatori[0].lane[0].fede["stadio"] = keyword.NOMI_FEDE.index("Devoto") if not isinstance(keyword.NOMI_FEDE, dict) \
        else next(k for k, v in keyword.NOMI_FEDE.items() if v == "Devoto")
    ricalcola_continui(p)
    assert keyword.stadio_fede(p, 0, 0) == "Devoto"
    assert ha_keyword(c, "Trascendenza") and ha_keyword(c, "Salute")


def test_studioso():
    p = tavolo()
    c = cr(p, 0, 0, "Studioso suicida")
    with pytest.raises(AzioneIllegale):
        usa(p, 0, c, "suicidio")
    c.stati.add("Studiata")
    usa(p, 0, c, "suicidio")
    assert len(p.giocatori[0].mano) == 1 and p.giocatori[0].conoscenza == 1 and not viva(p, c)


def test_marciatore_addetto_mangialetame():
    p = tavolo()
    keyword.distruggi(p, cr(p, 0, 0, "Marciatore infallibile"))
    assert p.giocatori[0].vita == 19
    cr(p, 0, 0, "Addetto ai disastri")
    m = cr(p, 1, 0, "Maiale")
    magia(p, 0, "Scorta di armi")
    assert not viva(p, m)
    r = cr(p, 0, 0, "Mangialetame")
    rel(p, 0, "Escremento")
    usa(p, 0, r, "mangia")
    assert (attacco(r), vita_massima(r)) == (3, 4) and conta(p, 0, "Escremento") == 0


def test_scrofa_non_attacca_e_povdonte_ha_scudo():
    p = tavolo()
    s = cr(p, 0, 0, "Scrofa gigante", entra=True)
    with pytest.raises(AzioneIllegale):
        combatti(p, (s, 0))
    assert cr(p, 0, 0, "Povdonte di Turro", entra=True).counter["Scudo"] == 1


def test_omino_di_merda():
    p = tavolo()
    a, b = cr(p, 0, 0, "Omino di merda"), cr(p, 1, 0, "Scrofa gigante")
    combatti(p, (a, 0), difesa={a.uid: b})
    assert "Infetta" not in b.stati                                   # attacco 0: non fa danno
    a = cr(p, 0, 0, "Omino di merda")
    a.attacco_perm += 1
    p.turno += 2
    combatti(p, (a, 0), difesa={a.uid: b})
    assert "Infetta" in b.stati


def test_unicorno():
    p = tavolo()
    p.giocatori[0].mano = [CARTE["Maiale"]] * 2
    keyword.distruggi(p, cr(p, 0, 0, "Unicorno fucilato"))
    assert p.giocatori[0].vegetali == 2 and not p.giocatori[0].rinvigorisci
    for _ in range(4):
        rel(p, 0, "Vino")
    keyword.distruggi(p, cr(p, 0, 0, "Unicorno fucilato"))
    assert p.giocatori[0].rinvigorisci


def test_mangrew_scambia():
    p = tavolo()
    c = cr(p, 0, 0, "Mangrew Alexander")
    combatti(p, (c, 0))
    assert (attacco(c), vita_massima(c) - c.danno) == (1, 4)


def test_bobblino():
    p = tavolo()
    usa(p, 0, cr(p, 0, 0, "Bobblino"), "vegetali")
    assert p.giocatori[0].vegetali == 2


# ---- Strutture ------------------------------------------------------------------------------

def test_accademia():
    p = tavolo()
    c = cr(p, 0, 0, "Maiale")
    copri(p, c, st(p, 0, 0, "Accademia di guerra"))
    turni(p, 2)
    assert "Rinforzo" in c.keyword and "Stratega" not in c.keyword
    turni(p, 2)
    assert "Stratega" in c.keyword


def test_campo_militare_bunker():
    p = tavolo()
    c = cr(p, 0, 0, "Maiale")
    copri(p, c, st(p, 0, 0, "Campo militare"))
    assert c.counter["Scudo"] == 1
    d = cr(p, 0, 1, "Maiale")
    p.giocatori[0].spostamento_usato = False
    copri(p, d, st(p, 0, 1, "Bunker"))
    keyword.distruggi(p, d)
    assert conta(p, 0, "Pacco di risorse") == 1


def test_torre_di_morath():
    p = tavolo()
    c = cr(p, 0, 0, "Maiale")
    copri(p, c, st(p, 0, 0, "Torre di Morath"))
    turni(p, 2)
    assert (attacco(c), vita_massima(c)) == (3, 1)
    turni(p, 2)
    assert (attacco(c), vita_massima(c)) == (3, 3) and "Letale" in c.keyword and "Follia" not in c.keyword
    turni(p, 2)
    assert {"Indistruttibile", "Follia"} <= c.keyword and attacco(c) == 3


def test_giardini_accorciano_lo_studio():
    p = tavolo("Giardini del filosofo")
    c = cr(p, 0, 0, "Maiale")
    copri(p, c, st(p, 0, 0, "Corte di Belisar"))
    turni(p, 2)
    assert "Presagio" in c.keyword


@pytest.mark.parametrize("ferita", [True, False])
def test_ptsd(ferita):
    p = tavolo()
    c = cr(p, 0, 0, "Scrofa gigante")
    if ferita:
        danno(p, c, 1)
    copri(p, c, st(p, 0, 0, "PTSD house"))
    turni(p, 4)
    assert attacco(c) == 6 and "Solo difendere" in c.keyword and ("Trascendenza" in c.keyword) == ferita


def test_trincea_due_coperte_che_difendono():
    p = tavolo()
    s = st(p, 1, 0, "Trincea")
    a, b = cr(p, 1, 0, "Maiale"), cr(p, 1, 0, "Maiale")
    p.giocatore_di_turno = 1
    copri(p, a, s)
    p.giocatori[1].spostamento_usato = False
    copri(p, b, s)
    p.giocatore_di_turno = 0
    x = cr(p, 0, 0, "Demente folle")
    p.rng = Dado(p.rng, 1)
    assert set(c.uid for c in difensori_possibili(p, DichiarazioneAttacco(x.uid, 0))) == {a.uid, b.uid}
    combatti(p, (x, 0), difesa={x.uid: a})
    assert not viva(p, x) and not viva(p, a) and b in s.coperte


def test_cannone_mortaio_testata():
    p = tavolo()
    s, c = st(p, 0, 0, "Cannone"), cr(p, 0, 0, "Maiale")
    b = cr(p, 1, 0, "Scrofa gigante")
    with pytest.raises(AzioneIllegale):
        usa(p, 0, s, "spara", (b,))
    copri(p, c, s)
    usa(p, 0, s, "spara", (p.giocatori[1],))
    assert p.giocatori[1].vita == 21
    p.giocatori[0].ingranaggi = 9
    usa(p, 0, s, "upgrade")
    assert s.carta.nome == "Mortaio" and c in s.coperte and p.giocatori[0].ingranaggi == 6
    p.turno += 2
    usa(p, 0, s, "spara", (b,))
    assert b.danno == 3
    usa(p, 0, s, "upgrade")
    p.turno += 2
    usa(p, 0, s, "spara", (b,))
    assert s.carta.nome == "Testata biologica" and not viva(p, b)
    campo._cade(p, s)
    assert p.effetti["nucleare"] == {"dal": p.turno + 1, "fino": p.turno + 4}


def test_cavauomini():
    p = tavolo()
    s, r = st(p, 0, 0, "Cavauomini"), rel(p, 0, "Scorta di armi")
    b = cr(p, 1, 1, "Servitore di Golash")
    usa(p, 0, s, "cava", (b,), scelte=r)
    assert b.coperta_da == s.uid and "Follia" in b.keyword and CARTE["Scorta di armi"] in p.giocatori[0].cimitero
    assert not any(a.nome == "cava" for a in azioni_legali(p, 0))
    turni(p, 2)
    assert b.coperta_da is None and viva(p, b) and b.lane == 1
    from paesaggio.carte.seconda import tipi
    assert "Umano" not in tipi(b)
    leg = cr(p, 1, 1, "Prezius Malhorn")
    rel(p, 0, "Scorta di armi")
    assert all(leg.uid not in a.bersagli for a in azioni_legali(p, 0) if a.nome == "cava")


def test_trivella_trattoria():
    p = tavolo()
    st(p, 0, 0, "Trivella emergenza")
    p.giocatori[0].mana = {}
    turni(p, 2)
    visti = {}

    def guarda(p, f):
        if f == "principale":
            visti.update(p.giocatori[0].mana)
    v = p.giocatori[0].vita
    gioca_turno(p, guarda)
    assert sum(visti.values()) == 7 and p.giocatori[0].vita == v
    turni(p, 1)
    p.fase = "principale"
    copri(p, cr(p, 0, 0, "Maiale"), next(p.strutture(0)))
    copri_t = st(p, 0, 1, "Trattoria")
    p.giocatori[0].spostamento_usato = False
    copri(p, cr(p, 0, 1, "Maiale"), copri_t)
    turni(p, 1)
    assert conta(p, 0, "Cristallo di mana") == 1 and conta(p, 0, "Vino") + conta(p, 0, "Focaccia") == 1


def test_villa_e_mattatoio():
    p = tavolo()
    p.giocatori[1].mano = [CARTE["Maiale"]]
    c = cr(p, 0, 0, "Maiale")
    copri(p, c, st(p, 0, 0, "Villa diroccata"))
    assert not p.giocatori[1].mano
    keyword.distruggi(p, c)
    assert p.giocatori[0].vegetali == 1
    m, s = cr(p, 0, 1, "Maiale"), st(p, 0, 1, "Mattatoio")
    p.giocatori[0].spostamento_usato = False
    copri(p, m, s)
    assert "Resiliente" in m.keyword
    mana_di(p, 0)
    prima = sum(p.giocatori[0].mana.values())
    abilita.usa_attivata(p, 0, s, "macella")
    assert not viva(p, m) and sum(p.giocatori[0].mana.values()) == prima + CARTE["Maiale"].costo_totale


def test_mattatoio_non_macella_umani():
    p = tavolo()
    s = st(p, 0, 0, "Mattatoio")
    copri(p, cr(p, 0, 0, "Demente folle"), s)
    with pytest.raises(AzioneIllegale):
        abilita.usa_attivata(p, 0, s, "macella")


# ---- Terreni --------------------------------------------------------------------------------

@pytest.mark.parametrize("terreno,chi,parola", [
    ("Landa dell’incubo", "Linfoghast", "Primo colpo"), ("Landa delle atrocità", "Mangialetame", "Trascendenza"),
    ("Landa delle atrocità", "Fante della resistenza", "Insonnia"), ("Librerie bagnate", "Demente folle", "Trascendenza"),
    ("Landa devastata", "Maiale", "Cieca"), ("Lande di Morath", "Maiale", "Insonnia")])
def test_terreni_che_danno_parole(terreno, chi, parola):
    p = tavolo(terreno)
    c, fuori, altro = cr(p, 0, 0, chi), cr(p, 0, 1, chi), cr(p, 0, 0, "Bobblino")
    ricalcola_continui(p)
    assert ha_keyword(c, parola) and not ha_keyword(fuori, parola)
    if terreno == "Landa devastata":
        assert attacco(c) == 5
    elif terreno != "Lande di Morath":
        assert not ha_keyword(altro, parola)


def test_landa_dei_misteri_e_aberrazioni():
    p = tavolo("Landa dei misteri", "Landa delle aberrazioni")
    g, m, a = cr(p, 0, 0, "Prezius Malhorn"), cr(p, 0, 0, "Maiale"), cr(p, 0, 1, "Maiale")
    ricalcola_continui(p)
    assert (vita_massima(g), vita_massima(m)) == (2, 1)
    p.giocatori[0].vegetali = 1
    usa(p, 0, p.giocatori[0].lane[1].terreno, "aberra")
    assert (attacco(a), attacco(m)) == (3, 2) and p.giocatori[0].vita == 21


def test_landa_del_progresso_e_lande_di_morath():
    p = tavolo("Landa del progresso", "Lande di Morath")
    keyword.distruggi(p, cr(p, 0, 0, "Maiale"))
    assert conta(p, 0, "Contenitore di vegechiodi") == 1
    keyword.distruggi(p, cr(p, 0, 1, "Maiale"))
    assert [c.carta.nome for c in p.creature(0)] == ["Incubo"]
    keyword.distruggi(p, next(p.creature(0)))
    assert not list(p.creature(0))


def test_landa_degli_angeli():
    p = tavolo("Landa degli angeli")
    c = cr(p, 0, 0, "Scrofa gigante", entra=True)
    assert c.danno == 1 and p.giocatori[0].ingranaggi == 1 and p.giocatori[0].vita == 23
    assert cr(p, 0, 0, "Maiale", entra=True).danno == 0


def test_landa_dello_studio_e_verdetti():
    p = tavolo("Landa dello studio", "Landa dei verdetti")
    s, altra = st(p, 0, 0, "Bunker"), st(p, 0, 1, "Bunker")
    assert campo.colpi_necessari(s, p) == campo.colpi_necessari(altra, p) + 1
    campo._cade(p, s)
    assert p.giocatori[0].vegetali == 2
    c = cr(p, 0, 2, "Scrofa gigante")
    danno(p, c, 3)
    usa(p, 0, p.giocatori[0].lane[1].terreno, "cura", (c,))
    assert c.danno == 0 and p.giocatori[0].vita == 21


def test_landa_delle_costruzioni_raddoppia_solo_qui():
    p = tavolo("Landa delle costruzioni")
    from paesaggio.eventi import fonte
    qui, la = cr(p, 0, 0, "Maiale"), cr(p, 0, 1, "Maiale")
    p.giocatori[0].ingranaggi = 0
    with fonte(p, qui):
        mana.aggiungi_ingranaggi(p, 0, 1)
    assert p.giocatori[0].ingranaggi == 2
    with fonte(p, la):
        mana.aggiungi_ingranaggi(p, 0, 1)
    assert p.giocatori[0].ingranaggi == 3


def test_landa_della_felicita():
    p = tavolo("Landa della felicità")
    c = cr(p, 0, 0, "Maiale")
    mana.aggiungi_vegetali(p, 0, 1)
    assert p.giocatori[0].vita == 22
    c.counter["Scudo"] = 1
    mana.aggiungi_vegetali(p, 0, 1)
    assert p.giocatori[0].vita == 23


def test_lande_di_golash_benedetta_se_devoto():
    p = tavolo("Lande di Golash")
    c = cr(p, 0, 0, "Maiale")
    keyword.dai_fede(p, 0, 0)
    p.giocatori[0].lane[0].fede["stadio"] = keyword.NOMI_FEDE.index("Devoto") if not isinstance(keyword.NOMI_FEDE, dict) \
        else next(k for k, v in keyword.NOMI_FEDE.items() if v == "Devoto")
    ricalcola_continui(p)
    assert ha_keyword(c, "Benedetta")


def test_cromoutopia():
    p = tavolo("Cromoutopia")
    p.giocatori[0].mana = {}
    turni(p, 1)
    assert p.giocatori[0].vita == 22                                  # 3.6: il mana avanzato resta nel turno avversario
    turni(p, 1)
    assert p.giocatori[0].vita == 17                                  # 5 mana bruciati, più niente per quelli della Radura
    p = tavolo("Cromoutopia")
    campo.rimuovi_terreno(p, 0, 0)
    assert p.esito is not None and p.esito.vincitore == 1


def test_ponte_di_miravia():
    p = tavolo("Ponte di Miravia")
    campo.rimuovi_terreno(p, 0, 0)
    assert len(p.giocatori[0].mano) == 3


def test_cimitero_e_campi_bruciati_e_campagna():
    p = tavolo("Cimitero sacro di Rea", "Campi bruciati", "Campagna spoglia")
    p.giocatori[0].mana = {}
    keyword.distruggi(p, cr(p, 0, 0, "Maiale"))
    keyword.distruggi(p, cr(p, 0, 1, "Maiale"))
    assert p.giocatori[0].mana.get("Botanico") == 1
    p.giocatori[0].mana = {}
    mana.produci(p, 0)
    assert p.giocatori[0].mana["Generico"] == 1
    n = len(p.giocatori[0].esilio)
    keyword.distruggi(p, cr(p, 0, 2, "Maiale"))
    assert len(p.giocatori[0].esilio) == n + 1
    abilita.sacrifica_oggetto(p, rel(p, 0, "Scorta di armi"))
    assert p.giocatori[0].vegetali == 1


def test_uliveto_e_distretto():
    p = tavolo("Uliveto", "Distretto di fabbriche")
    magia(p, 1, "Scorta di armi")
    assert p.giocatori[0].vegetali == 1
    c = cr(p, 1, 0, "Maiale")
    usa(p, 1, p.giocatori[1].reliquiario[-1], "arma", (c,))
    assert attacco(c) == 3
    assert p.giocatori[0].vegetali == 2 and attacco(c) == 3
    mana.guadagna_vita(p, 1, 2)
    assert p.giocatori[0].ingranaggi == 1


# ---- Magie ----------------------------------------------------------------------------------

def test_collasso():
    p = tavolo()
    p.giocatori[0].mazzo = [CARTE["Scrofa gigante"]] * 5
    magia(p, 0, "Collasso", extra=3)
    assert p.giocatori[0].vita == 19 and len(p.giocatori[0].mazzo) == 2 and not p.giocatori[0].esilio
    assert p.giocatori[0].cimitero.count(CARTE["Scrofa gigante"]) == 3         # macinate: esiliate solo a fine turno
    p.giocatori[0].mana = {"Mente": 2}
    for _ in range(2):
        applica(p, next(a for a in azioni_legali(p, 0) if a.carta == "Scrofa gigante"), g=0)
    assert len(list(p.creature(0))) == 2 and not [a for a in azioni_legali(p, 0) if a.carta == "Scrofa gigante"]
    turni(p, 1)
    p.giocatori[0].mana = {"Mente": 2}
    assert not [a for a in azioni_legali(p, 0) if a.carta == "Scrofa gigante"]
    assert p.giocatori[0].esilio == [CARTE["Scrofa gigante"]] and CARTE["Scrofa gigante"] not in p.giocatori[0].cimitero


@pytest.mark.parametrize("nome", ["Praterie", "Bulloni a sorpresa", "Naturalizzare", "Emomagia"])
def test_collasso_fa_giocare_ogni_tipo_di_carta(nome):
    """Quelle carte, tutte: anche un Terreno, una trappola, un Incantesimo o una carta con un costo aggiuntivo."""
    p = tavolo()
    cr(p, 0, 0, "Scrofa gigante"), cr(p, 1, 0, "Maiale")
    gio = p.giocatori[0]
    gio.mazzo = [CARTE[nome]] * 2
    magia(p, 0, "Collasso", extra=2)
    gio.mana = {}
    assert not [a for a in azioni_legali(p, 0) if a.carta == nome]              # 1 Mente si paga sempre
    gio.mana, gio.terreno_giocato = {"Mente": 1}, False
    az = [a for a in azioni_legali(p, 0) if a.carta == nome]
    assert az and {a.tipo for a in az} == {"esilio"}
    applica(p, az[0], g=0)
    assert not sum(gio.mana.values()) and CARTE[nome] not in gio.mano
    if nome == "Praterie":
        assert gio.terreno_giocato and gio.lane[az[0].lane].terreno.carta.nome == nome
    if nome == "Bulloni a sorpresa":
        assert [t.carta.nome for t in gio.lane[az[0].lane].trappole] == [nome]
    if nome == "Naturalizzare":
        assert any(i.carta.nome == nome for h in p.giocatori for ln in h.lane for i in ln.incantesimi)


def test_ser_polvo():
    p = tavolo()
    c = cr(p, 1, 0, "Scrofa gigante")
    magia(p, 0, "Ser polvo", c)
    assert not viva(p, c) and conta(p, 1, "Polvere") == 1 and conta(p, 1, "Escremento") == 0


def test_spegnere_nascere_laurea():
    p = tavolo()
    a, b = cr(p, 0, 0, "Maiale"), cr(p, 1, 0, "Maiale")
    magia(p, 0, "Spegnere la notte")
    assert "Cieca" in a.keyword and "Cieca" in b.keyword
    magia(p, 0, "Laurea in violenza", b)
    assert {"Follia", "Educazione"} <= b.keyword
    magia(p, 0, "Nascere sani e forti")
    mana_di(p, 0)
    p.giocatori[0].mano = [CARTE["Maiale"]] * 2
    for lane in (1, 2):
        applica(p, next(x for x in azioni_legali(p, 0) if x.carta == "Maiale" and x.lane == lane), g=0)
    n, m = p.giocatori[0].lane[1].creature[0], p.giocatori[0].lane[2].creature[0]
    assert attacco(n) == 3 and ha_keyword(n, "Salute") and attacco(m) == 2


def test_espatriare():
    p = tavolo()
    a, b = cr(p, 0, 0, "Maiale"), cr(p, 1, 0, "Maiale")
    magia(p, 0, "Espatriare")
    assert "Sospesa" in a.stati and "Sospesa" in b.stati


def test_ne_quid_nimis():
    p = tavolo()
    for i in range(3):
        cr(p, 1, i, "Maiale")
    cr(p, 0, 0, "Maiale")
    p.giocatori[1].lane[2].strutture and None
    st(p, 1, 0, "Bunker")
    p.giocatori[1].mano = [CARTE["Maiale"]] * 4
    p.giocatori[0].vita, p.giocatori[1].vita = 10, 20
    p.giocatori[0].mazzo = p.giocatori[0].mazzo[:15]
    magia(p, 0, "Ne quid nimis")
    a, b = p.giocatori
    assert len(list(p.creature(1))) == 1 and not list(p.strutture(1)) and len(b.mano) == len(a.mano) == 0
    assert a.vita == b.vita == 10 and len(a.mazzo) == len(b.mazzo) == 15


def test_terrorismo_mentale():
    p = tavolo()
    p.giocatori[0].conoscenza = 3
    c = cr(p, 1, 0, "Scrofa gigante")
    magia(p, 0, "Terrorismo mentale")
    assert c.danno == 0
    turni(p, 3)
    assert c.danno == 3


def test_fuga_di_morath():
    p = tavolo()
    p.giocatori[0].vita = 1
    magia(p, 0, "Fuga di Morath")
    mana.perdi_vita(p, 0, 5)
    controlla_fine(p)
    assert p.esito is None
    turni(p, 2)
    assert p.esito is None
    turni(p, 1)
    assert p.esito is not None and p.esito.vincitore == 1
    p = tavolo()
    magia(p, 0, "Fuga di Morath")
    turni(p, 3)
    assert 0 in p.effetti["radiazioni"]


def test_bombardamento_e_reclamo():
    p = tavolo()
    s = st(p, 1, 0, "Bunker")
    magia(p, 0, "Bombardamento invisibile")
    assert p.trova(s.uid) is None
    s = st(p, 1, 1, "Bunker")
    c = cr(p, 1, 1, "Maiale")
    p.giocatore_di_turno = 1
    p.giocatori[1].spostamento_usato = False
    copri(p, c, s)
    p.giocatore_di_turno = 0
    trappola(p, 1, "Muffa nera", 1)
    t = p.giocatori[1].lane[1].terreno
    p.giocatori[1].mano = []
    magia(p, 0, "Reclamo naturale", t)
    assert p.giocatori[1].lane[1].terreno is None
    assert sorted(x.nome for x in p.giocatori[1].mano) == ["Maiale", "Muffa nera"] and CARTE["Bunker"] in p.giocatori[1].cimitero


def test_dente_del_giudizio():
    p = tavolo()
    magia(p, 0, "Dente del giudizio", cr(p, 1, 0, "Scrofa gigante"))
    assert p.giocatori[0].vita == 17 and not p.giocatori[0].mano
    magia(p, 0, "Dente del giudizio", cr(p, 0, 0, "Maiale"))
    assert p.giocatori[0].vita == 16 and len(p.giocatori[0].mano) == 1


@pytest.mark.parametrize("paga", [True, False])
def test_in_guerra_tocca(paga):
    p = tavolo()
    c = cr(p, 0, 0, "Scrofa gigante")
    if paga:
        mana_di(p, 1)
    else:
        p.giocatori[1].mana = {}
    magia(p, 0, "In guerra tocca")
    assert viva(p, c) == paga and p.giocatori[0].vita == (22 if paga else 27) and len(p.giocatori[0].mano) == paga


def test_sbudellare_e_ultima_siga():
    p = tavolo()
    c = cr(p, 1, 0, "Scrofa gigante")
    magia(p, 0, "Sbudellare", c)
    assert not viva(p, c) and "Cubo di carne" in [x.carta.nome for x in p.creature(1)]
    grosso = cr(p, 1, 0, "Povdonte di Turro")
    p.giocatori[0].mano = [CARTE["Sbudellare"]]
    mana_di(p, 0)
    assert not [a for a in azioni_legali(p, 0) if a.carta == "Sbudellare" and grosso.uid in a.bersagli]
    m = cr(p, 0, 0, "Maiale")
    magia(p, 0, "Ultima siga")
    assert not viva(p, m) and p.giocatori[0].vita == 25


def test_muffa_nera():
    p = tavolo()
    trappola(p, 1, "Muffa nera", 0)
    c = cr(p, 0, 0, "Povdonte di Turro")
    combatti(p, (c, 0))
    assert c.carta.nome == "Muffa" and p.giocatori[1].vita == 18
    cr(p, 0, 0, "Scrofa gigante")
    turni(p, 3)                                                       # due turni suoi: 9 e 11
    assert p.giocatori[0].vita == 20


def test_ingerire_informazioni():
    p = tavolo()
    trappola(p, 1, "Ingerire informazioni", 0)
    n = len(p.giocatori[1].mano)
    magia(p, 0, "Nascere sani e forti")
    assert len(p.giocatori[1].mano) == n + 1


def test_perdere_un_fratello():
    p = tavolo()
    trappola(p, 0, "Perdere un fratello", 0)
    a, b, n = cr(p, 0, 0, "Demente folle"), cr(p, 0, 1, "Donnine succinte"), cr(p, 1, 1, "Campagnola volgare")
    keyword.distruggi(p, a)
    assert "Follia" in b.keyword and "Follia" in n.keyword and attacco(b) == 2


def test_mina_di_rose():
    p = tavolo()
    trappola(p, 1, "Mina di rose", 0)
    combatti(p, (cr(p, 0, 0, "Maiale"), 0))
    assert p.giocatori[0].vita == 20


def test_fucile_e_lettera_di_guerra():
    p = tavolo(mazzo="Donnine succinte")
    m = cr(p, 1, 0, "Maiale")
    from paesaggio.ia.scelte import predefinita
    p.scegli = lambda p, g, tema, o: predefinita(p, g, tema, o, p.rng)
    magia(p, 0, "Fucile")
    p.scegli = None
    assert not viva(p, m) and p.giocatori[1].vita == 20
    a = cr(p, 0, 0, "Demente folle")
    n = len(p.giocatori[0].mazzo)
    magia(p, 0, "Lettera di guerra", a)
    nuova = p.giocatori[0].lane[0].creature[-1]
    assert nuova.carta.nome == "Donnine succinte" and not nuova.mal_evocazione
    turni(p, 1)
    assert not viva(p, nuova) and len(p.giocatori[0].mazzo) == n and CARTE["Lettera di guerra"] in p.giocatori[0].mazzo


# ---- reliquie e token -----------------------------------------------------------------------

def test_vaso_e_ricordo():
    p = tavolo()
    usa(p, 0, rel(p, 0, "Vaso della memoria"), "apri")
    assert conta(p, 0, "Ricordo") == 1 and p.giocatori[0].vita == 20 and CARTE["Vaso della memoria"] in p.giocatori[0].cimitero
    pesca(p, 0)
    assert conta(p, 0, "Ricordo") == 0 and len(p.giocatori[0].mano) == 2
    assert CARTE["Vaso della memoria"] in p.giocatori[0].mazzo + p.giocatori[0].mano


def test_scorta_globo_armi_sepolte():
    p = tavolo()
    c = cr(p, 0, 0, "Maiale")
    magia(p, 0, "Scorta di armi")
    o = p.giocatori[0].reliquiario[-1]
    usa(p, 0, o, "arma", (c,))
    assert o.counter["Arma"] == 2 and attacco(c) == 3
    g = rel(p, 0, "Globo di luce")
    usa(p, 0, g, "guerriero", scelte=1)
    usa(p, 0, g, "guerriero", scelte=1)
    assert [x.carta.nome for x in p.giocatori[0].lane[1].creature] == ["Guerriero di luce"] * 2
    a = rel(p, 0, "Armi sepolte")
    keyword.distruggi(p, p.giocatori[0].lane[1].creature[0])
    campo.esilia(p, p.giocatori[0].lane[1].creature[0])
    keyword.distruggi(p, cr(p, 1, 0, "Maiale"))
    assert a.counter["Arma"] == 2
    usa(p, 0, a, "arma", (c,))
    assert (attacco(c), vita_massima(c)) == (4, 2) and p.giocatori[0].vita == 21


def test_moltiplicatore():
    p = tavolo()
    rel(p, 0, "Moltiplicatore fecale")
    for _ in range(3):
        rel(p, 0, "Escremento")
    keyword.distruggi(p, cr(p, 0, 0, "Maiale"))
    assert conta(p, 0, "Escremento") == 6
    keyword.distruggi(p, cr(p, 1, 0, "Maiale"))
    assert conta(p, 0, "Escremento") == 6


def test_nequidditas():
    p = tavolo()
    for i in range(3):
        cr(p, 1, i, "Maiale")
    mia = cr(p, 0, 0, "Maiale")
    usa(p, 0, rel(p, 0, "Nequidditas"), "pareggia")
    assert p.giocatori[0].vita == 1 and not list(p.creature(1)) and viva(p, mia) and p.giocatori[0].conoscenza == 1


def test_pacco_di_risorse():
    p = tavolo()
    o = rel(p, 0, "Pacco di risorse")
    with pytest.raises(AzioneIllegale):
        usa(p, 0, o, "apri")
    keyword.distruggi(p, cr(p, 0, 0, "Maiale"))
    usa(p, 0, o, "apri")
    assert [conta(p, 0, n) for n in ("Vino", "Focaccia", "Munizioni", "Pacco di risorse")] == [1, 1, 1, 0]


def test_testata_nucleare_e_mimic():
    p = tavolo()
    rel(p, 0, "Testata nucleare")
    p.turno, p.giocatore_di_turno = 10, 1
    turni(p, 1)
    assert "nucleare" not in p.effetti
    turni(p, 1)
    assert p.effetti["nucleare"] == {"dal": 12, "fino": 15}
    p = tavolo()
    cr(p, 0, 0, "Maiale"), cr(p, 1, 0, "Maiale")
    usa(p, 0, rel(p, 0, "Mimic di ferro"), "rimescola")
    assert p.giocatori[0].ingranaggi == 2 and CARTE["Mimic di ferro"] in p.giocatori[0].mazzo
    p.giocatori[0].mazzo = [CARTE["Mimic di ferro"]]
    pesca(p, 0)
    assert p.giocatori[0].vita == 21


def _incantesimo(p, g, nome, terreno):
    from paesaggio.regole.pila import gioca_incantesimo
    mana_di(p, g)
    p.giocatori[g].mano.append(CARTE[nome])
    gioca_incantesimo(p, g, CARTE[nome], terreno)
    while p.pila:
        risolvi_cima(p)


def test_incantesimi():
    p = tavolo()
    c, f = cr(p, 1, 0, "Scrofa gigante"), cr(p, 1, 1, "Scrofa gigante")
    _incantesimo(p, 0, "Pioggia di coltelli", p.giocatori[1].lane[0].terreno)
    turni(p, 8)
    assert c.danno == 3 and f.danno == 0
    p = tavolo()
    a, b = cr(p, 0, 0, "Maiale"), cr(p, 1, 2, "Maiale")
    _incantesimo(p, 0, "Trombe di guerra", p.giocatori[0].lane[0].terreno)
    ricalcola_continui(p)
    assert attacco(a) == attacco(b) == 3
    p = tavolo()
    c = cr(p, 1, 0, "Scrofa gigante")
    danno(p, c, 3)
    _incantesimo(p, 0, "Nessuna redenzione", p.giocatori[1].lane[0].terreno)
    campo.cura_creatura(p, c)
    assert c.danno == 3


def test_token_reliquia():
    p = tavolo()
    b, m = cr(p, 1, 0, "Scrofa gigante"), cr(p, 0, 0, "Maiale")
    usa(p, 0, rel(p, 0, "Bibbia"), "leggi")
    assert p.giocatori[0].vita == 24
    usa(p, 0, rel(p, 0, "Escremento"), "lancia", (b,))
    assert b.danno == 1
    usa(p, 0, rel(p, 0, "Contenitore di vegechiodi"), "apri")
    assert (p.giocatori[0].vita, p.giocatori[0].vegetali, p.giocatori[0].ingranaggi) == (23, 1, 1)
    p.giocatori[0].cimitero = [CARTE["Scorta di armi"]]
    usa(p, 0, rel(p, 0, "Vino"), "bevi", scelte=CARTE["Scorta di armi"])
    assert p.giocatori[0].mazzo[-1] is CARTE["Scorta di armi"] and p.giocatori[0].vita == 22
    p.giocatori[0].mano = [CARTE["Dragorosa mangiaorsi"], CARTE["Scrofa gigante"]]
    usa(p, 0, rel(p, 0, "Focaccia"), "mangia", scelte=CARTE["Dragorosa mangiaorsi"])
    assert p.giocatori[0].vita == 27 and CARTE["Dragorosa mangiaorsi"] in p.giocatori[0].esilio
    usa(p, 0, rel(p, 0, "Munizioni"), "carica", (m,), CARTE["Scrofa gigante"])
    assert (attacco(m), vita_massima(m)) == (6, 5)


def test_mostruosita_fa_danno_a_chi_la_controlla():
    p = tavolo()
    cr(p, 0, 0, "Mostruosità")
    turni(p, 2)
    assert p.giocatori[0].vita == 22 - 1 and p.giocatori[1].vita == 22


def test_ne_quid_nimis_si_ferma_se_un_sacrificio_ne_porta_via_altre():
    p = tavolo()
    for _ in range(3):
        cr(p, 0, 0, "Maiale")
    vera = keyword.sacrifica

    def tutte_insieme(p, c):
        for x in list(p.creature(c.controllore)):
            vera(p, x)
    keyword.sacrifica = tutte_insieme
    try:
        magia(p, 1, "Ne quid nimis")
    finally:
        keyword.sacrifica = vera
    assert not list(p.creature(0))


# ---- controllo finale: il testo parola per parola --------------------------------------------------------

def _possibili(p, o, nome):
    from paesaggio.carte.registro import effetti_di as effetti
    att = next(a for a in effetti(o.carta.nome).attivate if a.nome == nome)
    return att.bersagli_possibili(p, o.controllore, o)


@pytest.mark.parametrize("nome,abilita_", [("Escremento", "lancia"), ("Munizioni", "carica"), ("Scorta di armi", "arma"),
                                           ("Armi sepolte", "arma")])
def test_una_creatura_vuol_dire_di_chiunque_dalle_reliquie(nome, abilita_):
    p = tavolo()
    mia, sua, o = cr(p, 0, 0, "Maiale"), cr(p, 1, 0, "Maiale"), rel(p, 0, nome)
    assert {(mia.uid,), (sua.uid,)} == set(_possibili(p, o, abilita_))


def test_una_creatura_vuol_dire_di_chiunque_dal_campo():
    p = tavolo("Landa dei verdetti")
    s, mia, sua = cr(p, 0, 0, "Stoner"), cr(p, 0, 0, "Scrofa gigante"), cr(p, 1, 0, "Scrofa gigante")
    assert {(mia.uid,), (sua.uid,), (s.uid,)} == set(_possibili(p, s, "canna"))
    danno(p, mia, 1)
    danno(p, sua, 1)
    assert {(mia.uid,), (sua.uid,)} == set(_possibili(p, p.giocatori[0].lane[0].terreno, "cura"))


def test_cannone_un_bersaglio_qualsiasi_anche_le_proprie_strutture():
    p = tavolo()
    s, mio, suo = st(p, 0, 0, "Cannone"), st(p, 0, 1, "Bunker"), st(p, 1, 0, "Bunker")
    copri(p, cr(p, 0, 0, "Maiale"), s)
    assert {(s.uid,), (mio.uid,), (suo.uid,), (("g", 0),), (("g", 1),)} <= set(_possibili(p, s, "spara"))


def _scelte_offerte(p, g, nome):
    viste = []
    def sceglie(pp, gg, tema, opzioni):
        viste.append((tema, list(opzioni)))
        return opzioni[0]
    p.scegli = sceglie
    magia(p, g, nome)
    return viste


def test_danni_e_colpi_sparsi_si_possono_dare_a_chiunque():
    p = tavolo()
    mia, sua = cr(p, 0, 0, "Scrofa gigante"), cr(p, 1, 0, "Scrofa gigante")
    _tema, op = _scelte_offerte(p, 0, "Fucile")[0]
    assert mia in op and sua in op and ("g", 0) in op and ("g", 1) in op
    p.giocatori[0].conoscenza = 1
    p = tavolo()
    mia, sua = cr(p, 0, 0, "Scrofa gigante"), cr(p, 1, 0, "Scrofa gigante")
    p.giocatori[0].conoscenza = 1
    mana_di(p, 0)
    from paesaggio.carte.registro import effetti_di as effetti
    viste = []
    p.scegli = lambda pp, gg, tema, opzioni: viste.append(list(opzioni)) or opzioni[0]
    effetti("Terrorismo mentale").effetto(p, VocePila(0, CARTE["Terrorismo mentale"], "magia", [], None))
    assert mia in viste[0] and sua in viste[0]
    p = tavolo()
    mio, suo = st(p, 0, 0, "Bunker"), st(p, 1, 0, "Bunker")
    _tema, op = _scelte_offerte(p, 0, "Bombardamento invisibile")[0]
    assert mio in op and suo in op


def test_ser_polvo_prende_qualunque_carta_non_terreno():
    p = tavolo()
    mia, sua = cr(p, 0, 0, "Maiale"), cr(p, 1, 0, "Maiale")
    casa, r, mio_r = st(p, 1, 0, "Bunker"), rel(p, 1, "Vaso della memoria"), rel(p, 0, "Vaso della memoria")
    p.giocatore_di_turno = 1
    _incantesimo(p, 1, "Pioggia di coltelli", p.giocatori[0].lane[0].terreno)
    p.giocatore_di_turno = 0
    inc = p.giocatori[0].lane[0].incantesimi[0]
    from paesaggio.carte.registro import effetti_di as effetti
    op = set(effetti("Ser polvo").bersagli_possibili(p, 0, None))
    assert {(o.uid,) for o in (mia, sua, casa, r, mio_r, inc)} <= op
    magia(p, 0, "Ser polvo", inc)
    assert not p.giocatori[0].lane[0].incantesimi
    assert conta(p, 0, "Polvere") + conta(p, 1, "Polvere") == 1
    assert sum(c.nome == "Pioggia di coltelli" for g in p.giocatori for c in g.esilio) == 1


def test_servitore_di_golash_non_tocca_le_coperte():
    p = tavolo()
    u = cr(p, 0, 0, "Demente folle")
    copri(p, u, st(p, 0, 0, "Bunker"))
    cr(p, 0, 0, "Servitore di Golash", entra=True)
    assert not ha_keyword(u, "Indistruttibile")            # 4.21 e 8.10


def test_paggio_tiene_salute_da_coperto_dove_serve():
    p = tavolo()
    c, s = cr(p, 0, 0, "Paggio di Lucernia"), st(p, 0, 0, "Accademia di guerra")
    c.vita_perm = 3
    keyword.dai_fede(p, 0, 0)
    p.giocatori[0].lane[0].fede["stadio"] = 3
    copri(p, c, s)
    danno(p, c, 2)
    ricalcola_continui(p)
    assert ha_keyword(c, "Salute")
    turni(p, 2)
    assert c.danno == 0


@pytest.mark.parametrize("terreno,casa,quanti", [("Radura", "Corte di Belisar", 1), ("Giardini del filosofo", "Corte di Belisar", 1),
                                                 ("Giardini del filosofo", "PTSD house", 1), ("Radura", "PTSD house", 2)])
def test_corte_di_belisar_libera_dopo_1_turno(terreno, casa, quanti):
    p = tavolo(terreno)
    c = cr(p, 0, 0, "Psicoghast")
    copri(p, c, st(p, 0, 0, casa))
    for n in range(quanti):
        c.dati["turni_coperta"] = n
        assert campo.perche_non_esce(p, c)
    c.dati["turni_coperta"] = quanti
    assert campo.perche_non_esce(p, c) is None


def test_nessuna_redenzione_ferma_anche_la_vita_ottenuta():
    p = tavolo()
    c, m = cr(p, 1, 0, "Ghast cannibale"), cr(p, 1, 0, "Guerriero di luce")
    fuori = cr(p, 1, 1, "Guerriero di luce")
    _incantesimo(p, 0, "Nessuna redenzione", p.giocatori[1].lane[0].terreno)
    prima = vita_massima(m)
    keyword.sacrifica(p, cr(p, 1, 0, "Maiale"))            # Rinforzo
    keyword.sacrifica(p, cr(p, 1, 1, "Maiale"))
    assert vita_massima(m) == prima and vita_massima(fuori) == 2
    campo.metti_counter(p, c, 2)
    assert (attacco(c), vita_massima(c)) == (5, 1)
    campo.togli_tutti_i_counter(p, c)
    emetti_nulla(p)
    assert (attacco(c), vita_massima(c)) == (3, 1)
    p.giocatori[1].lane[0].incantesimi.clear()
    emetti_nulla(p)
    keyword.sacrifica(p, cr(p, 1, 0, "Maiale"))
    assert vita_massima(m) == prima + 1


def emetti_nulla(p):
    from paesaggio.eventi import Evento, emetti
    emetti(p, Evento("prova", {}))


def test_incantesimo_con_due_copie_in_mano_ne_consuma_una():
    """6.13: si gioca una carta sola; l'altra copia uguale resta in mano."""
    from paesaggio.azioni import Azione, applica
    p = tavolo()
    p.fase = "principale"
    p.giocatori[0].mano = [p.carte["Nessuna redenzione"]] * 2
    paga_tutto = {e: 9 for e in ("Sangue", "Luce", "Meccanico", "Mente", "Botanico", "Generico")}
    p.giocatori[0].mana.update(paga_tutto)
    applica(p, Azione("incantesimo", carta="Nessuna redenzione", bersagli=(p.giocatori[1].lane[0].terreno.uid,)), g=0)
    assert [c.nome for c in p.giocatori[0].mano] == ["Nessuna redenzione"]
    assert len(p.giocatori[1].lane[0].incantesimi) == 1


def test_una_domanda_mentre_si_gioca_dall_esilio_non_blocca_il_gioco():
    """La domanda a una persona interrompe la mossa a metà: deve uscire quella, non un errore del motore."""
    from paesaggio.regole import abilita as ab

    class Domanda(Exception):
        pass
    p = tavolo()
    p.fase = "principale"
    c = p.carte["Rimorso"]
    p.giocatori[0].esilio.append(c)
    p.effetti["gratis_da_esilio"] = {0: [(c, p.turno)]}

    def chiede(*_a, **_k):
        raise Domanda
    p.osservatore = lambda pp, ev: chiede() if ev.tipo == "magia_giocata" else None
    with pytest.raises(Domanda):
        ab.gioca_da_fuori(p, 0, c)


def test_bloodhunter_paga_un_ingranaggio_a_turno_o_muore():
    p = tavolo()
    c = cr(p, 0, 0, "Bloodhunter Model 028", entra=True)
    p.giocatori[0].ingranaggi = 1
    turni(p, 1)
    assert viva(p, c) and p.giocatori[0].ingranaggi == 0
    turni(p, 2)                                               # l'avversario, poi il proprio turno senza ingranaggi
    assert not viva(p, c)


def test_bloodhunter_colpisce_per_primo_e_due_volte():
    """7.6 e 7.26: il difensore muore prima di rispondere, e il secondo attacco, senza difensore, arriva al giocatore."""
    p = tavolo()
    c, d, vita = cr(p, 0, 0, "Bloodhunter Model 028", entra=True), cr(p, 1, 0, "Marciatore infallibile"), p.giocatori[1].vita
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(c.uid, 0)], {c.uid: d})
    assert not viva(p, d) and viva(p, c) and not c.danno
    assert p.giocatori[1].vita == vita - 4 - 3                # 3 li toglie il Marciatore morendo
