"""Eventi del motore e risoluzione degli inneschi (regola 2.3)."""
from contextlib import contextmanager
from dataclasses import dataclass, field

import sys

from .errori import CicloInfinito

# Gli inneschi si richiamano a catena dentro emetti: 500 eventi nidificati superano il limite predefinito.
sys.setrecursionlimit(max(sys.getrecursionlimit(), 8000))

# Funzioni che, data la partita e un evento, restituiscono [(controllore, funzione)] dalle carte in campo.
FORNITORI = []
# Funzioni (p) chiamate dopo ogni evento, per ricalcolare gli effetti continui.
DOPO_EVENTO = []
# Funzioni (p, evento, innesco) -> bool: chi porta un Innesco nella pila di risposta (6.6). True: ci ha pensato lui.
IN_PILA = []


@contextmanager
def fonte(p, oggetto):
    """Di quale carta è l'effetto in corso: (uid, controllore, lane), per chi guarda da dove arriva una risorsa."""
    pila = p.effetti.setdefault("fonti", [])
    pila.append((oggetto.uid, oggetto.controllore, getattr(oggetto, "lane", None)))
    try:
        yield
    finally:
        if pila:
            pila.pop()


@dataclass
class Evento:
    tipo: str
    dati: dict = field(default_factory=dict)


@dataclass(eq=False)
class Innesco:
    """Regola 6.5: un effetto di una carta che scatta da solo. È un oggetto e non una funzione chiusa sulla carta, così si
    sa da dove viene (2.3: chi ne ha più d'uno li ordina) e una copia della partita lo ritrova nella propria pila (6.6)."""
    funzione: object              # (p, oggetto, evento), oppure (p, oggetto) se solo_oggetto; con annuncio, più la scelta
    oggetto: object
    evento: object
    solo_oggetto: bool = False
    in_pila: bool = False         # il testo lo chiama "Innesco": l'avversario può rispondere
    trappola: bool = False        # 6.17
    vale: object = None           # (p, evento) -> bool, chiesto quando tocca a lui: se intanto non vale più, non scatta
    annuncio: object = None       # (p, oggetto, evento) -> la scelta fatta quando scatta (6.8), per esempio il bersaglio
    scelta: object = None
    annunciato: bool = False

    def annuncia(self, p):
        """Regole 6.6 e 6.8: i bersagli si scelgono quando l'effetto scatta, prima delle risposte."""
        if self.annuncio is not None and not self.annunciato:
            self.scelta, self.annunciato = self.annuncio(p, self.oggetto, self.evento), True

    def __call__(self, p, evento):
        if self.vale is not None and not self.vale(p, evento):
            return None
        self.annuncia(p)
        dati = (self.oggetto,) if self.solo_oggetto else (self.oggetto, evento)
        with fonte(p, self.oggetto):
            return self.funzione(p, *dati, *((self.scelta,) if self.annuncio is not None else ()))


def iscrivi(p, tipo, controllore, funzione):
    """Iscrizione diretta (usata dai test e dagli effetti temporanei)."""
    p.inneschi_extra.append((tipo, controllore, funzione))


def emetti(p, evento, dopo_ognuno=None):
    """Regola 2.3: un evento accade e i suoi effetti si risolvono subito. dopo_ognuno(p): vedi risolvi."""
    accade(p, evento)
    return risolvi(p, evento, raccogli(p, evento), dopo_ognuno)


def accade(p, evento):
    """L'evento avviene: lo vedono il registro e l'interfaccia. Gli effetti si risolvono con raccogli e risolvi."""
    p.eventi_turno += 1
    p.ultimi_eventi.append(evento.tipo)
    del p.ultimi_eventi[:-40]
    if p.eventi_turno > p.formato.max_eventi_turno:
        recenti = list(p.ultimi_eventi)
        p.cicli.append({"seme": p.seme, "turno": p.turno, "eventi_recenti": recenti})
        raise CicloInfinito(f"oltre {p.formato.max_eventi_turno} eventi nel turno {p.turno} (ultimo: {evento.tipo})",
                            seme=p.seme, eventi=recenti)
    if p.osservatore is not None:
        p.osservatore(p, evento)


def aggiorna(p):
    """Ricalcola gli effetti continui sul campo com'è adesso."""
    for f in DOPO_EVENTO:
        f(p)


def raccogli(p, evento):
    """Gli inneschi che scattano con questo evento, viste le carte in campo adesso: [(controllore, funzione)]."""
    raccolti = [(c, f) for (t, c, f) in list(p.inneschi_extra) if t == evento.tipo]
    for fornitore in FORNITORI:
        raccolti.extend(fornitore(p, evento))
    return raccolti


def risolvi(p, evento, raccolti, dopo_ognuno=None):
    """Regola 2.3: prima gli inneschi del giocatore di turno, nell'ordine che sceglie; poi quelli dell'avversario.
    dopo_ognuno(p): ciò che si controlla dopo ogni effetto, prima del successivo (4.17)."""
    for g in (p.giocatore_di_turno, 1 - p.giocatore_di_turno):
        lista = [f for (c, f) in raccolti if c == g]
        if p.ordina_inneschi is not None and len(lista) > 1:
            lista = p.ordina_inneschi(p, g, lista)
        for f in lista:
            if p.esito is not None:
                return evento
            if not (isinstance(f, Innesco) and f.in_pila and any(h(p, evento, f) for h in IN_PILA)):
                f(p, evento)
            if dopo_ognuno is not None and p.esito is None:
                dopo_ognuno(p)
    aggiorna(p)
    if p.verifica is not None:
        p.verifica(p)
    return evento
