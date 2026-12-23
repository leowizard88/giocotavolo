"""Starter Sangue (Task 12)."""
from ..eventi import Evento, emetti
from ..regole import abilita, campo, keyword
from ..regole.keyword import infliggi_danno
from ..regole.mana import aggiungi_mana, guadagna_vita, paga_vita
from ..regole.pila import fra_le_creature, rivela_trappola
from ..regole.preparazione import controlla_fine
from ..stato import CreaturaInCampo, Giocatore
from .registro import Attivata, EffettiCarta, Modificatore, carta

ZOMBIE = "Zombie"
BOLLA = "Bolla di sangue"


def _pos(p, t):
    for g in (0, 1):
        for i, ln in enumerate(p.giocatori[g].lane):
            if ln.terreno is t:
                return g, i
    return None, None


def _lane(p, t):
    g, i = _pos(p, t)
    return None if g is None else p.giocatori[g].lane[i]


def _pos_trappola(p, t):
    for g in (0, 1):
        for i, ln in enumerate(p.giocatori[g].lane):
            if t in ln.trappole:
                return g, i
    return None, None


def _perdi_vita(p, g, n):
    p.giocatori[g].vita -= n
    emetti(p, Evento("vita_persa", {"giocatore": g, "quantita": n, "pagata": False}))
    controlla_fine(p)


def _paga_se_vuoi(p, g, fonte, costo):
    """"Puoi pagare": si paga se si può e il giocatore lo vuole (p.sceglie_pagare)."""
    if keyword.puo_pagare_ora(p, g, costo, fonte) is None:
        return False
    if p.sceglie_pagare is not None and not p.sceglie_pagare(p, g, fonte):
        return False
    keyword._paga_costo(p, g, costo, fonte)
    return True


def _inizio_proprio(ev, o):
    return ev.dati["giocatore"] == o.controllore


def _danno_a_bersagli(n):
    def effetto(p, o, voce, scelte):
        if isinstance(scelte, tuple) and scelte[0] == "giocatore":
            _perdi_vita(p, scelte[1], n)
            return
        for b in voce.validi:
            if isinstance(b, Giocatore):
                _perdi_vita(p, b.idx, n)
            else:
                infliggi_danno(p, o, b, n)
        campo.controlla_morti(p)
    return effetto


# ---- Terreni --------------------------------------------------------------------------

@carta("Campi di fango")
def _campi_di_fango():
    def intrappola(p, t, ev):
        g, i = _pos(p, t)
        for cr, lane in ev.dati["scambi"]:
            if lane != i or cr.controllore == g or p.trova(cr.uid) is not cr:
                continue
            c = cr.carta
            if ("Umano" in c.sottotipi or "Bestia" in c.sottotipi) and c.costo_totale <= 3:
                campo.scopri_forzata(p, cr)
                if cr.lane != i:                        # cambia lane, non controllore
                    p.giocatori[cr.controllore].lane[cr.lane].creature.remove(cr)
                    p.giocatori[cr.controllore].lane[i].creature.append(cr)
                    cr.lane = i
                cr.stati.add("Imprigionata")
    return EffettiCarta(inneschi={"fine_combattimento": intrappola})


@carta("Caveau sinistro")
def _caveau():
    def conta(p, t, ev):
        g, i = _pos(p, t)
        cr = ev.dati["creatura"]
        if cr.controllore == g and cr.lane == i:
            t.counter["Contatore Sangue"] = t.counter.get("Contatore Sangue", 0) + 1
    return EffettiCarta(inneschi={"creatura_al_cimitero": conta},
                        attivate=[Attivata("danno", _danno_a_bersagli(1), counter="Contatore Sangue", rapida=True,
                                           bersagli_possibili=fra_le_creature())])


@carta("Festa delle baccanti")
def _festa():
    return EffettiCarta(non_bersaglio_di=("Incantesimo",))


def _danno_a_inizio_turno(solo_non_zombie):
    """1 danno alle creature scoperte di questa lane, poi a quelle della lane avversaria di fronte (1.1)."""
    def effetto(p, t, ev):
        if not _inizio_proprio(ev, t):
            return
        g, i = _pos(p, t)
        if g is None:                                      # il Terreno è sparito in risposta: "questa lane" non c'è più
            return
        for cr in list(p.giocatori[g].lane[i].creature) + list(p.giocatori[1 - g].lane[i].creature):
            if cr.coperta_da is None and not (solo_non_zombie and "Zombie" in cr.carta.sottotipi):
                infliggi_danno(p, t, cr, 1)
        campo.controlla_morti(p)
    return effetto


@carta("Fiume di sangue")
def _fiume():
    return EffettiCarta(inneschi={"inizio_turno": _danno_a_inizio_turno(True)})


@carta("Pianura lancinante")
def _pianura():
    return EffettiCarta(inneschi={"inizio_turno": _danno_a_inizio_turno(False)})


@carta("Necropoli")
def _necropoli():
    def zombie(p, t, ev):
        g, i = _pos(p, t)
        cr = ev.dati["creatura"]
        if cr.controllore == g and cr.lane == i and _paga_se_vuoi(p, g, t, {"vita": 2}):
            campo.entra_creatura(p, g, p.carte[ZOMBIE], i, token=True)
    return EffettiCarta(inneschi={"creatura_al_cimitero": zombie})


# ---- Strutture --------------------------------------------------------------------------

@carta("Castello soffrire")
def _castello():
    def soffri(p, s, ev):
        if not _inizio_proprio(ev, s):
            return
        for cr in list(s.coperte):
            infliggi_danno(p, s, cr, 1)
            cr.attacco_perm += 1
            cr.keyword.add("Incorruttibile")
        campo.controlla_morti(p)
    return EffettiCarta(inneschi={"inizio_turno": soffri})


@carta("Granaio")
def _granaio():
    def cura(p, s, ev):
        if _inizio_proprio(ev, s):
            for cr in s.coperte:
                campo.cura_creatura(p, cr, 1)
    return EffettiCarta(inneschi={"inizio_turno": cura})


@carta("Prigioni di Saegan")
def _prigioni():
    def imprigiona(p, s, voce, scelte):
        for cr in voce.validi:
            if cr.coperta_da is None:
                cr.stati.add("Imprigionata")
                cr.dati["imprigionata_da"] = s.uid

    def ha_perso_vita(p, s):
        return (p.turno, ("persa", s.controllore)) in p.usi_turno

    def libera(p, s, voce, scelte):
        for cr in voce.validi:
            if cr.dati.get("imprigionata_da") == s.uid:
                cr.stati.discard("Imprigionata")
                cr.dati.pop("imprigionata_da", None)

    def puo_liberare(p, g, s, bersagli, scelte):
        return len(bersagli) == 1 and bersagli[0].controllore == g and bersagli[0].dati.get("imprigionata_da") == s.uid

    def cade(p, s):
        for cr in p.creature():
            if cr.dati.get("imprigionata_da") == s.uid:
                cr.stati.discard("Imprigionata")
                cr.dati.pop("imprigionata_da", None)
    return EffettiCarta(
        muore=cade,
        attivate=[Attivata("imprigiona", imprigiona, costo={"Sangue": 3}, condizione=ha_perso_vita,
                           bersagli_possibili=fra_le_creature()),
                  Attivata("libera", libera, avversario=True, valida=puo_liberare,
                           bersagli_possibili=lambda p, g, s: [(c.uid,) for c in p.creature(g)
                                                               if c.dati.get("imprigionata_da") == s.uid],
                           costo_fn=lambda p, g, s, bers: {"vita": max(1, bers[0].carta.costo_totale)})])


@carta("Villa Morte")
def _villa_morte():
    def premio(p, s, ev):
        if ev.dati["struttura"] is s:
            ev.dati["creatura"].keyword.add("Trascendenza")
            ev.dati["creatura"].attacco_perm += 1
    return EffettiCarta(entra=lambda p, s: s.dati.update(patto=True), inneschi={"patto_completato": premio})


# ---- Creature -----------------------------------------------------------------------------

@carta("Becchino Benson")
def _becchino():
    def muore(p, cr):
        g = cr.controllore
        altre = list(p.giocatori[g].cimitero)
        if cr.carta in altre and not cr.token and cr.proprietario == g:       # "un'altra creatura": non la carta appena morta
            altre.remove(cr.carta)
        opzioni = [c for c in altre if c.tipo == "Creatura" and c.costo_totale <= 3 and campo.lane_legali(p, g, c)]
        if not opzioni or not _paga_se_vuoi(p, g, cr, {"vita": 2}):
            return
        c = abilita.scegli(p, g, "becchino", opzioni)
        p.giocatori[g].cimitero.remove(c)
        campo.entra_creatura(p, g, c, campo._scegli_lane(p, g, c, campo.lane_legali(p, g, c)))
    return EffettiCarta(muore=muore)


@carta("Fumatore incallito")
def _fumatore():
    def sorpassare(p, f, cr):
        if cr is f and (p.turno, ("persa", f.controllore)) in p.usi_turno:
            return {"keyword": {"Sorpassare"}}
    return EffettiCarta(continui=[Modificatore(sorpassare)])


@carta("Muro di carne")
def _muro():
    def muore(p, cr):
        guadagna_vita(p, cr.controllore, 2, cr)
    return EffettiCarta(keyword=frozenset({"Solo difendere"}), muore=muore)


@carta("Zombo")
def _zombo():
    return EffettiCarta(muore=lambda p, cr: campo.entra_creatura(p, cr.controllore, p.carte[ZOMBIE], cr.lane,
                                                                  token=True))


# ---- Magie ------------------------------------------------------------------------------------

@carta("Amuleto spinato")
def _amuleto():
    def entra(p, o):
        o.dati["mantenimento"] = {"costo": {"vita": 1}, "tipo": "normale", "cumulativo": False}

    def bolla(p, o, ev):
        if ev.dati["creatura"].controllore == o.controllore:
            abilita.crea_token_oggetto(p, o.controllore, p.carte[BOLLA])
    return EffettiCarta(entra=entra, inneschi={"creatura_al_cimitero": bolla})


@carta("Contratto vampirico")
def _contratto():
    def effetto(p, voce):
        gio = p.giocatori[voce.g]
        opzioni = [c for c in gio.mazzo if c.tipo == "Magia reliquia" and "Sangue" in c.costo]
        if opzioni:
            c = abilita.scegli(p, voce.g, "contratto", opzioni)
            gio.mazzo.remove(c)
            gio.mano.append(c)
            emetti(p, Evento("carta_rivelata", {"giocatore": voce.g, "carta": c}))
        p.rng.shuffle(gio.mazzo)
    return EffettiCarta(effetto=effetto)


@carta("Emomagia")
def _emomagia():
    def costo(p, g, c, extra, voce):
        if voce is None:
            return isinstance(extra, CreaturaInCampo) and extra.controllore == g and p.trova(extra.uid) is extra
        voce.dati["vita_sacrificata"] = campo.vita_massima(extra) - extra.danno
        keyword.sacrifica(p, extra)
        return True

    def effetto(p, voce):
        guadagna_vita(p, voce.g, max(0, voce.dati.get("vita_sacrificata", 0)), voce.carta)
    return EffettiCarta(effetto=effetto, costo_aggiuntivo=costo, extra_possibili=lambda p, g, c: list(p.creature(g)))


@carta("Emorragia")
def _emorragia():
    def effetto(p, voce):
        for b in voce.validi:
            infliggi_danno(p, None, b, 3)
        campo.controlla_morti(p)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta("Paura")
def _paura():
    def effetto(p, voce):
        avv = 1 - voce.g
        turno = p.turno + (2 if p.giocatore_di_turno == avv else 1)    # il primo turno avversario che comincia dopo
        p.limiti_attacco[(turno, avv)] = 1
    return EffettiCarta(effetto=effetto)


@carta("Rianimare")
def _rianimare():
    def effetto(p, voce):
        g = voce.g
        opzioni = [c for c in p.giocatori[g].cimitero if c.tipo == "Creatura" and c.costo_totale <= 3
                   and campo.lane_legali(p, g, c)]
        if not opzioni:
            return
        c = abilita.scegli(p, g, "rianimare", opzioni)
        p.giocatori[g].cimitero.remove(c)
        campo.entra_creatura(p, g, c, campo._scegli_lane(p, g, c, campo.lane_legali(p, g, c)))
    return EffettiCarta(effetto=effetto)


@carta("Sacrificio del sangue")
def _sacrificio():
    def effetto(p, voce):
        _perdi_vita(p, voce.g, 2)
        aggiungi_mana(p, voce.g, {"Sangue": 2})
    return EffettiCarta(effetto=effetto)


@carta("Statua di sangue")
def _statua():
    def costo(p, g, o, scelte, esegui):
        if not (isinstance(scelte, CreaturaInCampo) and scelte.controllore == g and p.trova(scelte.uid) is scelte):
            return False
        if esegui:
            keyword.sacrifica(p, scelte)
        return True

    def drenaggio(p, o, voce, scelte):
        for cr in voce.validi:
            cr.keyword.add("Drenaggio")
    return EffettiCarta(attivate=[Attivata("drenaggio", drenaggio, costo_extra=costo, rapida=True,
                                           bersagli_possibili=fra_le_creature(),
                                           scelte_possibili=lambda p, g, o: [("uid", c.uid) for c in p.creature(g)])])


@carta("Valanga di sangue")
def _valanga():
    def effetto(p, voce):
        scelti = []
        for g in (voce.g, 1 - voce.g):
            lane = [i for i, ln in enumerate(p.giocatori[g].lane) if ln.terreno is not None]
            if lane:
                scelti.append((g, abilita.scegli(p, g, "terreno", lane)))
        for g, i in scelti:
            for cr in list(p.giocatori[g].lane[i].creature):
                if cr.coperta_da is None:
                    keyword.distruggi(p, cr)
            campo.rimuovi_terreno(p, g, i)         # Strutture, trappole, Incantesimi; le coperte si scoprono e si spostano
    return EffettiCarta(effetto=effetto)


@carta("Vortice del terrore")
def _vortice():
    def scatta(p, t, ev):
        g, i = _pos_trappola(p, t)
        cr = ev.dati["creatura"]
        if g is None or not t.coperta or cr.controllore != g or cr.lane != i:
            return
        attaccanti = [p.trova(u) for u, lane in p.attacchi_in_corso if lane == i and p.trova(u) is not None]
        attaccanti = [a for a in attaccanti if a.controllore != g]
        if not attaccanti:
            return

        def effetto(p):
            a = abilita.scegli(p, g, "attaccante", attaccanti)
            keyword.manda_al_cimitero(p, a)
        rivela_trappola(p, g, t, effetto)
    return EffettiCarta(inneschi={"creatura_al_cimitero": scatta})


# ---- Token ---------------------------------------------------------------------------------------

@carta(ZOMBIE)
def _zombie():
    return EffettiCarta()


@carta(BOLLA)
def _bolla():
    return EffettiCarta(attivate=[Attivata("danno", _danno_a_bersagli(3), sacrifica=True, rapida=True,
                                           bersagli_possibili=fra_le_creature(giocatori=True))])
