"""Task 19: sfide tra IA su partite speculari (ogni coppia di mazzi giocata con i due ruoli)."""
from multiprocessing import Pool

from ..config import FormatoPartita
from ..ia.montecarlo import IAMonteCarlo
from ..ia.rapida import IARapida
from .mazzi import STARTER_DECKS, mazzo_starter
from .partita import gioca_partita

ELEMENTI = tuple(STARTER_DECKS)


def _una(args):
    i, continuazioni = args
    from ..dati import carica_carte, percorso_carte_predefinito
    from ..carte import tutte  # noqa: F401
    carte = carica_carte(percorso_carte_predefinito())
    a, b = ELEMENTI[i % 6], ELEMENTI[(i // 6 + 1 + i % 6) % 6]
    mazzi = (mazzo_starter(a), mazzo_starter(b))
    mc_gioca_per = 0 if (i // 36) % 2 == 0 else 1          # chi gioca Monte Carlo (e chi inizia lo decide il seme)

    def fabbrica(seme, g, mazzo_avv):
        if g == mc_gioca_per:
            return IAMonteCarlo(seme, g, mazzo_avv, continuazioni=continuazioni, profondita_turni=1)
        return IARapida(seme, g, mazzo_avv)
    e = gioca_partita(FormatoPartita(), carte, mazzi, 1000 + i, ia=fabbrica)
    return (e.vincitore == mc_gioca_per, e.vincitore is None)


def sfida_mc_rapida(partite, continuazioni=4, processi=4):
    """(vittorie della Monte Carlo, partite decise). I pareggi non contano come partite giocate."""
    with Pool(processi) as pool:
        esiti = pool.map(_una, [(i, continuazioni) for i in range(partite)], chunksize=1)
    decise = [v for v, pari in esiti if not pari]
    return sum(1 for v, _ in esiti if v), max(1, len(decise))
