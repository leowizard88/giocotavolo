"""Starter Mente (Task 11)."""
from ..eventi import Evento, emetti
from ..regole import abilita, campo, keyword
from ..regole.keyword import infliggi_danno
from ..regole.mana import aggiungi_mana, espandi_conoscenza, guadagna_vita, paga
from ..regole.pila import SONO_MAGIE, annulla, annullabili, fra_le_creature
from ..regole.preparazione import Esito, controlla_fine, pesca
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


def _prima_volta(p, chiave):
    """True la prima volta in questo turno per la chiave (regola 6.4 per gli inneschi "la prima volta")."""
    k = (p.turno, chiave)
    if k in p.usi_turno:
        return False
    p.usi_turno.add(k)
    return True


def _perdi_vita(p, fonte, g, n):
    p.giocatori[g].vita -= n
    emetti(p, Evento("vita_persa", {"giocatore": g, "quantita": n, "pagata": False}))
    controlla_fine(p)


def _magia_propria(o, ev):
    return ev.dati["giocatore"] == o.controllore


# ---- Terreni ----------------------------------------------------------------------

@carta("Agorà dell'agape")
def _agora():
    def piu(p, t, ev):
        if ev.dati["terreno"] is t:
            n = sum("Studiata" in c.stati for c in _lane(p, t).creature)
            ev.dati["mana"]["Mente"] = ev.dati["mana"].get("Mente", 0) + n
    return EffettiCarta(inneschi={"produzione_terreno": piu})


@carta("Cava di cristalloidi")
def _cava():
    def pesca_anche_tu(p, t, ev):
        g = t.controllore
        if ev.dati["giocatore"] == g or ev.dati.get("origine") == "cava":
            return
        if keyword.puo_pagare_ora(p, g, {"conoscenza": 2}, t) is None:
            return
        if p.sceglie_pagare is not None and not p.sceglie_pagare(p, g, t):
            return
        keyword._paga_costo(p, g, {"conoscenza": 2})
        pesca(p, g, origine="cava")
    return EffettiCarta(inneschi={"carta_pescata": pesca_anche_tu})


@carta("Citta del risentimento")
def _citta():
    def espandi(p, t, ev):
        if ev.dati["giocatore"] != t.controllore:
            return
        for cr in _lane(p, t).creature:
            s = p.trova(cr.coperta_da) if cr.coperta_da is not None else None
            if s is not None and s.dati.get("studia"):
                espandi_conoscenza(p, t.controllore)
                return
    return EffettiCarta(inneschi={"carta_pescata": espandi})


@carta("Lago di ghiacciavite")
def _lago():
    def trasforma(p, t, ev):
        g = t.controllore
        if ev.dati["giocatore"] == g and p.giocatori[g].conoscenza >= 20:
            t.carta = p.carte[FOSSA]                    # Strutture, creature, trappola e token restano dove sono
            emetti(p, Evento("terreno_trasformato", {"terreno": t}))
    return EffettiCarta(inneschi={"espandi": trasforma})


FOSSA = "Fossa Aberrante"


@carta(FOSSA)
def _fossa():
    def danno(p, t, ev):
        if ev.dati["giocatore"] == t.controllore:
            _perdi_vita(p, t, 1 - t.controllore, 1)
    return EffettiCarta(inneschi={"carta_pescata": danno})


@carta("Monti dei miracoli")
def _monti():
    def conta(p, t, ev):
        g = t.controllore
        c = ev.dati["carta"]
        if ev.dati["giocatore"] != g or c.tipo != "Magia oggetto" or not _lane(p, t).strutture:
            return
        if t.dati.get("raddoppia"):
            ev.dati["voce"].dati["ripeti"] = 2 if c.identita & {"Luce", "Mente"} else 1
            t.dati["raddoppia"] = False
        t.dati["oggetti"] = t.dati.get("oggetti", 0) + 1
        if t.dati["oggetti"] % 5 == 0:
            t.dati["raddoppia"] = True
    return EffettiCarta(inneschi={"magia_giocata": conta})


@carta("Neroinina di Gulliver")
def _neroinina():
    def entra(p, t):
        t.dati["mantenimento"] = {"costo": {"conoscenza": 1}, "tipo": "normale", "cumulativo": False}
    return EffettiCarta(entra=entra)


@carta("Viadotto qualunque")
def _viadotto():
    return EffettiCarta()


# ---- Strutture --------------------------------------------------------------------------

@carta("Sala studi")
def _sala_studi():
    def esce(p, s, ev):
        cr = ev.dati["creatura"]
        if ev.dati["struttura"] is not s or not ev.dati["studio"]:
            return
        cr.keyword |= {"Trascendenza", "Dolore"}
        if "Studioso" in cr.carta.sottotipi:
            cr.attacco_perm += 1
            cr.vita_perm += 1
    return EffettiCarta(entra=lambda p, s: s.dati.update(studia=True),
                        inneschi={"creatura_scoperta": esce})


@carta("Torre di controllo")
def _torre():
    def conta(p, s, ev):
        if _magia_propria(s, ev):
            s.counter["Controllo"] = s.counter.get("Controllo", 0) + 1

    def prendi(p, s, voce, scelte):
        for cr in voce.validi:
            if cr.controllore != s.controllore and keyword._puo_stare(p, cr, s.controllore, s.lane):
                campo.cambia_controllo(p, cr, s.controllore, lane=s.lane)
                cr.coperta_da = None
    return EffettiCarta(entra=lambda p, s: setattr(s, "capienza", 0),
                        inneschi={"magia_giocata": conta},
                        attivate=[Attivata("controllo", prendi, counter="Controllo", counter_n=5,
                                           bersagli_possibili=lambda p, g, s: fra_le_creature(mie=False, se=lambda p, g, c: (
                                               keyword._puo_stare(p, c, g, s.lane)))(p, g))])


# ---- Creature ----------------------------------------------------------------------------

@carta("Anziano")
def _anziano():
    def osserva(p, cr, ev):
        g = cr.controllore
        if ev.dati["giocatore"] == g and _prima_volta(p, ("anziano", cr.uid)):
            keyword.osserva(p, g, 1, lambda viste: viste[:1] if abilita.scegli(p, g, "osserva_in_fondo",
                                                                                [False, True]) else [])
    return EffettiCarta(inneschi={"carta_pescata": osserva})


@carta("Drago volante dei novi pensieri")
def _drago():
    def piu(p, cr, ev):
        if _magia_propria(cr, ev):
            cr.attacco_temp += 1
            cr.vita_temp += 1
    return EffettiCarta(inneschi={"magia_giocata": piu})


@carta("Fantamasma")
def _fantamasma():
    def incorruttibile(p, f, cr):
        if cr is f and "Studiata" in f.stati:
            return {"keyword": {"Incorruttibile"}}

    def sconto(p, f, g, c):
        return 1 if "Studiata" in f.stati and c.tipo == "Magia reliquia" else 0
    return EffettiCarta(continui=[Modificatore(incorruttibile)], riduzione_costo=sconto)


@carta("Fantasma della spazzatura")
def _spazzatura():
    def piu(p, cr, ev):
        if _magia_propria(cr, ev) and cr.dati.get("bonus_magie", 0) < 3:
            cr.dati["bonus_magie"] = cr.dati.get("bonus_magie", 0) + 1
            cr.attacco_perm += 1
    return EffettiCarta(inneschi={"magia_giocata": piu})


@carta("Soldato di pietra")
def _soldato():
    return EffettiCarta(muore=lambda p, cr: abilita.crea_token_oggetto(p, cr.controllore, p.carte[CRISTALLO]))


CRISTALLO = "Cristallo di mana"


@carta("Stregone della solitudine")
def _stregone():
    def entra(p, cr):
        if len(p.giocatori[cr.controllore].lane[cr.lane].creature) == 1:
            pesca(p, cr.controllore)

    def sposta(p, cr, ev):
        g = cr.controllore
        if ev.dati["giocatore"] != g or not _prima_volta(p, ("stregone", cr.uid)):
            return
        opzioni = [None]
        for c in p.creature(g):
            if c.coperta_da is not None or "Imprigionata" in c.stati:      # 7.12: non entra in una Struttura
                continue
            for s in p.strutture(g):
                if len(s.coperte) < s.capienza and all(r(p, c, s) for r in campo.RESTRIZIONI_COPERTURA) \
                        and (s.lane == c.lane or s.lane in campo.lane_legali(p, g, c.carta)):
                    opzioni.append((c, s))
        scelta = abilita.scegli(p, g, "stregone", opzioni)
        if scelta is None:
            return
        c, s = scelta
        if c.lane != s.lane:
            p.giocatori[g].lane[c.lane].creature.remove(c)
            p.giocatori[g].lane[s.lane].creature.append(c)
            c.lane = s.lane
        campo.copri(p, g, c, s, gratis=True)
    return EffettiCarta(entra=entra, inneschi={"carta_pescata": sposta})


@carta("Studioso generico")
def _studioso():
    def viaggia(p, cr, voce, scelte):
        try:
            keyword.viaggia(p, cr.controllore, cr, scelte)
        except keyword.AzioneIllegale:
            pass                                          # la lane scelta non era legale: l'abilità non ha effetto

    def disponibile(p, cr):
        return (p.turno, ("viaggiare", cr.uid)) not in p.usi_turno
    return EffettiCarta(entra=lambda p, cr: cr.keyword.add("Viaggiare"),
                        attivate=[Attivata("viaggia", viaggia, condizione=disponibile, rapida=True,
                                           valida=lambda p, g, cr, b, s: isinstance(s, int),
                                           scelte_possibili=lambda p, g, cr: [
                                               i for i in campo.lane_legali(p, g, cr.carta) if i != cr.lane])])


# ---- Magie ----------------------------------------------------------------------------------

@carta("Bomba mentale")
def _bomba():
    def effetto(p, voce):
        for cr in voce.validi:
            if cr.controllore != voce.g or not isinstance(cr, CreaturaInCampo):
                continue
            a, vm = campo.attacco(cr), campo.vita_massima(cr)
            attuale = min(vm - cr.danno, a)               # la vita attuale non supera la nuova massima
            cr.attacco_perm += vm - a
            cr.vita_perm += a - vm
            cr.danno = a - attuale
        campo.controlla_morti(p)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature(sue=False))


@carta("Endocanalizzatore")
def _endocanalizzatore():
    def pesca_danno(p, o, ev):
        g = o.controllore
        if ev.dati["giocatore"] != g:
            return
        prima = p.fase in ("pesca", "inizio", "mantenimenti_speciali") and p.giocatore_di_turno == g
        costo = {"Mente": 1}
        if keyword.puo_pagare_ora(p, g, costo, o) is None and not prima:
            return
        dal_pool = keyword._puo_pagare_costo(p, g, costo)
        if p.sceglie_pagare is not None and not p.sceglie_pagare(p, g, o):
            return
        if dal_pool:
            keyword._paga_costo(p, g, costo, o)
        else:
            o.dati["debito"] = o.dati.get("debito", 0) + 1     # si scala dalle Produzioni di questo turno
        bersaglio = abilita.scegli(p, g, "giocatore", [1 - g, g])
        _perdi_vita(p, o, bersaglio, 2)

    def scala(p, o, ev):
        if ev.dati["giocatore"] == o.controllore and o.dati.get("debito"):
            pool = p.giocatori[o.controllore].mana
            tolto = min(o.dati["debito"], pool.get("Mente", 0))
            pool["Mente"] = pool.get("Mente", 0) - tolto
            o.dati["debito"] -= tolto
    return EffettiCarta(inneschi={"carta_pescata": pesca_danno, "produzioni": scala}, fuori_pila=("produzioni",))


@carta("Inciampare")
def _inciampare():
    def effetto(p, voce):
        for cr in voce.validi:
            keyword.manda_al_cimitero(p, cr)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta("Manipolazione")
def _manipolazione():
    def effetto(p, voce):
        for v in voce.validi:
            if v in p.pila and v.g != voce.g and (v.tipo in SONO_MAGIE or v.tipo == "creatura"):
                annulla(p, v)
    return EffettiCarta(effetto=effetto,
                        bersagli_possibili=lambda p, g, extra: annullabili(p, g, (*SONO_MAGIE, "creatura")))


@carta("Multa mentale")
def _multa():
    def entra(p, o):
        o.dati["mantenimento"] = {"costo": {"vita": 1}, "tipo": "normale", "cumulativo": False}

    def pesca_avversario(p, o, ev):
        avv = ev.dati["giocatore"]
        if avv == o.controllore:
            return
        costo = {"Generico": 1}                            # 1 mana di qualsiasi colore
        if keyword.puo_pagare_ora(p, avv, costo, o) is not None and \
                (p.sceglie_pagare is None or p.sceglie_pagare(p, avv, o)):
            keyword._paga_costo(p, avv, costo, o)
        else:
            guadagna_vita(p, o.controllore, 1, o)
    return EffettiCarta(entra=entra, inneschi={"carta_pescata": pesca_avversario})


@carta("Pietra di Howller")
def _howller():
    def mana(p, o, ev):
        if ev.dati["fase"] == "produzioni" and ev.dati["giocatore"] == o.controllore:
            aggiungi_mana(p, o.controllore, {"Mente": 1})
    return EffettiCarta(inneschi={"inizio_fase": mana})


@carta("Pietra di Pulsar")
def _pulsar():
    return EffettiCarta(attivate=[Attivata(
        "mana", lambda p, o, v, s: aggiungi_mana(p, o.controllore, {"Generico": 2}),
        di_mana=True, una_volta_per_turno=True, rapida=True)])


@carta("Porta sul futuro")
def _porta():
    def vittoria(p, o):
        if not p.giocatori[o.controllore].mazzo:
            return Esito(o.controllore, "1.2: Porta sul futuro, il mazzo è finito")
        return None
    return EffettiCarta(vittoria=vittoria)
