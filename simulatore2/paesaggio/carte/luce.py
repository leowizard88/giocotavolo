"""Starter Luce (Task 13)."""
from ..dati import ELEMENTI
from ..eventi import Evento, emetti
from ..regole import abilita, campo, keyword
from ..regole.mana import aggiungi_mana, guadagna_vita, identita_di, perdi_vita
from ..regole.pila import fra_le_creature, rivela_trappola
from ..regole.preparazione import Esito
from ..stato import CreaturaInCampo
from .token import CRISTALLO_DI_MANA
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
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature(se=lambda p, g, c: c.carta.leggendaria))


# ---- Terreni ----------------------------------------------------------------------------

@carta("Luria (Citta)")
def _luria():
    def cura(p, t, ev):
        g = t.controllore
        if ev.dati["giocatore"] != g:
            return
        coperte = sum(1 for cr in p.creature(g) if cr.coperta_da is not None)
        guadagna_vita(p, g, coperte // 3, t)
    return EffettiCarta(inneschi={"inizio_turno": cura})


@carta("Foresta degli spiriti animali")
def _foresta():
    def potenzia(p, t, cr):
        ln = _lane(p, t)
        if ln is None or cr.coperta_da is not None or "Animale" not in cr.carta.sottotipi:
            return None
        primo = next((c for c in ln.creature if c.coperta_da is None and "Animale" in c.carta.sottotipi), None)
        if cr is not primo:                                   # "a tua scelta": sempre la prima scoperta
            return None
        k = sum(1 for c in ln.creature if c.coperta_da is not None and "Spirito" in c.carta.sottotipi)
        return {"attacco": k, "vita": k} if k else None

    def cura(p, t, ev):
        fonte = ev.dati["fonte"]
        if isinstance(fonte, CreaturaInCampo) and fonte.controllore == t.controllore \
                and "Animale" in fonte.carta.sottotipi and "Spirito" in fonte.carta.sottotipi \
                and ev.dati["giocatore"] != t.controllore:
            guadagna_vita(p, t.controllore, ev.dati["quantita"], t)
    return EffettiCarta(continui=[Modificatore(potenzia)], inneschi={"danno_diretto": cura})


def _monastero_restrizione(p, cr, g, lane):
    """Regola 7.2 (Monastero di W.B.): una seconda creatura scoperta nel Terreno è illegale."""
    ln = p.giocatori[g].lane[lane]
    if ln.terreno is None or ln.terreno.carta.nome != "Monastero di W.B." or getattr(cr, "coperta_da", None) is not None:
        return True                                          # una creatura coperta non è una seconda scoperta
    return not any(c is not cr and c.coperta_da is None for c in ln.creature)


if _monastero_restrizione not in keyword.RESTRIZIONI_LANE:
    keyword.RESTRIZIONI_LANE.append(_monastero_restrizione)


@carta("Monastero di W.B.")
def _monastero():
    def trascendenza(p, t, cr):
        ln = _lane(p, t)
        if ln is not None and cr in ln.creature and not any(c.coperta_da is not None for c in ln.creature):
            return {"keyword": {"Trascendenza"}}
        return None
    return EffettiCarta(continui=[Modificatore(trascendenza)])


@carta("Sentiero dei miracoli")
def _sentiero():
    def scegli_elemento(p, t, ev):
        if ev.dati["terreno"] is not t:
            return
        mana = ev.dati["mana"]
        n = mana.pop("Generico", 0)
        if n:
            el = abilita.scegli(p, t.controllore, "elemento", list(ELEMENTI))
            mana[el] = mana.get(el, 0) + n
    return EffettiCarta(inneschi={"produzione_terreno": scegli_elemento})


# ---- Creature (resto) ------------------------------------------------------------------------

@carta("Cannibale di pietra")
def _cannibale():
    def annuncio(p, cr, ev):                              # 6.8: la reliquia bersaglio si sceglie quando scatta
        opzioni = [o for gio in p.giocatori for o in gio.reliquiario if o.carta.tipo == "Magia reliquia"]
        return abilita.scegli(p, cr.controllore, "reliquia", opzioni) if opzioni else None

    def muore(p, cr, o):
        if o is None:
            return
        p.giocatori[o.controllore].reliquiario.remove(o)
        campo.al_cimitero(p, o)
        emetti(p, Evento("reliquia_distrutta", {"oggetto": o}))
    return EffettiCarta(muore=muore, annuncio={"muore": annuncio})


@carta("Predicatore")
def _predicatore():
    return EffettiCarta(entra=lambda p, cr: keyword.dai_fede(p, cr.controllore, cr.lane))


@carta("Fante luriano")
def _fante():
    def cresce(p, cr, ev):
        if ev.dati["difensore"] is not cr:
            return
        t = p.giocatori[cr.controllore].lane[cr.lane].terreno
        if t is not None and t.carta.nome == "Luria (Citta)":
            cr.attacco_perm += 1
            cr.vita_perm += 1
    return EffettiCarta(inneschi={"difensore_scelto": cresce})


# ---- Magie e reliquie ------------------------------------------------------------------------

@carta("Accumulatore")
def _accumulatore():
    def conta(p, o, ev):
        if ev.dati["giocatore"] == o.controllore:
            o.counter["Accumulo"] = o.counter.get("Accumulo", 0) + 1

    def cristallo(p, o, voce, scelte):
        abilita.crea_cristalli(p, o.controllore, 1, "accumulatore")
        perdi_vita(p, o.controllore, 1)
    return EffettiCarta(inneschi={"inizio_turno": conta},
                        attivate=[Attivata("cristallo", cristallo, counter="Accumulo", counter_n=3)])


@carta("Architettare")
def _architettare():
    def effetto(p, voce):
        cimitero = p.giocatori[voce.g].cimitero
        for c in voce.validi:
            if getattr(c, "tipo", None) == "Struttura" and c in cimitero:
                cimitero.remove(c)
                p.giocatori[voce.g].mano.append(c)
                return
    return EffettiCarta(effetto=effetto, bersagli_possibili=lambda p, g, extra: [
        (("c", g, n),) for n in dict.fromkeys(c.nome for c in p.giocatori[g].cimitero if c.tipo == "Struttura")])


@carta("Confinamento")
def _confinamento():
    def scatta(p, t, ev):
        g, i = _pos_trappola(p, t)
        cr = ev.dati["attaccante"]
        if g is None or not t.coperta or cr.controllore == g or ev.dati["lane"] != i or ev.dati["sorpassare"]:
            return
        rivela_trappola(p, g, t, lambda p: keyword.sospendi(p, cr, 3))
    return EffettiCarta(inneschi={"attacco_dichiarato": scatta})


def _pos_trappola(p, t):
    for g in (0, 1):
        for i, ln in enumerate(p.giocatori[g].lane):
            if t in ln.trappole:
                return g, i
    return None, None


@carta("Ripristino creature")
def _ripristino():
    def effetto(p, voce):
        for cr in p.creature(voce.g):
            if cr.coperta_da is None:
                cr.danno = 0
    return EffettiCarta(effetto=effetto)


@carta("Riposo")
def _riposo():
    def effetto(p, voce):
        for cr in voce.validi:
            if isinstance(cr, CreaturaInCampo):
                cr.danno = 0
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta("Rosario")
def _rosario():
    def effetto(p, voce):
        for cr in voce.validi:
            if isinstance(cr, CreaturaInCampo):
                cr.vita_perm += 1
                campo.cura_creatura(p, cr, 1)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta("Sangue del martire")
def _martire():
    def produce(p, o, ev):
        g = o.controllore
        if ev.dati["giocatore"] != g:
            return
        leggendaria = any(cr.carta.leggendaria for cr in p.creature(g))
        aggiungi_mana(p, g, {"Luce": 2 if leggendaria else 1})
    return EffettiCarta(inneschi={"produzioni": produce})


@carta("Serenità")
def _serenita():
    def vita(p, inc, cr):
        for g in (0, 1):
            for ln in p.giocatori[g].lane:
                if inc in ln.incantesimi:
                    return {"vita": 2} if cr in ln.creature else None
        return None
    return EffettiCarta(continui=[Modificatore(vita)])


# ---- Cavaliere di Kryo -------------------------------------------------------------------------

def _kryo_sostituisce(p, att, dif):
    """Regola 4.17 (testo di Cavaliere di Kryo): se attaccando distruggerebbe una creatura, questa resta a
    1 vita Pacifizzata e marcata; se è già marcata da questo Cavaliere e la distruggerebbe di nuovo, ne
    prende il controllo per 2 turni (una volta sola)."""
    if att.carta.nome != "Cavaliere di Kryo" or dif.controllore == att.controllore:
        return
    if dif.danno < campo.vita_massima(dif) or keyword.ha_keyword(dif, "Indistruttibile") \
            or keyword.comitato_attivo(p, dif):
        return                                            # non verrebbe distrutta: niente sostituzione
    a_uno = max(0, campo.vita_massima(dif) - 1)
    if dif.dati.get("marcata_da") == att.uid and not att.dati.get("controllo_usato"):
        originale = (dif.controllore, dif.lane)
        if campo.cambia_controllo(p, dif, att.controllore):
            att.dati["controllo_usato"] = True
            dif.danno = a_uno
            dif.dati["controllo_temp"] = {"restituisci": originale[0], "lane": originale[1],
                                          "fine_di": att.controllore, "salti": 1}
            return
    dif.danno = a_uno
    dif.stati.add("Pacifizzata")
    dif.dati["marcata_da"] = att.uid


if _kryo_sostituisce not in keyword.SOSTITUZIONI_DANNO_COMBATTIMENTO:
    keyword.SOSTITUZIONI_DANNO_COMBATTIMENTO.append(_kryo_sostituisce)


@carta("Cavaliere di Kryo")
def _kryo():
    return EffettiCarta()
