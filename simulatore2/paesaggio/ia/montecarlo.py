"""Task 19: l'IA Monte Carlo. Per ogni azione candidata, `continuazioni` mondi compatibili con la vista (stessi
semi per tutte le azioni, così il confronto è alla pari), si gioca fino alla fine del turno e, con
profondita_turni=1, anche del turno avversario con la politica euristica; si sceglie la media migliore."""
import random

from ..azioni import PASSA, azioni_legali
from ..esperimenti.partita import prova
from ..regole.turno import gioca_turno, prosegui_turno
from .euristica import IAEuristica
from .rapida import EPSILON, IARapida, difesa_euristica
from .scelte import Copione
from .valutazione import valuta
from .vista import vista_di

MAX_AZIONI_PLAYOUT = 10
MAX_TENTATIVI_PLAYOUT = 6


def _azioni_fase(ia):
    """Il decisore di una fase in un playout: come la partita vera, ma senza registro né finestre di risposta."""
    def svolgi(p, fase):
        g = p.giocatore_di_turno
        for _ in range(MAX_AZIONI_PLAYOUT):
            if p.esito is not None:
                return
            scartate = set()
            for _t in range(MAX_TENTATIVI_PLAYOUT):
                legali = [a for a in azioni_legali(p, g) if a not in scartate]
                az = ia[g].agisce(p, g, legali)
                if az.tipo == "passa":
                    return
                if prova(p, az, g, difesa=lambda q, att: difesa_euristica(q, att)):
                    if az.tipo == "attacco":
                        return
                    break
                scartate.add(az)
            else:
                return
    return svolgi


class IAMonteCarlo(IARapida):
    def __init__(self, seme, g, mazzo_avversario, continuazioni=4, profondita_turni=1, candidati=6):
        super().__init__(seme, g, mazzo_avversario, candidati=candidati)
        self.seme = seme
        self.continuazioni = continuazioni
        self.profondita_turni = profondita_turni
        self.decisioni = 0

    def _playout(self, w, ia):
        svolgi = _azioni_fase(ia)
        if w.esito is None and w.fase in ("principale", "combattimento", "secondaria"):
            prosegui_turno(w, svolgi)
        for _ in range(self.profondita_turni):
            if w.esito is not None:
                break
            gioca_turno(w, svolgi)

    def _valore_continuazione(self, p, azione, k, base, risposte=()):
        """Una continuazione: mondo k, azione, playout; None se l'azione è vietata."""
        rng = random.Random(base * 1000 + k)
        w = self.mondo(p, rng)
        self.installa_copione(w, Copione(risposte))
        ia = (IAEuristica(base * 31 + k, 0), IAEuristica(base * 31 + k, 1))
        if azione.tipo != "passa" and not prova(w, azione, self.g, difesa=lambda q, att: difesa_euristica(q, att)):
            return None
        if w.pila:                                         # una risposta: si risolve e basta
            from ..regole.pila import finestra_risposte
            finestra_risposte(w)
        elif p.giocatore_di_turno == self.g:
            self._playout(w, ia)
        return valuta(vista_di(w, self.g))

    def agisce(self, p, g, legali, risposta=False):
        scelte = self.candidati_da(p, legali, risposta)
        if not scelte:
            self._decide_copione(PASSA, [], risposta)
            return PASSA
        self.decisioni += 1
        base = self.seme * 7919 + self.decisioni
        migliore, vmax = None, None
        for a in [PASSA, *scelte]:
            risposte = [] if a is PASSA else [i for _, i in self._prova(p, a)[1]]
            valori = [self._valore_continuazione(p, a, k, base, risposte) for k in range(self.continuazioni)]
            valori = [v for v in valori if v is not None]
            if not valori:
                continue
            media = sum(valori) / len(valori)
            if vmax is None or media > vmax + EPSILON:
                migliore, vmax = a, media
        migliore = migliore or PASSA
        risposte = []
        if migliore is not PASSA:                          # le scelte dentro l'effetto con la valutazione rapida
            v, domande = self._prova(p, migliore)
            if v is not None and domande:
                risposte = self._migliora_scelte(p, migliore, v, domande)
        self._decide_copione(migliore, risposte, risposta)
        return migliore
