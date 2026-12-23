"""Task 23: una proposta di modifica come dato (JSON), applicata a una copia del pool e degli starter.

Forma: {"carte": {nome: {"costo"|"produzione": {elemento: n}, "attacco"|"vita"|"slot": n}},
        "mazzi": {starter: {"togli": {nome: n}, "metti": {nome: n}, "terreno": nome}}, "formato": {campo: valore}}.
Le fonti (carte-testi.json, starter.json, regolamento) non vengono mai toccate."""
import dataclasses

from ..config import FormatoPartita
from ..errori import AzioneIllegale
from ..regole.preparazione import valida_mazzo
from .mazzi import STARTER_DECKS, mazzo_starter

CAMPI_NUMERO = ("attacco", "vita", "slot")
CAMPI_MANA = ("costo", "produzione")


def _intero(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def _nuova_carta(carta, campi):
    for campo, v in campi.items():
        ok = (campo in CAMPI_NUMERO and _intero(v)) or \
             (campo in CAMPI_MANA and isinstance(v, dict) and all(_intero(x) for x in v.values()))
        if not ok:
            raise AzioneIllegale(f"proposta: {carta.nome}, {campo}={v!r} non è un numero intero ammesso")
    return dataclasses.replace(carta, **campi)


def applica_proposta(carte, proposta):
    """(pool, {starter: (nomi, Terreno iniziale)}, formato). Ogni mazzo rispetta le regole 1.4 e 1.5."""
    pool = dict(carte)
    for nome, campi in proposta.get("carte", {}).items():
        if nome not in pool:
            raise AzioneIllegale(f"proposta: la carta {nome} non esiste")
        pool[nome] = _nuova_carta(pool[nome], campi)
    formato = dataclasses.replace(FormatoPartita(), **proposta.get("formato", {}))
    mazzi = {}
    for elemento in STARTER_DECKS:
        nomi, terreno = mazzo_starter(elemento)
        cambi = proposta.get("mazzi", {}).get(elemento, {})
        for nome, n in cambi.get("togli", {}).items():
            for _ in range(n):
                if nome not in nomi:
                    raise AzioneIllegale(f"proposta: {nome} non è nel mazzo {elemento}")
                nomi.remove(nome)
        for nome, n in cambi.get("metti", {}).items():
            if nome not in pool:
                raise AzioneIllegale(f"proposta: la carta {nome} non esiste")
            nomi.extend([nome] * n)
        terreno = cambi.get("terreno", terreno)
        if cambi:
            valida_mazzo(nomi, pool, dataclasses.replace(formato, carte_mazzo=30))
        mazzi[elemento] = (nomi, terreno)
    return pool, mazzi, formato
