"""Task 17: una partita completa tra due IA, con registro e controllo delle invarianti."""
import random
from dataclasses import dataclass, field

from ..azioni import PASSA, Azione, applica, azioni_per_ia, fai_mana, puo_arrivarci
from ..carte import tutte  # noqa: F401  (registra le carte)
from ..carte.registro import verifica_mazzo
from ..errori import AzioneIllegale, CicloInfinito, ConflittoRegole
from ..regole import keyword
from ..regole.combattimento import attaccano_prima, difensori_possibili
from ..regole.preparazione import Esito, prepara_partita
from ..regole.turno import gioca_turno
from ..registro_partita import Registro

MAX_AZIONI_FASE = 40       # limite tecnico: azioni per fase (contro i giri a vuoto)
MAX_TENTATIVI = 25         # azioni rifiutate dal motore prima di passare
MAX_PILA = 6
MAX_RISPOSTE_PROVATE = 4


@dataclass
class EsitoPartita:
    vincitore: object
    motivo: str
    turni: int
    hash_registro: str = ""
    registro: list = field(default_factory=list)
    misure: dict = field(default_factory=dict)
    rifiuti: int = 0           # azioni scartate dal motore
    primo: int = 0             # chi ha cominciato
    conflitto: tuple = None    # (seme, regole, descrizione) se il motore ha sollevato un ConflittoRegole
    dati_carte: dict = field(default_factory=dict)   # mani, carte giocate e keyword in gioco, per le statistiche

    def testo_registro(self):
        r = Registro()
        r.turni = self.registro
        return r.testo()


class IACasuale:
    """Sceglie a caso, con un generatore proprio (seme derivato da quello della partita)."""

    def __init__(self, seme, g, p_passa=0.2):
        self.rng = random.Random(seme * 1000003 + g * 7919 + 17)
        self.p_passa = p_passa

    def agisce(self, p, g, legali, risposta=False):
        """L'interfaccia comune delle IA: sceglie tra le azioni legali (p è la partita, g chi gioca)."""
        return self.sceglie(legali)

    def vuole_rispondere(self):
        """Se guardare le proprie risposte in questa finestra. Chi gioca a caso lo fa una volta su tre, altrimenti
        butterebbe tutte le rapide alla prima occasione; le IA vere le guardano sempre."""
        return self.rng.random() <= 0.35

    def rivela(self, p, g, trappola):
        """6.16: una trappola che si può (non si deve) rivelare."""
        return self.rng.random() < 0.8

    def ordina(self, p, g, inneschi):
        """2.3: l'ordine dei propri inneschi simultanei."""
        inneschi = list(inneschi)
        self.rng.shuffle(inneschi)
        return inneschi

    def ordina_scambi(self, p, g, ordine, prova):
        """5.10: l'ordine degli scambi; chi deve attaccare prima resta davanti."""
        prima = attaccano_prima(p, ordine)
        altri = [u for u in ordine if u not in prima]
        self.rng.shuffle(altri)
        return prima + altri

    def scegli_pagamento(self, p, g, modi, per):
        """3.2: con quale mana si paga la parte generica (modi: il mana che resta)."""
        return self.rng.choice(modi)

    def prima_di_pagare(self, p, g, costi, per):
        """6.3: davanti a un costo che non può pagare, se fare mana con le proprie abilità."""
        if self.rng.random() < 0.5:
            self._fa_mana(p, g, costi)

    @staticmethod
    def _fa_mana(p, g, costi):
        for costo in costi:
            mana = keyword.solo_mana(costo)
            if keyword._puo_pagare_costo(p, g, {k: n for k, n in costo.items() if k not in mana}) and puo_arrivarci(p, g, mana):
                fai_mana(p, g, mana)
                return

    # le scelte dentro gli effetti
    def scegli(self, p, g, tema, opzioni):
        return self.rng.choice(opzioni)

    def scegli_lane(self, p, g, carta, legali):
        return self.rng.choice(legali)

    def sceglie_pagare(self, p, g, o):
        return self.rng.random() < 0.7

    def scarta(self, p, g, mano, n):
        return self.rng.sample(range(len(mano)), n)

    def sceglie(self, azioni):
        """Prima si sceglie il gesto (stessa carta o abilità), poi la variante."""
        altre = [a for a in azioni if a.tipo != "passa"]
        if not altre or self.rng.random() < self.p_passa:
            return PASSA
        gruppi = {}
        for a in altre:
            gruppi.setdefault(a.gruppo(), []).append(a)
        chiavi = sorted(gruppi, key=repr)
        return self.rng.choice(gruppi[self.rng.choice(chiavi)])

    def difende(self, p, attacchi):
        usati, scelte = set(), {}
        for d in attacchi:
            liberi = [c for c in difensori_possibili(p, d) if c.uid not in usati]
            if liberi and self.rng.random() < 0.6:
                c = self.rng.choice(sorted(liberi, key=lambda c: c.uid))
                usati.add(c.uid)
                scelte[d.attaccante_uid] = c
        return scelte


def prepara(formato, carte, mazzi, seme, lane=(None, None)):
    """mazzi: ((nomi, terreno iniziale), (nomi, terreno iniziale)). lane: dove ciascuno mette il Terreno iniziale (1.7);
    None: una lane scelta dal seme. La partita non ha ancora le funzioni di scelta delle IA."""
    rng = random.Random(seme * 31 + 5)
    liste = tuple(list(m[0]) for m in mazzi)
    for lista in liste:
        verifica_mazzo(lista, carte)
    a_caso = [rng.randrange(3) for _ in mazzi]
    scelte = tuple((m[1], i if l is None else l) for m, i, l in zip(mazzi, a_caso, lane))
    return prepara_partita(formato, carte, liste, scelte, seme)


def _installa(p, ia):
    """Le scelte dentro gli effetti. Funzioni libere (non metodi) perché la copia di sicurezza non le duplichi."""
    def scegli(pp, g, tema, opzioni):
        return ia[g].scegli(pp, g, tema, list(opzioni))

    def scegli_lane(pp, g, carta, legali):
        return ia[g].scegli_lane(pp, g, carta, list(legali))

    def sceglie_pagare(pp, g, o):
        return ia[g].sceglie_pagare(pp, g, o)

    def sceglie_rivelare(pp, g, t):
        return ia[g].rivela(pp, g, t)

    def scegli_scarti(mano, n):
        g = p.giocatore_di_turno
        return ia[g].scarta(p, g, mano, n)

    def ordina(pp, g, lista):
        return ia[g].ordina(pp, g, lista)

    def ordina_scambi(pp, g, ordine, prova):
        return ia[g].ordina_scambi(pp, g, ordine, prova)

    def scegli_pagamento(pp, g, modi, per):
        return ia[g].scegli_pagamento(pp, g, modi, per)

    def prima_di_pagare(pp, g, costi, per):
        ia[g].prima_di_pagare(pp, g, costi, per)

    p.ordina_scambi, p.scegli_pagamento, p.prima_di_pagare = ordina_scambi, scegli_pagamento, prima_di_pagare
    p.scegli, p.scegli_lane, p.sceglie_pagare, p.sceglie_rivelare = scegli, scegli_lane, sceglie_pagare, sceglie_rivelare
    p.scegli_scarti, p.ordina_inneschi = scegli_scarti, ordina


def _ripristina(p, copia):
    p.__dict__.update(copia.__dict__)


def prova(p, azione, g, difesa=None, risolvi=True):
    """Applica l'azione su una copia di sicurezza: se le regole la vietano ripristina lo stato e restituisce False."""
    copia = p.copia()
    try:
        applica(p, azione, g=g, difesa=difesa, risolvi=risolvi)
    except AzioneIllegale:
        _ripristina(p, copia)
        return False
    return True


def possibile(p, azione, g):
    """Se il motore accetta l'azione come risposta, provata su una copia nuda (i costi si pagano, niente si risolve)."""
    try:
        applica(p.copia_nuda(), azione, g=g, risolvi=False, difesa={})
    except AzioneIllegale:
        return False
    except (CicloInfinito, ConflittoRegole):
        pass
    return True


def sceglie_risposta(ia, p, g):
    """Regola 6.6: la risposta che l'IA vuole dare adesso, già controllata, oppure None. La usano il simulatore e il gioco,
    così un'IA risponde allo stesso modo in tutti e due."""
    if len(p.pila) >= MAX_PILA or not ia.vuole_rispondere():
        return None
    legali = azioni_per_ia(p, g, risposta=True)
    for _ in range(MAX_RISPOSTE_PROVATE):
        if not legali:
            return None
        az = ia.agisce(p, g, [PASSA, *legali], risposta=True)
        if az.tipo == "passa":
            return None
        if possibile(p, az, g):
            return az
        legali = [a for a in legali if a != az]
    return None


def gioca_partita(formato, carte, mazzi, seme, ia=None, registra=True, controlla=None):
    """Gioca una partita intera. controlla(p), se data, è chiamata dopo ogni evento (per le invarianti).
    Restituisce un EsitoPartita; un ciclo infinito o un conflitto tra regole terminano la partita con il motivo."""
    if ia is None:
        ia = (IACasuale(seme, 0), IACasuale(seme, 1))
    elif callable(ia):                                    # una fabbrica: ia(seme, g, mazzo dell'avversario)
        ia = tuple(ia(seme, g, list(mazzi[1 - g][0])) for g in (0, 1))
    p = prepara(formato, carte, mazzi, seme)
    reg = Registro()
    reg.inizia(p)
    esito = EsitoPartita(None, "", 0, primo=p.primo)

    def osservatore(pp, ev):
        if registra:
            reg.osserva(pp, ev)

    p.osservatore = osservatore
    p.verifica = controlla
    _installa(p, ia)

    def rispondi(pp, g):
        az = sceglie_risposta(ia[g], pp, g)
        if az is None:
            return False
        applica(pp, az, g=g, risolvi=False)
        if registra:
            reg.azione(pp, g, az)
        return True

    p.rispondi = rispondi

    def azioni_fase(pp, fase):
        g = pp.giocatore_di_turno
        for _ in range(MAX_AZIONI_FASE):
            if pp.esito is not None:
                return
            scartate = set()
            for _t in range(MAX_TENTATIVI):
                legali = [a for a in azioni_per_ia(pp, g) if a not in scartate]
                az = ia[g].agisce(pp, g, legali)
                if az.tipo == "passa":
                    return
                copia = pp.copia()
                try:
                    applica(pp, az, difesa=lambda q, att, h=1 - g: ia[h].difende(q, att))
                except AzioneIllegale as e:
                    _ripristina(pp, copia)
                    esito.rifiuti += 1
                    scartate.add(az)
                    continue
                if registra:
                    reg.azione(pp, g, az)
                if az.tipo == "attacco":
                    return
                break
            else:
                return

    try:
        while p.esito is None and p.turno <= formato.max_turni:
            gioca_turno(p, azioni_fase)
    except CicloInfinito as e:
        p.esito = Esito(None, f"ciclo infinito: {e}")
    except ConflittoRegole as e:
        p.esito = Esito(None, f"conflitto tra regole: {e}")
        esito.conflitto = (e.seme if e.seme is not None else seme, e.regole, e.descrizione)
    if p.esito is None:
        p.esito = Esito(None, f"limite di {formato.max_turni} turni")
    esito.vincitore, esito.motivo, esito.turni = p.esito.vincitore, p.esito.motivo, p.turno
    reg.chiudi(p)
    esito.registro = reg.turni
    esito.dati_carte = reg.dati_carte()
    esito.hash_registro = reg.hash()
    esito.misure = {"vita": [g.vita for g in p.giocatori], "mazzo": [len(g.mazzo) for g in p.giocatori]}
    esito.partita = p
    return esito


def fabbrica_casuale(seme, g, mazzo_avversario):
    """Fabbrica per `gioca_partita(ia=...)` e per gli esperimenti: l'IA casuale."""
    return IACasuale(seme, g)
