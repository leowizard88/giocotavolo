"""Task 18: vista, valutazione e IA rapida."""
import dataclasses
import time

from aiuti import CARTE, partita_vuota
from paesaggio.azioni import applica, azioni_legali
from paesaggio.config import FormatoPartita
from paesaggio.stato import CartaInCampo
from paesaggio.esperimenti.mazzi import mazzo_starter
from paesaggio.esperimenti.partita import gioca_partita, prepara
from paesaggio.ia.rapida import IARapida
from paesaggio.ia.valutazione import valuta
from paesaggio.ia.vista import vista_di

FORMATO = FormatoPartita()
ELEMENTI = ("Botanico", "Mente", "Sangue", "Luce", "Meccanico", "Omini")


def mazzi_per(seme):
    return (mazzo_starter(ELEMENTI[seme % 6]), mazzo_starter(ELEMENTI[(seme * 5 + 1) % 6]))


def creatura(p, g, lane, att, vita, nome="Maiale", pronta=True):
    carta = dataclasses.replace(CARTE[nome], attacco=att, vita=vita)
    cr = p.metti_creatura(g, lane, carta)
    cr.mal_evocazione = not pronta
    return cr


def scena(vita_avversario=22):
    p = partita_vuota(seme=1)
    for g in (0, 1):
        for lane in range(3):
            p.metti_terreno(g, lane, CARTE["Praterie"])
    for gio in p.giocatori:
        gio.mazzo = [CARTE["Praterie"]] * 10
    p.turno, p.giocatore_di_turno, p.fase = 1, 0, "combattimento"
    p.giocatori[1].vita = vita_avversario
    return p


def test_vista_senza_informazioni_nascoste():
    p1 = prepara(FORMATO, CARTE, mazzi_per(4), 4)
    p1.turno, p1.fase = 1, "principale"
    p2 = p1.copia()
    # cambia solo ciò che il giocatore 0 non può vedere: mano e mazzo dell'avversario, ordine del proprio mazzo
    av2 = p2.giocatori[1]
    av2.mano, av2.mazzo = list(reversed(av2.mazzo[:len(av2.mano)])), av2.mazzo[len(av2.mano):] + av2.mano
    p2.giocatori[0].mazzo.reverse()
    assert [c.nome for c in p1.giocatori[1].mano] != [c.nome for c in av2.mano]
    assert vista_di(p1, 0) == vista_di(p2, 0)
    avv = vista_di(p1, 0).avv
    assert avv.mano == () and avv.carte_in_mano == len(p1.giocatori[1].mano)
    assert not {f.name for f in dataclasses.fields(avv)} & {"mazzo"}


def test_vista_vede_la_propria_mano_e_non_le_trappole_avversarie_coperte():
    p = scena()
    p.giocatori[1].lane[0].trappole.append(CartaInCampo(CARTE["Mercato"], p.uid(), 1, 1, coperta=True))
    v = vista_di(p, 0)
    assert v.avv.lane[0].trappole_coperte == 1
    assert "Mercato" not in str(dataclasses.asdict(v.avv.lane[0]))
    assert [c for c in v.io.mano] == [c.nome for c in p.giocatori[0].mano]


def test_valuta_premia_vita_e_creature():
    p = scena()
    base = valuta(vista_di(p, 0))
    creatura(p, 0, 0, 3, 3)
    assert valuta(vista_di(p, 0)) > base
    p.giocatori[1].vita -= 5
    assert valuta(vista_di(p, 0)) > base + 5


def test_valuta_vittoria_e_sconfitta():
    from paesaggio.regole.preparazione import Esito
    p = scena()
    p.esito = Esito(0, "x")
    assert valuta(vista_di(p, 0)) > 1e5 > -1e5 > valuta(vista_di(p, 1))


def test_ia_prende_il_letale():
    p = scena(vita_avversario=3)
    creatura(p, 0, 1, 3, 3)
    ia = IARapida(1, 0, None)
    az = ia.agisce(p, 0, azioni_legali(p, 0))
    assert az.tipo == "attacco" and az.dati[0][1] == 1


def test_ia_non_regala_creature():
    p = scena()
    creatura(p, 0, 1, 1, 1)
    creatura(p, 1, 1, 3, 3)
    ia = IARapida(1, 0, None)
    az = ia.agisce(p, 0, azioni_legali(p, 0))
    assert az.tipo == "passa"


def test_ia_attacca_se_non_c_e_difesa():
    p = scena()
    creatura(p, 0, 1, 2, 2)
    ia = IARapida(1, 0, None)
    assert ia.agisce(p, 0, azioni_legali(p, 0)).tipo == "attacco"


def test_ia_difende_quando_conviene():
    p = scena()
    att = creatura(p, 0, 1, 1, 1)
    dif = creatura(p, 1, 1, 3, 3)
    ia = IARapida(1, 1, None)
    from paesaggio.regole.combattimento import DichiarazioneAttacco
    scelte = ia.difende(p, [DichiarazioneAttacco(att.uid, 1)])
    assert scelte.get(att.uid) is dif


def test_ia_non_difende_in_perdita_se_non_serve():
    p = scena()
    att = creatura(p, 0, 1, 5, 5)
    creatura(p, 1, 1, 1, 1)
    ia = IARapida(1, 1, None)
    from paesaggio.regole.combattimento import DichiarazioneAttacco
    assert ia.difende(p, [DichiarazioneAttacco(att.uid, 1)]) == {}


def test_partita_con_ia_rapida_finisce_ed_e_riproducibile():
    def fabbrica(seme, g, mazzo_avversario):
        return IARapida(seme, g, mazzo_avversario)
    esiti = [gioca_partita(FORMATO, CARTE, mazzi_per(s), s, ia=fabbrica) for s in (1, 2, 3)]
    assert all(e.vincitore in (0, 1, None) and e.motivo for e in esiti)
    again = gioca_partita(FORMATO, CARTE, mazzi_per(2), 2, ia=fabbrica)
    assert again.hash_registro == esiti[1].hash_registro


def test_velocita_rapida():
    def fabbrica(seme, g, mazzo_avversario):
        return IARapida(seme, g, mazzo_avversario)
    t = time.time()
    n = 6
    for s in range(n):
        gioca_partita(FORMATO, CARTE, mazzi_per(s), s, ia=fabbrica)
    medio = (time.time() - t) / n
    print(f"tempo medio per partita con IARapida: {medio:.2f} s")
    assert medio < 0.5


# ---- Task 19: IA Monte Carlo --------------------------------------------------------------------

def test_mc_non_bara():
    from paesaggio.ia.montecarlo import IAMonteCarlo
    p1 = prepara(FORMATO, CARTE, mazzi_per(4), 4)
    p1.turno, p1.fase, p1.giocatore_di_turno = 1, "principale", 0
    p2 = p1.copia()
    av2 = p2.giocatori[1]            # stessa vista, ma mano e mazzo avversari diversi
    av2.mano, av2.mazzo = list(reversed(av2.mazzo[:len(av2.mano)])), av2.mazzo[len(av2.mano):] + av2.mano
    p2.giocatori[0].mazzo.reverse()
    assert vista_di(p1, 0) == vista_di(p2, 0)
    mazzo_avv = mazzi_per(4)[1][0]
    scelte = []
    for p in (p1, p2):
        ia = IAMonteCarlo(7, 0, mazzo_avv, continuazioni=3, profondita_turni=1)
        scelte.append(ia.agisce(p, 0, azioni_legali(p, 0)))
    assert scelte[0] == scelte[1]


def test_mc_prende_il_letale_e_non_regala():
    from paesaggio.ia.montecarlo import IAMonteCarlo
    p = scena(vita_avversario=3)
    creatura(p, 0, 1, 3, 3)
    assert IAMonteCarlo(1, 0, None, continuazioni=2).agisce(p, 0, azioni_legali(p, 0)).tipo == "attacco"
    q = scena()
    creatura(q, 0, 1, 1, 1)
    creatura(q, 1, 1, 3, 3)
    assert IAMonteCarlo(1, 0, None, continuazioni=2).agisce(q, 0, azioni_legali(q, 0)).tipo == "passa"


def test_partita_con_mc_finisce_ed_e_riproducibile():
    from paesaggio.ia.montecarlo import IAMonteCarlo

    def fabbrica(seme, g, mazzo_avversario):
        return IAMonteCarlo(seme, g, mazzo_avversario, continuazioni=2, profondita_turni=1) if g == 0 \
            else IARapida(seme, g, mazzo_avversario)
    a = gioca_partita(FORMATO, CARTE, mazzi_per(5), 5, ia=fabbrica)
    b = gioca_partita(FORMATO, CARTE, mazzi_per(5), 5, ia=fabbrica)
    assert a.motivo and a.hash_registro == b.hash_registro


def test_velocita_mc():
    import time
    from paesaggio.ia.montecarlo import IAMonteCarlo

    def fabbrica(seme, g, mazzo_avversario):
        return IAMonteCarlo(seme, g, mazzo_avversario, continuazioni=8, profondita_turni=1)
    t = time.time()
    e = gioca_partita(FORMATO, CARTE, mazzi_per(1), 1, ia=fabbrica)
    print(f"tempo per una partita con 8 continuazioni (entrambi MC): {time.time() - t:.1f} s, {e.turni} turni")
    assert e.motivo


def test_mc_batte_rapida():
    """200 partite speculari: lenta, si esegue con PAESAGGIO_LENTI=1 (il risultato va nel registro dei lavori)."""
    import os
    import pytest
    if not os.environ.get("PAESAGGIO_LENTI"):
        pytest.skip("test lento: PAESAGGIO_LENTI=1")
    from paesaggio.esperimenti.sfida import sfida_mc_rapida
    vittorie_mc, giocate = sfida_mc_rapida(200, continuazioni=int(os.environ.get("PAESAGGIO_CONT", "4")))
    assert vittorie_mc / giocate >= 0.55


# ---- Task 24: il Terreno vale per quanto produce, e il gesto scelto prova più varianti ----


def test_valuta_un_terreno_per_quanto_produce():
    valori = []
    for nome in ("Purghe di Porcupine", "Praterie", "Boschi di sempricerna"):    # 1, 2 e 3 mana
        p = scena()
        p.giocatori[0].lane[0].terreno.carta = CARTE[nome]
        valori.append(valuta(vista_di(p, 0)))
    assert valori[0] < valori[1] < valori[2]


def test_valuta_preferisce_il_mana_che_la_mano_richiede():
    valori = []
    for nome in ("Festa delle baccanti", "Serra di Yuva"):                       # 2 Sangue, 2 Botanico
        p = scena()
        p.giocatori[0].mano = [CARTE["Zombo"]]
        for i in range(3):
            p.giocatori[0].lane[i].terreno.carta = CARTE["Viadotto qualunque"]
        p.giocatori[0].lane[0].terreno.carta = CARTE[nome]
        valori.append(valuta(vista_di(p, 0)))
    assert valori[0] > valori[1]


def test_ia_sceglie_il_terreno_che_produce_di_piu():
    scelti = []
    for s in range(6):
        p = scena()
        p.fase = "principale"
        p.giocatori[0].lane[2].terreno = None
        p.giocatori[0].mano = [CARTE["Praterie"], CARTE["Grande tundra piangente"], CARTE["Mecenate erbivoro"]]
        az = IARapida(s, 0, None).agisce(p, 0, [a for a in azioni_legali(p, 0) if a.tipo in ("terreno", "passa")])
        scelti.append(az.carta)
    assert scelti == ["Grande tundra piangente"] * 6


# ---- le regole 2.6, 3.6 e 6.6 nelle decisioni delle IA ---------------------------------------------------------------

def _in_risposta(carta_nemica, mia="Obliterare", bersaglio=0):
    """Tocca al giocatore 1, che gioca una carta; il giocatore 0 ha in mano una rapida e il mana avanzato dal suo turno."""
    from paesaggio.regole.pila import annuncia
    p = partita_vuota()
    p.turno, p.giocatore_di_turno, p.fase = 6, 1, "principale"
    for g in (0, 1):
        p.giocatori[g].mazzo = [CARTE["Maiale"]] * 12
        for i in range(3):
            p.metti_terreno(g, i, CARTE["Cava di cristalli"])
        p.giocatori[g].mana = {"Mente": 4, "Sangue": 4, "Luce": 4, "Meccanico": 4, "Botanico": 4, "Generico": 4}
    p.giocatori[0].mano = [CARTE[mia]]
    c = CARTE[carta_nemica]
    p.giocatori[1].mano = [c]
    annuncia(p, 1, c, lane=0 if c.tipo in ("Creatura", "Struttura") else None)
    return p


def test_ia_annulla_una_creatura_forte():
    forte = max((c for c in CARTE.values() if c.tipo == "Creatura" and not c.fuori_mazzo and c.solo_keyword),
                key=lambda c: c.attacco + c.vita).nome
    for seme in range(8):
        p = _in_risposta(forte)
        a = IARapida(seme, 0, [forte] * 30).agisce(p, 0, azioni_legali(p, 0, risposta=True), risposta=True)
        assert a.carta == "Obliterare" and a.bersagli == (("v", 0),)


def test_ia_non_risponde_solo_perche_la_carta_avversaria_fara_danno():
    """Una rapida inutile resta in mano: il danno in arrivo c'è sia rispondendo sia passando (6.6)."""
    from paesaggio.regole.pila import annuncia
    p = _in_risposta("Emorragia", mia="Riposo")
    p.pila.clear()
    mia = creatura(p, 0, 0, 4, 6)
    p.giocatori[0].mano = [CARTE["Crescita disumana"]]
    annuncia(p, 1, CARTE["Psicoemorragia"], bersagli=[mia])
    scelte = [IARapida(s, 0, ["Maiale"] * 30).agisce(p, 0, azioni_legali(p, 0, risposta=True), risposta=True)
              for s in range(6)]
    assert all(a.tipo == "passa" or a.carta == "Crescita disumana" for a in scelte)


def test_ia_salva_la_creatura_con_il_mana_avanzato():
    """3.6: con il mana rimasto risponde nel turno avversario se la risposta salva una creatura buona."""
    from paesaggio.regole.pila import annuncia
    p = _in_risposta("Maiale", mia="Crescita disumana")
    p.pila.clear()
    mia = creatura(p, 0, 0, 5, 3)
    annuncia(p, 1, CARTE["Emorragia"], bersagli=[mia])
    scelte = [IARapida(s, 0, ["Maiale"] * 30).agisce(p, 0, azioni_legali(p, 0, risposta=True), risposta=True)
              for s in range(6)]
    assert all(a.carta == "Crescita disumana" and a.bersagli == (mia.uid,) for a in scelte)


def test_2_6_ia_paga_per_pescare_se_il_mana_avanza_e_non_si_mazza_da_sola():
    def scelta(carte_nel_mazzo, seme):
        p = partita_vuota()
        p.turno, p.giocatore_di_turno, p.fase = 9, 0, "secondaria"
        for g in (0, 1):
            p.giocatori[g].mazzo = [CARTE["Maiale"]] * (carte_nel_mazzo if g == 0 else 12)
        p.giocatori[0].mana = {"Generico": 4}
        return IARapida(seme, 0, ["Maiale"] * 30).agisce(p, 0, azioni_legali(p, 0), risposta=False).tipo
    assert {scelta(12, s) for s in range(5)} == {"pesca_pagata"}
    assert {scelta(1, s) for s in range(5)} == {"passa"}


def test_le_ia_vere_rispondono_sempre_quella_a_caso_ogni_tanto():
    from paesaggio.esperimenti.partita import IACasuale
    assert all(IARapida(s, 0, None).vuole_rispondere() for s in range(50))
    assert 5 < sum(IACasuale(s, 0).vuole_rispondere() for s in range(50)) < 30
