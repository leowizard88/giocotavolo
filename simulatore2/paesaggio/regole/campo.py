"""Sezione 4: Terreni, Strutture, creature e copertura."""
from ..errori import AzioneIllegale
from ..eventi import Evento, accade, aggiorna, emetti, raccogli, risolvi
from ..stato import CartaInCampo
from .mana import paga, puo_pagare
from .turno import usa_spostamento

FASI_PRINCIPALI = ("principale", "secondaria")


def _proprio_turno(p, g, regola):
    if p.giocatore_di_turno != g or p.fase not in FASI_PRINCIPALI:
        raise AzioneIllegale(f"{regola}: solo nella fase Principale o Secondaria del proprio turno")


# Regola 4.10: carte che prevengono la distruzione di una Struttura: funzioni (p, struttura) -> bool.
PREVENZIONI_STRUTTURA = []

# Regola 4.11: restrizioni delle Strutture su chi possono coprire: funzioni (p, creatura, struttura) -> bool.
RESTRIZIONI_COPERTURA = []


def _scegli_lane(p, g, carta, legali):
    """La scelta spetta al controllore (4.5, 4.19). Senza un decisore, la prima lane."""
    if p.scegli_lane is not None:
        return p.scegli_lane(p, g, carta, list(legali))
    return legali[0]


def _togli_dalla_mano(p, g, carta):
    mano = p.giocatori[g].mano
    if carta in mano:
        mano.remove(carta)


def al_cimitero(p, oggetto):
    """Una carta in campo (Terreno, Struttura, trappola, Incantesimo) va al cimitero del proprietario.
    I token scompaiono (4.22)."""
    if not oggetto.dati.get("token"):
        p.giocatori[oggetto.proprietario].cimitero.append(oggetto.carta)
    if e_reliquia(oggetto.carta):
        emetti(p, Evento("reliquia_al_cimitero", {"giocatore": oggetto.controllore, "carta": oggetto.carta}))


def e_reliquia(carta):
    """Regola 6.12: valgono come reliquie le Magie reliquia, i token reliquia e il Miracolo."""
    return carta.tipo == "Magia reliquia" or bool({"reliquia", "Miracolo"} & set(carta.sottotipi))


# ---- Terreni ---------------------------------------------------------------

def _controlla_terreno_giocabile(p, g, carta):
    if carta.tipo != "Terreno":
        raise AzioneIllegale(f"4.2: {carta.nome} non è un Terreno")
    _proprio_turno(p, g, "4.2")
    from . import keyword as kw
    kw.controlla_leggendaria(p, g, carta)
    from ..carte.registro import puo_giocare
    puo_giocare(p, g, carta)
    if p.giocatori[g].terreno_giocato:
        raise AzioneIllegale(f"4.2: il giocatore {g} ha già giocato un Terreno in questo turno")


def gioca_terreno(p, g, carta, lane):
    """Regole 4.1 e 4.2. Il Terreno si gioca a costo 0; produce dal turno dopo (4.3)."""
    _controlla_terreno_giocabile(p, g, carta)
    if p.giocatori[g].lane[lane].terreno is not None:
        raise AzioneIllegale(f"4.1: la lane {lane + 1} ha già un Terreno")
    _togli_dalla_mano(p, g, carta)
    t = p.metti_terreno(g, lane, carta)
    t.dati["entrato_turno"] = p.turno
    p.giocatori[g].terreno_giocato = True
    emetti(p, Evento("terreno_giocato", {"giocatore": g, "lane": lane, "terreno": t}))
    return t


def ostacolo_sostituzione(p, g, carta, lane):
    """Regola 4.4: che cosa, nella lane, non può restare sul nuovo Terreno (una frase), oppure None se la sostituzione è
    permessa. Le Strutture devono stare negli slot (4.6), la lane deve essere legale per ogni creatura, coperta o
    scoperta (4.13), e un Terreno Aperto non può avere Magie trappola, token compresi (7.1)."""
    from . import keyword as kw
    ln = p.giocatori[g].lane[lane]
    if ln.terreno is None:
        return f"la lane {lane + 1} non ha un Terreno da sostituire"
    if len(ln.strutture) > carta.slot:
        return f"{carta.nome} ha {carta.slot} slot per {len(ln.strutture)} Strutture"
    if ln.trappole and carta.senza_trappole:
        return f"{carta.nome} è Aperto e nella lane c'è una Magia trappola"
    vecchio = ln.terreno
    ln.terreno = CartaInCampo(carta, vecchio.uid, g, g, coperta=False)      # si guarda la lane come sarebbe
    try:
        for cr in ln.creature:
            if not terreno_ospita(carta, cr.carta) or not all(r(p, cr, g, lane) for r in kw.RESTRIZIONI_LANE):
                return f"{cr.carta.nome} non può stare su {carta.nome}"
    finally:
        ln.terreno = vecchio
    return None


def sostituisci_terreno(p, g, carta, lane):
    """Regola 4.4: tutto ciò che sta nella lane resta com'è; il vecchio Terreno va al cimitero con counter, Fede e
    Incantesimi. La 4.5 non si applica."""
    _controlla_terreno_giocabile(p, g, carta)
    ln = p.giocatori[g].lane[lane]
    ostacolo = ostacolo_sostituzione(p, g, carta, lane)
    if ostacolo is not None:
        raise AzioneIllegale(f"4.4: {ostacolo}")
    _togli_dalla_mano(p, g, carta)
    vecchio = ln.terreno
    for inc in ln.incantesimi:
        al_cimitero(p, inc)
    ln.incantesimi = []
    al_cimitero(p, vecchio)
    ln.counter, ln.fede = {}, None
    t = p.metti_terreno(g, lane, carta)
    t.dati["entrato_turno"] = p.turno
    p.giocatori[g].terreno_giocato = True
    emetti(p, Evento("terreno_sostituito", {"giocatore": g, "lane": lane, "vecchio": vecchio, "terreno": t}))
    return t


def rimuovi_terreno(p, g, lane, distrutto=True):
    """Regola 4.5, nell'ordine scritto: Strutture, trappole e Incantesimi al cimitero; creature coperte
    scoperte; ogni creatura in un'altra lane legale scelta dal controllore, o al cimitero; counter e Fede persi."""
    ln = p.giocatori[g].lane[lane]
    terreno = ln.terreno
    if terreno is None:
        raise AzioneIllegale(f"4.5: la lane {lane + 1} non ha un Terreno")
    for s in ln.strutture:
        al_cimitero(p, s)
    for o in (*ln.trappole, *ln.incantesimi):
        al_cimitero(p, o)
    ln.strutture, ln.trappole, ln.incantesimi = [], [], []
    for cr in ln.creature:
        cr.coperta_da = None
    al_cimitero(p, terreno)
    ln.terreno = None
    ln.counter, ln.fede = {}, None
    ln.in_rimozione = True                                 # gli inneschi possono scattare fra una creatura e l'altra
    for cr in list(ln.creature):
        if cr not in ln.creature:                          # un innesco l'ha già tolta o spostata
            continue
        legali = lane_legali(p, cr.controllore, cr.carta, movimento=True)
        if not legali:
            _muori(p, cr)
            continue
        nuova = _scegli_lane(p, cr.controllore, cr.carta, legali)
        ln.creature.remove(cr)
        p.giocatori[cr.controllore].lane[nuova].creature.append(cr)
        cr.lane = nuova
    ln.in_rimozione = False
    emetti(p, Evento("terreno_rimosso", {"giocatore": g, "lane": lane, "terreno": terreno, "distrutto": distrutto}))


# ---- Strutture -------------------------------------------------------------

def gioca_struttura(p, g, carta, lane):
    """Regole 4.6 e 4.7."""
    if carta.tipo != "Struttura":
        raise AzioneIllegale(f"4.7: {carta.nome} non è una Struttura")
    _proprio_turno(p, g, "4.7")
    controlla_struttura(p, g, carta, lane)
    paga(p, g, carta.costo)
    _togli_dalla_mano(p, g, carta)
    return entra_struttura(p, g, carta, lane)


def controlla_struttura(p, g, carta, lane):
    """Regole 4.6, 4.7 e 7.16: un proprio Terreno con almeno uno slot libero."""
    from . import keyword as kw
    kw.controlla_leggendaria(p, g, carta)
    ln = p.giocatori[g].lane[lane]
    if ln.terreno is None:
        raise AzioneIllegale(f"4.7: la lane {lane + 1} non ha un Terreno")
    if len(ln.strutture) >= ln.terreno.carta.slot:
        raise AzioneIllegale(f"4.6: la lane {lane + 1} non ha slot Struttura liberi")


def entra_struttura(p, g, carta, lane):
    """Regola 4.7: occupa uno slot. Il costo è già pagato. Se intanto lo slot non c'è più va al cimitero (None)."""
    ln = p.giocatori[g].lane[lane]
    if ln.terreno is None or len(ln.strutture) >= ln.terreno.carta.slot:
        p.giocatori[g].cimitero.append(carta)
        return None
    s = p.metti_struttura(g, lane, carta)
    emetti(p, Evento("struttura_giocata", {"giocatore": g, "lane": lane, "struttura": s}))
    return s


# Regola 4.9: carte che cambiano i colpi necessari a una Struttura: funzioni (p, struttura) -> variazione.
MODIFICHE_COLPI = []


def colpi_necessari(s, p=None):
    """Regole 4.8 e 4.9: 2 colpi, 3 per una Struttura Difensiva, almeno 1."""
    base = 3 if s.carta.difensiva else 2
    extra = sum(f(p, s) for f in MODIFICHE_COLPI) if p is not None else 0
    return max(1, base + s.colpi_extra + extra)


def colpisci_struttura(p, s, fonte):
    """Regola 4.8: un colpo è un singolo evento di danno, di qualsiasi entità e fonte."""
    s.colpi += 1
    emetti(p, Evento("struttura_colpita", {"struttura": s, "fonte": fonte}))
    if s.colpi >= colpi_necessari(s, p):
        _cade(p, s)


# Carte che impediscono di curare un oggetto: funzioni (p, oggetto) -> bool.
CURE_BLOCCATE = []


def cura_struttura(p, s):
    """Regola 4.9: curare toglie tutti i colpi subiti."""
    if any(f(p, s) for f in CURE_BLOCCATE):
        return
    s.colpi = 0


def _cade(p, s, distrutta=True):
    """Regola 4.10. distrutta: False se va al cimitero senza essere distrutta (8.9), per esempio per un mantenimento non
    pagato: non si previene e per la Fede non conta."""
    ln = p.giocatori[s.controllore].lane[s.lane]
    if s not in ln.strutture:
        return
    from . import keyword as kw
    if distrutta:
        if any(f(p, s) for f in PREVENZIONI_STRUTTURA):
            s.colpi = max(0, colpi_necessari(s, p) - 1)
            return
        kw.nota_distruzione(p, s.controllore, s.lane)
    ln.strutture.remove(s)
    s.dati["distrutta"] = distrutta
    for cr in list(s.coperte):
        scopri_forzata(p, cr)                          # 7.3, 7.25, 7.36: si scopre senza altri effetti
    s.coperte = []
    al_cimitero(p, s)
    emetti(p, Evento("struttura_caduta", {"struttura": s, "distrutta": distrutta}))


# ---- Creature --------------------------------------------------------------

def terreno_ospita(t, carta, movimento=False, ignora=False):
    """Regole 4.13 e 7.20: la carta Terreno t condivide un elemento con la creatura, che se è generica sta ovunque.
    movimento: la creatura arriva per spostamento o cambio di controllo, e il suo testo può ignorare l'identità.
    ignora: l'effetto che la muove dice di ignorare l'identità."""
    if "Può stare su qualsiasi Terreno" in carta.testo:
        return True
    marina = "Marino" in carta.keyword_stampate
    if t.terreno_marino and (marina or not t.terreno_anche_normale):       # 7.20: ospita solo creature Marine
        return marina
    return bool(t.ospita_tutti
                or marina and "creature Marine di qualsiasi identità" in t.testo       # Laghetto celeste
                or not carta.identita or carta.identita & t.identita
                or movimento and "per spostamento o controllo, ignorando l'identità di mana" in carta.testo
                or ignora
                or "Ignora l'identità di mana dei Terreni" in carta.testo)


def lane_legali(p, g, carta, movimento=False, ignora=False):
    """Regole 4.13 e 7.20: le lane con un Terreno che ospita la creatura e senza restrizioni di carta (7.2)."""
    from . import keyword as kw
    return [i for i, ln in enumerate(p.giocatori[g].lane)
            if ln.terreno is not None and terreno_ospita(ln.terreno.carta, carta, movimento, ignora)
            and all(r(p, carta, g, i) for r in kw.RESTRIZIONI_LANE)]


def gioca_creatura(p, g, carta, lane):
    """Regole 4.12-4.15."""
    if carta.tipo != "Creatura":
        raise AzioneIllegale(f"4.13: {carta.nome} non è una creatura")
    _proprio_turno(p, g, "4.13")
    controlla_lane_creatura(p, g, carta, lane)
    paga(p, g, carta.costo)
    _togli_dalla_mano(p, g, carta)
    return entra_creatura(p, g, carta, lane)


def controlla_lane_creatura(p, g, carta, lane):
    """Regole 4.13, 7.16 e 7.20."""
    from . import keyword as kw
    kw.controlla_leggendaria(p, g, carta)
    if lane not in lane_legali(p, g, carta):
        t = p.giocatori[g].lane[lane].terreno
        regola = "7.20" if t is not None and t.carta.terreno_marino else "4.13"
        raise AzioneIllegale(f"{regola}: la lane {lane + 1} non è legale per {carta.nome}")


def entra_creatura(p, g, carta, lane, token=False, keyword=()):
    """Regole 4.14, 4.15 e 4.22: entra scoperta, con mal d'evocazione. Il costo è già pagato. Se intanto la lane è rimasta
    senza Terreno non entra (4.13): la carta va al cimitero, un token non viene creato; restituisce None. keyword: quelle
    con cui entra per un effetto subìto mentre veniva giocata."""
    if p.giocatori[g].lane[lane].terreno is None:
        if not token:
            p.giocatori[g].cimitero.append(carta)
        return None
    from ..carte.registro import effetti_registrati, prendi_caratteristiche
    cr = p.metti_creatura(g, lane, carta, token=token)
    prendi_caratteristiche(cr)
    cr.keyword.update(keyword)
    nasce = getattr(effetti_registrati(carta.nome), "nasce", None)
    if nasce is not None:
        nasce(p, cr)
    aggiorna(p)                                            # attacco e vita giusti già da adesso, anche se dipendono da altro
    evento = Evento("creatura_entrata", {"giocatore": g, "lane": lane, "creatura": cr})
    accade(p, evento)
    raccolti = raccogli(p, evento)
    if vita_massima(cr) <= 0:                              # 4.17: entrata con 0 vita, muore prima degli effetti
        controlla_morti(p, [lambda p: risolvi(p, evento, raccolti)])
    else:
        risolvi(p, evento, raccolti)
    return cr


def attacco(cr):
    """Regola 4.17: l'attacco non scende sotto 0."""
    return max(0, cr.carta.attacco + cr.attacco_perm + cr.attacco_temp + cr.dati.get("aura_attacco", 0))


def vita_massima(cr):
    """Regole 4.16 e 8.1: stampata, modificatori permanenti e temporanei, auree."""
    return cr.carta.vita + cr.vita_perm + cr.vita_temp + cr.dati.get("aura_vita", 0)


def cura_creatura(p, cr, n=None):
    """Regole 4.16 e 8.7: curare toglie danno senza superare la vita massima; senza n lo toglie tutto. È una cura solo se
    c'era danno da togliere: allora segnala "creatura_curata". Restituisce il danno tolto."""
    if any(f(p, cr) for f in CURE_BLOCCATE):
        return 0
    tolto = max(0, cr.danno if n is None else min(cr.danno, n))
    if tolto:
        cr.danno -= tolto
        emetti(p, Evento("creatura_curata", {"creatura": cr, "quantita": tolto}))
    return tolto


def metti_counter(p, cr, n=1, fonte=None):
    """Regola 8.13: n counter +1/+1 messi insieme. Sono modifiche permanenti; segnala "counter_messi"."""
    from .keyword import ha_keyword
    if n <= 0 or ha_keyword(cr, "Corrotta"):               # 7.42
        return
    cr.attacco_perm += n
    cr.vita_perm += n
    cr.dati["counter_piu"] = cr.dati.get("counter_piu", 0) + n
    emetti(p, Evento("counter_messi", {"creatura": cr, "quantita": n, "fonte": fonte}))


def togli_tutti_i_counter(p, cr):
    """Regola 8.13: i counter +1/+1 si portano via le modifiche che davano; senza counter Sospensione non è più Sospesa."""
    n = cr.dati.pop("counter_piu", 0)
    cr.attacco_perm -= n
    cr.vita_perm -= n - cr.dati.pop("counter_senza_vita", 0)
    cr.counter = {}
    cr.stati.discard("Sospesa")


def controlla_morti(p, effetti=()):
    """Regola 4.17: vita 0 o meno va al cimitero, salvo le protezioni della sezione 7 (Indistruttibile, Comitato); si
    ripete finché ce ne sono. Chi è a 0 nello stesso momento lascia il campo insieme e gli effetti scattano dopo, prima
    quelli del giocatore di turno (2.3): nessuno di loro salva gli altri.
    Regola 4.9: una Struttura che ha già subito i colpi ora necessari cade.
    effetti: funzioni (p) che aspettano le morti, come gli effetti dei danni di uno scambio (5.10)."""
    from . import keyword as kw
    esaminate, dopo, effetti = set(), [], list(effetti)    # esaminate: chi resta in campo così com'è, con quella vita
    while True:
        a_zero = [cr for g in (p.giocatore_di_turno, 1 - p.giocatore_di_turno) for cr in p.creature(g)
                  if cr.dati.get("letale") or vita_massima(cr) - cr.danno <= 0
                  and (cr.uid, vita_massima(cr) - cr.danno) not in esaminate]
        if a_zero:                                         # si ripete prima degli effetti: chi esce può portarsi via un'aura
            vanno = [cr for cr in a_zero if not kw.resta_a_zero(p, cr)]
            esaminate.update((cr.uid, vita_massima(cr) - cr.danno) for cr in a_zero if cr not in vanno)
            for cr in sorted(vanno, key=lambda cr: _ordine_di_uscita(p, cr)):
                if p.trova(cr.uid) is cr:
                    kw.vita_zero(p, cr, dopo)
            aggiorna(p)
        elif effetti or dopo:
            effetti += [lambda p, e=e: risolvi(p, e, raccogli(p, e)) for e in dopo]
            dopo = []
            effetti.pop(0)(p)                              # uno alla volta: anche un effetto può uccidere
        else:
            cadute = [s for s in p.strutture() if s.uid not in esaminate and s.colpi >= colpi_necessari(s, p)]
            if not cadute:
                return
            esaminate.update(s.uid for s in cadute)
            for s in cadute:
                if p.trova(s.uid) is s:
                    _cade(p, s)


# Funzioni (p, creatura) -> True se, al posto del cimitero, un effetto chiede qualcosa a un giocatore.
SOSTITUZIONI_CHE_CHIEDONO = []


def _ordine_di_uscita(p, cr):
    """Prima chi ci va e basta, poi chi torna con Ossessione (7.21), per ultimo chi fa scegliere: così chi sceglie vede il
    campo com'è."""
    from . import keyword as kw
    if kw.ha_keyword(cr, "Ossessione"):
        return 1
    return 2 if any(f(p, cr) for f in SOSTITUZIONI_CHE_CHIEDONO) else 0


# Effetti che valgono al posto dell'andare al cimitero (4.17): funzioni (p, creatura) -> True se la creatura non ci va. Prima
# quelli della creatura stessa, poi quelli di altre carte.
SOSTITUZIONI_CIMITERO = []


def _muori(p, cr, distrutta=True, dopo=None):
    """Regole 4.17 e 4.22: i token vanno al cimitero il tempo di far scattare gli effetti, poi scompaiono.
    Qualunque via verso il cimitero passa di qui, quindi vale la sostituzione di Ossessione (7.21). distrutta: False se è
    un sacrificio o un effetto che la manda al cimitero (8.9), che per la Fede non sono distruzioni (7.8).
    dopo: la lista in cui lasciare l'evento, se altre creature stanno lasciando il campo con lei (4.17)."""
    from . import keyword as kw
    if cr.dati.pop("esilia_se_muore", None):               # 6.18: un effetto la esilia invece di farla andare al cimitero
        return esilia(p, cr, dopo=dopo)
    if kw.ossessione_ritorna(p, cr):
        return
    if any(f(p, cr) for f in SOSTITUZIONI_CIMITERO):
        return
    if distrutta:
        kw.nota_distruzione(p, cr.controllore, cr.lane)
    ln = p.giocatori[cr.controllore].lane[cr.lane]
    if cr.coperta_da is not None:
        s = p.trova(cr.coperta_da)
        if s is not None and cr in s.coperte:
            s.coperte.remove(cr)
        cr.coperta_da = None
    if cr in ln.creature:
        ln.creature.remove(cr)
    if not cr.token:
        p.giocatori[cr.proprietario].cimitero.append(cr.carta)
    _segnala(p, Evento("creatura_al_cimitero", {"creatura": cr}), dopo)     # un token scompare dopo gli effetti


def _segnala(p, evento, dopo):
    """Un'uscita dal campo. Con dopo si vede subito, ma i suoi effetti aspettano le altre uscite (4.17)."""
    if dopo is None:
        emetti(p, evento)
    else:
        accade(p, evento)
        dopo.append(evento)


def esilia(p, cr, morta=False, dopo=None):
    """Regola 6.18: la carta esce dal gioco senza passare dal cimitero (non scatta Ossessione, 7.21)."""
    ln = p.giocatori[cr.controllore].lane[cr.lane]
    scopri_forzata(p, cr)
    if cr in ln.creature:
        ln.creature.remove(cr)
    if not cr.token:
        p.giocatori[cr.proprietario].esilio.append(cr.carta)
    _segnala(p, Evento("creatura_esiliata", {"creatura": cr, "morta": morta}), dopo)       # 7.41 e 8.19


def nel_mazzo(p, cr):
    """Regola 4.17: la carta si mischia nel mazzo del proprietario invece di andare al cimitero."""
    ln = p.giocatori[cr.controllore].lane[cr.lane]
    scopri_forzata(p, cr)
    if cr in ln.creature:
        ln.creature.remove(cr)
    if not cr.token:
        mazzo = p.giocatori[cr.proprietario].mazzo
        mazzo.append(cr.carta)
        p.rng.shuffle(mazzo)
    emetti(p, Evento("creatura_nel_mazzo", {"creatura": cr}))


def torna_in_mano(p, cr):
    """Regola 4.22: la carta torna in mano al proprietario; un token scompare. Non passa dal cimitero."""
    ln = p.giocatori[cr.controllore].lane[cr.lane]
    scopri_forzata(p, cr)
    if cr not in ln.creature:
        return
    ln.creature.remove(cr)
    if not cr.token:
        p.giocatori[cr.proprietario].mano.append(cr.carta)
    emetti(p, Evento("creatura_in_mano", {"creatura": cr}))


def cambia_controllo(p, cr, nuovo, lane=None, ignora=False):
    """Regola 4.19. Restituisce False se il cambio non avviene: il nuovo controllore non ha nessun Terreno, oppure la
    creatura non è più in campo."""
    if p.trova(cr.uid) is not cr:
        return False
    if cr.controllore == nuovo:
        return True
    legali = [lane] if lane is not None else lane_legali(p, nuovo, cr.carta, movimento=True, ignora=ignora)
    if not legali:
        legali = [i for i, ln in enumerate(p.giocatori[nuovo].lane) if ln.terreno is not None]
    if not legali:
        return False
    nuova = _scegli_lane(p, nuovo, cr.carta, legali)
    scopri_forzata(p, cr)
    p.giocatori[cr.controllore].lane[cr.lane].creature.remove(cr)
    p.giocatori[nuovo].lane[nuova].creature.append(cr)
    cr.controllore, cr.lane = nuovo, nuova
    cr.mal_evocazione = True
    emetti(p, Evento("cambio_controllo", {"creatura": cr, "controllore": nuovo}))
    return True


# ---- Copertura -------------------------------------------------------------

def scopri_forzata(p, cr):
    """Regole 7.3, 7.25, 7.36: un'uscita non voluta (la Struttura cade, un effetto) non costa nulla e non
    lascia Depressa, né paga il Patto di sangue, né dà Studiata."""
    cr.stati.discard("Depressa")
    cr.dati.pop("turni_coperta", None)
    if cr.coperta_da is None:
        return
    s = p.trova(cr.coperta_da)
    if s is not None and cr in s.coperte:
        s.coperte.remove(cr)
    cr.coperta_da = None
    if s is not None:
        emetti(p, Evento("creatura_uscita", {"creatura": cr, "struttura": s}))   # uscita, volontaria o forzata


def copri(p, g, cr, s, gratis=False):
    """Regole 4.11 e 4.20: costa lo spostamento del turno e nessun mana. Se è gratis (la carta lo fa
    fare) non è un'azione del giocatore e vale in qualunque fase."""
    if not gratis:
        _proprio_turno(p, g, "4.20")
        if perche_non_si_muove(cr):
            raise AzioneIllegale(perche_non_si_muove(cr))
    if cr.controllore != g or s.controllore != g:
        raise AzioneIllegale("4.20: solo una propria creatura in una propria Struttura")
    if "Imprigionata" in cr.stati:
        raise AzioneIllegale(f"7.12: {cr.carta.nome} è Imprigionata e non entra in una Struttura")
    if cr.coperta_da is not None:
        raise AzioneIllegale(f"4.20: {cr.carta.nome} è già coperta")
    if cr.lane != s.lane:
        raise AzioneIllegale("4.20: la creatura e la Struttura devono stare nella stessa lane")
    if len(s.coperte) >= s.capienza:
        raise AzioneIllegale(f"4.11: {s.carta.nome} copre già {len(s.coperte)} creature")
    if not all(r(p, cr, s) for r in RESTRIZIONI_COPERTURA):
        raise AzioneIllegale(f"4.11: {s.carta.nome} non può coprire {cr.carta.nome}")
    if not gratis:
        usa_spostamento(p, g)
    s.coperte.append(cr)
    cr.coperta_da = s.uid
    cr.dati["turni_coperta"] = 0
    evento = Evento("creatura_coperta", {"creatura": cr, "struttura": s})
    accade(p, evento)
    raccolti = raccogli(p, evento)
    aggiorna(p)
    if vita_massima(cr) - cr.danno <= 0:                   # 4.21: da coperta ha perso il suo effetto continuo, e con lui la vita
        controlla_morti(p, [lambda p: risolvi(p, evento, raccolti)])
    else:
        risolvi(p, evento, raccolti)


def perche_non_si_muove(cr):
    """Una creatura che solo gli effetti di altre carte spostano non usa lo spostamento del turno (4.20)."""
    from ..carte.registro import e_ferma
    return f"4.20: {cr.carta.nome} può essere spostato solo da effetti di altre carte" if e_ferma(cr.carta) else None


TURNI_PATTO = 2               # 7.25


def perche_non_esce(p, cr):
    """Regole 7.12, 7.25 e 7.36: il motivo per cui una creatura coperta non può uscire di sua volontà, oppure None."""
    if "Imprigionata" in cr.stati:
        return f"7.12: {cr.carta.nome} è Imprigionata e non esce da una Struttura"
    s, passati = p.trova(cr.coperta_da), cr.dati.get("turni_coperta", 0)
    if s.dati.get("patto") and passati < TURNI_PATTO:
        return f"7.25: {cr.carta.nome} non esce dal patto prima di {TURNI_PATTO} turni coperta ({passati})"
    from .keyword import turni_di_studio
    durata = s.dati.get("turni_studio", 2)
    if s.dati.get("studia") and (passati < 1 or turni_di_studio(p, cr) < durata):
        return f"7.36: {cr.carta.nome} non esce prima di {durata} turn{'i' if durata > 1 else 'o'} di studio ({passati})"
    return None


def esce(p, cr):
    """Uscita voluta, con lo spostamento del turno o con Viaggiare: chiude il patto (7.25) e lo studio (7.36)."""
    s = p.trova(cr.coperta_da)
    patto, studia = s.dati.get("patto"), s.dati.get("studia")
    scopri_forzata(p, cr)
    if patto:                                      # 7.25: vita massima -1 (minimo 1), la vita attuale non cresce
        if vita_massima(cr) > 1:
            cr.vita_perm -= 1
            cr.danno = max(0, cr.danno - 1)
        emetti(p, Evento("patto_completato", {"creatura": cr, "struttura": s}))
    if studia:                                     # 7.36
        cr.stati.add("Studiata")
        if studia == "arti oscure":                        # 7.55
            cr.dati["arti_oscure"] = True
    emetti(p, Evento("creatura_scoperta", {"creatura": cr, "struttura": s, "studio": bool(studia)}))


def scopri(p, g, cr):
    """Regola 4.20: uscire scoperta nella stessa lane."""
    _proprio_turno(p, g, "4.20")
    if cr.controllore != g:
        raise AzioneIllegale("4.20: solo una propria creatura")
    if cr.coperta_da is None:
        raise AzioneIllegale(f"4.20: {cr.carta.nome} non è coperta")
    motivo = perche_non_si_muove(cr) or perche_non_esce(p, cr)
    if motivo:
        raise AzioneIllegale(motivo)
    depressa = "Depressa" in cr.stati
    if depressa and not puo_pagare(p, g, cr.carta.costo):
        raise AzioneIllegale(f"7.3: {cr.carta.nome} è Depressa: per uscire deve pagare di nuovo il costo")
    usa_spostamento(p, g)
    if depressa:
        paga(p, g, cr.carta.costo)
    esce(p, cr)


def creature_scoperte(p, g=None):
    """Regola 4.21: gli effetti globali e le aure colpiscono solo le creature scoperte."""
    return [cr for cr in p.creature(g) if cr.coperta_da is None]


def bersagliabile(cr):
    """Regola 4.21."""
    return cr.coperta_da is None
