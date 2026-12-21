"""Task 22: varianti di regola per i confronti A/B, come gestori di contesto (valgono dentro il `with`).
Stanno in carte/ perché nominano carte."""
import contextlib
from itertools import combinations

from . import registro as registro_carte
from ..regole import abilita, campo, keyword
from ..eventi import Evento, emetti


def _forma_comitato_ovunque(p, cr, scelte):
    """Regola 7.2 com'era: il Comitato prende anche creature avversarie, spostandole scoperte nel Terreno del Re."""
    g = cr.controllore
    scelte = list(scelte)
    if len(scelte) != 3 or len({c.uid for c in scelte}) != 3:
        return False
    if any(c is cr or c.coperta_da is not None or p.trova(c.uid) is not c for c in scelte):
        return False
    if not set.intersection(*(set(c.carta.sottotipi) for c in scelte)):
        return False
    for c in scelte:
        if c.controllore != g:
            if not campo.cambia_controllo(p, c, g, lane=cr.lane):
                return False
        elif c.lane != cr.lane:
            p.giocatori[g].lane[c.lane].creature.remove(c)
            p.giocatori[g].lane[cr.lane].creature.append(c)
            c.lane = cr.lane
    cr.dati["comitato"] = [c.uid for c in scelte]
    emetti(p, Evento("comitato_formato", {"creatura": cr}))
    return True


@contextlib.contextmanager
def comitato_prima():
    """Il Comitato di Re omino com'era prima della modifica: le tre creature possono essere anche dell'avversario."""
    effetti = registro_carte._EFFETTI["Re omino"]
    originale_entra, originale_forma = effetti.entra, keyword.forma_comitato

    def entra(p, re):
        g = re.controllore
        for male in [c for c in p.creature(g) if c.carta.nome == "Omino del male"]:
            keyword.manda_al_cimitero(p, male)
        candidate = [c for c in p.creature() if c is not re and c.coperta_da is None]
        gruppi = [t for t in combinations(sorted(candidate, key=lambda c: c.uid), 3)
                  if set.intersection(*(set(c.carta.sottotipi) for c in t))]
        if gruppi:
            keyword.forma_comitato(p, re, abilita.scegli(p, g, "comitato", gruppi))
    effetti.entra, keyword.forma_comitato = entra, _forma_comitato_ovunque
    try:
        yield
    finally:
        effetti.entra, keyword.forma_comitato = originale_entra, originale_forma
