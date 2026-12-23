"""Regole del regolamento v2, una sezione per modulo."""
from . import mana, preparazione, turno, campo, pila, keyword, combattimento  # noqa: F401  (registra gli iscritti agli eventi)
from ..carte import registro  # noqa: F401,E402  (agganciato al bus degli eventi)
