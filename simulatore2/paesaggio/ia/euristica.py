"""Task 19: la politica economica dei playout: nessuna copia dello stato per decidere, solo regole semplici.
Prima il Terreno, poi carte a caso, attacca con le creature che non rischiano uno scambio perso."""
from ..azioni import PASSA, Azione
from ..esperimenti.partita import IACasuale
from ..regole import campo
from ..regole.combattimento import DichiarazioneAttacco, difensori_possibili
from .rapida import difesa_euristica


class IAEuristica(IACasuale):
    def __init__(self, seme, g):
        super().__init__(seme, g, p_passa=0.1)

    def agisce(self, p, g, legali, risposta=False):
        if risposta:
            return PASSA
        if p.fase == "combattimento":
            return self._attacco(p, g, legali)
        terreni = [a for a in legali if a.tipo == "terreno"]
        if terreni:
            return self.rng.choice(terreni)
        return self.sceglie([a for a in legali if a.tipo != "ciclo"])

    def _attacco(self, p, g, legali):
        scelti = {}
        for a in legali:
            if a.tipo != "attacco" or len(a.dati) != 1:
                continue
            uid, lane, bers = a.dati[0]
            cr = p.trova(uid)
            if uid in scelti or cr is None:
                continue
            rischio = False
            for c in difensori_possibili(p, DichiarazioneAttacco(uid, lane, bers)):
                if campo.attacco(c) >= campo.vita_massima(cr) - cr.danno \
                        and campo.attacco(cr) < campo.vita_massima(c) - c.danno:
                    rischio = True
            if rischio and "Furiosa" not in cr.stati:
                continue
            scelti[uid] = a.dati[0]
        if not scelti:
            return PASSA
        return Azione("attacco", dati=tuple(scelti.values()))

    def difende(self, p, attacchi):
        return difesa_euristica(p, attacchi)
