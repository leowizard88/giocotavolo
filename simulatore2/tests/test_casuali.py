"""Task 24: mazzi casuali di un elemento e valore di ogni carta misurato con una regressione."""
import random

import pytest

from aiuti import CARTE
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.casuali import (COPPIE, GENERICO, GRUPPI, TERNE, candidati, colori, gioca_casuali,
                                             mazzo_casuale, regressione, richiesta_di_mana)
from paesaggio.regole.preparazione import valida_mazzo


@pytest.mark.parametrize("gruppo", GRUPPI)
def test_mazzo_casuale_valido_e_del_suo_elemento(gruppo):
    for s in range(20):
        nomi, terreno = mazzo_casuale(gruppo, CARTE, random.Random(s))
        valida_mazzo(nomi, CARTE, FormatoPartita())
        assert terreno in nomi and CARTE[terreno].tipo == "Terreno"
        for n in nomi:
            c = CARTE[n]
            if c.tipo != "Terreno":
                assert c.identita <= ({gruppo} if gruppo != GENERICO else set())
            elif gruppo != GENERICO:
                assert gruppo in c.identita or not c.identita
        assert 7 <= sum(CARTE[n].tipo == "Terreno" for n in nomi) <= 12
        assert sum(CARTE[n].tipo == "Creatura" for n in nomi) >= 13


def test_mazzo_casuale_deterministico():
    assert mazzo_casuale("Sangue", CARTE, random.Random(3)) == mazzo_casuale("Sangue", CARTE, random.Random(3))


def test_candidati_senza_doppioni_e_senza_carte_fuori_mazzo():
    for g in GRUPPI:
        terreni, altre = candidati(g, CARTE)
        nomi = [c.nome for c in terreni + altre]
        assert len(nomi) == len(set(nomi)) and not any(c.fuori_mazzo for c in terreni + altre)


def test_regressione_ritrova_un_valore_noto():
    """Dati finti: la carta A vale +10 punti per copia, la B zero, la C meno 5."""
    rng = random.Random(1)
    righe = []
    for _ in range(6000):
        a, b = rng.randint(0, 4), rng.randint(0, 4)
        c = 12 - a - b
        x = {"A": a, "B": b, "C": c}
        medio = 0.5 + 0.10 * (a - 2) + 0.0 * (b - 2) - 0.05 * (c - 8)
        righe.append((x, 1 if rng.random() < min(1, max(0, medio)) else 0))
    r = regressione(righe)
    assert r["A"][0] - r["B"][0] == pytest.approx(10, abs=2.5)
    assert r["C"][0] - r["B"][0] == pytest.approx(-5, abs=2.5)
    assert all(m > 0 for _, m in r.values())


def test_gioca_casuali_piccolo():
    e = gioca_casuali(6, seme=1, processi=1)
    assert len(e) == 6 and all(len(x["mazzi"]) == 2 and x["vincitore"] in (0, 1, None) for x in e)
    assert e == gioca_casuali(6, seme=1, processi=1)


def test_mazzo_migliore_prende_le_carte_di_valore_piu_alto():
    from paesaggio.esperimenti.casuali import ValoreCarta, mazzo_migliore
    terreni, altre = candidati("Sangue", CARTE)
    valori = [ValoreCarta("Sangue", c.nome, float(i), 1.0, 100) for i, c in enumerate(terreni + altre)]
    nomi, iniziale = mazzo_migliore(valori, "Sangue", CARTE, terreni=7, creature=12)
    valida_mazzo(nomi, CARTE, FormatoPartita())
    assert sum(CARTE[n].tipo == "Terreno" for n in nomi) == 7
    assert sum(CARTE[n].tipo == "Creatura" for n in nomi) >= 12
    assert terreni[-1].nome in nomi and iniziale == "Radura"


def test_mazzo_pesato_preferisce_le_carte_di_valore():
    terreni, altre = candidati("Mente", CARTE)
    forte = next(c.nome for c in altre if c.tipo == "Creatura" and not c.leggendaria)
    debole = next(c.nome for c in reversed(altre) if c.tipo == "Creatura" and not c.leggendaria)
    valori = {c.nome: 0.0 for c in terreni + altre} | {forte: 6.0, debole: -6.0}
    mazzi = [mazzo_casuale("Mente", CARTE, random.Random(s), valori=valori)[0] for s in range(60)]
    for m in mazzi:
        valida_mazzo(m, CARTE, FormatoPartita())
    assert sum(forte in m for m in mazzi) > 55 and sum(debole in m for m in mazzi) < 5


def test_senza_radura_il_terreno_iniziale_e_estratto_tra_i_propri():
    from collections import defaultdict
    visti = defaultdict(set)
    for s in range(150):
        for g in ("Meccanico", "Generico"):
            nomi, iniziale = mazzo_casuale(g, CARTE, random.Random(s), radura=False)
            assert iniziale in nomi and CARTE[iniziale].tipo == "Terreno"
            assert g == "Generico" or g in CARTE[iniziale].identita
            visti[g].add(iniziale)
    propri = {c.nome for c in candidati("Meccanico", CARTE)[0] if "Meccanico" in c.identita}
    assert visti["Meccanico"] == propri                            # non sempre quello che produce di più


def test_i_valori_separano_carta_nel_mazzo_e_terreno_iniziale():
    """Un Terreno che aiuta solo se è quello iniziale vale 0 nel mazzo e molto come iniziale."""
    from paesaggio.esperimenti.casuali import valori_carte, valori_iniziali
    rng = random.Random(9)
    partite = []
    for _ in range(3000):
        mazzi = [rng.sample(["T1", "T2", "T3", "T4"], 2) + ["C1", "C2"] for _ in (0, 1)]
        iniziali = [rng.choice(m[:2]) for m in mazzi]
        f = [0.3 * (i == "T1") for i in iniziali]
        partite.append({"gruppi": ["Luce", "Luce"], "mazzi": mazzi, "iniziali": iniziali, "primo": 0,
                        "vincitore": 0 if rng.random() < 0.5 + f[0] - f[1] else 1})
    carte = {v.nome: v.punti for v in valori_carte(partite, "Luce")}
    inizi = {v.nome: v.punti for v in valori_iniziali(partite, "Luce")}
    assert abs(carte["T1"] - carte["T2"]) < 8
    assert inizi["T1"] - inizi["T2"] > 20
    assert all(v.margine < 8 for v in valori_iniziali(partite, "Luce"))     # margine della differenza, non del livello


def test_restringi_avvicina_a_zero_i_valori_incerti():
    from paesaggio.esperimenti.casuali import ValoreCarta, restringi
    veri = [ValoreCarta("Luce", f"a{i}", p, 1.0, 50) for i, p in enumerate((6.0, -6.0, 5.0, -5.0, 0.0))]
    incerto = ValoreCarta("Luce", "b", 6.0, 12.0, 5)
    r = {v.nome: v.punti for v in restringi(veri + [incerto])}
    assert 5.5 < r["a0"] <= 6.0 and 0 < r["b"] < 4.0
    solo_rumore = [ValoreCarta("Luce", f"c{i}", p, 4.0, 50) for i, p in enumerate((1.0, -1.0, 1.5, -1.5))]
    assert all(v.punti == 0 for v in restringi(solo_rumore))


def test_valori_per_mazzi_competitivi():
    from paesaggio.esperimenti.casuali import valori_competitivi
    partite = gioca_casuali(60, seme=8, processi=1)
    v = valori_competitivi(partite)
    assert set(v) == set(GRUPPI) and not any(CARTE[n].iniziale for g in GRUPPI for n in v[g] if n in CARTE)
    righe = gioca_casuali(3, seme=9, processi=1, valori=v)
    assert len(righe) == 3


def test_mazzi_casuali_rispettano_il_tetto_iniziale():
    for s in range(40):
        for g in ("Luce", "Botanico", "Generico"):
            for valori in (None, {}):
                nomi, iniziale = mazzo_casuale(g, CARTE, random.Random(s), valori=valori, max_iniziale=2,
                                               radura=False)
                assert sum(CARTE[iniziale].produzione.values()) <= 2 and iniziale in nomi
    righe = gioca_casuali(8, seme=3, formato=FormatoPartita(max_iniziale=2, rampa=2, radura=False), processi=1)
    assert len(righe) == 8


# ---- Task 37: Radura e mazzi misti ----

@pytest.mark.parametrize("gruppo", GRUPPI)
def test_ogni_mazzo_comincia_dalla_radura_che_e_una_sola(gruppo):
    nomi, iniziale = mazzo_casuale(gruppo, CARTE, random.Random(4))
    assert nomi[0] == iniziale == "Radura" and nomi.count("Radura") == 1


@pytest.mark.parametrize("gruppo", ["Sangue+Luce", "Mente+Botanico", "Sangue+Meccanico+Mente",
                                    "Sangue+Luce+Meccanico+Mente+Botanico"])
@pytest.mark.parametrize("valori", [None, {}])
def test_mazzo_misto_valido_con_una_fonte_per_ogni_colore_che_usa(gruppo, valori):
    suoi = colori(gruppo)
    for s in range(30):
        nomi, iniziale = mazzo_casuale(gruppo, CARTE, random.Random(s), valori=valori)
        valida_mazzo(nomi, CARTE, FormatoPartita())
        chiede = richiesta_di_mana(nomi, CARTE)
        assert set(chiede) <= suoi and iniziale == "Radura" and nomi.count("Radura") == 1
        assert all(CARTE[n].identita & suoi or not CARTE[n].identita for n in nomi)
        assert sum(CARTE[n].tipo == "Creatura" for n in nomi) >= 10
        if len(suoi) == 2:                                          # con due colori forti c'è sempre anche il secondo
            for e in suoi:
                if chiede[e] >= 12:
                    assert any(e in CARTE[n].identita for n in nomi if CARTE[n].tipo == "Terreno")


def test_coppie_e_terne():
    assert len(COPPIE) == 10 and len(TERNE) == 10 and "Sangue+Luce" in COPPIE
    assert len(gioca_casuali(4, seme=2, processi=1, gruppi=COPPIE + TERNE)) == 4


@pytest.mark.parametrize("gruppo, minimo", [("Sangue+Luce", 5), ("Mente+Botanico", 7), ("Sangue+Meccanico+Mente", 4),
                                            ("Sangue+Luce+Meccanico+Mente+Botanico", 3)])
@pytest.mark.parametrize("valori", [None, {c.nome: 3.0 for c in CARTE.values() if not c.identita}])
def test_mazzo_davvero_misto_ha_un_minimo_di_carte_per_ogni_colore(gruppo, minimo, valori):
    for s in range(25):
        nomi, terreno = mazzo_casuale(gruppo, CARTE, random.Random(s), valori=valori, minimo=minimo)
        valida_mazzo(nomi, CARTE, FormatoPartita())
        assert len(nomi) == 40 and sum(CARTE[n].tipo == "Creatura" for n in nomi) >= 10
        chiede = richiesta_di_mana(nomi, CARTE)
        for e in colori(gruppo):
            assert sum(e in CARTE[n].identita for n in nomi if CARTE[n].tipo != "Terreno") >= minimo
        # la Radura vale per il colore più richiesto: ogni altro ha almeno un Terreno suo
        assert all(chiede[e] == max(chiede.values()) for e in colori(gruppo) if not any(e in CARTE[n].produzione for n in nomi))


def test_il_minimo_per_colore_arriva_alle_partite_secondo_il_numero_di_colori():
    r = gioca_casuali(4, seme=2, gruppi=("Sangue+Luce", "Botanico"), processi=1, minimo={2: 6})
    for p in r:
        for g, m in zip(p["gruppi"], p["mazzi"]):
            if "+" in g:
                assert all(sum(e in CARTE[n].identita for n in m if CARTE[n].tipo != "Terreno") >= 6 for e in g.split("+"))


@pytest.mark.parametrize("gruppo", ["Sangue", "Mente"])
def test_con_un_minimo_anche_il_mazzo_di_un_colore_sceglie_i_terreni_come_i_misti(gruppo):
    for s in range(20):
        nomi, terreno = mazzo_casuale(gruppo, CARTE, random.Random(s), minimo=1)
        valida_mazzo(nomi, CARTE, FormatoPartita())
        assert terreno == "Radura" and sum(gruppo in CARTE[n].tipi_prodotti for n in nomi) >= 2
        assert all(CARTE[n].identita <= {gruppo} for n in nomi if CARTE[n].tipo != "Terreno")
    fonti = [sum(gruppo in CARTE[n].produzione for n in mazzo_casuale(gruppo, CARTE, random.Random(s), minimo=m)[0])
             for m in (0, 1) for s in range(60)]
    assert sum(fonti[60:]) > sum(fonti[:60])                 # tre Terreni su quattro sono del suo elemento
