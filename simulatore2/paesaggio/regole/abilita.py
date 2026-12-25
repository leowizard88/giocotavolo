"""Livello che collega le carte al motore: giocare Magie, usare abilità attivate, token oggetto."""
import copy

from ..carte.registro import Attivata, effetti_di
from ..carte.token import CRISTALLO_DI_MANA
from ..errori import AzioneIllegale
from ..eventi import FORNITORI, Evento, emetti, fonte
from ..stato import CartaInCampo, CreaturaInCampo
from . import campo, keyword, mana
from .campo import FASI_PRINCIPALI
from .pila import annuncia, controlla_bersagli, gioca_incantesimo, piazza_trappola


# Regola 6.4: carte che permettono di copiare un'abilità attivata pagata con certe risorse: funzioni
# (p, g, attivata, costo) -> bool.
COPIE_ATTIVATE = []


def gioca_magia(p, g, carta, bersagli=(), pagamento=None, extra=None, lane=None, alternativo=False):
    """Regole 6.1-6.12: annuncia la Magia con l'effetto registrato. Solleva CartaNonImplementata.
    extra: la scelta per un costo aggiuntivo della carta (per esempio la creatura da sacrificare)."""
    e = effetti_di(carta.nome, p.carte)
    if e.costo_aggiuntivo is not None and not e.costo_aggiuntivo(p, g, carta, extra, None):
        raise AzioneIllegale(f"6.2: il costo aggiuntivo di {carta.nome} non è pagabile")
    if alternativo:                                        # "puoi pagare X invece del costo di mana"
        if not e.costo_alternativo or not keyword._puo_pagare_costo(p, g, e.costo_alternativo):
            raise AzioneIllegale(f"6.2: il costo alternativo di {carta.nome} non è pagabile")
        pagamento = {**(pagamento or {}), "costo": {}}
    # 6.11: una Magia oggetto va al cimitero dopo l'effetto; resta solo se il suo testo dice "Resta in campo"
    persiste = carta.tipo != "Magia oggetto" or "Resta in campo" in carta.testo
    if e.bersagli_possibili is not None and not bersagli and () not in e.bersagli_possibili(p, g, extra):
        raise AzioneIllegale(f"6.8: {carta.nome} vuole un bersaglio")
    if e.temporalizza:
        return _temporalizza(p, g, carta, e, pagamento)

    def altri_costi(voce):
        if alternativo:
            keyword._paga_costo(p, g, e.costo_alternativo, carta)
        if e.costo_aggiuntivo is not None and p.esito is None:
            e.costo_aggiuntivo(p, g, carta, extra, voce)
    voce = annuncia(p, g, carta, bersagli=bersagli, pagamento=pagamento, effetto=e.effetto, lane=lane,
                    persiste=persiste, altri_costi=altri_costi)
    return voce


def _temporalizza(p, g, carta, e, pagamento):
    """Regola 7.52: si paga e si esilia coperta; non passa dalla pila, quindi non si annulla."""
    voce = annuncia(p, g, carta, pagamento=pagamento, effetto=e.effetto)
    if voce in p.pila:
        p.pila.remove(voce)
    p.effetti.setdefault("temporalizzate", []).append([g, carta.nome, e.temporalizza])
    return voce


def _scala_temporalizzate(p, evento):
    """Regola 7.52: all'inizio di ogni proprio Mantenimento speciale si toglie un turno; tolto l'ultimo si risolve."""
    from .pila import VocePila
    attesa = p.effetti.get("temporalizzate", [])
    for x in [x for x in attesa if x[0] == evento.dati["giocatore"]]:
        x[2] -= 1
        if x[2] <= 0:
            attesa.remove(x)
            c = p.carte[x[1]]
            emetti(p, Evento("carta_rivelata", {"giocatore": x[0], "carta": c}))
            effetti_di(c.nome, p.carte).effetto(p, VocePila(x[0], c, "normale", [], None))
            p.giocatori[x[0]].cimitero.append(c)
            campo.controlla_morti(p)


FORNITORI.append(lambda p, ev: [(ev.dati["giocatore"], _scala_temporalizzate)]
                 if ev.tipo == "mantenimento_speciale" and p.effetti.get("temporalizzate") else [])


def crea_token_oggetto(p, g, carta):
    """Regola 4.22: un token oggetto (per esempio Cristallo di mana) sta nel Reliquiario (8.17), senza slot."""
    o = CartaInCampo(carta, p.uid(), g, g, coperta=False, dati={"token": True})
    p.giocatori[g].reliquiario.append(o)
    emetti(p, Evento("oggetto_entrato", {"oggetto": o}))
    return o


def crea_cristalli(p, g, n, origine=None):
    """Regola 4.22: crea n token Cristallo di mana come un solo effetto. Segnala "cristalli_creati" con l'origine,
    così una carta (Cava di cristalli) può aggiungerne uno per ogni effetto diverso da lei."""
    if n <= 0:
        return
    for _ in range(n):
        crea_token_oggetto(p, g, p.carte[CRISTALLO_DI_MANA])
    emetti(p, Evento("cristalli_creati", {"giocatore": g, "quantita": n, "origine": origine}))


def sacrifica_oggetto(p, o):
    """Un oggetto, reliquia o token lascia il campo; un token scompare (4.22)."""
    gio = p.giocatori[o.controllore]
    if o in gio.reliquiario:
        gio.reliquiario.remove(o)
    else:
        for ln in gio.lane:
            for lista in (ln.trappole, ln.incantesimi):
                if o in lista:
                    lista.remove(o)
    campo.al_cimitero(p, o)


# Regole di keyword che danno un'abilità attivata a qualunque creatura le abbia: nome della keyword -> Attivata.
ATTIVATE_DI_KEYWORD = {}


def attivate_di(p, oggetto):
    """Le abilità attivate di un oggetto in campo: quelle della carta, quelle ricevute e quelle delle keyword."""
    sue = () if oggetto.dati.get("senza_effetti") else effetti_di(oggetto.carta.nome, p.carte).attivate
    tutte = [*sue, *oggetto.dati.get("attivate_extra", ()),
             *oggetto.dati.get("attivate_turno", ())]
    if isinstance(oggetto, CreaturaInCampo):
        tutte += [a for k, a in ATTIVATE_DI_KEYWORD.items() if keyword.ha_keyword(oggetto, k)]
    return tutte


def _per_uid(x, trova):
    """Le scelte di un'abilità con gli oggetti in campo ritrovati per uid (anche dentro una coppia)."""
    if isinstance(x, tuple):
        return tuple(_per_uid(i, trova) for i in x)
    return trova(x.uid) or x if getattr(x, "uid", None) is not None else x


def usa_attivata(p, g, oggetto, nome, bersagli=(), scelte=None):
    """Regole 6.3 e 6.4: paga tutti i costi subito, poi l'abilità passa dalla pila (di mana: subito)."""
    att = next((a for a in attivate_di(p, oggetto) if a.nome == nome), None)
    if att is not None and att.bersagli_possibili is not None and not bersagli and scelte is None:
        raise AzioneIllegale(f"6.8: {nome} vuole un bersaglio")
    if att is None:
        raise AzioneIllegale(f"6.4: {oggetto.carta.nome} non ha l'abilità {nome}")
    if oggetto.controllore != g and not att.avversario:
        raise AzioneIllegale(f"6.4: {oggetto.carta.nome} non è tua")
    if isinstance(oggetto, CreaturaInCampo):
        if "Imprigionata" in oggetto.stati:
            raise AzioneIllegale(f"7.12: {oggetto.carta.nome} è Imprigionata")
        if "Sospesa" in oggetto.stati:
            raise AzioneIllegale(f"7.35: {oggetto.carta.nome} è Sospesa")
    if not att.rapida and (p.giocatore_di_turno != g or p.fase not in att.fasi):
        raise AzioneIllegale(f"6.4: {nome} si usa nelle fasi {', '.join(att.fasi)} del proprio turno")
    if att.condizione is not None and not att.condizione(p, oggetto):
        raise AzioneIllegale(f"6.4: la condizione di {nome} non è soddisfatta")
    if att.valida is not None and not att.valida(p, g, oggetto, list(bersagli), scelte):
        raise AzioneIllegale(f"6.4: la scelta per {nome} non è valida")
    chiave = (oggetto.uid, nome)
    if att.una_volta_per_turno and (p.turno, chiave) in p.usi_turno:
        raise AzioneIllegale(f"6.4: {nome} è già stata usata in questo turno")
    costo = dict(att.costo)
    if att.costo_fn is not None:
        for k, v in att.costo_fn(p, g, oggetto, bersagli).items():
            costo[k] = costo.get(k, 0) + v
    if not keyword._puo_pagare_costo(p, g, costo):
        raise AzioneIllegale(f"6.4: non puoi pagare il costo di {nome}")
    if att.costo_extra is not None and not att.costo_extra(p, g, oggetto, scelte, False):
        raise AzioneIllegale(f"6.4: il costo speciale di {nome} non è pagabile")
    if att.counter and oggetto.counter.get(att.counter, 0) < att.counter_n:
        raise AzioneIllegale(f"6.4: {oggetto.carta.nome} non ha {att.counter_n} counter {att.counter}")
    controlla_bersagli(p, g, oggetto.carta, bersagli)
    keyword._paga_costo(p, g, costo, oggetto)
    if att.costo_extra is not None:
        att.costo_extra(p, g, oggetto, scelte, True)
    if att.counter:
        oggetto.counter[att.counter] -= att.counter_n
    if att.una_volta_per_turno:
        p.usi_turno.add((p.turno, chiave))
    if att.sacrifica:
        if isinstance(oggetto, CreaturaInCampo):
            keyword.sacrifica(p, oggetto)
        else:
            sacrifica_oggetto(p, oggetto)
    if p.esito is not None:                                # 1.10: ha perso mentre pagava, l'abilità non parte
        return None

    uid = oggetto.uid
    ultimo = copy.deepcopy(oggetto, {id(oggetto.carta): oggetto.carta})   # ultima informazione se lascia il campo

    def risolvi(p, voce):
        # L'oggetto si ritrova per uid: una copia della partita (simulazioni, ripristini) non deve toccare
        # l'oggetto di un'altra copia. Se ha lasciato il campo si usa l'ultima informazione.
        o = p.trova(uid) or ultimo
        with fonte(p, o):
            att.effetto(p, o, voce, _per_uid(scelte, p.trova))

    if att.di_mana:
        risolvi(p, None)
        return None
    voce = annuncia(p, g, oggetto.carta, bersagli=bersagli, effetto=risolvi, abilita=True, fonte=oggetto)
    if any(f(p, g, att, costo) for f in COPIE_ATTIVATE):
        annuncia(p, g, oggetto.carta, bersagli=bersagli, effetto=risolvi, abilita=True, fonte=oggetto)
    return voce


def _risveglio():
    """Regola 7.29: si sceglie una creatura del proprio cimitero con almeno una lane legale (quella di chi si sacrifica
    compresa), poi si sacrifica questa; se quella scelta non è più nel cimitero non torna niente."""
    def lane(p, cr, carta):
        ln = p.giocatori[cr.controllore].lane[cr.lane]
        i = ln.creature.index(cr) if cr in ln.creature else None
        if i is not None:                                  # si guarda il campo senza la creatura da sacrificare
            ln.creature.pop(i)
        try:
            return campo.lane_legali(p, cr.controllore, carta)
        finally:
            if i is not None:
                ln.creature.insert(i, cr)

    def scelte(p, g, cr):
        nomi = dict.fromkeys(c.nome for c in p.giocatori[g].cimitero if c.tipo == "Creatura")
        return [("carta", n) for n in nomi if lane(p, cr, p.carte[n])]

    def valida(p, g, cr, bersagli, carta):
        return carta in p.giocatori[g].cimitero and carta.tipo == "Creatura" and bool(lane(p, cr, carta))

    def effetto(p, cr, voce, carta):
        g = cr.controllore
        legali = campo.lane_legali(p, g, carta)
        if carta not in p.giocatori[g].cimitero or not legali:
            return
        p.giocatori[g].cimitero.remove(carta)
        campo.entra_creatura(p, g, carta, cr.lane if cr.lane in legali else campo._scegli_lane(p, g, carta, legali))
    return Attivata("Risveglio", effetto, sacrifica=True, valida=valida, scelte_possibili=scelte)


ATTIVATE_DI_KEYWORD["Risveglio"] = _risveglio()
# Regola 7.39: senza un momento indicato si usa quando si vuole, anche nel turno avversario (6.3), e anche da coperta (4.21).
ATTIVATE_DI_KEYWORD["Viaggiare"] = Attivata(
    "Viaggiare", lambda p, cr, voce, lane: keyword.viaggia(p, cr, lane), rapida=True, una_volta_per_turno=True,
    valida=lambda p, g, cr, bersagli, lane: lane in keyword.lane_viaggio(p, cr),
    scelte_possibili=lambda p, g, cr: keyword.lane_viaggio(p, cr))


def scegli(p, g, tema, opzioni):
    """Una scelta del giocatore dentro un effetto: p.scegli(p, g, tema, opzioni), altrimenti la prima."""
    opzioni = list(opzioni)
    return p.scegli(p, g, tema, opzioni) if p.scegli is not None else opzioni[0]


def osserva(p, g, x):
    """Osserva X: il giocatore sceglie quali carte guardate mettere in fondo (di default nessuna)."""
    def in_fondo(viste):
        fondo = []
        resto = list(viste)
        while resto:
            c = scegli(p, g, "osserva_in_fondo", [None, *resto])
            if c is None:
                break
            fondo.append(c)
            resto.remove(c)
        return fondo
    keyword.osserva(p, g, x, in_fondo)


def ciclo(p, g, carta):
    """Regola 6.19: invece di giocare la carta, nella fase Principale o Secondaria del proprio turno, la si
    scarta e si creano X token Cristallo di mana. La carta va al cimitero."""
    n = carta.ciclo
    if not n:
        raise AzioneIllegale(f"6.19: {carta.nome} non ha Ciclo")
    if p.giocatore_di_turno != g or p.fase not in FASI_PRINCIPALI:
        raise AzioneIllegale("6.19: Ciclo si usa nella fase Principale o Secondaria del proprio turno")
    mano = p.giocatori[g].mano
    if carta not in mano:
        raise AzioneIllegale(f"6.19: {carta.nome} non è nella tua mano")
    mano.remove(carta)
    p.giocatori[g].cimitero.append(carta)
    crea_cristalli(p, g, n, "ciclo")
    emetti(p, Evento("ciclo", {"giocatore": g, "carta": carta}))


def usa_solace(p, g, carta, nome):
    """Regola 7.33: un'attivata con Solace si usa dal cimitero, pagando il costo; passa dalla pila."""
    e = effetti_di(carta.nome, p.carte)
    att = next((a for a in e.attivate if a.nome == nome and a.dal_cimitero), None)
    if att is None:
        raise AzioneIllegale(f"7.33: {carta.nome} non ha l'abilità Solace {nome}")
    if carta not in p.giocatori[g].cimitero:
        raise AzioneIllegale(f"7.33: {carta.nome} deve stare nel tuo cimitero per usare Solace")
    if p.giocatore_di_turno != g or p.fase not in att.fasi:
        raise AzioneIllegale(f"6.4: {nome} si usa nelle fasi {', '.join(att.fasi)} del proprio turno")
    if not keyword._puo_pagare_costo(p, g, att.costo):
        raise AzioneIllegale(f"6.4: non puoi pagare il costo di {nome}")
    keyword._paga_costo(p, g, att.costo, carta)
    return keyword.solace(p, g, carta, lambda p, voce: att.effetto(p, carta, voce, None))


def zona_del_permesso(gio, permesso):
    """Dove sta la carta di un permesso: in esilio se si gioca senza costo di mana, nel cimitero se ha un costo suo."""
    return gio.cimitero if len(permesso) > 2 else gio.esilio


def gioca_da_fuori(p, g, carta, bersagli=(), lane=None, extra=None):
    """Una carta che un effetto permette di giocare da fuori della mano nel turno `turno`: (carta, turno) dall'esilio senza
    pagarne il costo di mana, (carta, turno, costo) dal cimitero pagando quel costo. Rispetta le normali regole di tempo
    (6.2) e vale per ogni tipo di carta."""
    gio, permessi = p.giocatori[g], p.effetti.get("gratis_da_esilio", {}).get(g, [])
    permesso = next((x for x in permessi if x[0] == carta and x[1] == p.turno and carta in zona_del_permesso(gio, x)), None)
    if permesso is None:
        raise AzioneIllegale(f"6.2: {carta.nome} non si può giocare da fuori della mano ora")
    costo, zona = dict(permesso[2]) if len(permesso) > 2 else {}, zona_del_permesso(gio, permesso)
    zona.remove(carta)
    gio.mano.append(carta)
    permessi.remove(permesso)
    try:
        if carta.tipo == "Terreno":
            if not mana.puo_pagare(p, g, costo):
                raise AzioneIllegale(f"3.8: non puoi pagare {carta.nome}")
            (campo.gioca_terreno if gio.lane[lane].terreno is None else campo.sostituisci_terreno)(p, g, carta, lane)
            return mana.paga(p, g, costo, per=carta)
        if carta.tipo == "Magia trappola":
            return piazza_trappola(p, g, carta, lane, costo=costo)
        if carta.tipo == "Incantesimo":
            return gioca_incantesimo(p, g, carta, bersagli[0], pagamento={"costo": costo})
        return gioca_magia(p, g, carta, bersagli=bersagli, pagamento={"costo": costo}, extra=extra, lane=lane)
    except AzioneIllegale:                                # rifiutata prima dell'annuncio: la carta torna dov'era
        gio.mano.remove(carta)
        zona.append(carta)
        permessi.append(permesso)
        raise
