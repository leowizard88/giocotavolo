"""Task 24: mazzi casuali di un elemento e valore di ogni carta misurato con una regressione."""
import random

import pytest

from aiuti import CARTE
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.casuali import GENERICO, GRUPPI, candidati, gioca_casuali, mazzo_casuale, regressione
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
        assert 5 <= sum(CARTE[n].tipo == "Terreno" for n in nomi) <= 9
        assert sum(CARTE[n].tipo == "Creatura" for n in nomi) >= 10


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
    assert terreni[-1].nome in nomi and "Sangue" in CARTE[iniziale].identita


def test_mazzo_pesato_preferisce_le_carte_di_valore():
    terreni, altre = candidati("Mente", CARTE)
    forte = next(c.nome for c in altre if c.tipo == "Creatura" and not c.leggendaria)
    debole = next(c.nome for c in reversed(altre) if c.tipo == "Creatura" and not c.leggendaria)
    valori = {c.nome: 0.0 for c in terreni + altre} | {forte: 6.0, debole: -6.0}
    mazzi = [mazzo_casuale("Mente", CARTE, random.Random(s), valori=valori)[0] for s in range(60)]
    for m in mazzi:
        valida_mazzo(m, CARTE, FormatoPartita())
    assert sum(forte in m for m in mazzi) > 55 and sum(debole in m for m in mazzi) < 5
