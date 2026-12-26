"""Sezione 6: Magie, tempi di gioco e pila di risposta."""
from dataclasses import dataclass, field

from ..errori import AzioneIllegale
from ..eventi import FORNITORI, IN_PILA, Evento, emetti
from ..impronta import impronta
from ..stato import CartaInCampo, CreaturaInCampo
from .campo import (FASI_PRINCIPALI, al_cimitero, controlla_lane_creatura, controlla_morti, controlla_struttura,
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


def controlla_bersagli(p, g, carta, bersagli):
    """Regola 8.2: chi annuncia può scegliere solo bersagli validi in quel momento, prima di pagare i costi (6.6)."""
    for b in bersagli:
        if not bersaglio_valido(p, b, VocePila(g, carta, "abilita", [], None)):
            raise AzioneIllegale(f"8.2: {getattr(getattr(b, 'carta', b), 'nome', b)} non può essere bersaglio di {carta.nome}")


def annuncia(p, g, carta, bersagli=(), pagamento=None, effetto=None, abilita=False, chiave_turno=None,
             persiste=True, lane=None, fonte=None, altri_costi=None):
    """Regole 6.2-6.4 e 6.6: si annuncia la carta o l'abilità e si pagano subito tutti i costi, prima che scatti
    qualunque effetto. altri_costi(voce) paga quelli che non sono mana (scarti, sacrifici).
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
    if not abilita:                                        # un'abilità li ha già controllati prima di pagare i costi
        controlla_bersagli(p, g, carta, bersagli)
    if chiave_turno is not None and (p.turno, chiave_turno) in p.usi_turno:
        raise AzioneIllegale(f"6.4: {carta.nome} è già stata usata in questo turno")
    if tipo == "creatura":
        if lane is None:
            raise AzioneIllegale("4.13: serve la lane in cui entra la creatura")
        controlla_lane_creatura(p, g, carta, lane)
        effetto = effetto or (lambda p, v: entra_creatura(p, g, carta, lane, keyword=v.dati.get("keyword_entrata", ())))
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
    paga(p, g, pag.get("costo", {} if abilita else carta.costo), riduzione, per=fonte or carta)
    if vita:
        paga_vita(p, g, vita)
    if chiave_turno is not None:
        p.usi_turno.add((p.turno, chiave_turno))
    mano = p.giocatori[g].mano
    if not abilita and carta in mano:
        mano.remove(carta)
        p.giocatori[g].sconti[carta.nome] = max(0, p.giocatori[g].sconti.get(carta.nome, 0) - 1)
    voce = VocePila(g, carta, tipo, list(bersagli), effetto, persiste, dati={"fonte_oggetto": fonte})
    p.pila.append(voce)
    if altri_costi is not None:
        altri_costi(voce)
    _benedette(p, voce)
    if tipo in SONO_MAGIE:
        emetti(p, Evento("magia_giocata", {"giocatore": g, "carta": carta, "voce": voce}))
    elif tipo == "abilita":
        emetti(p, Evento("abilita_attivata", {"giocatore": g, "fonte": carta, "voce": voce,
                                                       "fonte_oggetto": fonte}))
    return voce


def _benedette(p, voce):
    """Regola 7.48: bersaglio di un'altra carta."""
    from .keyword import ha_keyword
    from .mana import guadagna_vita
    for b in voce.bersagli:
        if isinstance(b, CreaturaInCampo) and voce.dati.get("fonte_oggetto") is not b and ha_keyword(b, "Benedetta"):
            guadagna_vita(p, b.controllore, 1)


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
        from .keyword import ha_keyword
        if bersaglio.coperta_da is not None and not ha_keyword(bersaglio, "Insonnia"):       # 7.47
            return False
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
    if voce.tipo not in ("abilita", "innesco"):            # solo le carte giocate vanno in una zona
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


def finestra_risposte(p, base=0):
    """Regola 6.6: le risposte si alternano; quando entrambi passano uno dopo l'altro si risolve l'ultima
    cosa annunciata, e poi risponde per primo il giocatore di turno. p.rispondi(p, g) fa un gesto e restituisce
    True, oppure passa e restituisce False. Un gesto che non va nella pila (mana, 3.13) non è un passo: tocca
    ancora a chi l'ha fatto. base: quante voci stavano già nella pila sotto quella da risolvere e restano lì (un Innesco
    scattato mentre qualcos'altro è annunciato)."""
    if len(p.pila) <= base:
        return
    chi = 1 - p.pila[-1].g
    passati = 0
    while len(p.pila) > base and p.esito is None:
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
            _dopo(p)
            passati = 0
            chi = p.giocatore_di_turno
        else:
            passati += 1
            chi = 1 - chi


def finestra_fine_fase(p):
    """Regola 6.2: chi è di turno ha finito la fase; prima che si passi alla successiva l'avversario può giocare una
    rapida o un'abilità a pila vuota. True se l'ha fatto: la fase continua, e chi è di turno può agire ancora."""
    if p.esito is not None or not _risposta(p, 1 - p.giocatore_di_turno):
        return False
    finestra_risposte(p)
    _dopo(p)
    return True


def _dopo(p):
    """Dopo una finestra a pila vuota in cui qualcuno ha agito: morti (4.17) e fine della partita."""
    from .preparazione import controlla_fine
    controlla_morti(p)
    controlla_fine(p)


# ---- Inneschi nella pila (6.6) ----------------------------------------------

MAX_VOCI_INNESCHI = 12         # limite tecnico: oltre, gli Inneschi si risolvono senza finestra


def _qualcuno_risponde(p, voce_g):
    """Se vale la pena aprire una finestra: una trappola che ascolta gli Inneschi, oppure una risposta possibile."""
    from ..carte.registro import trappola_in_ascolto
    if trappola_in_ascolto(p, 1 - voce_g, "innesco_scattato"):
        return True
    if p.rispondi is None:
        return False
    from ..azioni import risposte_utili
    return any(risposte_utili(p, g) for g in (1 - voce_g, voce_g))


def _fa_qualcosa(p, evento, innesco):
    """Se l'effetto cambierebbe qualcosa adesso, provato su una copia. Un effetto a caso (un dado) conta sempre: dire di no
    quando il tiro va a vuoto lo svelerebbe prima."""
    w, (inn, ev) = p.copia_nuda((innesco, evento))
    prima, dado = impronta(w), w.rng.getstate()
    try:
        inn(w, ev)
    except AzioneIllegale:
        return False
    return w.rng.getstate() != dado or impronta(w) != prima


def _risolvi_innesco(p, voce):
    """Regola 6.8: se il bersaglio scelto quando è scattato non è più valido, l'effetto su di lui non avviene."""
    inn = voce.dati["innesco"]
    scelta = inn.scelta if isinstance(inn.scelta, tuple) else (inn.scelta,)
    if any(getattr(b, "uid", None) is not None and not bersaglio_valido(p, b, voce) for b in scelta):
        inn.scelta = tuple(None if getattr(b, "uid", None) is not None and not bersaglio_valido(p, b, voce) else b
                           for b in scelta)
        if len(scelta) == 1:
            inn.scelta = inn.scelta[0]
    inn(p, voce.dati["evento"])


def innesco_in_pila(p, evento, innesco):
    """Regola 6.6: un Innesco che scatta si annuncia, l'altro può rispondere, poi si risolve. Ciò che era già nella pila
    resta sotto. Se nessuno può rispondere, o l'effetto non farebbe niente, si risolve subito (False: lo fa `emetti`)."""
    g = innesco.oggetto.controllore
    if len(p.pila) >= MAX_VOCI_INNESCHI or not _qualcuno_risponde(p, g) or not _fa_qualcosa(p, evento, innesco):
        return False
    innesco.annuncia(p)
    base = len(p.pila)
    voce = VocePila(g, innesco.oggetto.carta, "innesco", [], _risolvi_innesco,
                    dati={"fonte_oggetto": innesco.oggetto, "innesco": innesco, "evento": evento})
    p.pila.append(voce)
    trappola, p.trappola_in_risoluzione = p.trappola_in_risoluzione, False     # 6.7: una trappola può innescare altri
    try:                                                                       # effetti, e a quelli si risponde
        emetti(p, Evento("innesco_scattato", {"giocatore": g, "fonte": voce.carta, "voce": voce,
                                              "fonte_oggetto": innesco.oggetto}))
        finestra_risposte(p, base)
    finally:
        p.trappola_in_risoluzione = trappola
    return True


if innesco_in_pila not in IN_PILA:
    IN_PILA.append(innesco_in_pila)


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
    cui l'Incantesimo viene giocato non conta (decisione sul regolamento)."""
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

def piazza_trappola(p, g, carta, lane, token=False, costo=None):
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
    paga(p, g, carta.costo if costo is None else costo, per=carta)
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
        emetti(p, Evento("trappola_rivelata", {"giocatore": g, "trappola": trappola, "permanente": permanente}))
        effetto(p)
    finally:
        p.trappola_in_risoluzione = False
    if not permanente:
        for ln in p.giocatori[g].lane:
            if trappola in ln.trappole:
                ln.trappole.remove(trappola)
        al_cimitero(p, trappola)
    return True
