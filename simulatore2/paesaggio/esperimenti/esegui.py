"""Task 20: esecuzione di molte partite, in parallelo, con risultati leggeri e riproducibili."""
import contextlib
from dataclasses import dataclass, field
from multiprocessing import Pool

from ..config import FormatoPartita
from .misure import misure_partita
from .partita import gioca_partita

_CARTE = {}


def carte_predefinite():
    """Il pool di carte del progetto, caricato una volta per processo, con le carte registrate."""
    if "carte" not in _CARTE:
        from ..carte import tutte  # noqa: F401
        from ..dati import carica_carte, percorso_carte_predefinito
        _CARTE["carte"] = carica_carte(percorso_carte_predefinito())
    return _CARTE["carte"]


@dataclass(frozen=True)
class Compito:
    """Una partita da giocare: mazzi = ((nomi, Terreno iniziale), (nomi, Terreno iniziale)) per i posti 0 e 1."""
    formato: FormatoPartita
    mazzi: tuple
    seme: int
    ia: object                       # fabbrica (seme, g, mazzo avversario) -> IA, richiamabile e serializzabile
    carte: object = None             # None: il pool predefinito
    contesto: object = None          # richiamabile che dà un gestore di contesto (per le varianti di regola)
    etichetta: object = None         # a scelta di chi chiama, torna nel riassunto


@dataclass
class Riassunto:
    """Il risultato leggero di una partita: niente registro completo."""
    vincitore: object
    motivo: str
    turni: int
    primo: int
    seme: int
    misure: dict
    dati_carte: dict = field(default_factory=dict)
    etichetta: object = None
    registro: list = None
    conflitto: tuple = None


def gioca(compito):
    carte = compito.carte or carte_predefinite()
    with (compito.contesto() if compito.contesto else contextlib.nullcontext()):
        e = gioca_partita(compito.formato, carte, compito.mazzi, compito.seme, ia=compito.ia)
    return Riassunto(e.vincitore, e.motivo, e.turni, e.primo, compito.seme, misure_partita(e), e.dati_carte,
                     compito.etichetta, conflitto=e.conflitto)


def esegui(compiti, processi=4):
    """Gioca tutti i compiti e restituisce i riassunti nello stesso ordine."""
    compiti = list(compiti)
    if processi <= 1 or len(compiti) <= 1:
        return [gioca(c) for c in compiti]
    with Pool(processi) as pool:
        return pool.map(gioca, compiti, chunksize=max(1, len(compiti) // (processi * 8)))
