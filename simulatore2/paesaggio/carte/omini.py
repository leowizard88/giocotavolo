"""Starter Omini (Task 15)."""
from itertools import combinations

from ..eventi import Evento, emetti
from ..regole import abilita, campo, keyword
from ..regole.pila import fra_le_creature
from ..regole.mana import guadagna_vita
from ..stato import CreaturaInCampo
from .registro import Attivata, EffettiCarta, Modificatore, carta

OMINO_BIANCO = "Omino bianco"
CUBO_DI_CARNE = "Cubo di carne"
OMINIDI = "Ominidi"
OMINO_PER_BENE = "Omino per bene"
OMINO_DEL_MALE = "Omino del male"
OMINO_DEL_BENE = "Omino del bene"


def _pos(p, t):
    for g in (0, 1):
        for i, ln in enumerate(p.giocatori[g].lane):
            if ln.terreno is t:
                return g, i
    return None, None


def _lane(p, t):
    g, i = _pos(p, t)
    return None if g is None else p.giocatori[g].lane[i]


def _omino(cr):
    return "Omino" in cr.carta.sottotipi


def _scoperte_omini(p, g):
    return [c for c in p.creature(g) if c.coperta_da is None and _omino(c)]


def _metti_in_campo(p, g, carta_creatura, lane=None, token=False):
    """Mette una creatura in campo in un Terreno legale (la scelta spetta a chi controlla); None se non ce n'è."""
    legali = [lane] if lane is not None and lane in campo.lane_legali(p, g, carta_creatura) \
        else campo.lane_legali(p, g, carta_creatura)
    if not legali:
        return None
    return campo.entra_creatura(p, g, carta_creatura, campo._scegli_lane(p, g, carta_creatura, legali), token=token)


def _cerca_e_metti(p, g, filtro):
    """"Cerca nel tuo mazzo X e mettilo in campo in un Terreno legale, poi mischia il mazzo." """
    mazzo = p.giocatori[g].mazzo
    opzioni = [c for c in mazzo if c.tipo == "Creatura" and filtro(c)]
    if opzioni:
        scelta = abilita.scegli(p, g, "cerca_nel_mazzo", opzioni)
        mazzo.remove(scelta)
        if _metti_in_campo(p, g, scelta) is None:
            mazzo.append(scelta)
    p.rng.shuffle(mazzo)


# ---- Terreni ----------------------------------------------------------------------------------

@carta("Ominopoli")
def _ominopoli():
    def piu(p, t, cr):
        ln = _lane(p, t)
        return {"attacco": 1} if ln is not None and cr in ln.creature and _omino(cr) else None
    return EffettiCarta(continui=[Modificatore(piu)])


@carta("Cava di cristalli")
def _cava():
    def produce(p, t, ev):
        if ev.dati["giocatore"] == t.controllore:
            abilita.crea_cristalli(p, t.controllore, 1, "cava")

    def in_piu(p, t, ev):
        if ev.dati["giocatore"] == t.controllore and ev.dati["origine"] != "cava":
            abilita.crea_cristalli(p, t.controllore, 1, "cava")

    def non_attaccano(p, t, cr):
        ln = _lane(p, t)
        return {"keyword": {"Solo difendere"}} if ln is not None and cr in ln.creature else None

    def unica(p, g):
        return not any(ln.terreno is not None and ln.terreno.carta.nome == "Cava di cristalli"
                       for gio in p.giocatori for ln in gio.lane)
    return EffettiCarta(inneschi={"produzioni": produce, "cristalli_creati": in_piu}, fuori_pila=("cristalli_creati",),
                        continui=[Modificatore(non_attaccano)], condizione_gioco=unica)


# ---- Strutture --------------------------------------------------------------------------------

@carta("Casa di cura")
def _casa_di_cura():
    def trasforma(p, s, ev):
        cr = ev.dati["creatura"]
        if ev.dati["struttura"] is s and cr.carta.nome == "Omino pazzo":
            keyword.trasforma(p, cr, p.carte[OMINO_PER_BENE])      # conserva i danni subiti
    return EffettiCarta(entra=lambda p, s: s.dati.update(salute=True),
                        inneschi={"creatura_coperta": trasforma})


def _bordello_restrizione(p, cr, s):
    """Regola 4.11: il Bordello immane ospita solo Omini."""
    return s.carta.nome != "Bordello immane" or _omino(cr)


if _bordello_restrizione not in campo.RESTRIZIONI_COPERTURA:
    campo.RESTRIZIONI_COPERTURA.append(_bordello_restrizione)


@carta("Bordello immane")
def _bordello():
    def aggiorna(p, s):
        corrente = {c.uid for c in s.coperte}
        soggiorno = s.dati.setdefault("soggiorno", set())
        soggiorno |= corrente
        if soggiorno and not corrente:                       # è uscito l'ultimo Omino di quel soggiorno
            soggiorno.clear()
            _metti_in_campo(p, s.controllore, p.carte[OMINO_BIANCO], s.lane, token=True)

    def coperto(p, s, ev):
        if ev.dati["struttura"] is s:
            ev.dati["creatura"].dati["bordello_turni"] = 0
            aggiorna(p, s)

    def uscito(p, s, ev):
        if ev.dati.get("struttura") is s or ev.tipo == "creatura_al_cimitero":
            aggiorna(p, s)

    def fine_turno(p, s, ev):
        if ev.dati["giocatore"] != s.controllore:
            return
        for cr in list(s.coperte):
            cr.dati["bordello_turni"] = cr.dati.get("bordello_turni", 0) + 1
            if cr.dati["bordello_turni"] >= 2:
                campo.scopri_forzata(p, cr)                  # esce scoperto nella stessa lane
        aggiorna(p, s)
    return EffettiCarta(entra=lambda p, s: setattr(s, "capienza", 2),
                        inneschi={"creatura_coperta": coperto, "creatura_scoperta": uscito,
                                  "creatura_al_cimitero": uscito, "fine_turno": fine_turno})


# ---- Omini rosso, verde, blu e Ominidi -----------------------------------------------------------

def _gruppo_rgb(p, o):
    g = o.controllore
    ln = p.giocatori[g].lane[o.lane]
    trovati = {n: next((c for c in ln.creature if c.carta.nome == n and c.coperta_da is None), None)
               for n in ("Omino rosso", "Omino verde", "Omino blu")}
    return list(trovati.values()) if all(trovati.values()) else None


def _evoca_ominidi():
    def condizione(p, o):
        return o.coperta_da is None and _gruppo_rgb(p, o) is not None

    def costo(p, g, o, scelte, esegui):
        gruppo = _gruppo_rgb(p, o)
        if gruppo is None:
            return False
        if esegui:
            o.dati["lane_ominidi"] = o.lane
            for c in gruppo:
                keyword.sacrifica(p, c)
        return True

    def effetto(p, o, voce, scelte):
        _metti_in_campo(p, o.controllore, p.carte[OMINIDI], o.dati["lane_ominidi"])
    return EffettiCarta(attivate=[Attivata("ominidi", effetto, condizione=condizione, costo_extra=costo)])


for _nome in ("Omino rosso", "Omino verde", "Omino blu"):
    carta(_nome)(_evoca_ominidi)


@carta(OMINIDI)
def _ominidi():
    def cristallo(p, cr, ev):
        if ev.dati["fonte"] is cr:
            abilita.crea_cristalli(p, cr.controllore, 1, "ominidi")
    return EffettiCarta(inneschi={"danno_inflitto": cristallo})


@carta(OMINO_BIANCO)
def _omino_bianco():
    return EffettiCarta()


@carta(CUBO_DI_CARNE)
def _cubo():
    def vita(p, o, voce, scelte):
        guadagna_vita(p, o.controllore, 2, o.carta)
    return EffettiCarta(attivate=[Attivata("vita", vita, sacrifica=True, rapida=True)])


# ---- Altri Omini ------------------------------------------------------------------------------

@carta("Omino divertente")
def _divertente():
    def annuncio(p, cr, ev):                              # 6.8: il modo e l'Omino bersaglio si dicono subito
        g = cr.controllore
        modo = abilita.scegli(p, g, "omino_divertente", ["indistruttibile", "counter", "rianima"])
        opzioni = _scoperte_omini(p, g) if modo == "indistruttibile" else []
        return modo, abilita.scegli(p, g, "omino_bersaglio", opzioni) if opzioni else None

    def entra(p, cr, scelta):
        g = cr.controllore
        modo, omino = scelta
        if modo == "indistruttibile":
            if omino is not None:
                omino.keyword.add("Indistruttibile")
        elif modo == "counter":
            for c in [x for x in _scoperte_omini(p, g) if x.lane == cr.lane]:   # solo nella sua lane
                c.attacco_perm += 1
                c.vita_perm += 1
        else:
            cimitero = p.giocatori[g].cimitero
            opzioni = [c for c in cimitero if c.tipo == "Creatura" and "Omino" in c.sottotipi]
            if opzioni:
                scelta = abilita.scegli(p, g, "omino_rianimato", opzioni)
                posto = cimitero.index(scelta)
                cimitero.remove(scelta)                     # prima di entrare: un altro innesco può guardare il cimitero
                if _metti_in_campo(p, g, scelta) is None:
                    cimitero.insert(posto, scelta)
    return EffettiCarta(entra=entra, annuncio={"entra": annuncio})


@carta("Omino nero")
def _nero():
    def muore(p, cr):
        _cerca_e_metti(p, cr.controllore, lambda c: "Omino" in c.sottotipi)
    return EffettiCarta(muore=muore)


@carta("Omino pazzo")
def _pazzo():
    def attacca(p, cr, ev):
        if ev.dati["attaccante"] is not cr or p.rng.randint(1, 6) % 2 == 0:
            return
        candidate = [c for c in p.creature(cr.controllore) if c.coperta_da is None]
        if candidate:
            keyword.infliggi_danno(p, None, p.rng.choice(candidate), 1)
            campo.controlla_morti(p)
    return EffettiCarta(inneschi={"attacco_dichiarato": attacca})


@carta(OMINO_DEL_BENE)
def _del_bene():
    def entra(p, cr):
        cr.dati["mantenimento"] = {"costo": {"vita": 1}, "tipo": "normale", "cumulativo": False}

    def muore(p, cr):
        _cerca_e_metti(p, cr.controllore, lambda c: c.nome == OMINO_DEL_MALE)
    return EffettiCarta(entra=entra, muore=muore)


@carta("Re omino")
def _re_omino():
    def giocabile(p, g):
        return not any(c.carta.nome == OMINO_DEL_MALE for c in p.creature(g))

    def entra(p, re):
        g = re.controllore
        for male in [c for c in p.creature(g) if c.carta.nome == OMINO_DEL_MALE]:
            keyword.manda_al_cimitero(p, male)
        candidate = [c for c in p.creature(g) if c is not re and c.coperta_da is None]
        gruppi = [t for t in combinations(sorted(candidate, key=lambda c: c.uid), 3)
                  if set.intersection(*(set(c.carta.sottotipi) for c in t))]
        if gruppi:
            keyword.forma_comitato(p, re, abilita.scegli(p, g, "comitato", gruppi))

    def male_entra(p, re, ev):
        cr = ev.dati["creatura"]
        if cr.carta.nome == OMINO_DEL_MALE and cr.controllore == re.controllore and re.coperta_da is None:
            keyword.manda_al_cimitero(p, cr)
    return EffettiCarta(entra=entra, condizione_gioco=giocabile, inneschi={"creatura_entrata": male_entra})


@carta("Omino di cristallo")
def _omino_di_cristallo():
    def muore_altro(p, o, ev):
        cr = ev.dati["creatura"]
        if cr is o or cr.controllore != o.controllore or not _omino(cr) or p.trova(o.uid) is not o:
            return
        if p.sceglie_pagare is None or p.sceglie_pagare(p, o.controllore, o):
            keyword.sacrifica(p, o)
            abilita.crea_cristalli(p, o.controllore, 1, "omino_di_cristallo")
    return EffettiCarta(inneschi={"creatura_al_cimitero": muore_altro})


@carta("Omino fantasma")
def _fantasma():
    return EffettiCarta(entra=lambda p, cr: cr.keyword.add("Viaggiare"))


@carta("Omino amore")
def _amore():
    def primo_colpo(p, o, cr):
        if cr is not o and cr.controllore == o.controllore and _omino(cr):
            return {"keyword": {"Primo colpo"}}
        return None
    return EffettiCarta(continui=[Modificatore(primo_colpo)])


@carta("Omino triste")
def _triste():
    def scudo(p, triste, ev):
        cr = ev.dati["creatura"]
        g = triste.controllore
        if triste.coperta_da is not None and cr is not triste:
            return
        if cr is triste:                                     # all'ingresso: gli altri Omini scoperti presenti
            altri = [c for c in _scoperte_omini(p, g) if c is not triste]
        elif cr.controllore == g and _omino(cr):             # poi: ognuno che entra
            altri = [cr]
        else:
            return
        for c in altri:
            if not c.dati.get("scudo_triste"):
                c.dati["scudo_triste"] = True
                c.counter["Scudo"] = c.counter.get("Scudo", 0) + 1
    return EffettiCarta(inneschi={"creatura_entrata": scudo})


# ---- Reliquie e magie -----------------------------------------------------------------------------

@carta("Regolatore MKULTRA")
def _regolatore():
    def effetto(p, o, voce, scelte):
        g = o.controllore
        for cr in voce.validi:
            if isinstance(cr, CreaturaInCampo) and cr.controllore != g:
                originale = (cr.controllore, cr.lane)
                if campo.cambia_controllo(p, cr, g):
                    cr.dati["controllo_temp"] = {"restituisci": originale[0], "lane": originale[1],
                                                 "fine_di": g, "salti": 0}
    return EffettiCarta(attivate=[Attivata("controllo", effetto, sacrifica=True,
                                           bersagli_possibili=fra_le_creature(mie=False))])


@carta("Macina omini")
def _macina():
    def costo(p, g, o, scelte, esegui):
        if not (isinstance(scelte, CreaturaInCampo) and scelte.controllore == g and _omino(scelte)
                and p.trova(scelte.uid) is scelte):
            return False
        if esegui:
            o.dati["lane_macina"] = scelte.lane
            keyword.sacrifica(p, scelte)
        return True

    def effetto(p, o, voce, scelte):
        _metti_in_campo(p, o.controllore, p.carte[CUBO_DI_CARNE], o.dati["lane_macina"], token=True)
    return EffettiCarta(attivate=[Attivata("macina", effetto, una_volta_per_turno=True, costo_extra=costo,
                                           scelte_possibili=lambda p, g, o: [("uid", c.uid) for c in p.creature(g)
                                                                             if _omino(c)])])


@carta("Stampante di omini")
def _stampante():
    def effetto(p, o, voce, scelte):
        _metti_in_campo(p, o.controllore, p.carte[OMINO_BIANCO], token=True)
    return EffettiCarta(attivate=[Attivata("stampa", effetto, costo={"vita": 3}, una_volta_per_turno=True)])


def _copia_dopo_sospensione(p, cr):
    """Regola 7.35 (Duplicazione): alla fine della sospensione crea una copia token nel suo Terreno."""
    if cr.dati.pop("duplica", False):
        campo.entra_creatura(p, cr.controllore, cr.carta, cr.lane, token=True)


if _copia_dopo_sospensione not in keyword.FINE_SOSPENSIONE:
    keyword.FINE_SOSPENSIONE.append(_copia_dopo_sospensione)


@carta("Duplicazione")
def _duplicazione():
    def effetto(p, voce):
        for cr in voce.validi:
            if isinstance(cr, CreaturaInCampo) and cr.controllore == voce.g and cr.carta.costo_totale <= 3:
                cr.dati["duplica"] = True
                keyword.sospendi(p, cr, 2)
    return EffettiCarta(effetto=effetto,
                        bersagli_possibili=fra_le_creature(sue=False, se=lambda p, g, c: c.carta.costo_totale <= 3))


@carta("Affetto reciproco")
def _affetto():
    def effetto(p, voce):
        for b in voce.validi:
            if not (isinstance(b, CreaturaInCampo) and b.controllore == voce.g and b.coperta_da is None):
                continue
            b.attacco_temp += 2
            b.vita_temp += 2
            for c in p.creature(voce.g):
                if c is not b and c.coperta_da is None and set(c.carta.sottotipi) & set(b.carta.sottotipi):
                    c.attacco_temp += 1
                    c.vita_temp += 1
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature(sue=False))
