"""Le 7 creature Sangue approvate il 23 dicembre 2026."""
from ..regole import abilita, campo, keyword
from ..regole.campo import vita_massima
from ..regole.mana import guadagna_vita, perdi_vita
from ..regole.preparazione import pesca
from ..stato import CreaturaInCampo
from .pool import _scarta
from .registro import Attivata, EffettiCarta, carta

ABORTO, JORREN = "Aborto ambulante", "Jorren di Mira"


@carta("Ombra del notturno")
def _ombra():
    def attacca(p, cr, ev):
        if ev.dati["attaccante"] is not cr:
            return
        magie = sum(1 for c in p.giocatori[cr.controllore].mano if c.tipo.startswith("Magia"))
        cr.attacco_temp = magie - cr.carta.attacco - cr.attacco_perm - cr.dati.get("aura_attacco", 0)
    return EffettiCarta(inneschi={"attacco_dichiarato": attacca})


@carta("Don Gately")
def _don_gately():
    def muore(p, cr):
        perdi_vita(p, cr.controllore, 1)
        if p.esito is None:
            pesca(p, cr.controllore)
    return EffettiCarta(muore=muore)


@carta("Yurakren")
def _yurakren():
    def muore(p, cr):
        if p.giocatori[cr.controllore].mano:
            _scarta(p, cr.controllore)
    return EffettiCarta(muore=muore)


@carta("Zorakren")
def _zorakren():
    def muore(p, cr):
        g = cr.controllore
        guadagna_vita(p, g, 1, cr)
        coperte = [c for c in p.creature(g) if c.coperta_da is not None and "Imprigionata" not in c.stati]
        if p.esito is None and coperte:
            scelta = abilita.scegli(p, g, "zorakren", [None, *coperte])
            if scelta is not None:
                campo.scopri_forzata(p, scelta)
    return EffettiCarta(muore=muore)


@carta(ABORTO)
def _aborto():
    return EffettiCarta(mantenimento={"costo": {"vita": 1}, "tipo": "normale", "cumulativo": False,
                                      "meglio_non_pagare": True})     # per l'IA: passarla fa macinare 2 all'avversario


def _aborto_passa(p, cr):
    """Invece di andare al cimitero passa all'avversario, che sceglie la lane (4.19). Coperta non ha effetti (4.21)."""
    if cr.carta.nome != ABORTO or cr.coperta_da is not None or vita_massima(cr) <= 0:
        return False
    g = cr.controllore
    if not campo.cambia_controllo(p, cr, 1 - g):
        return False
    campo.cura_creatura(p, cr)
    keyword.macina(p, 1 - g, 2)                            # macina chi la riceve
    return True


@carta("Esiliatore")
def _esiliatore():
    def costi(p, g, e):
        return [("uid", c.uid) for c in p.creature(g) if c.carta.costo_totale >= 3]

    def bersagli(p, g, e):
        return [(c.uid,) for c in campo.creature_scoperte(p) if c.carta.costo_totale <= 3]

    def valida(p, g, e, bers, mia):
        return isinstance(mia, CreaturaInCampo) and p.trova(mia.uid) is mia and mia.controllore == g \
            and mia.carta.costo_totale >= 3 and len(bers) == 1 and isinstance(bers[0], CreaturaInCampo) \
            and bers[0] is not mia and bers[0].coperta_da is None and bers[0].carta.costo_totale <= 3

    def costo(p, g, e, mia, esegui):
        if esegui:
            campo.esilia(p, mia)
        return True

    def effetto(p, e, voce, mia):
        for cr in voce.validi:
            campo.esilia(p, cr)
    return EffettiCarta(attivate=[Attivata("esilia", effetto, una_volta_per_turno=True, valida=valida, costo_extra=costo,
                                           scelte_possibili=costi, bersagli_possibili=bersagli)])


@carta(JORREN)
def _jorren():
    return EffettiCarta()


def _jorren_per(p, cr):
    """I Jorren che possono salvare cr: non chi sta morendo con lei (4.17)."""
    return [] if cr.token else [c for c in campo.creature_scoperte(p, cr.controllore)
                                if c is not cr and c.carta.nome == JORREN and vita_massima(c) - c.danno > 0]


def _aborto_chiede(p, cr):
    return cr.carta.nome == ABORTO and cr.coperta_da is None and vita_massima(cr) > 0


def _jorren_salva(p, cr):
    """Un Jorren scoperto si sacrifica per mischiare nel mazzo un'altra creatura non token che sta per andare al cimitero."""
    g = cr.controllore
    jorren = _jorren_per(p, cr)
    if not jorren:
        return False
    p.effetti["jorren_salva"] = cr.uid                     # chi sceglie sa quale creatura salverebbe
    try:
        scelto = abilita.scegli(p, g, "jorren", [None, *jorren])
    finally:
        p.effetti.pop("jorren_salva", None)
    if scelto is None:
        return False
    campo.nel_mazzo(p, cr)
    keyword.sacrifica(p, scelto)
    guadagna_vita(p, g, 1, scelto)
    return True


campo.SOSTITUZIONI_CIMITERO += [_aborto_passa, _jorren_salva]
campo.SOSTITUZIONI_CHE_CHIEDONO += [_aborto_chiede, _jorren_per]
