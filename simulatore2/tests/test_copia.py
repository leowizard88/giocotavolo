"""Task 24: `Partita.copia` usa una copia veloce: deve valere quanto copy.deepcopy."""
import copy
import random

from aiuti import CARTE
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.casuali import mazzo_casuale
from paesaggio.esperimenti.partita import prepara
from paesaggio.stato import copia_profonda


class Nodo:
    def __init__(self, v):
        self.v, self.altro = v, None

    def metodo(self):
        return self.v


def test_copia_profonda_condivide_e_segue_i_cicli_come_deepcopy():
    a, b = Nodo([1, 2]), Nodo({"x": {3, 4}})
    a.altro, b.altro = b, a
    lista = [a, a, (b, 1), a.metodo, len]
    c = copia_profonda(lista, {})
    assert c[0] is c[1] and c[0] is not a and c[0].altro.altro is c[0]
    assert c[2][0] is c[0].altro and c[0].v == [1, 2] and c[0].v is not a.v
    assert c[0].altro.v == {"x": {3, 4}} and c[0].altro.v["x"] is not b.v["x"]
    assert c[3].__self__ is c[0] and c[4] is len


def test_copia_profonda_del_generatore_casuale():
    r = random.Random(3)
    c = copia_profonda(r, {})
    assert c is not r and [c.random() for _ in range(3)] == [copy.deepcopy(r).random()] + [c2 for c2 in _due(r)]


def _due(r):
    q = copy.deepcopy(r)
    q.random()
    return [q.random(), q.random()]


def test_copia_della_partita_indipendente():
    rng = random.Random(1)
    p = prepara(FormatoPartita(), CARTE, (mazzo_casuale("Luce", CARTE, rng), mazzo_casuale("Sangue", CARTE, rng)), 4)
    q = p.copia()
    assert q.giocatori[0].mano == p.giocatori[0].mano and q.giocatori[0].mano is not p.giocatori[0].mano
    q.giocatori[0].vita -= 5
    q.giocatori[1].lane[0].creature.append("x")
    assert p.giocatori[0].vita == 22 and p.giocatori[1].lane[0].creature == []
    assert q.carte is p.carte
