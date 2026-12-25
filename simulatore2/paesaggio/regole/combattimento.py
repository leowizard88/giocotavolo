"""Sezione 5: combattimento."""
from dataclasses import dataclass

from ..dati import GENERICO
from ..errori import AzioneIllegale
from ..eventi import FORNITORI, Evento, emetti
from .campo import attacco, colpisci_struttura, controlla_morti, vita_massima
from .keyword import infliggi_danno
from .mana import guadagna_vita
from .pila import finestra_azioni
from .preparazione import controlla_fine

NON_ATTACCANO = frozenset({"Pacifizzata", "Sospesa", "Imprigionata"})   # 5.2
NON_DIFENDONO = frozenset({"Sospesa", "Imprigionata"})                  # 5.8


@dataclass
class DichiarazioneAttacco:
    """Regola 5.6: un attaccante, la lane che attacca e il bersaglio ("giocatore" o l'uid di una Struttura)."""
    attaccante_uid: int
    lane: int
    bersaglio: object = "giocatore"
    annullato: bool = False
    cieco: bool = False            # 7.51: colpisce chi lo ha dichiarato, nessuno difende


def attaccanti_possibili(p, g):
    """Regola 5.2: scoperta, senza mal d'evocazione, non Sospesa, Imprigionata o Pacifizzata."""
    return [cr for cr in p.creature(g)
            if cr.coperta_da is None and not cr.mal_evocazione and not (cr.stati & NON_ATTACCANO)
            and not _ha(cr, "Solo difendere") and not al_limite(cr)]


def al_limite(cr):
    """Regola 7.41: una Liminale a 0 vita non attacca."""
    return _ha(cr, "Liminale") and vita_massima(cr) - cr.danno <= 0


def _difende_coperta(p, cr):
    """Una Struttura può lasciar difendere le creature che copre."""
    s = p.trova(cr.coperta_da)
    return s is not None and s.controllore == cr.controllore and bool(s.dati.get("difendono_coperte"))


def _ha(cr, nome):
    from .keyword import ha_keyword
    return ha_keyword(cr, nome) or (nome in cr.stati)


def difensori_possibili(p, dichiarazione):
    """Regola 5.8 con 7.10 (Furtivo), 7.34 (Sorpassare) e 7.37 (Trascendenza): scoperta, nella lane
    attaccata, non Sospesa né Imprigionata, non ha già difeso."""
    cr = p.trova(dichiarazione.attaccante_uid)
    if dichiarazione.cieco:                                # 7.51
        return []
    sorpassa = _ha(cr, "Sorpassare")
    avversario = p.giocatori[1 - cr.controllore]
    res = []
    for c in avversario.lane[dichiarazione.lane].creature:
        trincea = c.coperta_da is not None and _difende_coperta(p, c)
        if c.coperta_da is not None and not trincea or (c.stati & NON_DIFENDONO) or c.ha_difeso \
                or _ha(c, "Non può difendere"):
            continue
        if sorpassa and not trincea and not _ha(c, "Presagio"):
            continue
        if p.formato.attacco_stanca and c.dati.get("attacco_turno", -2) == p.turno - 1:
            continue
        if _ha(cr, "Trascendenza") and not _ha(c, "Trascendenza") and not _ha(c, "Presagio"):
            continue
        if _ha(c, "Furtivo") and cr.lane != c.lane:
            continue
        res.append(c)
    return res


def innesca_trappole(p, evento):
    """Le Magie trappola della lane attaccata non scattano per l'attacco di un Sorpassare (7.34) né per un attacco che nel
    frattempo è finito: annullato, oppure con l'attaccante Sospeso o fuori dal campo (5.7)."""
    cr = evento.dati["attaccante"]
    return not (evento.dati["sorpassare"] or evento.dati["attacco"].annullato or "Sospesa" in cr.stati
                or p.trova(cr.uid) is not cr)


# Regola 5.2: carte che vietano o rendono costoso dichiarare un attaccante.
RESTRIZIONI_ATTACCO = []     # funzioni (p, g, creatura, dichiarazione) -> bool: True se non può attaccare
COSTI_ATTACCO = []           # funzioni (p, g, creatura) -> costo (dict) da pagare per dichiararla


def _controlla_dichiarazione(p, g, cr, d):
    if any(f(p, g, cr, d) for f in RESTRIZIONI_ATTACCO):
        raise AzioneIllegale(f"5.2: un effetto impedisce a {cr.carta.nome} di attaccare")
    if "Attacca solo la lane avversaria di fronte" in cr.carta.testo and d.lane != cr.lane:
        raise AzioneIllegale(f"5.3: {cr.carta.nome} attacca solo la lane di fronte a sé")
    arciere = "Non può attaccare la lane centrale" in cr.carta.testo
    if arciere:
        ok = d.lane == cr.lane if cr.lane != 1 else d.lane in (0, 2)
        if d.lane == 1 or not ok:
            raise AzioneIllegale(f"5.3: {cr.carta.nome} non può attaccare la lane {d.lane + 1}")
    elif cr.lane == 1 and d.lane in (0, 2) and any(
            c.coperta_da is None and "Un attaccante avversario nella lane centrale può attaccare questa creatura"
            in c.carta.testo for c in p.giocatori[1 - g].lane[d.lane].creature):
        pass                                               # l'Arciere in una lane laterale può essere attaccato
    elif d.lane != cr.lane and not _ha(cr, "Furtivo"):
        da = p.giocatori[g].lane[cr.lane].terreno
        laterale = da is not None and abs(d.lane - cr.lane) == 1 \
            and "possono attaccare anche le lane adiacenti" in da.carta.testo
        if not laterale:
            raise AzioneIllegale(f"5.3: {cr.carta.nome} attacca la lane di fronte a sé, non la {d.lane + 1}")
    terreno = p.giocatori[1 - g].lane[d.lane].terreno
    if terreno is not None and "Solo creature con Trascendenza possono attaccare questa lane" in terreno.carta.testo \
            and not _ha(cr, "Trascendenza"):
        raise AzioneIllegale(f"7.37: solo creature con Trascendenza attaccano la lane {d.lane + 1}")
    if d.bersaglio != "giocatore":
        if _ha(cr, "Sorpassare"):
            raise AzioneIllegale("7.34: chi ha Sorpassare attacca direttamente il giocatore, non una Struttura")
        if not any(s.uid == d.bersaglio for s in p.giocatori[1 - g].lane[d.lane].strutture):
            raise AzioneIllegale("5.14: il bersaglio deve essere una Struttura della lane attaccata")


def svolgi_combattimento(p, dichiarazioni, scelte_difesa, ordine=None, g=None):
    """Regole 5.1-5.14. scelte_difesa: dizionario {uid attaccante: difensore} oppure funzione
    (p, attacchi) -> dizionario, chiamata dopo gli effetti dell'attacco. ordine: gli uid degli attaccanti
    nell'ordine scelto dal giocatore di turno per i danni (5.10); se manca lo si chiede al momento dei danni
    (p.ordina_scambi), e chi non sceglie segue l'ordine della dichiarazione."""
    g = p.giocatore_di_turno if g is None else g
    if g != p.giocatore_di_turno or p.fase != "combattimento":
        raise AzioneIllegale("5.1: si combatte solo nella fase Combattimento del proprio turno")
    if (p.turno, "combattimento") in p.usi_turno:
        raise AzioneIllegale("5.1: c'è una sola fase Combattimento per turno")
    dichiarazioni = tuple(dichiarazioni)                   # 5.6: dopo la dichiarazione niente cambia
    possibili = {c.uid: c for c in attaccanti_possibili(p, g)}
    visti = set()
    for d in dichiarazioni:
        if d.attaccante_uid in visti:
            raise AzioneIllegale(f"5.6: l'attaccante {d.attaccante_uid} è dichiarato due volte")
        visti.add(d.attaccante_uid)
        cr = possibili.get(d.attaccante_uid)
        if cr is None:
            raise AzioneIllegale(f"5.2: la creatura {d.attaccante_uid} non può attaccare")
        _controlla_dichiarazione(p, g, cr, d)
    for cr in possibili.values():                          # 7.9: Furiosa attacca se può
        if _ha(cr, "Furiosa") and cr.uid not in visti:
            raise AzioneIllegale(f"7.9: {cr.carta.nome} è Furiosa e deve attaccare")
    for d in dichiarazioni:
        possibili[d.attaccante_uid].dati["attacco_turno"] = p.turno
    from . import keyword as _kw
    totale = {}
    for d in dichiarazioni:
        for f in COSTI_ATTACCO:
            for k, n in f(p, g, possibili[d.attaccante_uid]).items():
                totale[k] = totale.get(k, 0) + n
    if totale and _kw.puo_pagare_ora(p, g, totale, None) is None:
        raise AzioneIllegale(f"5.2: non puoi pagare il costo per dichiarare gli attaccanti {totale}")
    limite = min((n for (t, gi), n in p.limiti_attacco.items() if t == p.turno and gi == g), default=None)
    if limite is not None and len(dichiarazioni) > limite:
        raise AzioneIllegale(f"5.5: un effetto limita gli attaccanti a {limite}")
    uids = [d.attaccante_uid for d in dichiarazioni]
    if ordine is not None:
        _controlla_ordine(p, ordine, uids)
    if totale:
        _kw._paga_costo(p, g, totale)
    p.usi_turno.add((p.turno, "combattimento"))
    p.attacchi_in_corso = [(d.attaccante_uid, d.lane) for d in dichiarazioni]
    p.scambi = []
    try:
        _combatti(p, g, dichiarazioni, possibili, scelte_difesa, ordine)
    finally:
        p.attacchi_in_corso = []
        for cr in p.creature():
            cr.ha_difeso = False


def attaccano_prima(p, uids):
    """Regola 5.10: gli attaccanti che una carta obbliga ad attaccare prima degli altri."""
    return [u for u in uids if "Deve attaccare prima delle altre tue creature" in p.trova(u).carta.testo]


def _controlla_ordine(p, ordine, uids):
    prima = attaccano_prima(p, uids)
    if sorted(ordine) != sorted(uids):
        raise AzioneIllegale("5.10: l'ordine dei danni deve elencare tutti e soli gli attaccanti")
    if prima and set(ordine[:len(prima)]) != set(prima):
        raise AzioneIllegale("5.10: una creatura che deve attaccare prima attacca prima delle altre")


def _ordine_dei_danni(p, g, validi, difese):
    """Regola 5.10: gli scambi si risolvono nell'ordine scelto adesso dal giocatore di turno, dopo difese e risposte."""
    uids = [u for u in validi if p.trova(u) is not None]
    prima = attaccano_prima(p, uids)
    ordine = prima + [u for u in uids if u not in prima]
    if p.ordina_scambi is None or len(ordine) < 2:
        return ordine

    def prova(altro):
        w = p.copia_nuda()
        _danni(w, g, altro, validi, difese)
        return w
    scelto = list(p.ordina_scambi(p, g, list(ordine), prova))
    _controlla_ordine(p, scelto, ordine)
    return scelto


def _combatti(p, g, dichiarazioni, possibili, scelte_difesa, ordine):
    if not _ondata(p, g, dichiarazioni, possibili, scelte_difesa, ordine, 0):
        return
    # Regola 7.6: dopo tutti i primi scambi, il secondo attacco di chi ha Doppio colpo (passi 5.7 a 5.12).
    # Un attacco annullato (5.7) non ne ha un secondo: chi paga per Educazione li annulla tutti e due (7.40).
    doppi = [d for d in dichiarazioni if d.attaccante_uid in possibili and not d.annullato
             and _attacca_ancora(p, possibili, d)
             and _ha(possibili[d.attaccante_uid], "Doppio colpo")]
    if doppi:
        secondi = []
        for d in doppi:
            bers = d.bersaglio
            if bers != "giocatore" and not any(s.uid == bers for s in p.giocatori[1 - g].lane[d.lane].strutture):
                bers = "giocatore"                         # la Struttura è caduta
            secondi.append(DichiarazioneAttacco(d.attaccante_uid, d.lane, bers, d.annullato))
        if not _ondata(p, g, secondi, possibili, scelte_difesa, None if ordine is None else [d.attaccante_uid for d in secondi], 1):
            return
    emetti(p, Evento("fine_combattimento", {"giocatore": g, "scambi": list(p.scambi)}))   # passo 6 (5.13)


def _attacca_ancora(p, possibili, d):
    """Regola 5.7: se l'attaccante ha lasciato il campo o è stato Sospeso, il suo attacco finisce senza danno."""
    cr = possibili[d.attaccante_uid]
    return p.trova(d.attaccante_uid) is cr and cr.controllore == p.giocatore_di_turno and "Sospesa" not in cr.stati


COSTO_EDUCAZIONE = {GENERICO: 2}                           # 7.40: 2 mana di qualsiasi tipo


def _educazione(p, ev):
    """Regola 7.40: nel passo 2, prima di scegliere i difensori, chi è attaccato può pagare 2 mana per annullare."""
    from . import keyword as kw
    d, cr, g = ev.dati["attacco"], ev.dati["attaccante"], 1 - ev.dati["giocatore"]
    if d.annullato or not _ha(cr, "Educazione") or p.trova(cr.uid) is not cr:
        return
    if kw.puo_pagare_ora(p, g, COSTO_EDUCAZIONE, cr) is None:
        return
    if p.sceglie_pagare is not None and not p.sceglie_pagare(p, g, cr):
        return
    kw._paga_costo(p, g, COSTO_EDUCAZIONE, cr)
    d.annullato = True
    emetti(p, Evento("attacco_annullato", {"attacco": d, "attaccante": cr, "giocatore": g}))


def _fornitore_educazione(p, evento):
    if evento.tipo != "attacco_dichiarato" or not _ha(evento.dati["attaccante"], "Educazione"):
        return []
    return [(evento.dati["giocatore"], _educazione)]


if _fornitore_educazione not in FORNITORI:
    FORNITORI.append(_fornitore_educazione)


def _ondata(p, g, dichiarazioni, possibili, scelte_difesa, ordine, w):
    """Passi 5.7-5.12 per un attacco (w=0) o per il secondo attacco di Doppio colpo (w=1).
    Restituisce False se la partita è finita."""
    for d in dichiarazioni:                                # passo 2, effetti dell'attacco (5.7)
        cr = possibili[d.attaccante_uid]
        emetti(p, Evento("attacco_dichiarato", {"attacco": d, "attaccante": cr, "giocatore": g,
                                                "lane": d.lane, "secondo": bool(w),
                                                "sorpassare": _ha(cr, "Sorpassare")}))
        if p.esito is not None:
            return False
    for lane in range(3):                                  # chi guarda gli attacchi a una lane tutti insieme (7.34)
        insieme = [d for d in dichiarazioni if d.lane == lane and not d.annullato and not d.cieco and _attacca_ancora(p, possibili, d)
                   and not _ha(possibili[d.attaccante_uid], "Sorpassare")]
        if insieme:
            emetti(p, Evento("lane_attaccata", {"giocatore": g, "lane": lane, "attacchi": insieme}))
            if p.esito is not None:
                return False
    controlla_morti(p)
    if controlla_fine(p) is not None:
        return False
    validi = {d.attaccante_uid: d for d in dichiarazioni
              if not d.annullato and _attacca_ancora(p, possibili, d)}
    difese = {}                                            # passo 3, difensori (5.8)
    if validi:
        callable_ = callable(scelte_difesa)
        scelte = scelte_difesa(p, list(validi.values())) if callable_ else scelte_difesa
        scelti = []
        for uid, d in validi.items():
            scelta = scelte.get(uid)
            if isinstance(scelta, (list, tuple)):
                massimo = 2 if _ha(possibili[uid], "Doppio colpo") else 1
                if len(scelta) > massimo:
                    raise AzioneIllegale("5.8: contro ogni attacco difende al massimo una creatura")
                i = 0 if callable_ else w
                scelta = scelta[i] if len(scelta) > i else None
            elif w and not callable_:
                scelta = None                              # un solo difensore indicato: vale per il primo attacco
            if scelta is None:
                continue
            if scelta.ha_difeso:
                regola = "7.6" if w else "5.8"
                raise AzioneIllegale(f"{regola}: {scelta.carta.nome} ha già difeso in questo combattimento")
            if _ha(possibili[uid], "Sorpassare") and not any(c is scelta for c in difensori_possibili(p, d)):
                raise AzioneIllegale("7.34: contro un attaccante con Sorpassare nessuno può difendere")
            if not any(c is scelta for c in difensori_possibili(p, d)):
                raise AzioneIllegale(f"5.8: {scelta.carta.nome} non può difendere questo attacco")
            scelta.ha_difeso = True
            difese[uid] = scelta.uid
            scelti.append((scelta, possibili[uid], d.lane))
        for scelta, cr, lane in scelti:                    # le difese si scelgono tutte insieme, poi scattano gli effetti
            emetti(p, Evento("difensore_scelto", {"difensore": scelta, "attaccante": cr, "giocatore": 1 - g, "lane": lane}))
    finestra_azioni(p)                                     # passo 4, risposte (5.9)
    if p.esito is not None:
        return False
    if ordine is None:
        ordine = _ordine_dei_danni(p, g, validi, difese)
    return _danni(p, g, ordine, validi, difese)


def _danni(p, g, ordine, validi, difese):
    """Passo 5, danno, uno scambio alla volta (5.10-5.12). Gli oggetti si cercano per uid: vale anche su una copia della
    partita. Restituisce False se la partita è finita."""
    for uid in ordine:
        d = validi.get(uid)
        cr = p.trova(uid)
        if d is None or cr is None or cr.controllore != g:  # 5.11: l'attaccante ha lasciato il campo o cambiato controllo
            continue
        if uid in difese:
            dif = p.trova(difese[uid])
            if dif is not None and (dif.coperta_da is None or _difende_coperta(p, dif)) and dif.controllore != g:
                _scambio(p, cr, dif)
                if attacco(cr) > 0 or attacco(dif) > 0:
                    p.scambi.append((cr, d.lane))
        else:
            _non_difeso(p, g, cr, d)
            if attacco(cr) > 0 and d.bersaglio == "giocatore":
                p.scambi.append((cr, d.lane))
        controlla_morti(p)                                 # 5.12
        if controlla_fine(p) is not None:
            return False
    return True


def _scambio(p, cr, dif):
    """Regole 5.10 e 7.26: danno a vicenda nello stesso momento; con Primo colpo prima chi lo ha, e se
    l'avversario muore non c'è danno di risposta. L'eccesso si perde."""
    primo_cr, primo_dif = _ha(cr, "Primo colpo"), _ha(dif, "Primo colpo")
    da_cr, da_dif = attacco(cr), attacco(dif)
    if primo_cr == primo_dif:
        infliggi_danno(p, cr, dif, da_cr, combattimento=True)
        infliggi_danno(p, dif, cr, da_dif, combattimento=True)
        return
    prima, seconda, n1, n2 = (cr, dif, da_cr, da_dif) if primo_cr else (dif, cr, da_dif, da_cr)
    di = seconda.controllore
    infliggi_danno(p, prima, seconda, n1, combattimento=True)
    controlla_morti(p)
    if p.trova(seconda.uid) is seconda and (seconda.coperta_da is None or _difende_coperta(p, seconda)) \
            and seconda.controllore == di:
        infliggi_danno(p, seconda, prima, n2, combattimento=True)


def _non_difeso(p, g, cr, d):
    """Regole 5.10, 5.11, 5.14 e 7.7."""
    n = attacco(cr)
    if d.cieco:                                            # 7.51
        g, d = 1 - g, DichiarazioneAttacco(d.attaccante_uid, d.lane)
    if d.bersaglio != "giocatore":
        s = next((s for s in p.giocatori[1 - g].lane[d.lane].strutture if s.uid == d.bersaglio), None)
        if s is not None:
            if n >= 1:
                colpisci_struttura(p, s, cr)
            return
    if n > 0:                                              # 5.15: danno diretto
        gio = p.giocatori[1 - g]
        gio.vita -= n
        if _ha(cr, "Drenaggio"):                           # 7.7: vale anche per il danno diretto
            guadagna_vita(p, cr.controllore, n, cr, controlla=False)
        emetti(p, Evento("danno_diretto", {"fonte": cr, "giocatore": 1 - g, "quantita": n}))
        emetti(p, Evento("vita_persa", {"giocatore": 1 - g, "quantita": n, "pagata": False}))
