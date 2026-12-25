"""Starter Botanico (Task 10): gli effetti delle carte, scritti sul testo di carte-testi.json.
I costi, le statistiche e la produzione si leggono dai dati, non si ricopiano qui."""
from itertools import combinations

from ..dati import ELEMENTI
from ..eventi import Evento, emetti
from ..regole import abilita, campo, keyword, mana
from ..regole.dado import tira_dado
from ..stato import CreaturaInCampo, Giocatore
from ..regole.keyword import infliggi_danno
from ..regole.mana import aggiungi_mana, aggiungi_vegetali, guadagna_vita
from ..regole.pila import annulla, fra_le_creature, piazza_trappola, rivela_trappola
from ..regole.preparazione import controlla_fine, pesca
from .registro import Attivata, EffettiCarta, Modificatore, carta


def _pos(p, terreno):
    """(giocatore, lane) di un Terreno in campo."""
    for g in (0, 1):
        for i, ln in enumerate(p.giocatori[g].lane):
            if ln.terreno is terreno:
                return g, i
    return None, None


def _lane_del_terreno(p, t):
    g, i = _pos(p, t)
    return None if g is None else p.giocatori[g].lane[i]


def _ha_sottotipo(ln, sottotipo):
    return ln is not None and any(sottotipo in c.carta.sottotipi for c in ln.creature)


def _inizio_produzioni(ev, g):
    return ev.dati["fase"] == "produzioni" and ev.dati["giocatore"] == g


def _tuo_terreno(p, t, ev):
    return ev.dati["terreno"] is t


# ---- Terreni ---------------------------------------------------------------------

@carta("Boschi di sempricerna")
def _boschi():
    def vegetale(p, t, ev):
        if _inizio_produzioni(ev, t.controllore) and not _lane_del_terreno(p, t).strutture:
            aggiungi_vegetali(p, t.controllore, 1)

    def meno_mana(p, t, ev):
        if _tuo_terreno(p, t, ev) and _ha_sottotipo(_lane_del_terreno(p, t), "Umano"):
            ev.dati["mana"]["Botanico"] = max(0, ev.dati["mana"].get("Botanico", 0) - 1)
    return EffettiCarta(inneschi={"inizio_fase": vegetale, "produzione_terreno": meno_mana})


@carta("Campi giurati")
def _campi_giurati():
    def piu_uno(p, t, ev):
        if _tuo_terreno(p, t, ev) and _ha_sottotipo(_lane_del_terreno(p, t), "Agricoltore"):
            ev.dati["mana"]["Botanico"] = ev.dati["mana"].get("Botanico", 0) + 1
    return EffettiCarta(inneschi={"produzione_terreno": piu_uno})


@carta("Campo agricolo")
def _campo_agricolo():
    def vegetale(p, t, ev):
        if _inizio_produzioni(ev, t.controllore) and _ha_sottotipo(_lane_del_terreno(p, t), "Agricoltore"):
            aggiungi_vegetali(p, t.controllore, 1)
    return EffettiCarta(inneschi={"inizio_fase": vegetale})


@carta("Mercato")
def _mercato():
    def cura(p, t, voce, scelte):
        for b in voce.validi:
            campo.cura_creatura(p, b)

    def mana(p, t, voce, scelte):
        aggiungi_mana(p, t.controllore, {"Botanico": 1})

    def valida(p, g, t, bersagli, c):
        _, i = _pos(p, t)
        return i is not None and c in p.giocatori[g].cimitero and c.tipo == "Creatura" \
            and "Botanico" in c.identita and c.costo_totale <= 3 \
            and i in campo.lane_legali(p, g, c)

    def botaniche(p, g, t):
        nomi = dict.fromkeys(c.nome for c in p.giocatori[g].cimitero)
        return [("carta", n) for n in nomi if valida(p, g, t, (), p.carte[n])]

    def rimetti(p, t, voce, scelte):
        g, i = _pos(p, t)
        if valida(p, g, t, (), scelte):
            p.giocatori[g].cimitero.remove(scelte)
            cr = campo.entra_creatura(p, g, scelte, i)
            cr.mal_evocazione, cr.dati["esilia_a_fine_turno"] = False, True
    return EffettiCarta(attivate=[Attivata("cura", cura, costo={"vegetali": 1},
                                           bersagli_possibili=fra_le_creature()),
                                  Attivata("mana", mana, costo={"vegetali": 2}, di_mana=True),
                                  Attivata("rimetti", rimetti, costo={"vegetali": 3}, valida=valida,
                                           scelte_possibili=botaniche)])


@carta("Praterie")
def _praterie():
    def vita(p, t, cr):
        g, i = _pos(p, t)
        ln = p.giocatori[g].lane[i]
        if cr.controllore == g and cr.lane == i and len(ln.strutture) >= t.carta.slot:
            return {"vita": 1}
    return EffettiCarta(continui=[Modificatore(vita)])


@carta("Serra di Yuva")
def _serra():
    def cubo(p, t, ev):
        g, i = _pos(p, t)
        if ev.dati["giocatore"] != g or ev.dati["lane"] != i:
            return
        costo = {"vegetali": 1, "Botanico": 1}
        if keyword.puo_pagare_ora(p, g, costo, t) is None:
            return
        if p.sceglie_pagare is not None and not p.sceglie_pagare(p, g, t):
            return
        keyword._paga_costo(p, g, costo, t)
        piazza_trappola(p, g, p.carte[CUBO], i, token=True)
    return EffettiCarta(inneschi={"creatura_entrata": cubo})


# ---- Strutture -------------------------------------------------------------------------

@carta("Falciatore per disabilitazioni")
def _falciatore():
    def colpo(n):
        def effetto(p, s, voce, scelte):
            if isinstance(scelte, tuple) and scelte[0] == "giocatore" and n == 3:
                bers = p.giocatori[scelte[1]]
                bers.vita -= n
                emetti(p, Evento("danno_diretto", {"fonte": s, "giocatore": scelte[1], "quantita": n}))
                emetti(p, Evento("vita_persa", {"giocatore": scelte[1], "quantita": n, "pagata": False}))
                controlla_fine(p)
                return
            for b in voce.validi:
                if isinstance(b, Giocatore):               # 3 danni al giocatore bersaglio, come con la scelta
                    if n == 3:
                        colpo(n)(p, s, voce, ("giocatore", b.idx))
                    continue
                infliggi_danno(p, s, b, n)
            campo.controlla_morti(p)
        return effetto
    return EffettiCarta(attivate=[Attivata(f"danno{n}", colpo(n), costo={"vegetali": n}, rapida=True,
                                           bersagli_possibili=fra_le_creature(giocatori=n == 3))
                                  for n in (1, 2, 3)])


@carta("Fontana della beatitudine")
def _fontana():
    def vita(p, s, ev):
        if ev.dati["struttura"] is s:
            guadagna_vita(p, s.controllore, 1, s)

    def distrutta(p, s):
        avv = p.giocatori[1 - s.controllore]
        avv.vita -= 5
        emetti(p, Evento("vita_persa", {"giocatore": 1 - s.controllore, "quantita": 5, "pagata": False}))
        controlla_fine(p)
    return EffettiCarta(inneschi={"creatura_coperta": vita}, muore=distrutta)


@carta("Sede del seme")
def _sede():
    def livello(n, capienza):
        def effetto(p, s, voce, scelte):
            s.capacita["vegetali"] = capienza
            s.dati["livello"] = max(s.dati.get("livello", 1), n)
        return effetto

    def da(n):
        return lambda p, s: s.dati.get("livello", 1) < n

    def entra(p, s):
        s.capacita["vegetali"] = 10
        s.dati["livello"] = 1
    return EffettiCarta(
        entra=entra,
        attivate=[Attivata("livello2", livello(2, 20), costo={"Botanico": 4}, condizione=da(2)),
                  Attivata("livello3", livello(3, 30), costo={"Botanico": 7}, condizione=da(3))])


# ---- Creature --------------------------------------------------------------------------

@carta("Agricoltore solitario")
def _agricoltore():
    def vegetale(p, cr, ev):
        if ev.dati["giocatore"] == cr.controllore and cr.coperta_da is not None:
            aggiungi_vegetali(p, cr.controllore, 1)
    return EffettiCarta(inneschi={"inizio_turno": vegetale}, anche_coperta=True)


def _cristallo(p, g):
    abilita.crea_token_oggetto(p, g, p.carte[CRISTALLO])


@carta("Blob di liane")
def _blob():
    return EffettiCarta(muore=lambda p, cr: _cristallo(p, cr.controllore))


@carta("Fantasma silvestre")
def _fantasma():
    def muore(p, cr):
        g = cr.controllore
        if keyword.puo_pagare_ora(p, g, {"vegetali": 2}, cr) is not None and \
                (p.sceglie_pagare is None or p.sceglie_pagare(p, g, cr)):
            keyword._paga_costo(p, g, {"vegetali": 2})
            _cristallo(p, g)
    return EffettiCarta(muore=muore)


@carta("Fauno performativo")
def _fauno():
    def annuncio(p, cr, ev):                              # 6.8: la trappola bersaglio si sceglie quando scatta
        g = cr.controllore
        opzioni = [(gi, t) for gi in (1 - g, g) for ln in p.giocatori[gi].lane for t in ln.trappole]
        return abilita.scegli(p, g, "trappola", opzioni) if opzioni else (None, None)

    def entra(p, cr, scelta):
        gi, t = scelta
        if t is None:
            return
        for ln in p.giocatori[gi].lane:
            if t in ln.trappole:
                ln.trappole.remove(t)
        campo.al_cimitero(p, t)
        emetti(p, Evento("trappola_distrutta", {"trappola": t}))
    return EffettiCarta(entra=entra, annuncio={"entra": annuncio})


@carta("Maiale")
def _maiale():
    return EffettiCarta()


@carta("Malumaca")
def _malumaca():
    def muore(p, cr):
        g = cr.controllore
        if abilita.scegli(p, g, "malumaca", ["cristallo", "vegetale"]) == "cristallo":
            _cristallo(p, g)
        else:
            aggiungi_vegetali(p, g, 1)
    return EffettiCarta(muore=muore)


@carta("Mecenate erbivoro")
def _mecenate():
    def piu(p, m, cr):
        if cr is not m and cr.controllore == m.controllore and cr.lane == m.lane \
                and "Botanico" in cr.carta.identita:
            return {"attacco": 1, "vita": 1}
    return EffettiCarta(continui=[Modificatore(piu)])


@carta("Negania dei Fiori")
def _negania():
    def mana(p, cr, ev):
        t = ev.dati["terreno"]
        if cr.coperta_da is not None or ev.dati["giocatore"] != cr.controllore or ev.dati["lane"] != cr.lane:
            return
        if set(k for k, v in t.carta.produzione.items() if v) != {"Botanico"} or ev.dati.get("negania"):
            return
        ev.dati["mana"]["Botanico"] = ev.dati["mana"].get("Botanico", 0) + 1
        ev.dati["negania"] = True            # massimo +1 per lane
    return EffettiCarta(inneschi={"produzione_terreno": mana})


@carta("Piccolo uomo verdura")
def _piccolo_uomo():
    def entra(p, cr):
        ln = p.giocatori[cr.controllore].lane[cr.lane]
        if any("Agricoltore" in c.carta.sottotipi for c in ln.creature if c is not cr):
            aggiungi_vegetali(p, cr.controllore, 1)
    return EffettiCarta(
        entra=entra,
        attivate=[Attivata("sacrifica", lambda p, cr, v, s: aggiungi_vegetali(p, cr.controllore, 1),
                           sacrifica=True, rapida=True)])


# ---- Magie ----------------------------------------------------------------------------------

@carta("Banca della memoria")
def _banca():
    def conta(p, b, ev):
        cr = ev.dati["creatura"]
        if cr.controllore == b.controllore and not cr.carta.identita:
            b.counter["Memoria"] = b.counter.get("Memoria", 0) + 1

    def conserva(p, b, ev):
        if ev.dati["giocatore"] != b.controllore:          # 3.6: brucia alla fine del turno avversario
            return
        pool = p.giocatori[b.controllore].mana
        libero = b.counter.get("Memoria", 0) - b.dati.get("conservato", 0)
        presi = max(0, min(libero, pool.get("Generico", 0)))
        if presi:
            pool["Generico"] -= presi
            b.dati["conservato"] = b.dati.get("conservato", 0) + presi

    def restituisci(p, b, ev):
        if _inizio_produzioni(ev, b.controllore) and b.dati.get("conservato"):
            aggiungi_mana(p, b.controllore, {"Generico": b.dati["conservato"]})
            b.dati["conservato"] = 0

    def previeni(p, b, voce, scelte):
        for cr in voce.validi:
            cr.dati["previeni"] = cr.dati.get("previeni", 0) + 1
    return EffettiCarta(
        inneschi={"creatura_al_cimitero": conta, "prima_di_bruciare": conserva, "inizio_fase": restituisci},
        fuori_pila=("prima_di_bruciare", "inizio_fase"),
        attivate=[Attivata("previeni", previeni, counter="Memoria", rapida=True,
                           bersagli_possibili=fra_le_creature())])


@carta("Cubo d'erba")
def _cubo_erba():
    return EffettiCarta(entra=lambda p, o: o.capacita.update(vegetali=4))


@carta("Lillà oscuro")
def _lilla():
    def effetto(p, voce):
        keyword.germoglia(p, voce.g)
        keyword.ottieni_rinvigorisci(p, voce.g)
    return EffettiCarta(effetto=effetto)


@carta("Ritorno all'humus")
def _ritorno():
    def effetto(p, voce):
        for gio in p.giocatori:
            for o in list(gio.reliquiario):
                if o.carta.tipo == "Magia reliquia":
                    abilita.sacrifica_oggetto(p, o)
    return EffettiCarta(effetto=effetto)


@carta("Taglio viperico")
def _taglio():
    def annulla_magia(p, t, ev):
        g = t.controllore
        if ev.dati["giocatore"] == g or not t.coperta:
            return
        opzioni = [1, 0] if p.giocatori[g].vegetali else [0]

        def effetto(p):
            n = abilita.scegli(p, g, "vegetali", opzioni)
            annulla(p, ev.dati["voce"])
            if n:
                keyword._paga_costo(p, g, {"vegetali": n})
                pesca(p, g)
        rivela_trappola(p, g, t, effetto, facoltativa=True)
    return EffettiCarta(inneschi={"magia_giocata": annulla_magia})


# ---- Token --------------------------------------------------------------------------------------

CRISTALLO = "Cristallo di mana"
CUBO = "Cubo di pseudohumus"


@carta(CRISTALLO)
def _cristallo_token():
    def mana(p, o, voce, scelte):
        colore = scelte or abilita.scegli(p, o.controllore, "colore", ELEMENTI)
        aggiungi_mana(p, o.controllore, {colore: 1})
    return EffettiCarta(attivate=[Attivata("mana", mana, di_mana=True, rapida=True, sacrifica=True)])


@carta(CUBO)
def _cubo_pseudohumus():
    def risposta(p, t, ev):
        g = t.controllore
        if ev.dati["giocatore"] == g or not t.coperta:
            return
        if not isinstance(ev.dati.get("fonte_oggetto"), CreaturaInCampo):
            return

        def effetto(p):
            annulla(p, ev.dati["voce"])
            aggiungi_vegetali(p, g, 1)
        rivela_trappola(p, g, t, effetto, facoltativa=True)
    return EffettiCarta(inneschi={"abilita_attivata": risposta, "innesco_scattato": risposta})


# ==== Resto del pool (Task 16, lotto A1) ===========================================================

BOLLICINE = "Bollicine d'erba"


def _scarta(p, g):
    """Scarta una carta scelta dalla mano di g."""
    mano = p.giocatori[g].mano
    if not mano:
        return
    c = abilita.scegli(p, g, "scarta", list(mano))
    mano.remove(c)
    p.giocatori[g].cimitero.append(c)
    emetti(p, Evento("carta_scartata", {"giocatore": g, "carta": c}))


def _scoperte_tue(p, g):
    return [cr for cr in p.creature() if cr.controllore == g and cr.coperta_da is None]


@carta("Grande uomo verdura")
def _grande_uomo():
    return EffettiCarta(muore=lambda p, cr: aggiungi_vegetali(p, cr.controllore, 3))


@carta("Bombospino")
def _bombospino():
    def troppi(p, b, ev):
        if ev.dati["giocatore"] == b.controllore and b in p.creature():
            keyword.manda_al_cimitero(p, b)               # i vegetali contenuti si perdono con la capacità
    return EffettiCarta(capacita={"vegetali": 5}, inneschi={"eccesso_vegetali": troppi})


@carta("Draghetto del frutteto")
def _draghetto():
    def entra(p, cr):
        aggiungi_vegetali(p, cr.controllore, 2)

    def piu(p, cr, ev):
        if ev.dati["giocatore"] == cr.controllore and ev.dati["lane"] == cr.lane:
            ev.dati["mana"]["Botanico"] = ev.dati["mana"].get("Botanico", 0) + 1
    return EffettiCarta(mantenimento={"costo": {"vegetali": 1}, "tipo": "speciale", "cumulativo": False},
                        entra=entra, inneschi={"produzione_terreno": piu})


@carta("Spinomostro")
def _spinomostro():
    return EffettiCarta(mantenimento={"costo": {"vegetali": 1}, "tipo": "normale", "cumulativo": False})


@carta("Florucertola")
def _florucertola():
    def piu(p, cr, voce, scelte):
        cr.attacco_temp += 1
    return EffettiCarta(attivate=[Attivata("attacco", piu, costo={"vegetali": 2}, rapida=True)])


@carta("Botanico zombie")
def _botanico_zombie():
    def pesca_scarta(p, cr, voce, scelte):
        pesca(p, cr.controllore)
        _scarta(p, cr.controllore)
    return EffettiCarta(attivate=[
        Attivata("pesca", pesca_scarta, costo={"vegetali": 1}),
        Attivata("vegetale", lambda p, cr, v, s: aggiungi_vegetali(p, cr.controllore, 1), costo={"vita": 3})])


@carta("Bolle d'erba")
def _bolle():
    def muore(p, cr):
        aggiungi_mana(p, cr.controllore, {"Botanico": 1})
        campo.entra_creatura(p, cr.controllore, p.carte[BOLLICINE], cr.lane, token=True)
    return EffettiCarta(muore=muore)


@carta(BOLLICINE)
def _bollicine():
    return EffettiCarta(attivate=[Attivata("mana", lambda p, b, v, s: aggiungi_mana(p, b.controllore, {"Botanico": 1}),
                                           costo={"vegetali": 1}, rapida=True, di_mana=True)])


@carta("Crescita disumana")
def _crescita():
    def effetto(p, voce):
        for cr in voce.validi:
            cr.attacco_temp += 3
            cr.vita_temp += 3
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta("Deformazione innaturale")
def _deformazione():
    def effetto(p, voce):
        for cr in voce.validi:
            cr.attacco_temp += 3
            cr.danno = max(0, campo.vita_massima(cr) - 1)   # vita attuale 1
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta("Sacca di Poter")
def _sacca():
    def costo(p, g, c, extra, voce):
        if not extra:
            return True
        if voce is None:
            return p.giocatori[g].vegetali >= 1
        keyword._paga_costo(p, g, {"vegetali": 1})
        voce.dati["seconda"] = True
        return True

    def effetto(p, voce):
        for cr in voce.validi[:2 if voce.dati.get("seconda") else 1]:
            campo.cura_creatura(p, cr)

    def bersagli(p, g, extra):
        scoperte = [c.uid for h in (g, 1 - g) for c in p.creature(h) if c.coperta_da is None]
        return list(combinations(scoperte, 2)) if extra else [(u,) for u in scoperte]
    return EffettiCarta(effetto=effetto, costo_aggiuntivo=costo, extra_possibili=lambda p, g, c: [None, True],
                        bersagli_possibili=bersagli)


@carta("Clessidra vegetale")
def _clessidra():
    def vita(p, o, voce, scelte):
        guadagna_vita(p, o.controllore, 2, o)
    return EffettiCarta(entra=lambda p, o: keyword.ottieni_rinvigorisci(p, o.controllore),
                        attivate=[Attivata("vita", vita, costo={"vegetali": 2})])


@carta("Lapide animale")
def _lapide():
    def bestia(p, o, ev):
        cr = ev.dati["creatura"]
        if cr.controllore == o.controllore and "Bestia" in cr.carta.sottotipi:
            guadagna_vita(p, o.controllore, 1, o)
    return EffettiCarta(inneschi={"creatura_al_cimitero": bestia})


@carta("Pietra di Shekara")
def _pietra():
    def produci(p, o, ev):
        if _inizio_produzioni(ev, o.controllore):
            aggiungi_mana(p, o.controllore, {"Botanico": 2 if p.giocatori[o.controllore].vegetali >= 10 else 1})
    return EffettiCarta(inneschi={"inizio_fase": produci})


@carta("Cubo convertitore verde")
def _cubo_convertitore():
    def fine(p, o, ev):
        abilita.sacrifica_oggetto(p, o)
    return EffettiCarta(
        inneschi={"fine_turno": fine},
        attivate=[Attivata("mana", lambda p, o, v, s: aggiungi_mana(p, o.controllore, {"Botanico": 1}),
                           costo={"vegetali": 4}, rapida=True, di_mana=True)])


@carta("Aggrovigliare")
def _aggrovigliare():
    def effetto(p, voce):
        for cr in voce.validi:
            keyword.sospendi(p, cr, 3)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta("Semitrappola")
def _semitrappola():
    def scatta(p, t, ev):
        g = t.controllore
        cr = ev.dati["attaccante"]
        i = next((k for k, ln in enumerate(p.giocatori[g].lane) if t in ln.trappole), None)
        if i is None or not t.coperta or cr.controllore == g or ev.dati["lane"] != i:
            return

        def effetto(p):
            infliggi_danno(p, t, cr, campo.vita_massima(cr) - cr.danno)
            keyword.ottieni_rinvigorisci(p, g)
        rivela_trappola(p, g, t, effetto)
    return EffettiCarta(inneschi={"attacco_dichiarato": scatta})


@carta("Richiamo della natura")
def _richiamo():
    def effetto(p, voce):
        for cr in _scoperte_tue(p, voce.g):
            cr.attacco_temp += 3
            cr.vita_temp += 3
    return EffettiCarta(effetto=effetto, costo_alternativo={"vegetali": 4})


# ---- Lotto A2 ------------------------------------------------------------------------------------

ABERRAZIONE = "Aberrazione filiforme"
FIORE = "Fiore di pietra"


@carta("Arciere di mais")
def _arciere():
    return EffettiCarta()                                  # le restrizioni d'attacco sono regole di combattimento


@carta("Grande tundra piangente")
def _tundra():
    return EffettiCarta()                                  # "Aperta": il dato senza_trappole la rende un Terreno Aperto


def _casa_fungo_restrizione(p, cr, s):
    return s.carta.nome != "Casa fungo" or "Bestia" in cr.carta.sottotipi


if _casa_fungo_restrizione not in campo.RESTRIZIONI_COPERTURA:
    campo.RESTRIZIONI_COPERTURA.append(_casa_fungo_restrizione)


@carta("Casa fungo")
def _casa_fungo():
    def copia(p, cr, voce, scelte):
        campo.entra_creatura(p, cr.controllore, cr.carta, cr.lane, token=True)

    def uscita(p, s, ev):
        cr = ev.dati["creatura"]
        if ev.dati["struttura"] is s and "Bestia" in cr.carta.sottotipi:
            cr.dati.setdefault("attivate_turno", []).append(
                Attivata("copia", copia, costo={"vegetali": 1}, rapida=True, una_volta_per_turno=True))
    return EffettiCarta(inneschi={"creatura_uscita": uscita})


@carta("Triste castello di Caroto")
def _castello():
    def coperta(p, s, ev):
        if ev.dati["struttura"] is s:
            ev.dati["creatura"].stati.add("Depressa")

    def uscita(p, s, ev):
        if ev.dati["struttura"] is s:
            ev.dati["creatura"].keyword.add("Incorruttibile")
            keyword.ottieni_rinvigorisci(p, s.controllore)
    return EffettiCarta(inneschi={"creatura_coperta": coperta, "creatura_uscita": uscita})


def _cavalier_protegge(p, s):
    ln = p.giocatori[s.controllore].lane[s.lane]
    for cav in ln.creature:
        if cav.carta.nome == "Cavalier Arbusto":
            if p.sceglie_pagare is None or p.sceglie_pagare(p, s.controllore, cav):
                keyword.sacrifica(p, cav)
                return True
    return False


if _cavalier_protegge not in campo.PREVENZIONI_STRUTTURA:
    campo.PREVENZIONI_STRUTTURA.append(_cavalier_protegge)


@carta("Cavalier Arbusto")
def _cavalier():
    def solace(p, carta, voce, scelte):
        g = voce.g
        cimitero = p.giocatori[g].cimitero
        legali = campo.lane_legali(p, g, carta)
        if carta not in cimitero or not legali:
            return
        cimitero.remove(carta)
        campo.entra_creatura(p, g, carta, campo._scegli_lane(p, g, carta, legali))
    return EffettiCarta(attivate=[Attivata("solace", solace, costo={"vegetali": 4}, dal_cimitero=True)])


def _frassino_mantenimento(p, g, o):
    if not isinstance(o, CreaturaInCampo) or o.controllore != g:
        return None
    ln = p.giocatori[g].lane[o.lane]
    return {"vegetali": 1} if any(s.carta.nome == "Frassino dell'impiccato" for s in ln.strutture) else None


if _frassino_mantenimento not in keyword.MANTENIMENTI_ALTERNATIVI:
    keyword.MANTENIMENTI_ALTERNATIVI.append(_frassino_mantenimento)


@carta("Frassino dell'impiccato")
def _frassino():
    def inizio(p, s, ev):
        if ev.dati["giocatore"] != s.controllore:
            return
        cr = s.coperte[0] if s.coperte else None
        if cr is not None and cr.dati.get("turni_coperta", 0) > 3 and tira_dado(p, s, "5 o 6") >= 5:
            keyword.trasforma(p, cr, p.carte[ABERRAZIONE])
        else:
            aggiungi_vegetali(p, s.controllore, 1)
    return EffettiCarta(inneschi={"inizio_turno": inizio})


@carta(ABERRAZIONE)
def _aberrazione():
    return EffettiCarta(mantenimento={"costo": {"vegetali": 1}, "tipo": "speciale", "cumulativo": False})


def _tempio_extra(p, g):
    return sum(1 for s in p.strutture() if s.controllore == g and s.carta.nome == "Tempio del sacrificio del girasole"
               and s.coperte)


if _tempio_extra not in mana.VEGETALI_EXTRA:
    mana.VEGETALI_EXTRA.append(_tempio_extra)


@carta("Tempio del sacrificio del girasole")
def _tempio():
    def inizio(p, s, ev):
        if ev.dati["giocatore"] == s.controllore:
            for cr in list(s.coperte):
                infliggi_danno(p, s, cr, 1)
    return EffettiCarta(inneschi={"inizio_turno": inizio})


def _bono_copia(p, g, att, costo):
    """"Puoi copiare quell'azione": lo decide chi la usa, una volta per ogni Bonosmaitropekia (è una sola: Leggendaria)."""
    return costo.get("vegetali", 0) > 0 and any(
        cr.carta.nome == "Bonosmaitropekia" and cr.coperta_da is None for cr in p.creature(g)) \
        and abilita.scegli(p, g, "copia", [True, False])


if _bono_copia not in abilita.COPIE_ATTIVATE:
    abilita.COPIE_ATTIVATE.append(_bono_copia)


@carta("Bonosmaitropekia")
def _bonosmaitropekia():
    def costo(p, g, c, extra, voce):
        if voce is None:
            return p.giocatori[g].vegetali >= 1
        keyword._paga_costo(p, g, {"vegetali": 1})
        return True

    def muore(p, cr):
        campo.entra_creatura(p, cr.controllore, p.carte["Piccolo uomo verdura"], cr.lane, token=True)
    return EffettiCarta(muore=muore, costo_aggiuntivo=costo)


@carta("Florealizzazione")
def _florealizzazione():
    def effetto(p, voce):
        for cr in voce.validi:
            keyword.trasforma(p, cr, p.carte[FIORE])
            cr.keyword.clear()
            for chiave in ("mantenimento", "attivate_extra", "attivate_turno", "keyword_turno"):
                cr.dati.pop(chiave, None)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta(FIORE)
def _fiore():
    return EffettiCarta()


@carta("Naturalizzare")
def _naturalizzare():
    def piu(p, inc, ev):
        for gio in p.giocatori:
            for ln in gio.lane:
                if inc in ln.incantesimi and ev.dati["terreno"] is ln.terreno:
                    ev.dati["mana"]["Botanico"] = ev.dati["mana"].get("Botanico", 0) + 1
    return EffettiCarta(inneschi={"produzione_terreno": piu})
