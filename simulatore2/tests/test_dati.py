import os

import pytest

from paesaggio.config import FormatoPartita
from paesaggio.dati import carica_carte, percorso_carte_predefinito

CARTE = carica_carte(percorso_carte_predefinito())


def nomi_unici():
    return {c.nome: c for c in CARTE.values()}


def test_la_seconda_edizione_ha_115_carte_da_mazzo_e_16_token():
    carte = [c for c in nomi_unici().values() if c.edizione == 2]
    assert len(carte) == 131 and sum(1 for c in carte if not c.fuori_mazzo) == 115


def test_carica_303_voci():
    carte = {n: c for n, c in nomi_unici().items() if c.edizione == 1}
    assert len(carte) == 303
    assert sum(1 for c in carte.values() if not c.fuori_mazzo) == 282


def test_alias():
    assert CARTE["Luria"].nome == "Luria"
    assert CARTE["Lillà oscuro"].nome == "Lillà oscuro"


def test_ominopoli_costo_zero():
    # Regola 4.2: i Terreni si giocano a costo 0, Ominopoli compreso.
    assert CARTE["Ominopoli"].costo == {}
    assert CARTE["Ominopoli"].costo_totale == 0


def test_identita():
    # Regola 3.9.
    assert CARTE["Re omino"].identita == frozenset({"Luce", "Mente"})
    assert CARTE["Cava di cristalli"].identita == frozenset()
    assert CARTE["Maiale"].identita == frozenset({"Botanico"})
    assert CARTE["Viadotto qualunque"].identita == frozenset()
    assert CARTE["Foresta degli spiriti animali"].identita == frozenset({"Luce", "Botanico"})


def test_costo_totale():
    assert CARTE["Akranos sovrano dei cieli"].costo_totale == 4
    assert CARTE["Gigante severo"].costo_totale == 10


def test_leggendaria_e_fuori_mazzo():
    assert CARTE["Akranos sovrano dei cieli"].leggendaria
    assert not CARTE["Maiale"].leggendaria
    assert CARTE["Zombie"].fuori_mazzo
    assert CARTE["Ominidi"].fuori_mazzo
    assert not CARTE["Maiale"].fuori_mazzo


def test_formato_predefinito():
    f = FormatoPartita()
    assert (f.vita, f.carte_mazzo, f.mano, f.extra_secondo) == (22, 40, 5, 1)
    assert f.primo_pesca and f.limite_mano == 6
    assert (f.max_turni, f.max_eventi_turno) == (200, 500)
    with pytest.raises(Exception):
        f.vita = 20  # congelata
