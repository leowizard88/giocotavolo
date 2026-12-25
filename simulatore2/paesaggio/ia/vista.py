"""Task 18: ciò che un giocatore può vedere della partita. Niente mano né mazzo avversari, niente identità delle
carte coperte (Magie trappola e creature coperte avversarie): solo quanti sono."""
from dataclasses import dataclass, field

from ..carte.registro import effetti_di, ricalcola_continui
from ..regole import campo, keyword

PRIMA_DEL_COMBATTIMENTO = ("pesca", "inizio", "mantenimenti_speciali", "produzioni", "mantenimenti_normali", "principale",
                           "combattimento")


@dataclass(frozen=True)
class VistaCreatura:
    uid: int
    nome: str
    attacco: int
    vita: int            # vita rimasta (massima meno il danno)
    vita_massima: int
    keyword: tuple
    stati: tuple
    pronta: bool         # può attaccare (senza mal d'evocazione, non Sospesa, Imprigionata o Pacifizzata)
    coperta: bool
    mantenibile: bool = True   # False se gli ingranaggi non basteranno per il suo prossimo mantenimento (7.19)
    di_turno: tuple = ()       # le keyword che ha solo fino alla fine del turno
    scudi: int = 0
    promessa: float = 0.0      # quanto vale restare coperta dove sta (premi e servizi della Struttura)
    attacca: bool = False      # può ancora attaccare in questo turno, o sta attaccando


@dataclass(frozen=True)
class VistaStruttura:
    uid: int
    nome: str
    colpi_rimasti: int
    coperte: int
    capienza: int
    mantenibile: bool = True


@dataclass(frozen=True)
class VistaLane:
    terreno: object                         # nome o None
    produzione: tuple = ()                  # coppie (elemento, quantità) stampate sul Terreno
    a_scelta: bool = False                  # il mana del Terreno è di un elemento scelto ogni volta (4.3)
    strutture: tuple = ()
    creature: tuple = ()
    creature_coperte: int = 0               # solo per l'avversario: quante, non quali
    trappole_coperte: int = 0
    trappole_scoperte: tuple = ()
    incantesimi: tuple = ()
    protetta: bool = False                  # non si può attaccare nel prossimo turno avversario (o in quello in corso)


@dataclass(frozen=True)
class VistaGiocatore:
    idx: int
    vita: int
    carte_in_mano: int
    carte_nel_mazzo: int
    cimitero: tuple
    esilio: tuple
    mana: tuple                             # coppie (elemento, quantità), ordinate
    vegetali: int
    ingranaggi: int
    conoscenza: int
    lane: tuple
    reliquiario: tuple
    mano: tuple = ()                        # solo per chi guarda: i nomi delle proprie carte in mano
    futuro: float = 0.0
    elementi_mazzo: tuple = ()              # solo per chi guarda: gli elementi di tutte le proprie carte, ovunque siano


@dataclass(frozen=True)
class Vista:
    g: int
    turno: int
    fase: str
    giocatore_di_turno: int
    io: VistaGiocatore
    avv: VistaGiocatore
    pila: int = 0
    esito: object = None                    # None, oppure (vincitore, motivo)


def _keyword(cr):
    return tuple(sorted(set(cr.carta.keyword_stampate) | set(cr.keyword) | set(cr.dati.get("keyword_aura", ()))))


def _non_mantenibili(p, gio, mia):
    """Le carte il cui mantenimento in ingranaggi non si potrà pagare, con quelli che ci sono adesso, nell'ordine in cui si
    pagano. Gli ingranaggi e i mantenimenti li vedono tutti (una creatura coperta solo il suo controllore); il mana invece
    torna a ogni turno, quindi non si conta."""
    restano, fuori = gio.ingranaggi, set()
    for o in keyword.oggetti_con_mantenimento(p, gio.idx, "normale"):
        if not mia and getattr(o, "coperta_da", None) is not None:
            continue
        n = keyword.costo_mantenimento(p, o).get("ingranaggi", 0)
        if n > restano:
            fuori.add(o.uid)
        else:
            restano -= n
    return fuori


def _stadio_che_arriva(p):
    """Regola 7.8: la Fede sale a fine turno, quindi una lane non ancora Devota si guarda anche com'è allo stadio dopo:
    {uid: (attacco, vita massima, keyword)}. Si calcola sul posto e poi si rimette tutto com'era."""
    lane = [ln for gio in p.giocatori for ln in gio.lane if isinstance(ln.fede, dict) and ln.fede["stadio"] < 3]
    if not lane:
        return {}
    for ln in lane:
        ln.fede["stadio"] += 1
    ricalcola_continui(p)
    dopo = {c.uid: (campo.attacco(c), campo.vita_massima(c), _keyword(c)) for ln in lane for c in ln.creature}
    for ln in lane:
        ln.fede["stadio"] -= 1
    ricalcola_continui(p)
    return dopo


def _attacca(p, cr, pronta):
    """Se la creatura può ancora attaccare in questo turno, oppure il suo attacco è in corso."""
    if not pronta or p.giocatore_di_turno != cr.controllore:
        return False
    if (p.turno, "combattimento") in p.usi_turno:
        return cr.uid in dict(p.attacchi_in_corso)
    return p.fase in PRIMA_DEL_COMBATTIMENTO


PESO_STADIO_CHE_ARRIVA = 0.75


def _creatura(p, cr, mantenibile=True, dopo=None):
    pronta = (cr.coperta_da is None and not cr.mal_evocazione and "Pacifizzata" not in cr.stati
              and "Sospesa" not in cr.stati and "Imprigionata" not in cr.stati
              and not keyword.ha_keyword(cr, "Solo difendere")
              and not (keyword.ha_keyword(cr, "Liminale") and campo.vita_massima(cr) - cr.danno <= 0))
    forza, vita, nomi = campo.attacco(cr), campo.vita_massima(cr), _keyword(cr)
    if dopo is not None:
        w = PESO_STADIO_CHE_ARRIVA
        forza, vita, nomi = (1 - w) * forza + w * dopo[0], (1 - w) * vita + w * dopo[1], dopo[2]
    return VistaCreatura(cr.uid, cr.carta.nome, forza, max(0, vita - cr.danno), vita, nomi, tuple(sorted(cr.stati)), pronta,
                         cr.coperta_da is not None, mantenibile,
                         tuple(sorted(set(cr.dati.get("keyword_turno", ())) - set(nomi))),
                         cr.counter.get("Scudo", 0), _promessa(p, cr), _attacca(p, cr, pronta))


def _promessa(p, cr):
    s = p.trova(cr.coperta_da) if cr.coperta_da is not None else None
    if s is None or s.controllore != cr.controllore:
        return 0.0
    f = effetti_di(s.carta.nome, p.carte).promessa
    if f is not None:
        return f(p, s, cr) - 0.25 * campo.attacco(cr)
    return 1.3 if s.dati.get("studia") and cr.dati.get("turni_coperta", 0) < 2 else 0.0


def _futuro(p, g):
    """Ciò che è già pagato e arriverà: carte Temporalizzate, permessi, stati della partita."""
    s, e, gio = 0.0, p.effetti, p.giocatori[g]
    for h, nome, _ in e.get("temporalizzate", ()):
        if h == g:
            s += 0.8 + 0.45 * p.carte[nome].costo_totale
    if g in e.get("radiazioni", ()):
        s -= 6.0
    if g in e.get("fuga", {}):
        minaccia = sum(campo.attacco(c) for c in p.creature(1 - g) if c.coperta_da is None)
        s += 9.0 if minaccia >= gio.vita else -4.0
    s += 1.1 * e.get("nascere", {}).get(g, 0)
    for ln in gio.lane:
        f = effetti_di(ln.terreno.carta.nome, p.carte).promessa if ln.terreno is not None else None
        if f is not None:
            s += f(p, ln.terreno, None)
    for ln in gio.lane:                                    # Incantesimi che continueranno a farsi sentire su questa lane
        for o in ln.incantesimi:
            f = effetti_di(o.carta.nome, p.carte).promessa
            if f is not None:
                s += f(p, o, [c for c in ln.creature if c.coperta_da is None])
    costi = sorted((x[0].costo_totale for x in e.get("gratis_da_esilio", {}).get(g, ()) if len(x) > 2 and x[1] == p.turno
                    and x[0].tipo not in ("Terreno", "Magia trappola", "Incantesimo")), reverse=True)
    s += sum(0.9 + 0.7 * n for n in costi[:gio.mana.get("Mente", 0)])
    n = e.get("nucleare")
    if n is not None and n["fino"] > p.turno or any(o.carta.nome == "Testata nucleare" and not o.dati.get("esplosa")
                                                    for h in p.giocatori for o in h.reliquiario):
        s -= 0.3 * sum(campo.attacco(c) + campo.vita_massima(c) for c in p.creature(g)) + (9.0 if gio.vita <= 5 else 1.5)
    return s


def _protetta(p, g, ln):
    return ln.protetta == p.turno + int(p.giocatore_di_turno == g)


def _lane(p, g, ln, mia, non_mantenibili=frozenset(), dopo=None):
    creature = tuple(_creatura(p, c, c.uid not in non_mantenibili, (dopo or {}).get(c.uid))
                     for c in ln.creature if mia or c.coperta_da is None)
    return VistaLane(
        terreno=ln.terreno.carta.nome if ln.terreno is not None else None,
        produzione=tuple(sorted(ln.terreno.carta.produzione.items())) if ln.terreno is not None else (),
        a_scelta=ln.terreno is not None and ln.terreno.carta.elemento_a_scelta,
        strutture=tuple(VistaStruttura(s.uid, s.carta.nome, max(0, campo.colpi_necessari(s, p) - s.colpi),
                                       len(s.coperte), s.capienza, s.uid not in non_mantenibili) for s in ln.strutture),
        creature=creature,
        creature_coperte=0 if mia else sum(1 for c in ln.creature if c.coperta_da is not None),
        trappole_coperte=sum(1 for t in ln.trappole if t.coperta),
        trappole_scoperte=tuple(t.carta.nome for t in ln.trappole if not t.coperta),
        incantesimi=tuple(i.carta.nome for i in ln.incantesimi), protetta=_protetta(p, g, ln))


def _giocatore(p, gio, mia, dopo):
    fuori = _non_mantenibili(p, gio, mia)
    return VistaGiocatore(
        idx=gio.idx, vita=gio.vita, carte_in_mano=len(gio.mano), carte_nel_mazzo=len(gio.mazzo),
        cimitero=tuple(c.nome for c in gio.cimitero), esilio=tuple(c.nome for c in gio.esilio),
        mana=tuple(sorted((k, v) for k, v in gio.mana.items() if v)),
        vegetali=gio.vegetali, ingranaggi=gio.ingranaggi, conoscenza=gio.conoscenza,
        lane=tuple(_lane(p, gio.idx, ln, mia, fuori, dopo) for ln in gio.lane),
        reliquiario=tuple(o.carta.nome for o in gio.reliquiario),
        mano=tuple(c.nome for c in gio.mano) if mia else (),
        futuro=_futuro(p, gio.idx), elementi_mazzo=_elementi(gio) if mia else ())


def _elementi(gio):
    """Di che cosa è fatto il proprio mazzo si sa: gli elementi di tutte le proprie carte, ovunque siano."""
    carte = [*gio.mano, *gio.mazzo, *gio.cimitero, *(o.carta for ln in gio.lane for o in (*ln.creature, *ln.strutture)),
             *(o.carta for o in gio.reliquiario)]
    return tuple(sorted({e for c in set(carte) if c.tipo != "Terreno" for e in c.identita}))


def vista_di(p, g):
    """Punto di vista del giocatore g. L'ordine del proprio mazzo non si vede (non è nella vista)."""
    dopo = _stadio_che_arriva(p)
    return Vista(g=g, turno=p.turno, fase=p.fase, giocatore_di_turno=p.giocatore_di_turno,
                 io=_giocatore(p, p.giocatori[g], True, dopo), avv=_giocatore(p, p.giocatori[1 - g], False, dopo),
                 pila=len(p.pila),
                 esito=None if p.esito is None else (p.esito.vincitore, p.esito.motivo))
