"""Eventi del motore e risoluzione degli inneschi (regola 2.3)."""
from dataclasses import dataclass, field

from .errori import CicloInfinito

# Funzioni che, data la partita e un evento, restituiscono [(controllore, funzione)] dalle carte in campo.
FORNITORI = []


@dataclass
class Evento:
    tipo: str
    dati: dict = field(default_factory=dict)


def iscrivi(p, tipo, controllore, funzione):
    """Iscrizione diretta (usata dai test e dagli effetti temporanei)."""
    p.inneschi_extra.append((tipo, controllore, funzione))


def emetti(p, evento):
    """Regola 2.3: prima gli inneschi del giocatore di turno, nell'ordine che sceglie; poi quelli dell'avversario."""
    p.eventi_turno += 1
    if p.eventi_turno > p.formato.max_eventi_turno:
        raise CicloInfinito(f"oltre {p.formato.max_eventi_turno} eventi nel turno {p.turno} (ultimo: {evento.tipo})")
    raccolti = [(c, f) for (t, c, f) in list(p.inneschi_extra) if t == evento.tipo]
    for fornitore in FORNITORI:
        raccolti.extend(fornitore(p, evento))
    for g in (p.giocatore_di_turno, 1 - p.giocatore_di_turno):
        lista = [f for (c, f) in raccolti if c == g]
        if p.ordina_inneschi is not None and len(lista) > 1:
            lista = p.ordina_inneschi(p, g, lista)
        for f in lista:
            if p.esito is not None:
                return evento
            f(p, evento)
    return evento
