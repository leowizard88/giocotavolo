"""Task 28: le scelte che un effetto chiede a chi lo controlla. `Copione` le registra e le ripete, così l'IA può provare
le alternative su un mondo copiato e poi fare davvero quella migliore; `predefinita` decide senza provare."""
from itertools import combinations

from ..regole import campo, keyword
from ..regole.combattimento import DichiarazioneAttacco, difensori_possibili
from ..regole.mana import _piano, puo_pagare
from ..stato import CreaturaInCampo

TEMI_DI_PERDITA = {"distruggi", "sacrifica", "scarta", "in_fondo", "osserva_in_fondo", "contratto"}
VITA_DI_SICUREZZA = 8
COSTO_DA_SALVARE = 3         # Jorren di Mira ne costa 2
MANO_CONSIDERATA = 8          # oltre queste carte i gruppi da provare diventano troppi
CREATURE_DA_DIVIDERE = 10     # oltre queste creature le divisioni in due gruppi diventano troppe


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
    """L'elemento con cui si gioca più mana di carte in mano questo turno; poi quello che manca di più alla mano; poi
    quello più chiesto dalle proprie carte in campo, nel mazzo e nel cimitero (di che cosa è fatto il proprio mazzo si
    sa, l'ordine no)."""
    gio = p.giocatori[g]
    i = p.effetti.get("lane_che_produce")
    arriva = 1 if i is None else max(1, gio.lane[i].terreno.carta.produzione.get("Generico", 0))
    bisogno, mie = {o: 0.0 for o in opzioni}, {o: 0 for o in opzioni}
    for c in gio.mano:
        for e, n in c.costo.items():
            if e in bisogno:
                bisogno[e] += max(0, n - gio.mana.get(e, 0)) / (1 + c.costo_totale)
    for c in [x.carta for ln in gio.lane for x in ln.creature + ln.strutture] + gio.mano + gio.mazzo + gio.cimitero:
        for e, n in c.costo.items():
            if e in mie:
                mie[e] += n
    return max(opzioni, key=lambda o: (_giocabile(gio, {**gio.mana, o: gio.mana.get(o, 0) + arriva}), bisogno[o], mie[o]))


def _giocabile(gio, mana):
    """Il costo totale più alto di un gruppo di carte in mano che quel mana paga insieme."""
    costi = sorted((c.costo for c in gio.mano if c.costo), key=lambda c: -sum(c.values()))[:MANO_CONSIDERATA]
    tanto, meglio = sum(mana.values()), 0
    for n in range(1, len(costi) + 1):
        for gruppo in combinations(costi, n):
            somma = {}
            for c in gruppo:
                for e, k in c.items():
                    somma[e] = somma.get(e, 0) + k
            tot = sum(somma.values())
            if meglio < tot <= tanto and _piano(mana, somma, 0) is not None:
                meglio = tot
    return meglio


def _produce(gio):
    return sum(sum(ln.terreno.carta.produzione.values()) for ln in gio.lane if ln.terreno is not None)


def _in_fondo(p, g, carte):
    """La prima carta guardata che è meglio mettere in fondo al mazzo: un Terreno quando quelli in campo e in mano bastano,
    oppure una carta che non si potrà pagare per un pezzo finché mancano Terreni. None se vanno tutte bene."""
    gio = p.giocatori[g]
    terreni = sum(1 for ln in gio.lane if ln.terreno is not None) + sum(1 for c in gio.mano if c.tipo == "Terreno")
    for c in carte:
        if c.tipo == "Terreno" and terreni >= len(gio.lane) or c.tipo != "Terreno" and terreni < len(gio.lane) \
                and c.costo_totale > _produce(gio) + 3:
            return c
    return None


def mancano_ingranaggi(p, g):
    """Se con quelli che ha adesso non pagherà tutti i mantenimenti in ingranaggi del prossimo turno (7.19)."""
    serve = sum(keyword.costo_mantenimento(p, o).get("ingranaggi", 0) for o in keyword.oggetti_con_mantenimento(p, g, "normale"))
    return serve > p.giocatori[g].ingranaggi


def _scarto_per_ingranaggi(p, g, mano):
    """Un Terreno di troppo si scarta sempre volentieri; un'altra carta solo se gli ingranaggi servono al mantenimento."""
    c = mano[scarti(p, g, mano, 1)[0]]
    di_troppo = c.tipo == "Terreno" and all(ln.terreno is not None for ln in p.giocatori[g].lane)
    return c if di_troppo or mancano_ingranaggi(p, g) else None


def _primo_gruppo(p, creature):
    """Il primo dei due gruppi che valgono il più possibile uguale: l'avversario prenderà il più caro."""
    creature = sorted(creature, key=lambda c: (-_valore(p, c), c.uid))
    vale = [_valore(p, c) for c in creature]
    if len(creature) > CREATURE_DA_DIVIDERE:               # una alla volta nel gruppo più leggero
        gruppi, somme = ([], []), [0, 0]
        for c, v in zip(creature, vale):
            i = int(somme[1] < somme[0])
            gruppi[i].append(c)
            somme[i] += v
        return gruppi[0]
    tutto = sum(vale)
    meglio = min(range(1 << max(0, len(creature) - 1)),
                 key=lambda m: abs(tutto - 2 * sum(v for i, v in enumerate(vale) if m >> i & 1)), default=0)
    return [c for i, c in enumerate(creature) if meglio >> i & 1]


def _chi_colpire(p, g, opzioni, uno):
    """Dove mettere il prossimo punto di danno: chi si può finire e vale di più; altrimenti il giocatore avversario."""
    gia = p.effetti.get("gia_dati", {})

    def resta(c):
        return campo.vita_massima(c) - c.danno - gia.get(c.uid, 0)
    creature = [c for c in opzioni if not isinstance(c, tuple) and c.controllore != g and resta(c) > 0
                and not keyword.ha_keyword(c, "Resiliente")]
    vicine = [c for c in creature if resta(c) <= (1 if uno else 3)]
    giocatori = [x for x in opzioni if isinstance(x, tuple) and x[1] != g]
    if vicine:
        return max(vicine, key=lambda c: (gia.get(c.uid, 0), _valore(p, c) / resta(c)))
    if giocatori:
        return giocatori[0]
    if creature:
        return max(creature, key=lambda c: (gia.get(c.uid, 0), _valore(p, c)))
    return min(opzioni, key=lambda c: (getattr(c, "controllore", g) == g, 0 if isinstance(c, tuple) else _valore(p, c)))


def _per_tema(p, g, tema, opzioni):
    """Le scelte che hanno un criterio proprio. Restituisce (True, scelta), oppure (False, None)."""
    if tema in ("danno_nemico", "danno_sparso"):
        return True, _chi_colpire(p, g, opzioni, tema == "danno_nemico")
    if tema == "colpi_sparsi":
        gia = p.effetti.get("gia_dati", {})
        return True, min(opzioni, key=lambda s: (s.controllore == g, n if (n := campo.colpi_necessari(s, p) - s.colpi - gia.get(s.uid, 0)) > 0 else 99,
                                                 -_valore(p, s)))
    if tema == "sospende_la_sua":
        return True, min(opzioni, key=lambda c: (c.coperta_da is None, _valore(p, c)))
    if tema == "ostruisci":
        return True, max(opzioni, key=lambda c: _valore(p, c))
    if tema == "vita_per_vegetale":
        return True, p.giocatori[g].vita > 15
    if tema == "osserva_in_fondo":
        return True, _in_fondo(p, g, [o for o in opzioni if o is not None])
    if tema == "scarta" and all(getattr(o, "tipo", None) for o in opzioni):
        return True, opzioni[scarti(p, g, opzioni, 1)[0]]
    if tema == "babbo_natale":
        return True, _scarto_per_ingranaggi(p, g, [o for o in opzioni if o is not None])
    if tema == "jorren":                                      # salva solo una carta che vale più di Jorren
        cr = p.trova(p.effetti.get("jorren_salva"))
        return True, opzioni[1] if cr is not None and cr.carta.costo_totale >= COSTO_DA_SALVARE else None
    if tema == "zorakren":
        return True, max((o for o in opzioni if o is not None), key=lambda c: _valore(p, c))
    if tema == "vegetali":
        return True, max(opzioni)
    if tema == "griglia_dividi":
        resto = opzioni[1:]
        return True, next((c for c in _primo_gruppo(p, campo.creature_scoperte(p, g)) if any(c is x for x in resto)), None)
    if tema == "griglia_scegli":
        return True, max(opzioni, key=lambda gruppo: sum(_valore(p, c) for c in gruppo))
    return False, None


def predefinita(p, g, tema, opzioni, rng):
    """La scelta senza simulare: il colore che serve, il mio pezzo peggiore se si perde, il migliore altrimenti."""
    opzioni = list(opzioni)
    if len(opzioni) == 1:
        return opzioni[0]
    if tema in ("copia", "ricordo", "vaso"):                                       # copiare un'abilità già pagata non costa niente
        return True
    decisa, scelta = _per_tema(p, g, tema, opzioni)
    if decisa:
        return scelta
    if tema in ("produce", "colore", "tipo_mana", "mana_pioggia"):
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


def _attacco_da_annullare(p, g, cr):
    """Regola 7.40: 2 mana avanzati, che brucerebbero comunque (3.6), per annullare un attacco. Si pagano, salvo se
    l'attacco non fa danno, se una propria creatura può fermarla e vincere lo scambio, o se servono per una rapida che vale
    di più."""
    forza, vita = campo.attacco(cr), campo.vita_massima(cr) - cr.danno
    if forza <= 0:
        return False
    lane = dict(p.attacchi_in_corso).get(cr.uid, cr.lane)
    if any(campo.attacco(c) >= vita and campo.vita_massima(c) - c.danno > forza
           for c in difensori_possibili(p, DichiarazioneAttacco(cr.uid, lane))):
        return False
    gio, resta = p.giocatori[g], sum(p.giocatori[g].mana.values()) - 2
    return not any(c.tipo == "Magia rapida" and puo_pagare(p, g, c.costo) and c.costo_totale > max(resta, forza)
                   for c in gio.mano)


def paga_predefinito(p, g, o):
    """Si paga un mantenimento o un "puoi pagare", salvo quando la vita è agli sgoccioli. Un costo che non chiede vita si
    paga comunque se tiene in campo una propria carta."""
    if isinstance(o, CreaturaInCampo) and o.controllore != g:
        return _attacco_da_annullare(p, g, o)
    if getattr(o, "dati", {}).get("mantenimento") and p.fase.startswith("mantenimenti") \
            and "vita" not in keyword.costo_mantenimento(p, o):
        return True
    if (getattr(o, "dati", {}).get("mantenimento") or {}).get("meglio_non_pagare"):     # lo dice la carta: perderla conviene
        return False
    return p.giocatori[g].vita > 3


def scarti(p, g, mano, n):
    """Gli indici da scartare: prima i Terreni di troppo, poi le carte più care rispetto al mana prodotto."""
    gio = p.giocatori[g]
    vuote = sum(1 for ln in gio.lane if ln.terreno is None)
    produce = _produce(gio)
    terreni = [i for i, c in enumerate(mano) if c.tipo == "Terreno"]
    di_troppo = set(terreni[vuote:])

    def chiave(i):
        c = mano[i]
        if c.tipo == "Terreno":
            return (0, 0) if i in di_troppo else (3, 0)
        return (1, -c.costo_totale) if c.costo_totale > produce else (2, -c.costo_totale)
    return sorted(range(len(mano)), key=chiave)[:n]
