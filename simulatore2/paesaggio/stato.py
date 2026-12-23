"""Stato della partita. Le regole stanno in regole/, gli effetti delle carte in carte/."""
import copy
import random
import types
from dataclasses import dataclass, field

from .config import FormatoPartita
from .dati import CartaDef


_ATOMI = frozenset({type(None), int, float, bool, str, bytes, complex, type, range, types.FunctionType,
                    types.BuiltinFunctionType, CartaDef, FormatoPartita})     # le ultime due sono immutabili


_SEMPLICI = set()            # tipi già riconosciuti: il loro stato è tutto nel __dict__


def _semplice(t):
    ok = (t.__reduce_ex__ is object.__reduce_ex__ and t.__reduce__ is object.__reduce__
          and not issubclass(t, (list, dict, set, tuple, frozenset))
          and not any(hasattr(t, a) for a in ("__deepcopy__", "__slots__", "__setstate__", "__getnewargs__"))
          and getattr(t, "__getstate__", None) is object.__getstate__ and t.__new__ is object.__new__)
    if ok:
        _SEMPLICI.add(t)
    return ok


def copia_profonda(o, memo):
    """Come copy.deepcopy per gli oggetti dello stato, ma molto più veloce: conserva i riferimenti condivisi e i
    cicli. I tipi che non conosce passano a copy.deepcopy con lo stesso memo."""
    t = type(o)
    if t in _ATOMI:
        return o
    i = id(o)
    if i in memo:
        return memo[i]
    if t is list:
        c = memo[i] = []
        for x in o:
            c.append(x if type(x) in _ATOMI else copia_profonda(x, memo))
        return c
    if t is dict:
        c = memo[i] = {}
        for k, v in o.items():
            c[k if type(k) in _ATOMI else copia_profonda(k, memo)] = v if type(v) in _ATOMI else copia_profonda(v, memo)
        return c
    if t is tuple:
        nuovi = [copia_profonda(x, memo) for x in o]
        if i in memo:                                       # un ciclo passa da questa tupla
            return memo[i]
        c = memo[i] = o if all(a is b for a, b in zip(nuovi, o)) else tuple(nuovi)
        return c
    if t is set:
        c = memo[i] = {copia_profonda(x, memo) for x in o}
        return c
    if t is random.Random:
        c = memo[i] = random.Random()
        c.setstate(o.getstate())
        return c
    if t is types.MethodType:
        c = memo[i] = types.MethodType(o.__func__, copia_profonda(o.__self__, memo))
        return c
    if t in _SEMPLICI or _semplice(t):
        c = memo[i] = t.__new__(t)
        stato = c.__dict__
        for k, v in o.__dict__.items():
            stato[k] = v if type(v) in _ATOMI else copia_profonda(v, memo)
        return c
    return copy.deepcopy(o, memo)


# Gli agganci di chi guarda o decide: una copia "nuda" della partita non li ha, quindi non fa domande e non registra niente.
AGGANCI = ("osservatore", "verifica", "rispondi", "scegli", "scegli_lane", "sceglie_pagare", "sceglie_rivelare",
           "scegli_scarti", "ordina_inneschi", "ordina_scambi", "scegli_pagamento", "prima_di_pagare")


CAPACITA_BASE = {"vegetali": 5, "ingranaggi": 5}          # 3.10 e 3.11


@dataclass
class CartaInCampo:
    """Terreni, Magie trappola, Incantesimi, reliquie, oggetti, token oggetto."""
    carta: object
    uid: int
    proprietario: int
    controllore: int
    counter: dict = field(default_factory=dict)
    coperta: bool = True          # trappola non rivelata
    capacita: dict = field(default_factory=dict)
    dati: dict = field(default_factory=dict)


@dataclass
class StrutturaInCampo:
    carta: object
    uid: int
    proprietario: int
    controllore: int
    lane: int
    colpi: int = 0
    colpi_extra: int = 0          # 4.9: Germoglia (+), Landa Laida (-)
    capienza: int = 1             # 4.11
    coperte: list = field(default_factory=list)
    counter: dict = field(default_factory=dict)
    capacita: dict = field(default_factory=dict)
    dati: dict = field(default_factory=dict)


@dataclass
class CreaturaInCampo:
    carta: object
    uid: int
    proprietario: int
    controllore: int
    lane: int
    danno: int = 0
    counter: dict = field(default_factory=dict)
    coperta_da: object = None
    mal_evocazione: bool = True
    stati: set = field(default_factory=set)
    keyword: set = field(default_factory=set)
    ha_difeso: bool = False
    attacco_perm: int = 0
    vita_perm: int = 0
    attacco_temp: int = 0
    vita_temp: int = 0
    capacita: dict = field(default_factory=dict)
    dati: dict = field(default_factory=dict)
    token: bool = False


@dataclass
class Lane:
    terreno: object = None
    strutture: list = field(default_factory=list)
    creature: list = field(default_factory=list)
    trappole: list = field(default_factory=list)
    incantesimi: list = field(default_factory=list)
    fede: object = None
    counter: dict = field(default_factory=dict)
    protetta: int = -1            # il turno in cui questa lane non può essere attaccata; non dipende dal Terreno
    in_rimozione: bool = False    # 4.5 in corso: le creature aspettano di essere spostate


@dataclass
class Giocatore:
    idx: int
    vita: int
    mano: list = field(default_factory=list)
    mazzo: list = field(default_factory=list)
    cimitero: list = field(default_factory=list)
    esilio: list = field(default_factory=list)
    lane: list = field(default_factory=lambda: [Lane(), Lane(), Lane()])
    reliquiario: list = field(default_factory=list)
    vegetali: int = 0
    ingranaggi: int = 0
    conoscenza: int = 0
    espansioni: int = 0
    rinvigorisci: int = 0
    germoglia: int = 0
    mana: dict = field(default_factory=dict)
    spostamento_usato: bool = False
    terreno_giocato: bool = False
    sconti: dict = field(default_factory=dict)   # Bisturi di mana: {nome: copie in mano che costano 1 generico in meno}
    pescate_turno: tuple = (-1, 0)     # 6.4: (turno, carte pescate in quel turno)


@dataclass
class Partita:
    formato: object
    carte: dict
    giocatori: tuple
    rng: random.Random
    seme: int = 0
    turno: int = 0
    giocatore_di_turno: int = 0
    primo: int = 0
    fase: str = "preparazione"
    pila: list = field(default_factory=list)
    registro: list = field(default_factory=list)
    prossimo_uid: int = 1
    eventi_turno: int = 0
    esito: object = None
    inneschi_extra: list = field(default_factory=list)
    ordina_inneschi: object = None
    ordina_scambi: object = None   # 5.10: ordina_scambi(p, g, ordine, prova) -> gli uid nell'ordine scelto
    scegli_pagamento: object = None   # 3.2: scegli_pagamento(p, g, modi, per) -> uno dei modi (il mana che resta)
    prima_di_pagare: object = None    # 6.3: prima_di_pagare(p, g, costi, per): l'occasione di fare mana
    scegli_scarti: object = None
    scegli_lane: object = None     # 4.5, 4.19: scelta della lane da parte del controllore
    rispondi: object = None        # 6.6: rispondi(p, g) -> True se il giocatore ha annunciato una risposta
    sceglie_rivelare: object = None   # 6.16: sceglie_rivelare(p, g, trappola) -> bool, per "puoi rivelare"
    scegli: object = None          # scegli(p, g, tema, opzioni) -> una delle opzioni (le carte con scelte); default la prima
    scambi: list = field(default_factory=list)     # (attaccante, lane) che hanno inflitto o subito danno di combattimento
    limiti_attacco: dict = field(default_factory=dict)   # (turno, giocatore) -> massimo di attaccanti (5.5)
    attacchi_in_corso: list = field(default_factory=list)  # (uid attaccante, lane) durante il combattimento
    sceglie_pagare: object = None  # 7.19: sceglie_pagare(p, g, oggetto) -> bool, per il mantenimento
    ultimi_eventi: list = field(default_factory=list)   # per diagnosticare i cicli
    cicli: list = field(default_factory=list)           # catene infinite registrate (seme, turno, eventi)
    usi_turno: set = field(default_factory=set)   # 6.4: (turno, chiave) già usati
    trappola_in_risoluzione: bool = False         # 6.7
    verifica: object = None                       # verifica(p): chiamata alla fine di ogni evento (le invarianti)
    osservatore: object = None                    # osservatore(p, evento): per il registro della partita
    effetti: dict = field(default_factory=dict)   # effetti globali a durata (per esempio i Terreni che non producono)

    @classmethod
    def nuova(cls, formato, carte, seme):
        g = (Giocatore(0, formato.vita), Giocatore(1, formato.vita))
        return cls(formato=formato, carte=carte, giocatori=g, rng=random.Random(seme), seme=seme)

    def copia(self, con=None):
        """Una copia indipendente. con: altri dati che parlano di questa partita (inneschi, eventi); se ci sono si
        restituisce (copia, gli stessi dati riferiti alla copia)."""
        carte, memo = self.carte, {}
        self.carte = None
        try:
            c = copia_profonda(self, memo)       # le definizioni delle carte non cambiano: si condividono
            altri = copia_profonda(con, memo)
        finally:
            self.carte = carte
        c.carte = carte
        return c if con is None else (c, altri)

    def copia_nuda(self, con=None):
        """Una copia senza agganci (AGGANCI): ogni scelta è quella predefinita, nessuno risponde e nessuno guarda."""
        tenuti = {a: getattr(self, a) for a in AGGANCI}
        for a in AGGANCI:
            setattr(self, a, None)
        try:
            return self.copia(con)
        finally:
            for a, f in tenuti.items():
                setattr(self, a, f)

    def uid(self):
        u = self.prossimo_uid
        self.prossimo_uid += 1
        return u

    # Costruttori di basso livello: non controllano le regole (lo fanno regole/).
    def metti_terreno(self, g, lane, carta):
        t = CartaInCampo(carta, self.uid(), g, g, coperta=False)
        self.giocatori[g].lane[lane].terreno = t
        return t

    def nuova_creatura(self, g, lane, carta, token=False):
        return CreaturaInCampo(carta, self.uid(), g, g, lane, token=token)

    def metti_creatura(self, g, lane, carta, token=False):
        cr = self.nuova_creatura(g, lane, carta, token)
        cr.stati |= carta.stati_stampati          # Pacifizzata, Furiosa stampate (7.9, 7.24)
        self.giocatori[g].lane[lane].creature.append(cr)
        return cr

    def metti_struttura(self, g, lane, carta):
        s = StrutturaInCampo(carta, self.uid(), g, g, lane)
        self.giocatori[g].lane[lane].strutture.append(s)
        return s

    def creature(self, g=None):
        for gi in ((g,) if g is not None else (0, 1)):
            for ln in self.giocatori[gi].lane:
                yield from ln.creature

    def strutture(self, g=None):
        for gi in ((g,) if g is not None else (0, 1)):
            for ln in self.giocatori[gi].lane:
                yield from ln.strutture

    def trova(self, uid):
        for g in self.giocatori:
            for ln in g.lane:
                for o in (ln.terreno, *ln.strutture, *ln.creature, *ln.trappole, *ln.incantesimi):
                    if o is not None and o.uid == uid:
                        return o
            for o in g.reliquiario:
                if o.uid == uid:
                    return o
        return None

    def capacita(self, g, risorsa):
        """Regole 3.10 e 3.11: la somma delle capacità dei contenitori in campo del giocatore, più 5 vegetali e 5
        ingranaggi che ognuno tiene anche senza contenitori."""
        gio = self.giocatori[g]
        tot = CAPACITA_BASE.get(risorsa, 0)
        for ln in gio.lane:
            for o in (*ln.strutture, *ln.creature):
                tot += o.capacita.get(risorsa, 0)
        for o in gio.reliquiario:
            tot += o.capacita.get(risorsa, 0)
        return tot

    def log(self, testo):
        self.registro.append(testo)
