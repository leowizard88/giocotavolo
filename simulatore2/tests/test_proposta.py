"""Task 23: le proposte di modifica (numeri delle carte, liste dei mazzi, formato) come dati, provate senza toccare le fonti."""
import dataclasses

import pytest

from aiuti import CARTE
from paesaggio.config import FormatoPartita
from paesaggio.errori import AzioneIllegale
from paesaggio.esperimenti.mazzi import matrice_starter, mazzo_starter
from paesaggio.esperimenti.proposta import applica_proposta
from paesaggio.ia.rapida import IARapida


SANGUE = mazzo_starter("Sangue")[0]
UNA = next(n for n in SANGUE if SANGUE.count(n) == 1 and not CARTE[n].iniziale)     # una carta in copia singola, qualunque sia la lista
STRUTTURA = next(n for n, c in CARTE.items() if c.tipo == "Struttura" and n not in SANGUE)


def _forti():
    return {n: (dataclasses.replace(c, attacco=9, vita=9) if c.tipo == "Creatura" else c) for n, c in CARTE.items()}


def test_matrice_usa_le_carte_ricevute():
    """Difetto trovato il 21 dicembre: il parametro `carte` non arrivava alle partite."""
    arg = dict(partite_per_coppia=3, semi=range(3), processi=1, elementi=("Mente", "Sangue"))
    a = matrice_starter(FormatoPartita(), IARapida, **arg)
    b = matrice_starter(FormatoPartita(), IARapida, carte=_forti(), **arg)
    assert [e.turni for e in a.esiti] != [e.turni for e in b.esiti]


def test_matrice_usa_i_mazzi_ricevuti_e_salta_le_speculari():
    mente = mazzo_starter("Mente")
    r = matrice_starter(FormatoPartita(), IARapida, partite_per_coppia=2, semi=range(2), processi=1,
                        elementi=("Mente", "Sangue"), mazzi={"Sangue": mente}, speculari=False)
    assert set(r.coppie) == {("Mente", "Sangue")}
    ammessi = set(mente[0])
    for e in r.esiti:
        assert set(e.dati_carte["mani"][0]) <= ammessi and set(e.dati_carte["mani"][1]) <= ammessi


def test_proposta_cambia_solo_quello_che_dice():
    pool, mazzi, formato = applica_proposta(CARTE, {
        "carte": {"Zombo": {"vita": 2}, "Necropoli": {"produzione": {"Sangue": 4}}},
        "mazzi": {"Sangue": {"togli": {UNA: 1}, "metti": {"Zombo": 1}}}, "formato": {"mano": 6}})
    assert pool["Zombo"].vita == 2 and pool["Zombo"].attacco == CARTE["Zombo"].attacco
    assert pool["Necropoli"].produzione == {"Sangue": 4}
    assert CARTE["Zombo"].vita == 1                                  # la fonte non cambia
    assert [n for n in CARTE if pool[n] != CARTE[n]] == ["Necropoli", "Zombo"] or \
        {n for n in CARTE if pool[n] != CARTE[n]} == {"Necropoli", "Zombo"}
    assert mazzi["Sangue"][0].count("Zombo") == SANGUE.count("Zombo") + 1 and UNA not in mazzi["Sangue"][0]
    assert mazzi["Mente"] == mazzo_starter("Mente")
    assert formato.mano == 6


@pytest.mark.parametrize("proposta", [
    {"carte": {"Carta che non esiste": {"vita": 2}}},
    {"carte": {"Zombo": {"vita": 1.5}}},
    {"carte": {"Zombo": {"testo": "altro"}}},
    {"mazzi": {"Sangue": {"togli": {UNA: 1}}}},                 # 29 carte
    {"mazzi": {"Sangue": {"togli": {"Maiale": 1}, "metti": {"Zombo": 1}}}},   # non c'è
    {"mazzi": {"Sangue": {"togli": {"Zombo": 2}, "metti": {STRUTTURA: 2}}}},  # due Strutture uguali
])
def test_proposta_non_valida_viene_rifiutata(proposta):
    with pytest.raises(AzioneIllegale):
        applica_proposta(CARTE, proposta)
