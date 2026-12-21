"""Errori del motore."""


class CartaNonImplementata(Exception):
    """Una carta senza effetti implementati non può entrare in un mazzo."""


class AzioneIllegale(Exception):
    """Un'azione vietata dal regolamento."""


class ConflittoRegole(Exception):
    """Due regole danno esiti incompatibili, o nessuna regola copre il caso."""

    def __init__(self, regole, descrizione, seme=None):
        super().__init__(f"{', '.join(regole)}: {descrizione}")
        self.regole = tuple(regole)
        self.descrizione = descrizione
        self.seme = seme


class CicloInfinito(Exception):
    """Troppi eventi in un turno: catena di effetti che non termina."""

    def __init__(self, descrizione, seme=None, eventi=()):
        super().__init__(descrizione)
        self.seme = seme
        self.eventi = tuple(eventi)
