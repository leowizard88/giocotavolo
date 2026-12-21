"""Task 26: carte sonda, senza testo, per misurare quanto valgono costo, statistiche, keyword e produzione."""
import random

from aiuti import CARTE
from paesaggio.config import FormatoPartita
from paesaggio.dati import ELEMENTI
from paesaggio.esperimenti.casuali import GRUPPI, gioca_casuali, mazzo_casuale
from paesaggio.esperimenti.sonde import KEYWORD_SONDA, dati_sonda, pool_con_sonde
from paesaggio.regole.preparazione import valida_mazzo


def test_le_sonde_non_toccano_il_pool_originale():
    n = len(CARTE)
    pool = pool_con_sonde(CARTE)
    assert len(CARTE) == n and set(CARTE) < set(pool)
    nuove = [pool[k] for k in pool if k not in CARTE]
    creature = [c for c in nuove if c.tipo == "Creatura"]
    terreni = [c for c in nuove if c.tipo == "Terreno"]
    assert all(c.costo_totale >= 1 and not c.identita and c.vita >= 1 for c in creature)
    assert {next(iter(c.keyword_stampate)) for c in creature if c.testo} == set(KEYWORD_SONDA)
    for e in ELEMENTI:
        assert {sum(c.produzione.values()) for c in terreni if c.identita == {e}} == {1, 2, 3, 4, 5}


def test_dati_sonda_descrive_la_carta():
    pool = pool_con_sonde(CARTE)
    nome = next(k for k, c in pool.items() if k not in CARTE and c.tipo == "Creatura" and not c.testo)
    d = dati_sonda(pool[nome])
    assert d["costo"] == pool[nome].costo_totale and d["statistiche"] == pool[nome].attacco + pool[nome].vita


def test_si_gioca_con_le_sonde():
    pool = pool_con_sonde(CARTE)
    rng = random.Random(1)
    for g in GRUPPI:
        valida_mazzo(mazzo_casuale(g, pool, rng)[0], pool, FormatoPartita())
    righe = gioca_casuali(6, seme=4, carte=pool, formato=FormatoPartita(), processi=1)
    assert len(righe) == 6
    assert any(n not in CARTE for r in righe for m in r["giocate"] for n in m)
