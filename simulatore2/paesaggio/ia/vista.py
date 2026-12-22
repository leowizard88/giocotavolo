"""Task 18: ciò che un giocatore può vedere della partita. Niente mano né mazzo avversari, niente identità delle
carte coperte (Magie trappola e creature coperte avversarie): solo quanti sono."""
from dataclasses import dataclass, field

from ..regole import campo, keyword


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


@dataclass(frozen=True)
class VistaStruttura:
    uid: int
    nome: str
    colpi_rimasti: int
    coperte: int
    capienza: int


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
    elementi_mano: tuple = ()               # solo per chi guarda: gli elementi che le carte in mano richiedono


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
    nomi = set(cr.carta.keyword_stampate) | set(cr.keyword) | set(cr.dati.get("keyword_aura", ())) \
        | set(cr.dati.get("keyword_turno", ()))
    return tuple(sorted(nomi))


def _non_mantenibili(p, gio):
    """Le creature il cui mantenimento in ingranaggi non si potrà pagare, con quelli che ci sono adesso. Gli ingranaggi e i
    mantenimenti li vedono tutti; il mana invece torna a ogni turno, quindi non si conta."""
    restano, fuori = gio.ingranaggi, set()
    for cr in p.creature(gio.idx):
        m = cr.dati.get("mantenimento")
        n = 0 if not m or m.get("costo_fn") or cr.coperta_da is not None else m["costo"].get("ingranaggi", 0)
        if n > restano:
            fuori.add(cr.uid)
        else:
            restano -= n
    return fuori


def _creatura(p, cr, mantenibile=True):
    pronta = (cr.coperta_da is None and not cr.mal_evocazione and "Pacifizzata" not in cr.stati
              and "Sospesa" not in cr.stati and "Imprigionata" not in cr.stati)
    return VistaCreatura(cr.uid, cr.carta.nome, campo.attacco(cr), max(0, campo.vita_massima(cr) - cr.danno),
                         campo.vita_massima(cr), _keyword(cr), tuple(sorted(cr.stati)), pronta,
                         cr.coperta_da is not None, mantenibile)


def _lane(p, ln, mia, non_mantenibili=frozenset()):
    creature = tuple(_creatura(p, c, c.uid not in non_mantenibili) for c in ln.creature if mia or c.coperta_da is None)
    return VistaLane(
        terreno=ln.terreno.carta.nome if ln.terreno is not None else None,
        produzione=tuple(sorted(ln.terreno.carta.produzione.items())) if ln.terreno is not None else (),
        a_scelta=ln.terreno is not None and ln.terreno.carta.elemento_a_scelta,
        strutture=tuple(VistaStruttura(s.uid, s.carta.nome, max(0, campo.colpi_necessari(s, p) - s.colpi),
                                       len(s.coperte), s.capienza) for s in ln.strutture),
        creature=creature,
        creature_coperte=0 if mia else sum(1 for c in ln.creature if c.coperta_da is not None),
        trappole_coperte=sum(1 for t in ln.trappole if t.coperta),
        trappole_scoperte=tuple(t.carta.nome for t in ln.trappole if not t.coperta),
        incantesimi=tuple(i.carta.nome for i in ln.incantesimi))


def _giocatore(p, gio, mia):
    fuori = _non_mantenibili(p, gio)
    return VistaGiocatore(
        idx=gio.idx, vita=gio.vita, carte_in_mano=len(gio.mano), carte_nel_mazzo=len(gio.mazzo),
        cimitero=tuple(c.nome for c in gio.cimitero), esilio=tuple(c.nome for c in gio.esilio),
        mana=tuple(sorted((k, v) for k, v in gio.mana.items() if v)),
        vegetali=gio.vegetali, ingranaggi=gio.ingranaggi, conoscenza=gio.conoscenza,
        lane=tuple(_lane(p, ln, mia, fuori) for ln in gio.lane),
        reliquiario=tuple(o.carta.nome for o in gio.reliquiario),
        mano=tuple(c.nome for c in gio.mano) if mia else (),
        elementi_mano=tuple(sorted({e for c in gio.mano if c.tipo != "Terreno" for e in c.identita})) if mia else ())


def vista_di(p, g):
    """Punto di vista del giocatore g. L'ordine del proprio mazzo non si vede (non è nella vista)."""
    return Vista(g=g, turno=p.turno, fase=p.fase, giocatore_di_turno=p.giocatore_di_turno,
                 io=_giocatore(p, p.giocatori[g], True), avv=_giocatore(p, p.giocatori[1 - g], False),
                 pila=len(p.pila),
                 esito=None if p.esito is None else (p.esito.vincitore, p.esito.motivo))
