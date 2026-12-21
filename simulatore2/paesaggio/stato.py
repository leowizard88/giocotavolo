"""Stato della partita. Le regole stanno in regole/, gli effetti delle carte in carte/."""
import copy
import random
from dataclasses import dataclass, field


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


@dataclass
class Giocatore:
    idx: int
    vita: int
    mano: list = field(default_factory=list)
    mazzo: list = field(default_factory=list)
    cimitero: list = field(default_factory=list)
    esilio: list = field(default_factory=list)
    lane: list = field(default_factory=lambda: [Lane(), Lane(), Lane()])
    zona_destra: list = field(default_factory=list)
    vegetali: int = 0
    ingranaggi: int = 0
    conoscenza: int = 0
    espansioni: int = 0
    rinvigorisci: int = 0
    germoglia: int = 0
    mana: dict = field(default_factory=dict)
    spostamento_usato: bool = False
    terreno_giocato: bool = False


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

    def copia(self):
        carte = self.carte
        self.carte = None
        memo = {id(d): d for d in carte.values()}      # le definizioni delle carte non cambiano: si condividono
        try:
            c = copy.deepcopy(self, memo)
        finally:
            self.carte = carte
        c.carte = carte
        return c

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
            for o in g.zona_destra:
                if o.uid == uid:
                    return o
        return None

    def capacita(self, g, risorsa):
        """Regole 3.10-3.11: somma delle capacità dei contenitori in campo del giocatore."""
        gio = self.giocatori[g]
        tot = 0
        for ln in gio.lane:
            for o in (*ln.strutture, *ln.creature):
                tot += o.capacita.get(risorsa, 0)
        for o in gio.zona_destra:
            tot += o.capacita.get(risorsa, 0)
        return tot

    def log(self, testo):
        self.registro.append(testo)
