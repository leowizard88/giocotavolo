"""L'impronta di una partita: ciò che conta per dire se due sviluppi portano allo stesso punto. Serve a non chiedere scelte
che non cambiano niente (2.3, 5.10) e a non fermare il gioco per un Innesco senza effetto (6.6)."""


def _dati(x):
    """I dati interni di un oggetto, senza oggetti in campo (che hanno già la loro riga) e senza numeri di serie."""
    if isinstance(x, dict):
        return tuple(sorted(((repr(k), _dati(v)) for k, v in x.items() if v not in (0, None, False) and v != set()
                             and v != {} and v != []), key=repr))
    if isinstance(x, (list, tuple)):
        return tuple(_dati(v) for v in x)
    if isinstance(x, (set, frozenset)):
        return tuple(sorted((_dati(v) for v in x), key=repr))
    if hasattr(x, "carta"):
        return x.carta.nome
    if hasattr(x, "costo_totale"):
        return x.nome
    return x if isinstance(x, (int, str, bool, float)) or x is None else type(x).__name__


def _creatura(c, p):
    s = p.trova(c.coperta_da) if c.coperta_da is not None else None
    return (c.carta.nome, c.controllore, c.danno, _dati(c.counter), s.carta.nome if s is not None else None,
            c.mal_evocazione, _dati(c.stati), _dati(c.keyword), c.attacco_perm, c.vita_perm, c.attacco_temp, c.vita_temp,
            c.token, _dati(c.dati))


def _oggetto(o):
    if o is None:
        return None
    return (o.carta.nome, o.controllore, getattr(o, "coperta", None), getattr(o, "colpi", 0), getattr(o, "colpi_extra", 0),
            _dati(o.counter), _dati(o.capacita), _dati(o.dati))


def impronta(p):
    """Tutto ciò che distingue due partite, senza l'ordine dei cimiteri e delle creature in una lane."""
    righe = []
    for g in p.giocatori:
        lane = [(_oggetto(ln.terreno), sorted((_oggetto(s) for s in ln.strutture), key=repr),
                 sorted((_creatura(c, p) for c in ln.creature), key=repr), sorted((_oggetto(t) for t in ln.trappole), key=repr),
                 sorted((_oggetto(t) for t in ln.incantesimi), key=repr), _dati(ln.fede), _dati(ln.counter), ln.protetta)
                for ln in g.lane]
        righe.append((g.vita, sorted(c.nome for c in g.mano), [c.nome for c in g.mazzo], sorted(c.nome for c in g.cimitero),
                      sorted(c.nome for c in g.esilio), sorted((_oggetto(o) for o in g.reliquiario), key=repr), g.vegetali,
                      g.ingranaggi, g.conoscenza, g.espansioni, g.rinvigorisci, g.germoglia, _dati(g.mana),
                      g.spostamento_usato, g.terreno_giocato, lane))
    esito = None if p.esito is None else (p.esito.vincitore, p.esito.motivo)
    return repr((righe, _dati(p.effetti), _dati(p.limiti_attacco), [v.annullata for v in p.pila], esito))
