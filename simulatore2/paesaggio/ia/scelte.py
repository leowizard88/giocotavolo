"""Task 28: le scelte che un effetto chiede a chi lo controlla. `Copione` le registra e le ripete, così l'IA può provare
le alternative su un mondo copiato e poi fare davvero quella migliore; `predefinita` decide senza provare."""
from ..regole import campo

TEMI_DI_PERDITA = {"distruggi", "sacrifica", "scarta", "in_fondo", "osserva_in_fondo", "contratto"}
VITA_DI_SICUREZZA = 8


class Copione:
    """Le risposte da dare in ordine (indici) e le domande ricevute: [(numero di opzioni, indice scelto)]."""

    def __init__(self, risposte=(), sotto=None):
        self.risposte = list(risposte)
        self.domande = []
        self.sotto = sotto                 # il copione di ciò che si risolverà dopo questa risposta (6.6)

    def finito(self):
        return len(self.domande) >= len(self.risposte)

    def risponde(self, n, altrimenti):
        k = len(self.domande)
        i = self.risposte[k] if k < len(self.risposte) and self.risposte[k] < n else altrimenti()
        self.domande.append((n, i))
        return i

    def indici(self):
        return [i for _, i in self.domande]


def _valore(p, x):
    """Quanto vale per il suo controllore un oggetto in campo o una carta."""
    carta = getattr(x, "carta", x)
    if hasattr(x, "coperta_da"):
        return campo.attacco(x) + campo.vita_massima(x) - x.danno
    return getattr(carta, "costo_totale", 0) + (3 if getattr(carta, "tipo", "") == "Terreno" else 0)


def _colore(p, g, opzioni):
    """L'elemento che manca di più per giocare le carte in mano."""
    gio = p.giocatori[g]
    bisogno = {o: 0.0 for o in opzioni}
    for c in gio.mano:
        for e, n in c.costo.items():
            if e in bisogno:
                bisogno[e] += max(0, n - gio.mana.get(e, 0)) / (1 + c.costo_totale)
    return max(opzioni, key=lambda o: bisogno[o])


def predefinita(p, g, tema, opzioni, rng):
    """La scelta senza simulare: il colore che serve, il mio pezzo peggiore se si perde, il migliore altrimenti."""
    opzioni = list(opzioni)
    if len(opzioni) == 1:
        return opzioni[0]
    if tema == "copia":                                       # copiare un'abilità già pagata non costa niente
        return True
    if tema in ("colore", "elemento", "tipo_mana", "mana_pioggia"):
        return _colore(p, g, opzioni)
    if "vita" in [o for o in opzioni if isinstance(o, str)] and p.giocatori[g].vita > VITA_DI_SICUREZZA:
        return "vita"
    oggetti = [o for o in opzioni if hasattr(o, "carta") or hasattr(o, "costo_totale")]
    if len(oggetti) == len(opzioni):
        perdita = tema in TEMI_DI_PERDITA
        suoi = [o for o in oggetti if getattr(o, "controllore", g) != g]
        if perdita and suoi:
            return max(suoi, key=lambda o: _valore(p, o))
        return (min if perdita else max)(oggetti, key=lambda o: _valore(p, o))
    return rng.choice(opzioni)


def lane_predefinita(p, g, legali):
    """La lane con meno creature mie; a parità quella con più attacco avversario di fronte."""
    def chiave(i):
        mie = sum(1 for c in p.giocatori[g].lane[i].creature if c.coperta_da is None)
        sue = sum(campo.attacco(c) for c in p.giocatori[1 - g].lane[i].creature if c.coperta_da is None)
        return (mie, -sue, i)
    return min(legali, key=chiave)


def paga_predefinito(p, g, o):
    """Si paga un mantenimento o un "puoi pagare", salvo quando la vita è agli sgoccioli."""
    return p.giocatori[g].vita > 3


def scarti(p, g, mano, n):
    """Gli indici da scartare: prima i Terreni di troppo, poi le carte più care rispetto al mana prodotto."""
    gio = p.giocatori[g]
    vuote = sum(1 for ln in gio.lane if ln.terreno is None)
    produce = sum(sum(ln.terreno.carta.produzione.values()) for ln in gio.lane if ln.terreno is not None)
    terreni = [i for i, c in enumerate(mano) if c.tipo == "Terreno"]
    di_troppo = set(terreni[vuote:])

    def chiave(i):
        c = mano[i]
        if c.tipo == "Terreno":
            return (0, 0) if i in di_troppo else (3, 0)
        return (1, -c.costo_totale) if c.costo_totale > produce else (2, -c.costo_totale)
    return sorted(range(len(mano)), key=chiave)[:n]
