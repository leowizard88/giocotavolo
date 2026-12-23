"""Funzioni di supporto per i test."""
from paesaggio.config import FormatoPartita
from paesaggio.dati import carica_carte, percorso_carte_predefinito
from paesaggio.regole import abilita
from paesaggio.regole.pila import risolvi_cima
from paesaggio.stato import Partita

CARTE = carica_carte(percorso_carte_predefinito())

CREATURE_BOTANICO = ["Maiale", "Malumaca", "Agricoltore solitario", "Piccolo uomo verdura",
                     "Mecenate erbivoro", "Bombospino", "Negania dei Fiori", "Grande uomo verdura", "Arciere di mais",
                     "Fauno performativo"]


def mazzo_semplice(terreni=("Radura", "Campo agricolo")):
    nomi = list(terreni)
    for n in CREATURE_BOTANICO:
        nomi += [n] * 4
    return nomi[:40]


def partita_vuota(seme=1, formato=None):
    return Partita.nuova(formato or FormatoPartita(), CARTE, seme=seme)


def viaggia(p, g, cr, lane):
    """Usa Viaggiare (7.39) e risolve l'abilità."""
    abilita.usa_attivata(p, g, cr, "Viaggiare", scelte=lane)
    risolvi_cima(p)
