"""Livello che collega le carte al motore: giocare Magie, usare abilità attivate, token oggetto."""
import copy

from ..carte.registro import effetti_di
from ..carte.token import CRISTALLO_DI_MANA
from ..errori import AzioneIllegale
from ..eventi import Evento, emetti
from ..stato import CartaInCampo, CreaturaInCampo
from . import campo, keyword
from .campo import FASI_PRINCIPALI
from .pila import annuncia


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
    persiste = carta.tipo != "Magia oggetto" or "Resta in campo" in carta.testo     # 6.12: solo se il testo lo dice
    voce = annuncia(p, g, carta, bersagli=bersagli, pagamento=pagamento, effetto=e.effetto, lane=lane,
                    persiste=persiste)
    if alternativo:
        keyword._paga_costo(p, g, e.costo_alternativo)
    if e.costo_aggiuntivo is not None:
        e.costo_aggiuntivo(p, g, carta, extra, voce)
    return voce


def crea_token_oggetto(p, g, carta):
    """Regola 4.22: un token oggetto (per esempio Cristallo di mana) sta nella zona destra, senza slot."""
    o = CartaInCampo(carta, p.uid(), g, g, coperta=False, dati={"token": True})
    p.giocatori[g].zona_destra.append(o)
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
    if o in gio.zona_destra:
        gio.zona_destra.remove(o)
    else:
        for ln in gio.lane:
            for lista in (ln.trappole, ln.incantesimi):
                if o in lista:
                    lista.remove(o)
    campo.al_cimitero(p, o)


def usa_attivata(p, g, oggetto, nome, bersagli=(), scelte=None):
    """Regole 6.3 e 6.4: paga tutti i costi subito, poi l'abilità passa dalla pila (di mana: subito)."""
    e = effetti_di(oggetto.carta.nome, p.carte)
    tutte = [*e.attivate, *oggetto.dati.get("attivate_extra", ()), *oggetto.dati.get("attivate_turno", ())]
    att = next((a for a in tutte if a.nome == nome), None)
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
    keyword._paga_costo(p, g, costo)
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

    uid = oggetto.uid
    ultimo = copy.deepcopy(oggetto, {id(oggetto.carta): oggetto.carta})   # ultima informazione se lascia il campo

    def risolvi(p, voce):
        # L'oggetto si ritrova per uid: una copia della partita (simulazioni, ripristini) non deve toccare
        # l'oggetto di un'altra copia. Se ha lasciato il campo si usa l'ultima informazione.
        att.effetto(p, p.trova(uid) or ultimo, voce, scelte)

    if att.di_mana:
        risolvi(p, None)
        return None
    voce = annuncia(p, g, oggetto.carta, bersagli=bersagli, effetto=risolvi, abilita=True, fonte=oggetto)
    if any(f(p, g, att, costo) for f in COPIE_ATTIVATE):
        annuncia(p, g, oggetto.carta, bersagli=bersagli, effetto=risolvi, abilita=True, fonte=oggetto)
    return voce


def scegli(p, g, tema, opzioni):
    """Una scelta del giocatore dentro un effetto: p.scegli(p, g, tema, opzioni), altrimenti la prima."""
    opzioni = list(opzioni)
    return p.scegli(p, g, tema, opzioni) if p.scegli is not None else opzioni[0]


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
    keyword._paga_costo(p, g, att.costo)
    return keyword.solace(p, g, carta, lambda p, voce: att.effetto(p, carta, voce, None))


def gioca_gratis_da_esilio(p, g, carta, bersagli=(), lane=None):
    """Una carta esiliata con il permesso di giocarla senza pagarne il costo di mana nel turno `turno`
    (p.effetti["gratis_da_esilio"][g]); rispetta le normali regole di tempo."""
    permessi = p.effetti.get("gratis_da_esilio", {}).get(g, [])
    voce_permesso = next((x for x in permessi if x[0] == carta and x[1] == p.turno), None)
    if voce_permesso is None or carta not in p.giocatori[g].esilio:
        raise AzioneIllegale(f"6.2: {carta.nome} non si può giocare gratis dall'esilio ora")
    p.giocatori[g].esilio.remove(carta)
    p.giocatori[g].mano.append(carta)
    permessi.remove(voce_permesso)
    try:
        return gioca_magia(p, g, carta, bersagli=bersagli, pagamento={"costo": {}}, lane=lane)
    except Exception:
        p.giocatori[g].mano.remove(carta)
        p.giocatori[g].esilio.append(carta)
        permessi.append(voce_permesso)
        raise
