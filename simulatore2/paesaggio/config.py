"""Formato della partita (regole 1.4-1.9), come parametri."""
from dataclasses import dataclass


@dataclass(frozen=True)
class FormatoPartita:
    vita: int = 22               # 1.6
    carte_mazzo: int = 30        # 1.4
    mano: int = 5                # 1.7
    extra_secondo: int = 1       # 1.7
    primo_pesca: bool = True     # 1.8
    limite_mano: int = 6         # 1.9
    radura: bool = True          # 1.4 e 1.7: ogni mazzo ha una Radura e comincia da quella (False: regola di prima)
    max_iniziale: int = 0        # variante di 1.7: mana massimo del Terreno iniziale (0: nessun limite)
    rampa: int = 0               # variante di 4.3: mana massimo al primo turno proprio, poi +1 a turno (0: nessuno)
    attacco_stanca: bool = False  # variante di 5.8: chi ha attaccato non difende nel turno avversario dopo
    max_turni: int = 200         # limite tecnico, non una regola
    max_eventi_turno: int = 500  # limite tecnico contro le catene infinite
