"""Funzioni di supporto per i test."""
from paesaggio.config import FormatoPartita
from paesaggio.dati import carica_carte, percorso_carte_predefinito
from paesaggio.stato import Partita

CARTE = carica_carte(percorso_carte_predefinito())

CREATURE_BOTANICO = ["Maiale", "Malumaca", "Agricoltore solitario", "Piccolo uomo verdura",
                     "Mecenate erbivoro", "Bombospino", "Negania dei Fiori"]


def mazzo_semplice(terreni=("Radura botanica", "Campo agricolo")):
    nomi = list(terreni)
    for n in CREATURE_BOTANICO:
        nomi += [n] * 4
    return nomi[:30] if len(nomi) >= 30 else nomi


def partita_vuota(seme=1, formato=None):
    return Partita.nuova(formato or FormatoPartita(), CARTE, seme=seme)
