"""Livello che collega le carte al motore: giocare Magie, usare abilità attivate, token oggetto."""
from ..carte.registro import effetti_di
from ..errori import AzioneIllegale
from ..eventi import Evento, emetti
from ..stato import CartaInCampo, CreaturaInCampo
from . import campo, keyword
from .campo import FASI_PRINCIPALI
from .pila import annuncia


def gioca_magia(p, g, carta, bersagli=(), pagamento=None):
    """Regole 6.1-6.12: annuncia la Magia con l'effetto registrato. Solleva CartaNonImplementata."""
    e = effetti_di(carta.nome, p.carte)
    return annuncia(p, g, carta, bersagli=bersagli, pagamento=pagamento, effetto=e.effetto)


def crea_token_oggetto(p, g, carta):
    """Regola 4.22: un token oggetto (per esempio Cristallo di mana) sta nella zona destra, senza slot."""
    o = CartaInCampo(carta, p.uid(), g, g, coperta=False, dati={"token": True})
    p.giocatori[g].zona_destra.append(o)
    emetti(p, Evento("oggetto_entrato", {"oggetto": o}))
    return o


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
    att = next((a for a in e.attivate if a.nome == nome), None)
    if att is None:
        raise AzioneIllegale(f"6.4: {oggetto.carta.nome} non ha l'abilità {nome}")
    if oggetto.controllore != g:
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
    chiave = (oggetto.uid, nome)
    if att.una_volta_per_turno and (p.turno, chiave) in p.usi_turno:
        raise AzioneIllegale(f"6.4: {nome} è già stata usata in questo turno")
    if not keyword._puo_pagare_costo(p, g, att.costo):
        raise AzioneIllegale(f"6.4: non puoi pagare il costo di {nome}")
    keyword._paga_costo(p, g, att.costo)
    if att.una_volta_per_turno:
        p.usi_turno.add((p.turno, chiave))
    if att.sacrifica:
        if isinstance(oggetto, CreaturaInCampo):
            keyword.sacrifica(p, oggetto)
        else:
            sacrifica_oggetto(p, oggetto)

    def risolvi(p, voce):
        att.effetto(p, oggetto, voce, scelte)

    if att.di_mana:
        risolvi(p, None)
        return None
    return annuncia(p, g, oggetto.carta, bersagli=bersagli, effetto=risolvi, abilita=True)
