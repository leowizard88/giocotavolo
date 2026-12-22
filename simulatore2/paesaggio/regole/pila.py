"""Sezione 6: Magie, tempi di gioco e pila di risposta."""
from dataclasses import dataclass, field

from ..errori import AzioneIllegale
from ..eventi import FORNITORI, Evento, emetti
from ..stato import CartaInCampo, CreaturaInCampo
from .campo import (FASI_PRINCIPALI, al_cimitero, controlla_lane_creatura, controlla_struttura,
                    entra_creatura, entra_struttura)
from .mana import aggiungi_mana, paga, paga_vita

TIPO_VOCE = {"Magia normale": "normale", "Magia rapida": "rapida", "Magia oggetto": "oggetto",
             "Magia reliquia": "reliquia", "Incantesimo": "incantesimo", "Creatura": "creatura",
             "Struttura": "struttura"}
SONO_MAGIE = ("normale", "rapida", "oggetto", "reliquia", "incantesimo")   # regola 6.1


@dataclass
class VocePila:
    g: int
    carta: object
    tipo: str
    bersagli: list
    effetto: object
    persiste: bool = True
    annullata: bool = False
    validi: list = field(default_factory=list)
    dati: dict = field(default_factory=dict)


def annuncia(p, g, carta, bersagli=(), pagamento=None, effetto=None, abilita=False, chiave_turno=None,
             persiste=True, lane=None, fonte=None):
    """Regole 6.2-6.4 e 6.6: si annuncia la carta o l'abilità e si pagano subito tutti i costi.
    pagamento: {"costo": {...}, "riduzione": n, "vita": n}. effetto(p, voce) agisce sui voce.validi."""
    tipo = "abilita" if abilita else TIPO_VOCE.get(carta.tipo)
    if tipo is None:
        raise AzioneIllegale(f"6.2: {carta.nome} ({carta.tipo}) non passa dalla pila")
    if p.trappola_in_risoluzione:
        raise AzioneIllegale("6.7: nessuno può rispondere a una Magia trappola rivelata")
    if not abilita:
        from .keyword import controlla_leggendaria
        controlla_leggendaria(p, g, carta)                 # 7.16: vale per ogni carta Leggendaria
        from ..carte.registro import puo_giocare
        puo_giocare(p, g, carta)                           # condizione di gioco scritta sulla carta
    if tipo not in ("abilita", "rapida"):
        if p.giocatore_di_turno != g or p.fase not in FASI_PRINCIPALI or p.pila:
            raise AzioneIllegale(f"6.2: {carta.nome} si gioca solo nella fase Principale o Secondaria "
                                 f"del proprio turno, a pila vuota")
    for b in bersagli:
        if not bersaglio_valido(p, b, VocePila(g, carta, tipo, [], None)):
            raise AzioneIllegale(f"8.2: {getattr(getattr(b, 'carta', b), 'nome', b)} non può essere bersaglio di {carta.nome}")
    if chiave_turno is not None and (p.turno, chiave_turno) in p.usi_turno:
        raise AzioneIllegale(f"6.4: {carta.nome} è già stata usata in questo turno")
    if tipo == "creatura":
        if lane is None:
            raise AzioneIllegale("4.13: serve la lane in cui entra la creatura")
        controlla_lane_creatura(p, g, carta, lane)
        effetto = effetto or (lambda p, v: entra_creatura(p, g, carta, lane))
    elif tipo == "struttura":
        if lane is None:
            raise AzioneIllegale("4.7: serve la lane in cui entra la Struttura")
        controlla_struttura(p, g, carta, lane)
        effetto = effetto or (lambda p, v: entra_struttura(p, g, carta, lane))
    pag = pagamento or {}
    vita = pag.get("vita", 0)
    if vita > p.giocatori[g].vita:
        raise AzioneIllegale(f"3.8: il giocatore {g} non può pagare {vita} vita")
    riduzione = pag.get("riduzione", 0)
    if not abilita:
        from ..carte.registro import riduzione_costo
        riduzione += riduzione_costo(p, g, carta)          # carte che riducono il costo (per esempio uno sconto)
    paga(p, g, pag.get("costo", {} if abilita else carta.costo), riduzione)
    if vita:
        paga_vita(p, g, vita)
    if chiave_turno is not None:
        p.usi_turno.add((p.turno, chiave_turno))
    mano = p.giocatori[g].mano
    if not abilita and carta in mano:
        mano.remove(carta)
    voce = VocePila(g, carta, tipo, list(bersagli), effetto, persiste, dati={"fonte_oggetto": fonte})
    p.pila.append(voce)
    if tipo in SONO_MAGIE:
        emetti(p, Evento("magia_giocata", {"giocatore": g, "carta": carta, "voce": voce}))
    elif tipo == "abilita":
        emetti(p, Evento("abilita_attivata", {"giocatore": g, "fonte": carta, "voce": voce,
                                                       "fonte_oggetto": fonte}))
    return voce


def abilita_di_mana(p, g, mana):
    """Regola 6.3: un'abilità che aggiunge mana non passa dalla pila."""
    aggiungi_mana(p, g, mana)


def fra_le_creature(mie=True, sue=True, giocatori=False, se=None):
    """Regola 8.2: elenco dei bersagli fra le creature (e i giocatori) che chi annuncia può scegliere. se(p, g, creatura)
    aggiunge la condizione scritta sulla carta. Fuori le coperte (4.21) e le Incorruttibili altrui (7.13)."""
    def elenco(p, g, _=None):
        fonte = VocePila(g, None, "abilita", [], None)
        out = [(c.uid,) for h, si in ((1 - g, sue), (g, mie)) if si for c in p.creature(h)
               if bersaglio_valido(p, c, fonte) and (se is None or se(p, g, c))]
        return out + ([(("g", 1 - g),), (("g", g),)] if giocatori else [])
    return elenco


def annullabili(p, g, tipi):
    """Regola 6.9: le carte avversarie che si stanno giocando adesso, di questi tipi di voce."""
    return [(("v", i),) for i, v in enumerate(p.pila) if v.g != g and v.tipo in tipi and not v.annullata]


def annulla(p, voce):
    """Regola 6.9: la carta annullata non si risolve e non entra in campo."""
    voce.annullata = True
    emetti(p, Evento("voce_annullata", {"voce": voce}))


def bersaglio_valido(p, bersaglio, fonte):
    """Regola 6.8: il bersaglio deve essere ancora in campo, non coperto e non Incorruttibile
    rispetto a una fonte avversaria."""
    if bersaglio is None:
        return False
    uid = getattr(bersaglio, "uid", None)
    if uid is not None and p.trova(uid) is not bersaglio:
        return False
    if isinstance(bersaglio, CreaturaInCampo):
        if bersaglio.coperta_da is not None:
            return False
        from .keyword import ha_keyword
        if ha_keyword(bersaglio, "Incorruttibile") and fonte.g != bersaglio.controllore:
            return False
    return True


def risolvi_cima(p):
    """Regole 6.6, 6.8-6.12: si risolve l'ultima cosa annunciata."""
    voce = p.pila.pop()
    g = voce.g
    gio = p.giocatori[g]
    eseguita = False
    if not voce.annullata:
        voce.validi = [b for b in voce.bersagli if bersaglio_valido(p, b, voce)]
        eseguita = not voce.bersagli or bool(voce.validi)
        if eseguita and voce.effetto is not None:
            for _ in range(1 + voce.dati.get("ripeti", 0)):  # una carta può risolversi più volte (Monti)
                voce.effetto(p, voce)
    if voce.tipo != "abilita":
        if not eseguita:                                   # annullata o senza bersagli validi (6.8, 6.9)
            gio.cimitero.append(voce.carta)
        elif voce.tipo in ("normale", "rapida"):           # 6.10
            gio.cimitero.append(voce.carta)
        elif voce.tipo == "reliquia" or (voce.tipo == "oggetto" and voce.persiste):   # 6.11, 6.12
            o = CartaInCampo(voce.carta, p.uid(), g, g, coperta=False)
            gio.reliquiario.append(o)
            emetti(p, Evento("oggetto_entrato", {"oggetto": o}))
        elif voce.tipo == "oggetto":
            gio.cimitero.append(voce.carta)
    emetti(p, Evento("voce_risolta", {"voce": voce, "eseguita": eseguita}))
    return voce


def _risposta(p, g):
    return p.rispondi is not None and bool(p.rispondi(p, g))


def finestra_risposte(p):
    """Regola 6.6: le risposte si alternano; quando entrambi passano uno dopo l'altro si risolve l'ultima
    cosa annunciata, e poi risponde per primo il giocatore di turno. p.rispondi(p, g) fa un gesto e restituisce
    True, oppure passa e restituisce False. Un gesto che non va nella pila (mana, 3.13) non è un passo: tocca
    ancora a chi l'ha fatto."""
    if not p.pila:
        return
    chi = 1 - p.pila[-1].g
    passati = 0
    while p.pila and p.esito is None:
        prima = len(p.pila)
        if _risposta(p, chi):
            passati = 0
            if len(p.pila) == prima:
                continue
        else:
            passati += 1
        chi = 1 - chi
        if passati == 2:
            risolvi_cima(p)
            passati = 0
            chi = p.giocatore_di_turno


def finestra_azioni(p):
    """Regole 5.9 e 6.6: una finestra in cui entrambi possono giocare rapide e abilità anche a pila vuota,
    prima di un passaggio del gioco (per esempio prima del danno). Comincia il giocatore di turno; si chiude
    quando passano entrambi di seguito con la pila vuota."""
    if p.pila:
        finestra_risposte(p)
    chi = p.giocatore_di_turno
    passati = 0
    while passati < 2 and p.esito is None:
        if _risposta(p, chi):
            finestra_risposte(p)
            passati = 0
            chi = p.giocatore_di_turno
        else:
            passati += 1
            chi = 1 - chi


# ---- Incantesimi (6.13) ----------------------------------------------------

def _lane_di(p, terreno):
    for gi in (0, 1):
        for ln in p.giocatori[gi].lane:
            if ln.terreno is terreno and terreno is not None:
                return gi, ln
    return None


def gioca_incantesimo(p, g, carta, terreno, pagamento=None):
    """Regola 6.13: si gioca su un Terreno bersaglio, proprio o avversario."""
    if carta.tipo != "Incantesimo" or carta.durata is None:
        raise AzioneIllegale(f"6.13: {carta.nome} non è un Incantesimo con una durata")
    if terreno is None or _lane_di(p, terreno) is None:
        raise AzioneIllegale("6.13: un Incantesimo si gioca su un Terreno bersaglio")
    from ..carte.registro import protegge_da
    if protegge_da(p, terreno, "Incantesimo"):
        raise AzioneIllegale(f"6.13: {terreno.carta.nome} non può essere bersaglio di Incantesimi")

    def piazza(p, voce):
        trovato = _lane_di(p, voce.validi[0])              # il Terreno bersaglio, ritrovato in questa partita
        _, ln = trovato
        inc = CartaInCampo(carta, p.uid(), g, g, coperta=False, counter={"turni": carta.durata},
                           dati={"turno_giocato": p.turno})
        ln.incantesimi.append(inc)
        emetti(p, Evento("incantesimo_piazzato", {"incantesimo": inc, "terreno": voce.validi[0]}))

    return annuncia(p, g, carta, bersagli=[terreno], pagamento=pagamento, effetto=piazza)


def _scala_incantesimi(p, evento):
    """Regola 6.13: alla fine di ogni turno del controllore del Terreno si toglie un counter. Il turno in
    cui l'Incantesimo viene giocato non conta (decisione di Leonardo)."""
    g = evento.dati["giocatore"]
    for ln in p.giocatori[g].lane:
        for inc in list(ln.incantesimi):
            if inc.dati.get("turno_giocato") == p.turno:
                continue
            inc.counter["turni"] -= 1
            if inc.counter["turni"] <= 0:
                ln.incantesimi.remove(inc)
                al_cimitero(p, inc)


def _fornitore_incantesimi(p, evento):
    if evento.tipo != "fine_turno":
        return []
    g = evento.dati["giocatore"]
    if any(ln.incantesimi for ln in p.giocatori[g].lane):
        return [(g, _scala_incantesimi)]
    return []


if _fornitore_incantesimi not in FORNITORI:
    FORNITORI.append(_fornitore_incantesimi)


# ---- Magie trappola (6.14-6.17) -------------------------------------------

def piazza_trappola(p, g, carta, lane, token=False):
    """Regole 6.14 e 6.15: coperta, su un proprio Terreno, pagando il costo al piazzamento.
    I token creati da una carta non hanno limite e non seguono i tempi di gioco."""
    if carta.tipo != "Magia trappola":
        raise AzioneIllegale(f"6.14: {carta.nome} non è una Magia trappola")
    if not token and (p.giocatore_di_turno != g or p.fase not in FASI_PRINCIPALI):
        raise AzioneIllegale("6.14: una trappola si piazza nella fase Principale o Secondaria del proprio turno")
    ln = p.giocatori[g].lane[lane]
    if ln.terreno is None:
        raise AzioneIllegale(f"6.14: la lane {lane + 1} non ha un Terreno")
    if ln.terreno.carta.senza_trappole:
        raise AzioneIllegale(f"6.14: {ln.terreno.carta.nome} è un Terreno Aperto")
    if not token and any(not t.dati.get("token") for t in ln.trappole):
        raise AzioneIllegale(f"6.14: la lane {lane + 1} ha già una Magia trappola")
    paga(p, g, carta.costo)
    mano = p.giocatori[g].mano
    if carta in mano:
        mano.remove(carta)
    t = CartaInCampo(carta, p.uid(), g, g, coperta=True, dati={"token": token})
    ln.trappole.append(t)
    emetti(p, Evento("trappola_piazzata", {"giocatore": g, "lane": lane}))
    return t


# Regola 6.16: carte che impediscono a un giocatore di rivelare le sue Magie trappola: funzioni (p, g) -> bool.
BLOCCHI_TRAPPOLE = []


def rivela_trappola(p, g, trappola, effetto, facoltativa=False, permanente=False):
    """Regole 6.7, 6.16: si risolve subito, senza risposte. "Rivela" è obbligatorio; "puoi rivelare" lo
    sceglie il controllore (p.sceglie_rivelare). Dopo l'effetto va al cimitero, salvo le permanenti."""
    if not trappola.coperta or trappola.controllore != g:
        raise AzioneIllegale("6.16: la trappola non è una trappola coperta del giocatore")
    if any(b(p, g) for b in BLOCCHI_TRAPPOLE):
        return False
    if facoltativa and p.sceglie_rivelare is not None and not p.sceglie_rivelare(p, g, trappola):
        return False
    trappola.coperta = False
    p.trappola_in_risoluzione = True
    try:
        emetti(p, Evento("trappola_rivelata", {"giocatore": g, "trappola": trappola}))
        effetto(p)
    finally:
        p.trappola_in_risoluzione = False
    if not permanente:
        for ln in p.giocatori[g].lane:
            if trappola in ln.trappole:
                ln.trappole.remove(trappola)
        al_cimitero(p, trappola)
    return True
