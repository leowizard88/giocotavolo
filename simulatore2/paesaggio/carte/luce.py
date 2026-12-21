"""Starter Luce (Task 13)."""
from ..eventi import Evento, emetti
from ..regole import abilita, campo, keyword
from ..regole.mana import aggiungi_mana, guadagna_vita, identita_di
from ..regole.preparazione import Esito
from ..stato import CreaturaInCampo
from .registro import Attivata, EffettiCarta, Modificatore, carta


def _pos(p, t):
    for g in (0, 1):
        for i, ln in enumerate(p.giocatori[g].lane):
            if ln.terreno is t:
                return g, i
    return None, None


def _lane(p, t):
    g, i = _pos(p, t)
    return None if g is None else p.giocatori[g].lane[i]


# ---- Creature ---------------------------------------------------------------------------

@carta("Angelus Novus")
def _angelus():
    def vittoria(p, o):
        g = o.controllore
        if p.giocatori[g].vita > 11:
            return Esito(1 - g, "1.2: Angelus Novus, la vita di chi lo controlla supera 11")
        return None

    def previeni(p, o, ev):
        g = o.controllore
        if ev.dati["giocatore"] != g or ev.dati["pagata"]:
            return
        gio = p.giocatori[g]
        if gio.vita <= 0 and gio.vita + ev.dati["quantita"] < 10:      # danno letale da una vita sotto 10
            gio.vita = 1

    def cure(p, o, g, fonte):
        return g == o.controllore and "Luce" in identita_di(fonte)
    return EffettiCarta(entra=lambda p, cr: cr.keyword.add("Solo difendere"), vittoria=vittoria,
                        inneschi={"vita_persa": previeni}, cure_invertite=cure)


@carta("Paladino di Combrance")
def _paladino():
    def entra(p, cr):
        cr.counter["Scudo"] = cr.counter.get("Scudo", 0) + 1
    return EffettiCarta(entra=entra)


@carta("Urlatore onesto")
def _urlatore():
    def umani(p, o, cr):
        if cr.controllore == o.controllore and "Umano" in cr.carta.sottotipi:
            return {"attacco": 1}
        return None
    return EffettiCarta(continui=[Modificatore(umani)])


@carta("Akranos sovrano dei cieli")
def _akranos():
    def entra(p, cr):
        cr.dati["mantenimento"] = {"costo": {"Luce": 1}, "tipo": "normale", "cumulativo": True}

    def attacca(p, ak, ev):
        if ev.dati["attaccante"] is not ak or ev.dati["secondo"]:
            return
        for uid, _ in p.attacchi_in_corso:
            altro = p.trova(uid)
            if altro is not None and altro is not ak and "Luce" in altro.carta.identita:
                altro.attacco_temp += 1
                altro.vita_temp += 1

    def muore(p, cr):
        guadagna_vita(p, cr.controllore, 6, cr)
    return EffettiCarta(entra=entra, muore=muore, inneschi={"attacco_dichiarato": attacca})


# ---- Magie ------------------------------------------------------------------------------

@carta("Akranos impazzirà")
def _impazzira():
    def effetto(p, voce):
        for cr in voce.validi:
            if isinstance(cr, CreaturaInCampo) and cr.carta.leggendaria:
                cr.dati.setdefault("keyword_turno", set()).add("Indistruttibile")
    return EffettiCarta(effetto=effetto)
