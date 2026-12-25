"""Task 36: le quattro modifiche di bilanciamento approvate il 2026-12-22 (docs/bilanciamento)."""
import dataclasses
import json
import os

import pytest

from aiuti import CARTE, CREATURE_BOTANICO, partita_vuota
from paesaggio.config import FormatoPartita
from paesaggio.dati import carica_carte
from paesaggio.errori import AzioneIllegale
from paesaggio.esperimenti.proposta import applica_proposta
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import campo
from paesaggio.regole.campo import attacco, vita_massima
from paesaggio.regole.preparazione import prepara_partita, valida_mazzo
from test_carte_nuove import NUOVE
from test_carte_sangue_23 import SANGUE

CAMPAGNA = os.path.join(os.path.dirname(__file__), "..", "rapporti", "campagna-2")
# Duplodiota e Lillà oscuro costano diversamente dal 23 dicembre. I testi sono stati riscritti più corti lo stesso giorno: che
# dicano al motore le stesse cose di prima lo controlla test_testi_e_motore.py.
# Costi e valori cambiati con la batch del 23 dicembre: i valori nuovi stanno in test_batch_23.py.
BATCH_23 = {
    "Pira di Zusan",
    "Valanga di sangue",
    "Statua di sangue",
    "Villa Morte",
    "Castello soffrire",
    "Campi di fango",
    "Paura",
    "Cataclisma divino",
    "Akranos sovrano dei cieli",
    "Urlatore onesto",
    "Cavaliere di Dyo",
    "Angelus Novus",
    "Guerriero disonesto",
    "Fante luriano",
    "Luria",
    "Laghetto celeste",
    "Terremoto meccanico",
    "Olio per guarnizioni",
    "Raffinamento BioTech",
    "Axis 001, Macchina di Carne",
    "Guerriero divergente",
    "Osservare il noumeno",
    "Legge caldaica",
    "Multa mentale",
    "Simulatore di finzioni",
    "Levitazione",
    "Bisturi di mana",
    "Obliterare",
    "Camera di prismi",
    "Drago marino",
    "Sentinella metaforica",
    "Ritorno all'humus",
    "Florealizzazione",
    "Lillà oscuro",
    "Parassita del maiale",
    "Florastasia Papvonka",
    "Arciere di mais",
    "Serra di Yuva",
    "Grande tundra piangente",
    "Stampante di omini",
    "Macinatore",
    "Macina omini",
    "Ripristino del Paesaggio",
    "Elisir abietto",
    "Caverna",
    "Granaio",
    "Cannibale di pietra",
    "Coppia di omini",
    "Frutteto del tutto",
    "Città del risentimento",
}
COSTI_23 = {"Duplodiota": {"Generico": 2}, "Confinamento": {"Generico": 3}}
RIPETE_PRODUZIONE = {"Frutteto del tutto", "Sentiero dei miracoli"}


def mazzo(radura="Radura", altri=("Praterie",)):
    nomi = ([radura] if radura else []) + list(altri)
    for n in CREATURE_BOTANICO:
        nomi += [n] * 4
    return nomi[:40]


def base(terreno="Viadotto qualunque"):
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            p.metti_terreno(g, i, CARTE[terreno]).dati["entrato_turno"] = 0
    p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
    return p


def terreno(p, g, lane, nome):
    t = p.metti_terreno(g, lane, CARTE[nome])
    t.dati["entrato_turno"] = 0
    return t


def crea(p, g, lane, nome):
    return campo.entra_creatura(p, g, CARTE[nome], lane)


def inizio_turno(p, g):
    p.giocatore_di_turno = g
    emetti(p, Evento("inizio_turno", {"giocatore": g}))


# ---- i dati ----

def test_il_pool_e_quello_di_prima_piu_solo_cio_che_e_stato_approvato():
    prima = carica_carte(os.path.join(CAMPAGNA, "carte-testi-prima.json"))
    with open(os.path.join(CAMPAGNA, "proposte", "r5noM.json"), encoding="utf-8") as f:
        proposta = json.load(f)
    atteso = applica_proposta(prima, proposta)[0]
    assert {c.nome for c in CARTE.values() if c.edizione == 1} - {CARTE[n].nome for n in atteso} == {"Radura", *NUOVE, *SANGUE, "Frammento", "Pesce titanio", "Umano Guerriero"}
    for nome, c in atteso.items():
        if nome != c.nome or CARTE[nome].nome in BATCH_23:   # un alias, o una carta cambiata dopo
            continue
        ora = dataclasses.replace(CARTE[nome], testo=c.testo)
        if c.nome in COSTI_23:
            assert ora.costo == COSTI_23[c.nome] != c.costo
            ora = dataclasses.replace(ora, costo=c.costo)
        assert ora.edizione == 1                            # regola 1.14, arrivata dopo: il resto non deve cambiare
        ora = dataclasses.replace(ora, edizione=c.edizione)
        for campo_ in dataclasses.fields(c):
            assert getattr(ora, campo_.name) == getattr(c, campo_.name), (nome, campo_.name)


@pytest.mark.parametrize("nome", sorted(RIPETE_PRODUZIONE))
def test_i_testi_che_ripetono_la_produzione_dicono_il_numero_giusto(nome):
    c = CARTE[nome]
    assert f"roduce {sum(c.produzione.values())} " in c.testo


# ---- la Radura (1.4, 1.7) ----

def test_1_4_ogni_mazzo_contiene_esattamente_una_radura():
    f = FormatoPartita()
    valida_mazzo(mazzo(), CARTE, f)
    with pytest.raises(AzioneIllegale, match="Radura"):
        valida_mazzo(mazzo(None, ("Praterie", "Mercato")), CARTE, f)
    with pytest.raises(AzioneIllegale, match="Radura"):
        valida_mazzo(mazzo("Radura", ("Radura",)), CARTE, f)
    valida_mazzo(mazzo(None, ("Praterie", "Mercato")), CARTE, dataclasses.replace(f, radura=False))


def test_1_7_si_comincia_dalla_radura_e_solo_da_quella():
    f = FormatoPartita()
    p = prepara_partita(f, CARTE, (mazzo(), mazzo()), (("Radura", 0), ("Radura", 2)), 5)
    assert p.giocatori[0].lane[0].terreno.carta.nome == "Radura"
    assert p.giocatori[1].lane[2].terreno.carta.nome == "Radura"
    for g in p.giocatori:
        assert not any(c.iniziale for c in g.mazzo + g.mano)
        assert len(g.mazzo) + len(g.mano) == 39
    with pytest.raises(AzioneIllegale, match="1.7"):
        prepara_partita(f, CARTE, (mazzo(), mazzo()), (("Praterie", 0), ("Radura", 2)), 5)


# ---- i quattro testi ----

def test_big_eb_7600_il_bonus_vale_solo_nella_sua_lane():
    p = base()
    terreno(p, 0, 1, "Big EB 7600")
    qui, altrove, suo = crea(p, 0, 1, "Maiale"), crea(p, 0, 0, "Maiale"), crea(p, 1, 1, "Maiale")
    m = CARTE["Maiale"]
    assert (attacco(qui), vita_massima(qui)) == (m.attacco + 1, m.vita + 1)
    for cr in (altrove, suo):
        assert (attacco(cr), vita_massima(cr)) == (m.attacco, m.vita)


def test_big_eb_7600_la_punizione_vale_in_tutte_le_lane():
    p = base()
    terreno(p, 0, 1, "Big EB 7600")
    forte = crea(p, 0, 0, "Prototipo Biolib Mk Ultra: Insuccesso")
    assert attacco(forte) > 3
    p.scegli = lambda p, g, tema, opzioni: "vita" if tema == "big_eb" else opzioni[0]
    emetti(p, Evento("fine_turno", {"giocatore": 0}))
    assert p.giocatori[0].vita == p.formato.vita - 3


def test_omino_divertente_counter_solo_agli_omini_della_sua_lane():
    p = base()
    qui, altrove = crea(p, 0, 1, "Omino rosso"), crea(p, 0, 0, "Omino rosso")
    p.scegli = lambda p, g, tema, opz: "counter" if tema == "omino_divertente" else opz[0]
    div = crea(p, 0, 1, "Omino divertente")
    assert (qui.attacco_perm, div.attacco_perm, altrove.attacco_perm) == (1, 1, 0)
    assert (qui.vita_perm, div.vita_perm, altrove.vita_perm) == (1, 1, 0)


@pytest.mark.parametrize("nome", ["Pianura lancinante", "Fiume di sangue"])
def test_pianura_e_fiume_colpiscono_anche_la_lane_di_fronte(nome):
    p = base()
    terreno(p, 0, 1, nome)
    mia, sua = crea(p, 0, 1, "Mecenate erbivoro"), crea(p, 1, 1, "Mecenate erbivoro")
    lontana, coperta = crea(p, 1, 0, "Mecenate erbivoro"), crea(p, 1, 1, "Anziano")
    coperta.coperta_da = p.metti_struttura(1, 1, CARTE["Granaio"])
    zombie = crea(p, 1, 1, "Zombo")
    inizio_turno(p, 1)
    assert mia.danno == sua.danno == 0
    inizio_turno(p, 0)
    assert (mia.danno, sua.danno, lontana.danno, coperta.danno) == (1, 1, 0, 0)
    assert zombie.danno == (0 if nome == "Fiume di sangue" else 1)
