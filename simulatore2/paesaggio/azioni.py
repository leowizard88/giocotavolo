"""Task 17: le azioni che un giocatore può compiere e la loro applicazione al motore.

Le azioni sono dati immutabili (hashable): `azioni_legali` le elenca, `applica` le esegue chiamando le
funzioni delle regole. L'elenco è un'ipotesi ragionevole (carte in mano pagabili, lane legali, bersagli
plausibili dal testo); l'ultima parola spetta sempre al motore, che solleva AzioneIllegale se la
regola vieta l'azione. Chi gioca la partita (esperimenti/partita.py) scarta l'azione rifiutata."""
from dataclasses import dataclass, replace

from .carte.registro import effetti_di, riduzione_costo
from .errori import AzioneIllegale, CicloInfinito, ConflittoRegole
from .eventi import aggiorna
from .regole import abilita, campo, combattimento, keyword, pila, turno
from .regole.campo import FASI_PRINCIPALI
from .regole.mana import guarda_mazzo, manca, puo_pagare, quante_guardare
from .regole.preparazione import controlla_fine


@dataclass(frozen=True)
class Azione:
    """tipo: passa, terreno, gioca (creatura, Struttura, Magia), trappola, incantesimo, ciclo, copri, scopri,
    attivata, solace, esilio, attacco, pesca_pagata, conoscenza.
    carta: nome della carta in mano (o nel cimitero/esilio); uid: l'oggetto in campo che agisce;
    bersagli: uid (int), ("g", giocatore), ("v", posizione nella pila), ("c", giocatore, nome) per una carta in un
    cimitero; scelte: scelta per l'abilità;
    extra: scelta per un costo aggiuntivo; dati: per l'attacco, le dichiarazioni (uid, lane, bersaglio);
    mana: le abilità di mana da usare prima, per poterla pagare (6.3)."""
    tipo: str
    carta: str = None
    uid: int = None
    lane: int = None
    bersagli: tuple = ()
    nome: str = None
    scelte: object = None
    extra: object = None
    alternativo: bool = False
    dati: tuple = ()
    mana: tuple = ()

    def gruppo(self):
        """Le varianti dello stesso gesto (stessa carta o abilità, bersagli diversi) hanno lo stesso gruppo."""
        return (self.tipo, self.carta, self.uid, self.nome, self.lane if self.tipo in ("terreno", "gioca") else None)


PASSA = Azione("passa")

# Regola 6.2: nome della regola di riferimento per ogni tipo di azione (per il registro).
REGOLA = {"passa": "2.2", "terreno": "4.2", "gioca": "6.2", "trappola": "6.14", "incantesimo": "6.13",
          "ciclo": "6.19", "copri": "4.20", "scopri": "4.20", "attivata": "6.4",
          "solace": "7.33", "esilio": "6.2", "pesca_pagata": "2.6", "conoscenza": "3.13", "attacco": "5.6", "difesa": "5.8"}


def _codifica(b):
    return getattr(b, "uid", None) if hasattr(b, "uid") else b


def _decodifica(p, b):
    if isinstance(b, int):
        o = p.trova(b)
        if o is None:
            raise AzioneIllegale(f"6.8: il bersaglio {b} non è più in campo")
        return o
    if isinstance(b, tuple) and b[0] == "g":
        return p.giocatori[b[1]]
    if isinstance(b, tuple) and b[0] == "c":
        carta = _carta_in(p.giocatori[b[1]].cimitero, b[2])
        if carta is None:
            raise AzioneIllegale(f"6.8: {b[2]} non è più nel cimitero")
        return carta
    if isinstance(b, tuple) and b[0] == "v":
        if b[1] >= len(p.pila):
            raise AzioneIllegale("6.8: la voce bersaglio non è più nella pila")
        return p.pila[b[1]]
    raise AzioneIllegale(f"bersaglio sconosciuto {b!r}")


def _carta_in(zona, nome):
    return next((c for c in zona if c.nome == nome), None)


# ---- bersagli -----------------------------------------------------------------------------------

def _bersagli_magia(p, g, e, extra=None):
    """Regola 8.2: i bersagli fra cui scegliere quando si annuncia una Magia. Elenco vuoto: vuole un bersaglio e non c'è,
    quindi non si può giocare. Un oggetto o una reliquia entra comunque: il suo bersaglio si sceglie dopo."""
    return [()] if e.bersagli_possibili is None else list(e.bersagli_possibili(p, g, extra))


# ---- costi aggiuntivi ---------------------------------------------------------------------------

def _extra_possibili(p, g, carta, e):
    """Le scelte per il costo aggiuntivo che passano il controllo (senza pagare)."""
    if e.costo_aggiuntivo is None:
        return [None]
    candidati = [None] if e.extra_possibili is None else e.extra_possibili(p, g, carta)
    return [c for c in candidati if e.costo_aggiuntivo(p, g, carta, c, None)]


def _codifica_extra(x):
    if x is None or isinstance(x, (bool, int)):
        return x
    if isinstance(x, list):
        return tuple(_codifica_extra(i) for i in x)
    if hasattr(x, "uid"):
        return ("uid", x.uid)
    return ("carta", x.nome)


def _decodifica_extra(p, g, x):
    if x is None:
        return None
    if isinstance(x, tuple) and x and x[0] == "uid":
        return p.trova(x[1])
    if isinstance(x, tuple) and x and x[0] == "carta":
        return _carta_in(p.giocatori[g].mano, x[1])
    if isinstance(x, tuple):
        return [_decodifica_extra(p, g, i) for i in x]
    return x


# ---- elenco delle azioni legali -----------------------------------------------------------------

def _puo_pagare_carta(p, g, carta, e, costo=None):
    if costo is not None:
        return puo_pagare(p, g, costo, riduzione_costo(p, g, carta))
    if e.costo_alternativo and keyword._puo_pagare_costo(p, g, e.costo_alternativo):
        return True
    return puo_pagare(p, g, carta.costo, riduzione_costo(p, g, carta))


def azioni_legali(p, g, risposta=False):
    """Le azioni che g può tentare adesso. "passa" c'è sempre. Con risposta=True (la pila non è vuota o è una
    finestra di risposta) solo Magie rapide e abilità rapide."""
    res = [PASSA]
    mio_turno = p.giocatore_di_turno == g
    principale = mio_turno and p.fase in FASI_PRINCIPALI and not p.pila and not risposta
    gio = p.giocatori[g]
    if principale:
        _azioni_mano(p, g, res)
        _azioni_campo(p, g, res)
        _azioni_cimitero(p, g, res)
        if turno.puo_pescare_a_pagamento(p, g):
            res.append(Azione("pesca_pagata"))
    elif mio_turno and p.fase == "combattimento" and not p.pila and not risposta \
            and (p.turno, "combattimento") not in p.usi_turno:
        _azioni_attacco(p, g, res)
    _azioni_rapide(p, g, res, gio)
    return list(dict.fromkeys(res))


def _di_mana(p, a):
    """Se l'azione è un'abilità che aggiunge mana (6.3)."""
    if a.tipo != "attivata":
        return False
    o = p.trova(a.uid)
    return any(att.nome == a.nome and att.di_mana for att in abilita.attivate_di(p, o))


def risposte_utili(p, g):
    """Regole 6.2 e 6.3: le rapide e le abilità che g può usare adesso. Fare solo mana non è una risposta: serve a pagare."""
    return [a for a in azioni_legali(p, g, risposta=True) if a.tipo != "passa" and not _di_mana(p, a)]


def abilita_di_mana(p, g):
    """Regola 6.3: le abilità di mana che g può usare in qualunque momento in cui deve pagare."""
    return [a for a in azioni_legali(p, g, risposta=True) if _di_mana(p, a)]


def mana_in_arrivo(p, g):
    """Quanto mana potrebbe ancora fare g con le sue abilità di mana (una stima: un mana per uso)."""
    tot = 0
    for uid, nome in dict.fromkeys((a.uid, a.nome) for a in abilita_di_mana(p, g)):
        att = next(x for x in abilita.attivate_di(p, p.trova(uid)) if x.nome == nome)
        usi = [getattr(p.giocatori[g], k) // n for k, n in att.costo.items() if k in keyword._RISORSE and n]
        tot += 1 if att.una_volta_per_turno or att.sacrifica or not usi else min(usi)
    return tot


def puo_arrivarci(p, g, costo, riduzione=0):
    """Se g può pagare quel costo di mana subito, oppure dopo aver usato le sue abilità di mana (6.3)."""
    m = manca(p, g, costo, riduzione)
    return m == 0 or m <= mana_in_arrivo(p, g)


def fai_mana(p, g, costo, riduzione=0):
    """Regola 6.3: usa le proprie abilità di mana finché quel costo si può pagare; ogni volta la prima che avvicina, con
    il colore che manca se lo può scegliere. Restituisce le azioni fatte, anche se poi non bastano."""
    fatte = []
    while (resta := manca(p, g, costo, riduzione)) > 0:
        colori = [e for e, n in costo.items() if e != "Generico" and n > p.giocatori[g].mana.get(e, 0)]
        for a in [replace(x, scelte=e) if e else x for x in abilita_di_mana(p, g)
                  for e in (*(colori if x.scelte is None else ()), None)]:
            w = p.copia_nuda()
            try:
                applica(w, a, g=g, risolvi=False)
            except AzioneIllegale:
                continue
            if manca(w, g, costo, riduzione) < resta:
                break
        else:
            return fatte
        applica(p, a, g=g, risolvi=False)
        fatte.append(a)
    return fatte


def azioni_per_ia(p, g, risposta=False):
    """Le azioni legali, più le carte in mano che si pagano solo facendo prima mana con le proprie abilità (6.3). Una persona
    quel mana lo fa da sé, un tocco alla volta; per un'IA è una mossa sola, da valutare tutta insieme."""
    legali = risposte_utili(p, g) if risposta else azioni_legali(p, g)
    arriva = 0 if p.fase == "combattimento" and not risposta else mana_in_arrivo(p, g)
    if not arriva:
        return legali
    principale = p.giocatore_di_turno == g and p.fase in FASI_PRINCIPALI and not p.pila and not risposta
    for carta in {c.nome: c for c in p.giocatori[g].mano}.values():
        riduzione = riduzione_costo(p, g, carta)
        if carta.tipo == "Terreno" or not (principale or carta.tipo == "Magia rapida") \
                or any(a.carta == carta.nome for a in legali) \
                or not 0 < manca(p, g, carta.costo, riduzione) <= arriva:
            continue
        w = p.copia_nuda()
        fatte = tuple(fai_mana(w, g, carta.costo, riduzione))
        if fatte:
            legali += [replace(a, mana=fatte) for a in azioni_legali(w, g, risposta) if a.carta == carta.nome]
    return legali


def rapide_con_altro_mana(p, g):
    """Regola 6.3: le Magie rapide in mano che g non può pagare adesso ma potrebbe dopo aver fatto mana."""
    fatto = mana_in_arrivo(p, g)
    return [c for c in p.giocatori[g].mano if c.tipo == "Magia rapida"
            and 0 < manca(p, g, c.costo, riduzione_costo(p, g, c)) <= fatto] if fatto else []


def _modi_in_piu(p, g, carta, res):
    """Regola 6.2: i modi in più di giocare una carta che danno le carte in campo (EffettiCarta.gioca_con)."""
    for o in _oggetti_di(p, g):
        modo = effetti_di(o.carta.nome, p.carte).gioca_con
        if modo is not None:
            for scelta in modo[0](p, g, carta):
                for lane in campo.lane_legali(p, g, carta):
                    res.append(Azione("gioca", carta=carta.nome, uid=o.uid, lane=lane, extra=_codifica_extra(scelta)))


def sguardi_possibili(p, g):
    """Regola 3.13: guardare le prime carte del proprio mazzo. Sta fuori da `azioni_legali` perché le IA non se ne fanno
    niente (la loro valutazione non dà valore a un'informazione): la sessione di gioco la propone alle persone."""
    return [Azione("conoscenza", scelte=x) for x in range(1, quante_guardare(p, g) + 1)]


def _azioni_mano(p, g, res, carte=None, costo=None):
    """`carte` e `costo`: una carta che si gioca da un'altra zona, con un costo diverso dal suo."""
    gio = p.giocatori[g]
    visti = set()
    for carta in gio.mano if carte is None else carte:
        if carta.nome in visti:
            continue
        visti.add(carta.nome)
        try:
            e = effetti_di(carta.nome, p.carte)
        except Exception:
            continue
        t = carta.tipo
        suo = carta.costo if costo is None else costo
        if t == "Terreno":
            if costo and not puo_pagare(p, g, costo) or gio.terreno_giocato or carta.leggendaria and any(
                    ln.terreno is not None and ln.terreno.carta is carta for ln in gio.lane):       # 7.16
                continue
            for i, ln in enumerate(gio.lane):
                if ln.terreno is None or campo.ostacolo_sostituzione(p, g, carta, i) is None:
                    res.append(Azione("terreno", carta=carta.nome, lane=i))
            continue
        if carta.ciclo and costo is None:
            res.append(Azione("ciclo", carta=carta.nome))
        if t == "Magia trappola":
            if puo_pagare(p, g, suo):
                for i, ln in enumerate(gio.lane):
                    if ln.terreno is not None and not ln.terreno.carta.senza_trappole \
                            and not any(not x.dati.get("token") for x in ln.trappole):
                        res.append(Azione("trappola", carta=carta.nome, lane=i))
            continue
        if t == "Incantesimo":
            if puo_pagare(p, g, suo, riduzione_costo(p, g, carta)):
                for gi in (1 - g, g):
                    for ln in p.giocatori[gi].lane:
                        if ln.terreno is not None:
                            res.append(Azione("incantesimo", carta=carta.nome, bersagli=(ln.terreno.uid,)))
            continue
        if t == "Creatura" and costo is None:
            _modi_in_piu(p, g, carta, res)
        if not _puo_pagare_carta(p, g, carta, e, costo):
            continue
        alt = costo is None and bool(e.costo_alternativo) and keyword._puo_pagare_costo(p, g, e.costo_alternativo) \
            and not puo_pagare(p, g, carta.costo, riduzione_costo(p, g, carta))
        extras = _extra_possibili(p, g, carta, e)
        if t == "Creatura":
            for lane in campo.lane_legali(p, g, carta):
                for x in extras:
                    res.append(Azione("gioca", carta=carta.nome, lane=lane, extra=_codifica_extra(x), alternativo=alt))
        elif t == "Struttura":
            for i, ln in enumerate(gio.lane):
                if ln.terreno is not None and len(ln.strutture) < ln.terreno.carta.slot:
                    for x in extras:
                        res.append(Azione("gioca", carta=carta.nome, lane=i, extra=_codifica_extra(x), alternativo=alt))
        elif t.startswith("Magia"):
            for x in extras:
                for bers in _bersagli_magia(p, g, e, x):
                    res.append(Azione("gioca", carta=carta.nome, bersagli=bers, extra=_codifica_extra(x),
                                      alternativo=alt))


def _azioni_campo(p, g, res):
    gio = p.giocatori[g]
    for ln in gio.lane:
        for cr in ln.creature:
            if campo.perche_non_si_muove(cr):
                continue
            if cr.coperta_da is None:
                for s in ln.strutture:
                    if len(s.coperte) < s.capienza:
                        res.append(Azione("copri", uid=cr.uid, bersagli=(s.uid,)))
            else:
                res.append(Azione("scopri", uid=cr.uid))
    _azioni_attivate(p, g, res, rapide=False)


def _azioni_da_fuori(p, g, res, rapide):
    """Le carte che un effetto permette di giocare da fuori della mano: dall'esilio senza costo di mana, oppure dal cimitero
    al costo scritto nel permesso. Valgono i tempi, i bersagli e i costi aggiuntivi di sempre (6.2)."""
    gio, visti = p.giocatori[g], set()
    for permesso in p.effetti.get("gratis_da_esilio", {}).get(g, []):
        carta, turno = permesso[:2]
        costo = permesso[2] if len(permesso) > 2 else {}
        chiave = (carta.nome, tuple(costo.items()))
        if turno != p.turno or chiave in visti or carta not in abilita.zona_del_permesso(gio, permesso):
            continue
        visti.add(chiave)
        mano, trovate = gio.mano, []
        gio.mano = [*mano, carta]                              # si gioca come se fosse in mano
        try:
            (_rapide_di if rapide else _azioni_mano)(p, g, trovate, [carta], costo)
        finally:
            gio.mano = mano
        res += [replace(a, tipo="esilio") for a in trovate]


def _azioni_rapide(p, g, res, gio):
    _rapide_di(p, g, res, gio.mano)
    _azioni_da_fuori(p, g, res, rapide=True)
    _azioni_attivate(p, g, res, rapide=True)


def _rapide_di(p, g, res, carte, costo=None):
    for carta in carte:
        if carta.tipo != "Magia rapida":
            continue
        try:
            e = effetti_di(carta.nome, p.carte)
        except Exception:
            continue
        if not _puo_pagare_carta(p, g, carta, e, costo):
            continue
        for x in _extra_possibili(p, g, carta, e):
            for bers in _bersagli_magia(p, g, e, x):
                res.append(Azione("gioca", carta=carta.nome, bersagli=bers, extra=_codifica_extra(x)))


def _oggetti_di(p, g):
    gio = p.giocatori[g]
    for ln in gio.lane:
        yield from ln.creature
        yield from ln.strutture
        yield from (o for o in ln.trappole if not o.coperta)
        yield from ln.incantesimi
        if ln.terreno is not None:
            yield ln.terreno
    yield from gio.reliquiario


def _scelte_possibili(p, g, o, att):
    """Le scelte che una abilità attivata può ricevere: nessuna, oppure una creatura, un giocatore o una carta
    (il motore e la `valida` della carta scartano quelle senza senso)."""
    if att.scelte_possibili is not None:
        return list(att.scelte_possibili(p, g, o))
    return [None]


def _azioni_attivate(p, g, res, rapide):
    for o in (*_oggetti_di(p, g), *_oggetti_di(p, 1 - g)):
        try:
            tutte = abilita.attivate_di(p, o)
        except Exception:
            continue
        for att in tutte:
            if att.dal_cimitero or (o.controllore != g and not att.avversario):
                continue
            if rapide and not att.rapida:
                continue
            if not att.rapida and (p.giocatore_di_turno != g or p.fase not in att.fasi):
                continue
            if att.una_volta_per_turno and (p.turno, (o.uid, att.nome)) in p.usi_turno:
                continue
            if att.condizione is not None and not att.condizione(p, o):
                continue
            if not keyword._puo_pagare_costo(p, g, dict(att.costo)):
                continue
            if att.counter and o.counter.get(att.counter, 0) < att.counter_n:
                continue
            for bers in [()] if att.bersagli_possibili is None else att.bersagli_possibili(p, g, o):
                for sc in _scelte_possibili(p, g, o, att):
                    res.append(Azione("attivata", uid=o.uid, nome=att.nome, bersagli=bers, scelte=sc))


def _azioni_cimitero(p, g, res):
    gio = p.giocatori[g]
    for carta in gio.cimitero:
        try:
            e = effetti_di(carta.nome, p.carte)
        except Exception:
            continue
        for att in e.attivate:
            if att.dal_cimitero and keyword._puo_pagare_costo(p, g, att.costo):
                res.append(Azione("solace", carta=carta.nome, nome=att.nome))
    _azioni_da_fuori(p, g, res, rapide=False)


def dichiarazioni_possibili(p, g):
    """Per ogni attaccante possibile, le dichiarazioni accettate dalle regole (lane e bersaglio)."""
    out = {}
    for cr in combattimento.attaccanti_possibili(p, g):
        lista = []
        for lane in range(3):
            for bers in ("giocatore", *[s.uid for s in p.giocatori[1 - g].lane[lane].strutture]):
                d = combattimento.DichiarazioneAttacco(cr.uid, lane, bers)
                try:
                    combattimento._controlla_dichiarazione(p, g, cr, d)
                except AzioneIllegale:
                    continue
                lista.append((cr.uid, lane, bers))
        out[cr.uid] = lista
    return out


def _azioni_attacco(p, g, res):
    per = dichiarazioni_possibili(p, g)
    for uid, lista in per.items():
        for d in lista:
            res.append(Azione("attacco", dati=(d,)))
    # tutti gli attaccanti insieme, ciascuno con la prima dichiarazione e poi con una diversa
    tutti = tuple(lista[0] for lista in per.values() if lista)
    if len(tutti) > 1:
        res.append(Azione("attacco", dati=tutti))
    ultimi = tuple(lista[-1] for lista in per.values() if lista)
    if len(ultimi) > 1 and ultimi != tutti:
        res.append(Azione("attacco", dati=ultimi))
    furiosi = tuple(lista[0] for uid, lista in per.items()
                    if lista and keyword.ha_keyword(p.trova(uid), "Furiosa") or
                    lista and "Furiosa" in p.trova(uid).stati)
    if furiosi and furiosi != tutti:
        res.append(Azione("attacco", dati=furiosi))


# ---- applicazione -------------------------------------------------------------------------------

def _chiudi(p, risolvi):
    """Dopo un'azione: risposte e risoluzione della pila, morti, fine partita."""
    if risolvi and p.pila:
        aggiorna(p)
        campo.controlla_morti(p)                           # 4.17: pagare un costo può togliere vita, prima delle risposte
        pila.finestra_risposte(p)
    campo.controlla_morti(p)
    controlla_fine(p)


def possibile(p, azione, g):
    """Se il motore accetta l'azione come risposta, provata su una copia nuda (i costi si pagano, niente si risolve)."""
    try:
        applica(p.copia_nuda(), azione, g=g, risolvi=False, difesa={})
    except AzioneIllegale:
        return False
    except (CicloInfinito, ConflittoRegole):
        pass
    return True


def applica(p, azione, g=None, risolvi=True, difesa=None):
    """Esegue l'azione per il giocatore g (di turno, se non indicato). Solleva AzioneIllegale se le regole la
    vietano; in quel caso lo stato può essere stato toccato a metà: chi chiama lavora su una copia di
    sicurezza (vedi esperimenti/partita.py). difesa: i difensori scelti (dizionario o funzione) per un attacco. Con risolvi=False non apre la finestra di risposte (per le risposte
    date dentro una finestra già aperta).
    Il mana di `azione.mana` si fa prima (6.3). Può far scattare un effetto e aprire una finestra di risposta: se dopo la carta non
    si può più giocare (è già stata giocata lì, il bersaglio non c'è più, il mana è stato speso) la mossa finisce col mana fatto."""
    g = p.giocatore_di_turno if g is None else g
    if azione.mana and p.rispondi is not None and not possibile(p, azione, g):
        raise AzioneIllegale(f"6.3: {azione.carta} non si può giocare nemmeno facendo mana")
    for a in azione.mana:
        applica(p, a, g=g, risolvi=False)
    if p.esito is not None:                                # 1.10: ha perso facendo il mana per pagare
        return None
    if azione.mana and p.rispondi is not None and not possibile(p, replace(azione, mana=()), g):
        return None
    gio = p.giocatori[g]
    t = azione.tipo
    if t == "passa":
        return None
    if t == "terreno":
        carta = _carta_in(gio.mano, azione.carta)
        if carta is None:
            raise AzioneIllegale(f"4.2: {azione.carta} non è nella tua mano")
        if gio.lane[azione.lane].terreno is None:
            campo.gioca_terreno(p, g, carta, azione.lane)
        else:
            campo.sostituisci_terreno(p, g, carta, azione.lane)
    elif t == "gioca":
        carta = _carta_in(gio.mano, azione.carta)
        if carta is None:
            raise AzioneIllegale(f"6.2: {azione.carta} non è nella tua mano")
        bers = [_decodifica(p, b) for b in azione.bersagli]
        extra = _decodifica_extra(p, g, azione.extra)
        if azione.uid is not None:                             # un modo in più, dato da una carta in campo
            o = _decodifica(p, azione.uid)
            effetti_di(o.carta.nome, p.carte).gioca_con[1](p, g, carta, azione.lane, extra)
            _chiudi(p, risolvi)
            return None
        abilita.gioca_magia(p, g, carta, bersagli=bers, extra=extra, lane=azione.lane,
                            alternativo=azione.alternativo)
    elif t == "trappola":
        carta = _carta_in(gio.mano, azione.carta)
        if carta is None:
            raise AzioneIllegale(f"6.14: {azione.carta} non è nella tua mano")
        pila.piazza_trappola(p, g, carta, azione.lane)
    elif t == "incantesimo":
        carta = _carta_in(gio.mano, azione.carta)
        if carta is None:
            raise AzioneIllegale(f"6.13: {azione.carta} non è nella tua mano")
        pila.gioca_incantesimo(p, g, carta, _decodifica(p, azione.bersagli[0]))      # la toglie dalla mano l'annuncio
    elif t == "ciclo":
        carta = _carta_in(gio.mano, azione.carta)
        if carta is None:
            raise AzioneIllegale(f"6.19: {azione.carta} non è nella tua mano")
        abilita.ciclo(p, g, carta)
    elif t == "copri":
        campo.copri(p, g, _decodifica(p, azione.uid), _decodifica(p, azione.bersagli[0]))
    elif t == "scopri":
        campo.scopri(p, g, _decodifica(p, azione.uid))
    elif t == "attivata":
        o = _decodifica(p, azione.uid)
        abilita.usa_attivata(p, g, o, azione.nome, [_decodifica(p, b) for b in azione.bersagli],
                             _decodifica_scelta(p, azione.scelte))
    elif t == "solace":
        carta = _carta_in(gio.cimitero, azione.carta)
        if carta is None:
            raise AzioneIllegale(f"7.33: {azione.carta} non è nel tuo cimitero")
        abilita.usa_solace(p, g, carta, azione.nome)
    elif t == "esilio":
        abilita.gioca_da_fuori(p, g, p.carte[azione.carta], [_decodifica(p, b) for b in azione.bersagli], azione.lane,
                               _decodifica_extra(p, g, azione.extra))
    elif t == "pesca_pagata":
        turno.pesca_a_pagamento(p, g)
    elif t == "conoscenza":
        guarda_mazzo(p, g, azione.scelte)
    elif t == "attacco":
        dichiarazioni = [combattimento.DichiarazioneAttacco(u, lane, bers) for (u, lane, bers) in azione.dati]
        combattimento.svolgi_combattimento(p, dichiarazioni, difesa if difesa is not None else {}, g=g)
        campo.controlla_morti(p)
        controlla_fine(p)
        return None
    else:
        raise AzioneIllegale(f"azione sconosciuta {t}")
    _chiudi(p, risolvi)
    return None


def _decodifica_scelta(p, s):
    """Le scelte di un'abilità si scrivono come dati: ("uid", n) è un oggetto in campo, ("carta", nome) una carta; una
    coppia può contenerli (per esempio modalità e bersaglio). Il resto resta com'è."""
    if isinstance(s, tuple) and len(s) == 2 and s[0] == "uid":
        return p.trova(s[1])
    if isinstance(s, tuple) and len(s) == 2 and s[0] == "carta":
        return p.carte[s[1]]
    if isinstance(s, tuple):
        return tuple(_decodifica_scelta(p, x) for x in s)
    return s
