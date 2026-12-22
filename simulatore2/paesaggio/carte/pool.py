"""Resto del pool (Task 16): Mente, generiche e le altre carte non di uno starter."""
from itertools import combinations

from ..dati import ELEMENTI
from ..eventi import Evento, emetti
from ..regole import abilita, campo, combattimento, keyword, pila
from ..regole.keyword import infliggi_danno
from ..regole.mana import aggiungi_mana, aggiungi_vegetali, espandi_conoscenza, guadagna_vita, perdi_vita
from ..regole.pila import SONO_MAGIE, annulla, annullabili, fra_le_creature, rivela_trappola
from ..regole.preparazione import pesca
from ..stato import CartaInCampo, CreaturaInCampo, Giocatore
from .registro import Attivata, EffettiCarta, Modificatore, carta


def _indice(b):
    """Il bersaglio giocatore arriva come indice o come oggetto Giocatore."""
    return b.idx if isinstance(b, Giocatore) else b


def _scarta(p, g, carta_scelta=None):
    """Scarta una carta (scelta dal giocatore se non indicata) dalla mano di g."""
    mano = p.giocatori[g].mano
    if not mano:
        return
    c = carta_scelta or abilita.scegli(p, g, "scarta", list(mano))
    mano.remove(c)
    p.giocatori[g].cimitero.append(c)
    emetti(p, Evento("carta_scartata", {"giocatore": g, "carta": c}))


def _ha_reliquia(p, g):
    return any(o.carta.tipo == "Magia reliquia" for o in p.giocatori[g].reliquiario)


def _cerca(p, g, filtro):
    """"Cerca nel tuo mazzo una carta X, rivelala e mettila nella tua mano. Poi mescola il mazzo." """
    mazzo = p.giocatori[g].mazzo
    opzioni = [c for c in mazzo if filtro(c)]
    if opzioni:
        c = abilita.scegli(p, g, "cerca_nel_mazzo", opzioni)
        mazzo.remove(c)
        p.giocatori[g].mano.append(c)
        emetti(p, Evento("carta_rivelata", {"giocatore": g, "carta": c}))
    p.rng.shuffle(mazzo)


def _osserva(p, g, x):
    """Osserva X: il giocatore sceglie quali carte guardate mettere in fondo (di default nessuna)."""
    def scegli(viste):
        fondo = []
        resto = list(viste)
        while resto:
            c = abilita.scegli(p, g, "osserva_in_fondo", [None, *resto])
            if c is None:
                break
            fondo.append(c)
            resto.remove(c)
        return fondo
    keyword.osserva(p, g, x, scegli)


def _guarda_mano(p, g, avversario):
    emetti(p, Evento("mano_guardata", {"giocatore": g, "bersaglio": avversario}))


# ---- Magie Mente e generiche ---------------------------------------------------------------

@carta("Periodo")
def _periodo():
    return EffettiCarta(effetto=lambda p, voce: pesca(p, voce.g))


@carta("Rimorso")
def _rimorso():
    def effetto(p, voce):
        pesca(p, voce.g)
        _scarta(p, voce.g)
    return EffettiCarta(effetto=effetto)


@carta("Mangiapietrame")
def _mangiapietrame():
    def effetto(p, voce):
        pesca(p, voce.g, 2)
        perdi_vita(p, voce.g, 2)
    return EffettiCarta(effetto=effetto)


@carta("Decafantasia del prodotto mentale")
def _decafantasia():
    def effetto(p, voce):
        for b in map(_indice, voce.validi):
            keyword.ostruisci(p, voce.g, b, lambda mano: abilita.scegli(p, voce.g, "ostruisci", mano))
    return EffettiCarta(effetto=effetto, bersagli_possibili=lambda p, g, extra: [(("g", 1 - g),)])


@carta("Legge caldaica")
def _legge_caldaica():
    def effetto(p, voce):
        _osserva(p, voce.g, 3)
        pesca(p, voce.g, 3)
    return EffettiCarta(effetto=effetto)


@carta("Osservare il noumeno")
def _noumeno():
    def effetto(p, voce):
        pesca(p, voce.g, 6)
        _guarda_mano(p, voce.g, 1 - voce.g)
    return EffettiCarta(effetto=effetto)


@carta("Ricerca del povero")
def _ricerca():
    return EffettiCarta(effetto=lambda p, voce: _cerca(p, voce.g, lambda c: c.tipo.startswith("Magia")))


@carta("Simulatore di finzioni")
def _simulatore():
    return EffettiCarta(effetto=lambda p, voce: _cerca(p, voce.g, lambda c: c.tipo == "Terreno"))


@carta("Igiene mentale")
def _igiene():
    def effetto(p, voce):
        if _ha_reliquia(p, voce.g):
            pesca(p, voce.g)
            guadagna_vita(p, voce.g, 2, voce.carta)
    return EffettiCarta(effetto=effetto)


@carta("Ansiolitico d'emergenza")
def _ansiolitico():
    def effetto(p, voce):
        if _ha_reliquia(p, voce.g):
            for cr in voce.validi:
                if isinstance(cr, CreaturaInCampo):
                    keyword.pacifizza(p, cr)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature(se=lambda p, g, c: _ha_reliquia(p, g)))


@carta("Microrivelazione")
def _microrivelazione():
    def effetto(p, voce):
        g = voce.g
        mazzo = p.giocatori[g].mazzo
        viste = list(reversed(mazzo[-4:]))
        if not viste:
            return
        emetti(p, Evento("mazzo_guardato", {"giocatore": g, "carte": tuple(viste)}))
        modo = abilita.scegli(p, g, "modo", [1, 2])
        presa = abilita.scegli(p, g, "carta", viste)
        mazzo.remove(presa)
        p.giocatori[g].mano.append(presa)
        resto = list(viste)
        resto.remove(presa)
        if modo == 1:
            for c in resto:
                mazzo.remove(c)
                p.giocatori[g].cimitero.append(c)
        else:
            while resto:                                   # "in fondo, in qualsiasi ordine": ognuna sotto le precedenti
                c = abilita.scegli(p, g, "in_fondo", resto)
                resto.remove(c)
                mazzo.remove(c)
                mazzo.insert(0, c)
            _scarta(p, g)
    return EffettiCarta(effetto=effetto)


@carta("Sfondacatrami")
def _sfondacatrami():
    def effetto(p, voce):
        for o in voce.validi:
            if isinstance(o, CartaInCampo) and o.carta.tipo == "Magia reliquia":
                abilita.sacrifica_oggetto(p, o)
                emetti(p, Evento("reliquia_distrutta", {"oggetto": o}))
    return EffettiCarta(effetto=effetto,
                        bersagli_possibili=lambda p, g, extra: [
        (o.uid,) for h in (1 - g, g) for o in p.giocatori[h].reliquiario if o.carta.tipo == "Magia reliquia"])


@carta("Cristallo di Botan")
def _cristallo_botan():
    def costo(p, g, c, extra, voce):
        mano = p.giocatori[g].mano
        scelte = list(extra or [])
        if voce is None:
            return len(scelte) == 2 and scelte[0] is not scelte[1] and all(x in mano for x in scelte) \
                or (len(scelte) == 2 and scelte[0] == scelte[1] and mano.count(scelte[0]) >= 2)
        for x in scelte:
            _scarta(p, g, x)
        return True

    def coppie(p, g, c):
        mano = list(p.giocatori[g].mano)
        mano.remove(c)
        return [list(x) for x in dict.fromkeys(combinations(sorted(mano, key=lambda x: x.nome), 2))]

    def effetto(p, voce):
        aggiungi_mana(p, voce.g, {"Mente": 3})
    return EffettiCarta(effetto=effetto, costo_aggiuntivo=costo, extra_possibili=coppie)


@carta("Psicoemorragia")
def _psicoemorragia():
    def effetto(p, voce):
        for cr in voce.validi:
            g = cr.controllore
            infliggi_danno(p, voce.carta, cr, 3)
            keyword.macina(p, g, 2)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta("Severance")
def _severance():
    def effetto(p, voce):
        g = voce.g
        perdi_vita(p, g, (p.giocatori[g].vita + 1) // 2)
        for b in map(_indice, voce.validi):
            keyword.macina(p, b, (len(p.giocatori[b].mazzo) + 1) // 2)
    return EffettiCarta(effetto=effetto, bersagli_possibili=lambda p, g, extra: [(("g", 1 - g),), (("g", g),)])


@carta("Elisir abietto")
def _elisir():
    def effetto(p, voce):
        for cr in voce.validi:
            cr.stati.add("Furiosa")
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta("Ripristino strutture")
def _ripristino_strutture():
    def effetto(p, voce):
        for s in p.strutture():
            if s.controllore == voce.g:
                campo.cura_struttura(p, s)
    return EffettiCarta(effetto=effetto)


@carta("Pira di Zusan")
def _pira():
    def costo(p, g, c, extra, voce):
        if voce is None:
            return isinstance(extra, CreaturaInCampo) and extra.controllore == g and p.trova(extra.uid) is extra
        keyword.sacrifica(p, extra)
        return True

    def effetto(p, voce):
        for c in voce.validi:
            for gio in p.giocatori:
                if c in gio.cimitero:
                    gio.cimitero.remove(c)
                    gio.esilio.append(c)
                    break
    return EffettiCarta(effetto=effetto, costo_aggiuntivo=costo, extra_possibili=lambda p, g, c: list(p.creature(g)),
                        bersagli_possibili=lambda p, g, extra: [
                            (("c", h, n),) for h in (1 - g, g) for n in dict.fromkeys(c.nome for c in p.giocatori[h].cimitero)])


# ---- Reliquie e oggetti --------------------------------------------------------------------

@carta("Pietra di legno")
def _pietra_di_legno():
    def effetto(p, o, voce, scelte):
        g = o.controllore
        colore = scelte or abilita.scegli(p, g, "colore", ELEMENTI)
        aggiungi_mana(p, g, {colore: 1})
        perdi_vita(p, g, 1)
    return EffettiCarta(attivate=[Attivata("mana", effetto, una_volta_per_turno=True)])


@carta("Congegno per malati")
def _congegno():
    def paga_e_pesca(p, o, ev):
        g = o.controllore
        if keyword.puo_pagare_ora(p, g, {"vita": 3}, o) is None:
            return
        if p.sceglie_pagare is not None and not p.sceglie_pagare(p, g, o):
            return
        keyword._paga_costo(p, g, {"vita": 3})
        pesca(p, g)

    def creatura(p, o, ev):
        if ev.dati["creatura"].controllore == o.controllore:
            paga_e_pesca(p, o, ev)

    def struttura(p, o, ev):
        if ev.dati["struttura"].controllore == o.controllore:
            paga_e_pesca(p, o, ev)
    return EffettiCarta(inneschi={"creatura_al_cimitero": creatura, "struttura_caduta": struttura})


@carta("Macinatore")
def _macinatore():
    return EffettiCarta(attivate=[Attivata(
        "macina", lambda p, o, v, s: keyword.macina(p, 1 - o.controllore, 1), costo={"Generico": 1})])


# ---- Creature e Terreni --------------------------------------------------------------------

@carta("Gigante severo")
def _gigante():
    return EffettiCarta()


@carta("Lande di cemento")
def _lande():
    return EffettiCarta()                                  # "Aperta": il dato senza_trappole basta


def _sconto_mente(solo_magie):
    def sconto(p, o, g, c):
        if "Mente" not in c.identita:
            return 0
        return 1 if (not solo_magie or c.tipo.startswith("Magia")) else 0
    return sconto


@carta("Sentinella metaforica")
def _sentinella():
    return EffettiCarta(riduzione_costo=_sconto_mente(False))


@carta("Drago marino")
def _drago_marino():
    return EffettiCarta(riduzione_costo=_sconto_mente(True))


@carta("Bisturi di mana")
def _bisturi():
    def sconto(p, o, g, c):
        if not c.tipo.startswith("Magia") or not _ha_reliquia(p, g):
            return 0
        primo = next(x for x in p.giocatori[g].reliquiario if x.carta.nome == "Bisturi di mana")
        return 1 if o is primo else 0                      # non si cumula con altre copie
    return EffettiCarta(riduzione_costo=sconto)


# ==== Lotto B2 =====================================================================================

def _costo_totale(c):
    return sum(c.costo.values())


@carta("Obliterare")
def _obliterare():
    def effetto(p, voce):
        for v in voce.validi:
            if v in p.pila and v.g != voce.g and v.tipo in ("creatura", "struttura"):
                annulla(p, v)
    return EffettiCarta(effetto=effetto,
                        bersagli_possibili=lambda p, g, extra: annullabili(p, g, ("creatura", "struttura")))


@carta("Necronegoziare")
def _necronegoziare():
    def effetto(p, voce):
        for v in voce.validi:
            if v in p.pila and v.g != voce.g and v.tipo in SONO_MAGIE:
                annulla(p, v)
                guadagna_vita(p, v.g, _costo_totale(v.carta), voce.carta)
                pesca(p, voce.g)
    return EffettiCarta(effetto=effetto, bersagli_possibili=lambda p, g, extra: annullabili(p, g, SONO_MAGIE))


@carta("Malattia del prione")
def _malattia():
    def scatta(p, t, ev):
        fonte, cr = ev.dati["fonte"], ev.dati["bersaglio"]
        if not t.coperta or not isinstance(fonte, CreaturaInCampo) or not isinstance(cr, CreaturaInCampo):
            return
        if campo.vita_massima(cr) - cr.danno > 0:
            return
        rivela_trappola(p, t.controllore, t, lambda p: fonte.stati.add("Prione"))
    return EffettiCarta(inneschi={"danno_inflitto": scatta})


@carta("Nanoparticella involontaria")
def _nanoparticella():
    def effetto(p, t):
        if p.rng.randint(1, 6) % 2 == 0:
            return
        for g in (p.giocatore_di_turno, 1 - p.giocatore_di_turno):
            mano = p.giocatori[g].mano
            if mano:
                _scarta(p, g, p.rng.choice(mano))
            mie = [cr for cr in p.creature(g)]
            if mie:
                keyword.sacrifica(p, abilita.scegli(p, g, "sacrifica", mie))

    def inizio(p, t, ev):
        if ev.dati["giocatore"] != t.controllore:
            return
        if t.coperta:
            rivela_trappola(p, t.controllore, t, lambda p: effetto(p, t), permanente=True)
        else:
            effetto(p, t)
    return EffettiCarta(inneschi={"inizio_turno": inizio})


@carta("Rubino dell'immortalità")
def _rubino():
    def inizio(p, t, ev):
        g = t.controllore
        if ev.dati["giocatore"] == g and t.coperta and not p.giocatori[g].mano:
            rivela_trappola(p, g, t, lambda p: guadagna_vita(p, g, p.giocatori[g].vita, t))
    return EffettiCarta(inneschi={"inizio_turno": inizio})


@carta("Golem schizofrenico")
def _golem():
    def entra(p, cr):
        cr.dati["mantenimento"] = {"costo": {"Generico": 1}, "tipo": "normale", "cumulativo": False}

    def letale(p, cr, ev):
        b = ev.dati["bersaglio"]
        if ev.dati["fonte"] is cr and isinstance(b, CreaturaInCampo) and campo.vita_massima(b) - b.danno <= 0:
            espandi_conoscenza(p, cr.controllore)
    return EffettiCarta(entra=entra, inneschi={"danno_inflitto": letale})


@carta("Torturatore di Valdiria")
def _torturatore():
    def annuncio(p, cr, ev):                              # 6.8: il modo e la trappola bersaglio si dicono subito
        g = cr.controllore
        opzioni = [t for ln in p.giocatori[1 - g].lane for t in ln.trappole]
        modo = abilita.scegli(p, g, "torturatore", ["trappola", "scarta"])
        return modo, abilita.scegli(p, g, "trappola", opzioni) if modo == "trappola" and opzioni else None

    def entra(p, cr, scelta):
        g = cr.controllore
        modo, t = scelta
        if modo == "trappola":
            if t is not None:
                for ln in p.giocatori[1 - g].lane:
                    if t in ln.trappole:
                        ln.trappole.remove(t)
                campo.al_cimitero(p, t)
                emetti(p, Evento("trappola_distrutta", {"trappola": t}))
        else:
            mano = p.giocatori[1 - g].mano
            if mano:
                _scarta(p, 1 - g, p.rng.choice(mano))
        espandi_conoscenza(p, g)
    return EffettiCarta(entra=entra, annuncio={"entra": annuncio})


def _testuggine_restrizione(p, cr, s):
    return cr.carta.nome != "Testuggine temporale"


if _testuggine_restrizione not in campo.RESTRIZIONI_COPERTURA:
    campo.RESTRIZIONI_COPERTURA.append(_testuggine_restrizione)


@carta("Testuggine temporale")
def _testuggine():
    def danno(p, cr, ev):
        if ev.dati["bersaglio"] is cr:
            pesca(p, cr.controllore)
    return EffettiCarta(inneschi={"danno_inflitto": danno})


def _globo_in_campo(p):
    return any(o.carta.nome == "Globo della piramide" for gio in p.giocatori for o in gio.reliquiario)


def _legge_in_campo(p):
    return any(o.carta.nome == "Legge imparziale" for gio in p.giocatori for o in gio.reliquiario)


if not getattr(combattimento, "_pool_agganciato", False):
    combattimento.RESTRIZIONI_ATTACCO.append(lambda p, g, cr, d: _globo_in_campo(p))
    combattimento.COSTI_ATTACCO.append(lambda p, g, cr: {"Generico": 1} if _legge_in_campo(p) else {})
    combattimento._pool_agganciato = True


@carta("Globo della piramide")
def _globo():
    def entra(p, o):
        o.dati["mantenimento"] = {"costo": {"vita": 1}, "tipo": "normale", "cumulativo": False}
    return EffettiCarta(entra=entra)


@carta("Legge imparziale")
def _legge():
    return EffettiCarta()


def _camera_blocca(p, g):
    return any(s.carta.nome == "Camera di prismi" and s.controllore != g
               and any("Depressa" in cr.stati for cr in s.coperte) for s in p.strutture())


if _camera_blocca not in pila.BLOCCHI_TRAPPOLE:
    pila.BLOCCHI_TRAPPOLE.append(_camera_blocca)


@carta("Camera di prismi")
def _camera():
    def coperta(p, s, ev):
        if ev.dati["struttura"] is s:
            ev.dati["creatura"].stati.add("Depressa")
    return EffettiCarta(inneschi={"creatura_coperta": coperta})


@carta("Biblioliblioteca")
def _biblioliblioteca():
    def esce(p, s, ev):
        cr = ev.dati["creatura"]
        if ev.dati["struttura"] is not s or not ev.dati["studio"]:
            return
        cr.keyword |= {"Trascendenza", "Risveglio"}
        if "Studioso" in cr.carta.sottotipi:
            cr.attacco_perm += 1
            cr.vita_perm += 1
    return EffettiCarta(entra=lambda p, s: s.dati.update(studia=True), inneschi={"creatura_scoperta": esce})


@carta("Macchina per le macchine")
def _macchina():
    def costo(p, g, s, scelte, esegui):
        if scelte not in p.giocatori[g].mano:
            return False
        if esegui:
            _scarta(p, g, scelte)
        return True

    def guarda(p, s, voce, scelte):
        _guarda_mano(p, s.controllore, 1 - s.controllore)

    def fine(p, s, ev):
        if ev.dati["giocatore"] == s.controllore:
            for cr in s.coperte:
                if cr.dati.get("turni_coperta", 0) >= 2:
                    cr.keyword.add("Ossessione")
    return EffettiCarta(inneschi={"fine_turno": fine},
                        attivate=[Attivata("guarda", guarda, una_volta_per_turno=True, costo_extra=costo,
                                           scelte_possibili=lambda p, g, s: [
                                               ("carta", n) for n in dict.fromkeys(c.nome for c in p.giocatori[g].mano)])])


@carta("Trasmigratore")
def _trasmigratore():
    def sposta(p, o, voce, scelte):
        g = o.controllore
        for cr in voce.validi:
            if not isinstance(cr, CreaturaInCampo) or cr.controllore != g:
                continue
            legali = [i for i in campo.lane_legali(p, g, cr.carta, movimento=True) if i != cr.lane]
            if not legali:
                continue
            nuova = campo._scegli_lane(p, g, cr.carta, legali)
            campo.scopri_forzata(p, cr)
            p.giocatori[g].lane[cr.lane].creature.remove(cr)
            p.giocatori[g].lane[nuova].creature.append(cr)
            cr.lane = nuova
            emetti(p, Evento("creatura_spostata", {"creatura": cr}))
    return EffettiCarta(attivate=[Attivata("sposta", sposta, rapida=True, sacrifica=True,
                                           bersagli_possibili=fra_le_creature(sue=False, se=lambda p, g, c: any(
                                               i != c.lane for i in campo.lane_legali(p, g, c.carta, movimento=True))))])


@carta("Pioggia")
def _pioggia():
    def piazzata(p, inc, ev):
        if ev.dati["incantesimo"] is not inc:
            return
        produce = [k for k, v in ev.dati["terreno"].carta.produzione.items() if v]
        if produce:
            inc.dati["tipo"] = abilita.scegli(p, inc.controllore, "mana_pioggia", produce)

    def meno(p, inc, ev):
        tipo = inc.dati.get("tipo")
        for gio in p.giocatori:
            for ln in gio.lane:
                if inc in ln.incantesimi and ev.dati["terreno"] is ln.terreno and tipo in ev.dati["mana"]:
                    ev.dati["mana"][tipo] = max(0, ev.dati["mana"][tipo] - 1)
    return EffettiCarta(inneschi={"incantesimo_piazzato": piazzata, "produzione_terreno": meno})


# ==== Lotto C1: Terreni, Strutture e magie globali =============================================

def _lane_di(p, o):
    """(giocatore, lane) di un Terreno o altro oggetto in lane."""
    for g in (0, 1):
        for i, ln in enumerate(p.giocatori[g].lane):
            if ln.terreno is o:
                return g, i
            if o in ln.incantesimi:
                return g, i
    return None, None


def _distruggi_struttura(p, s):
    s.colpi = campo.colpi_necessari(s, p)
    campo._cade(p, s)


def _forma(p, cr, nome):
    """Una creatura diventa un'altra carta e perde tutte le abilità; i counter restano."""
    keyword.trasforma(p, cr, p.carte[nome])
    cr.keyword.clear()
    for chiave in ("mantenimento", "attivate_extra", "attivate_turno", "keyword_turno"):
        cr.dati.pop(chiave, None)


def _terreno_in(p, s):
    return p.giocatori[s.controllore].lane[s.lane].terreno


def _giardini_mantenimento(p, t):
    g, i = _lane_di(p, t)
    return {"vegetali": 2 + (len(p.giocatori[g].lane[i].strutture) if g is not None else 0)}


@carta("Giardini superiori")
def _giardini():
    def entra(p, t):
        t.dati["mantenimento"] = {"costo": {}, "costo_fn": _giardini_mantenimento, "tipo": "speciale",
                                  "cumulativo": False}

    def piu3(p, t, cr):
        g, i = _lane_di(p, t)
        if cr.coperta_da is not None and cr.controllore == g and cr.lane == i and "Guerriero" in cr.carta.sottotipi:
            return {"attacco": 3}
    return EffettiCarta(entra=entra, continui=[Modificatore(piu3, solo_scoperte=False)])


@carta("Promontorio Fatato")
def _promontorio():
    def converti(p, t, ev):
        if ev.dati["terreno"] is not t:
            return
        totale = sum(ev.dati["mana"].values())
        if not totale:
            return
        n = abilita.scegli(p, t.controllore, "converti", list(range(totale, -1, -1)))
        for k in list(ev.dati["mana"]):
            togli = min(n, ev.dati["mana"][k])
            ev.dati["mana"][k] -= togli
            n -= togli
            if togli and ev.dati["mana"][k] == 0:
                del ev.dati["mana"][k]
        convertiti = totale - sum(ev.dati["mana"].values())
        if convertiti:
            aggiungi_vegetali(p, t.controllore, convertiti)
    return EffettiCarta(inneschi={"produzione_terreno": converti})


@carta("Necrosi")
def _necrosi():
    def inizio(p, inc, ev):
        g, i = _lane_di(p, inc)
        if g is None or ev.dati["giocatore"] != g:
            return
        for cr in list(p.giocatori[g].lane[i].creature):
            if cr.coperta_da is None:
                infliggi_danno(p, inc, cr, 1)
    return EffettiCarta(inneschi={"inizio_turno": inizio})


@carta("Rovine proibite")
def _rovine():
    def inizio(p, t, ev):
        g, i = _lane_di(p, t)
        if g is None or ev.dati["giocatore"] != g:
            return
        ln = p.giocatori[g].lane[i]
        if not ln.creature and not ln.strutture:
            pesca(p, g)

    def fine(p, t, ev):
        g, i = _lane_di(p, t)
        if g is None or ev.dati["giocatore"] != g:
            return
        opzioni = ["vita"]
        if list(p.creature(g)):
            opzioni.append("creatura")
        if list(p.strutture(g)):
            opzioni.append("struttura")
        scelta = abilita.scegli(p, g, "rovine", opzioni)
        if scelta == "creatura":
            keyword.distruggi(p, abilita.scegli(p, g, "distruggi", list(p.creature(g))), t)
        elif scelta == "struttura":
            _distruggi_struttura(p, abilita.scegli(p, g, "distruggi", list(p.strutture(g))))
        else:
            perdi_vita(p, g, 2)
    return EffettiCarta(inneschi={"inizio_turno": inizio, "fine_turno": fine})


@carta("Caverna")
def _caverna():
    def inizio(p, s, ev):
        if ev.dati["giocatore"] == s.controllore:
            for cr in s.coperte:
                cr.vita_perm += 1
                campo.cura_creatura(p, cr, 1)
    return EffettiCarta(inneschi={"inizio_turno": inizio})


def _landa_meno_colpi(p, s):
    t = _terreno_in(p, s)
    return -1 if t is not None and t.carta.nome == "Landa Laida" else 0


if _landa_meno_colpi not in campo.MODIFICHE_COLPI:
    campo.MODIFICHE_COLPI.append(_landa_meno_colpi)


@carta("Landa Laida")
def _landa():
    def zombie(p, t, ev):
        s = ev.dati["struttura"]
        g, i = _lane_di(p, t)
        if g is not None and s.controllore == g and s.lane == i:
            campo.entra_creatura(p, g, p.carte["Zombie"], i, token=True)
    return EffettiCarta(inneschi={"struttura_caduta": zombie})


@carta("Cittadella d'argento")
def _cittadella():
    def incorruttibile(p, t, cr):
        g, i = _lane_di(p, t)
        if cr.controllore == g and cr.lane == i and not cr.carta.identita:
            return {"keyword": {"Incorruttibile"}}
    return EffettiCarta(continui=[Modificatore(incorruttibile)])


@carta("Frutteto del tutto")
def _frutteto():
    def piu(p, t, ev):
        n = ev.dati["mana"].pop("Generico", 0) if ev.dati["terreno"] is t else 0
        if n:                                                # il mana stampato è dell'elemento scelto, non in più
            colore = abilita.scegli(p, t.controllore, "colore", ELEMENTI)
            ev.dati["mana"][colore] = ev.dati["mana"].get(colore, 0) + n
    return EffettiCarta(inneschi={"produzione_terreno": piu})


@carta("Laghetto celeste")
def _laghetto():
    return EffettiCarta()


for _radura in ("Radura di sangue", "Radura di luce", "Radura meccanica", "Radura della mente", "Radura botanica",
                "Radura generica"):                           # 1.7: nessun testo, solo 2 mana e 2 slot
    carta(_radura)(EffettiCarta)


def _tempio_restrizione(p, cr, s):
    t = _terreno_in(p, s)
    return t is None or t.carta.nome != "Grande tempio di Akranos" or cr.carta.leggendaria


if _tempio_restrizione not in campo.RESTRIZIONI_COPERTURA:
    campo.RESTRIZIONI_COPERTURA.append(_tempio_restrizione)


@carta("Grande tempio di Akranos")
def _grande_tempio():
    return EffettiCarta()


@carta("Piedistallo promateriale")
def _piedistallo():
    def entra(p, o):
        g = o.controllore
        terreni = [ln.terreno for gio in p.giocatori for ln in gio.lane if ln.terreno is not None]
        if not terreni:
            return
        t = abilita.scegli(p, g, "terreno", terreni)
        tipi = [k for k, v in t.carta.produzione.items() if v]
        if tipi:
            o.dati["terreno_uid"] = t.uid
            o.dati["tipo"] = abilita.scegli(p, g, "tipo_mana", tipi)

    def piu(p, o, ev):
        if ev.dati["terreno"].uid == o.dati.get("terreno_uid"):
            tipo = o.dati["tipo"]
            ev.dati["mana"][tipo] = ev.dati["mana"].get(tipo, 0) + 2
    return EffettiCarta(entra=entra, inneschi={"produzione_terreno": piu})


@carta("Carnificazione")
def _carnificazione():
    def effetto(p, voce):
        for cr in [c for c in p.creature() if c.coperta_da is None]:
            _forma(p, cr, "Poltiglia di carne")
    return EffettiCarta(effetto=effetto)


@carta("Poltiglia di carne")
def _poltiglia():
    return EffettiCarta()


@carta("Cataclisma divino")
def _cataclisma():
    def effetto(p, voce):
        condannate = [c for c in p.creature() if c.coperta_da is None]
        for s in list(p.strutture()):
            _distruggi_struttura(p, s)                    # le coperte si scoprono e sopravvivono
        for cr in condannate:
            if p.trova(cr.uid) is cr:
                keyword.distruggi(p, cr, voce.carta)
    return EffettiCarta(effetto=effetto)


def _in_mano(p, oggetto):
    p.giocatori[oggetto.proprietario].mano.append(oggetto.carta)


@carta("Tempesta mentale")
def _tempesta():
    def effetto(p, voce):
        scoperte = [c for c in p.creature() if c.coperta_da is None]
        for s in list(p.strutture()):
            ln = p.giocatori[s.controllore].lane[s.lane]
            keyword.nota_distruzione(p, s.controllore, s.lane)
            for cr in list(s.coperte):
                campo.scopri_forzata(p, cr)
            s.coperte = []
            ln.strutture.remove(s)
            _in_mano(p, s)
        for cr in scoperte:
            p.giocatori[cr.controllore].lane[cr.lane].creature.remove(cr)
            if not cr.token:
                _in_mano(p, cr)
    return EffettiCarta(effetto=effetto)


@carta("Terremoto meccanico")
def _terremoto():
    def effetto(p, voce):
        p.effetti["senza_produzione"] = {0: 3, 1: 3}
    return EffettiCarta(effetto=effetto)


@carta("Guerriero disonesto")
def _guerriero_disonesto():
    return EffettiCarta(entra=lambda p, cr: cr.counter.__setitem__("Scudo", cr.counter.get("Scudo", 0) + 1))


@carta("Guerriero divergente")
def _guerriero_divergente():
    def annuncio(p, cr, ev):                              # 6.8: il Guerriero bersaglio si sceglie quando scatta
        g = cr.controllore
        uid = fra_le_creature(se=lambda p, g, c: c is not cr and "Guerriero" in c.carta.sottotipi)(p, g)
        guerrieri = sorted((p.trova(u) for (u,) in uid), key=lambda c: c.controllore != g)
        return abilita.scegli(p, g, "guerriero", guerrieri) if guerrieri else None

    def muore(p, cr, b):
        if b is not None:
            b.attacco_perm += 1
            b.vita_perm += 1
    return EffettiCarta(entra=lambda p, cr: cr.counter.__setitem__("Scudo", cr.counter.get("Scudo", 0) + 1),
                        muore=muore, annuncio={"muore": annuncio})


def _per_bene_restrizione(p, g, cr, d):
    return cr.carta.nome == "Omino per bene"


if _per_bene_restrizione not in combattimento.RESTRIZIONI_ATTACCO:
    combattimento.RESTRIZIONI_ATTACCO.append(_per_bene_restrizione)


@carta("Omino per bene")
def _omino_per_bene():
    def trascendenza(p, o, cr):
        if "Omino" in cr.carta.sottotipi and cr.controllore == o.controllore and cr.lane == o.lane:
            return {"keyword": {"Trascendenza"}}
    return EffettiCarta(continui=[Modificatore(trascendenza)])


# ==== Lotto D1: Omini e Robot ===================================================================

from .omini import _cerca_e_metti  # noqa: E402


def _omino(cr):
    return "Omino" in cr.carta.sottotipi


@carta("Omino del male")
def _omino_del_male():
    def entra(p, cr):
        cr.dati["mantenimento"] = {"costo": {"vita": 1}, "tipo": "normale", "cumulativo": False}

    def muore(p, cr):
        _cerca_e_metti(p, cr.controllore, lambda c: c.nome == "Omino del bene")
    return EffettiCarta(entra=entra, muore=muore)


def _costo_sacrifica_omini(n, somma):
    """Costo aggiuntivo: sacrifica n Omini che controlli (extra = la lista); se somma, la creatura prenderà
    la somma di attacco e vita massima dei sacrificati."""
    def costo(p, g, c, extra, voce):
        scelti = list(extra or [])
        validi = len(scelti) == n and len({s.uid for s in scelti}) == n and all(
            isinstance(s, CreaturaInCampo) and s.controllore == g and _omino(s) and p.trova(s.uid) is s
            for s in scelti)
        if voce is None:
            return validi
        if somma:
            p.effetti["coppia"] = (sum(campo.attacco(s) for s in scelti), sum(campo.vita_massima(s) for s in scelti))
        for s in scelti:
            keyword.sacrifica(p, s)
        return True

    def gruppi(p, g, c):
        """Ogni gruppo di n Omini; due gruppi uguali in tutto (nome, lane, attacco, vita) sono una scelta sola."""
        visti = {}
        for x in combinations([o for o in p.creature(g) if _omino(o)], n):
            visti.setdefault(tuple(sorted((o.carta.nome, o.lane, campo.attacco(o), campo.vita_massima(o), o.danno)
                                          for o in x)), list(x))
        return list(visti.values())
    return {"costo_aggiuntivo": costo, "extra_possibili": gruppi}


@carta("Coppia di omini")
def _coppia():
    def entra(p, cr):
        att, vita = p.effetti.pop("coppia", (0, 0))
        cr.attacco_perm += att
        cr.vita_perm += vita
    return EffettiCarta(entra=entra, **_costo_sacrifica_omini(2, True))


@carta("Omino di omini")
def _omino_di_omini():
    return EffettiCarta(**_costo_sacrifica_omini(3, False))


@carta("Catapulta di omini")
def _catapulta():
    def omino_entra(p, s, ev):
        cr = ev.dati["creatura"]
        if ev.dati["struttura"] is not s or not _omino(cr):
            return
        if p.sceglie_pagare is not None and not p.sceglie_pagare(p, s.controllore, s):
            return
        keyword.sacrifica(p, cr)
        perdi_vita(p, 1 - s.controllore, 2)
    return EffettiCarta(inneschi={"creatura_coperta": omino_entra})


@carta("Omino obeso")
def _omino_obeso():
    def conserva(p, cr, ev):
        g = cr.controllore
        if ev.dati["giocatore"] != g or cr.coperta_da is not None or cr.dati.get("conservato"):
            return
        pool = p.giocatori[g].mana
        tipo = next((k for k, v in pool.items() if v > 0), None)
        if tipo is not None:
            pool[tipo] -= 1
            cr.dati["conservato"] = tipo

    def restituisci(p, cr, ev):
        if ev.dati["fase"] == "produzioni" and ev.dati["giocatore"] == cr.controllore and cr.dati.get("conservato"):
            aggiungi_mana(p, cr.controllore, {cr.dati.pop("conservato"): 1})

    def muore(p, cr):
        cr.dati.pop("conservato", None)                    # il mana conservato è perso
        perdi_vita(p, 1 - cr.controllore, 1)
    return EffettiCarta(muore=muore, inneschi={"prima_di_bruciare": conserva, "inizio_fase": restituisci},
                        fuori_pila=("prima_di_bruciare", "inizio_fase"))


def _evolving(forma, passo, prossima, ingranaggi):
    def esperienza(cr, p):
        cr.dati["esperienza"] = cr.dati.get("esperienza", 0) + passo
        if cr.dati["esperienza"] >= 100:
            cr.dati["esperienza"] = 0
            cr.attacco_perm += 1
            cr.vita_perm += 1
            cr.dati["upgrade_pronto"] = True

    def attacca(p, cr, ev):
        if ev.dati["attaccante"] is cr:
            esperienza(cr, p)

    def difende(p, cr, ev):
        if ev.dati["difensore"] is cr:
            esperienza(cr, p)

    def upgrade(p, cr, voce, scelte):
        cr.dati["upgrade_pronto"] = False
        keyword.trasforma(p, cr, p.carte[prossima])
    return EffettiCarta(
        inneschi={"attacco_dichiarato": attacca, "difensore_scelto": difende},
        attivate=[Attivata("upgrade", upgrade, costo={"ingranaggi": ingranaggi},
                           condizione=lambda p, cr: bool(cr.dati.get("upgrade_pronto")))])


@carta("G.R. Evolving Machine 0.1")
def _evolving_01():
    return _evolving("0.1", 25, "G.R. Evolving Machine 0.2", 10)


@carta("G.R. Evolving Machine 0.2")
def _evolving_02():
    return _evolving("0.2", 20, "G.R. Perfect Machine", 30)


@carta("G.R. Perfect Machine")
def _perfect():
    return EffettiCarta()


# ==== Lotto D2 =====================================================================================

from ..eventi import FORNITORI  # noqa: E402


@carta("Treno dei tulipani")
def _treno():
    def valida(p, g, s, bersagli, scelte):
        return len(bersagli) == 1 and bersagli[0] is not s and getattr(bersagli[0], "controllore", None) == g \
            and bersagli[0] in p.strutture(g)

    def effetto(p, s, voce, scelte):
        for altra in voce.validi:
            g = s.controllore
            for x in (s, altra):
                for cr in list(x.coperte):
                    campo.scopri_forzata(p, cr)
                x.coperte = []
                p.giocatori[g].lane[x.lane].strutture.remove(x)
            s.lane, altra.lane = altra.lane, s.lane
            for x in (s, altra):
                p.giocatori[g].lane[x.lane].strutture.append(x)
            emetti(p, Evento("strutture_scambiate", {"strutture": (s, altra)}))
            aggiungi_vegetali(p, g, 1)
    return EffettiCarta(attivate=[Attivata("scambia", effetto, una_volta_per_turno=True, valida=valida,
                                           bersagli_possibili=lambda p, g, s: [(x.uid,) for x in p.strutture(g) if x is not s])])


@carta("Vegefabbrica di vegetorture")
def _vegefabbrica():
    def valida(p, g, s, bersagli, scelte):
        return bool(s.coperte) and len(bersagli) == 1 and isinstance(bersagli[0], CreaturaInCampo) \
            and bersagli[0].controllore != g

    def sacrificio(p, g, s, scelte, esegui):
        if not s.coperte:
            return False
        if esegui:
            keyword.sacrifica(p, s.coperte[0])
        return True

    def ruba(p, s, voce, scelte):
        g = s.controllore
        for cr in voce.validi:
            if s.coperte or not campo.cambia_controllo(p, cr, g, lane=s.lane):
                continue
            cr.coperta_da = s.uid
            cr.dati["turni_coperta"] = 0
            cr.dati["rubata"] = True
            s.coperte.append(cr)
            emetti(p, Evento("creatura_coperta", {"creatura": cr, "struttura": s}))

    def inizio(p, s, ev):
        if ev.dati["giocatore"] == s.controllore:
            for cr in list(s.coperte):
                if cr.dati.get("rubata"):
                    infliggi_danno(p, s, cr, 1)
    return EffettiCarta(inneschi={"inizio_turno": inizio},
                        attivate=[Attivata("ruba", ruba, costo={"vegetali": 2}, rapida=True, valida=valida,
                                           bersagli_possibili=fra_le_creature(mie=False),
                                           costo_extra=sacrificio)])


@carta("Florastasia Papvonka")
def _florastasia():
    def entra(p, cr):
        cr.dati["mantenimento"] = {"costo": {"vegetali": 2}, "tipo": "speciale", "cumulativo": False}

    def stat(p, f, cr):
        if cr is f:
            n = p.giocatori[f.controllore].vegetali
            return {"attacco": n, "vita": n}

    def incorruttibile(p, f, cr):
        if cr.controllore == f.controllore:
            return {"keyword": {"Incorruttibile"}}

    def rinvigorisci(p, f, ev):
        cr = ev.dati["creatura"]
        if cr is not f and cr.controllore == f.controllore and cr.coperta_da is None:
            keyword.ottieni_rinvigorisci(p, f.controllore)
    return EffettiCarta(entra=entra, continui=[Modificatore(stat), Modificatore(incorruttibile)],
                        muore=lambda p, cr: keyword.ottieni_rinvigorisci(p, cr.controllore),
                        inneschi={"creatura_al_cimitero": rinvigorisci})


@carta("Organigramma della disperazione")
def _organigramma():
    def effetto(p, voce):
        ordine = [p.giocatore_di_turno, 1 - p.giocatore_di_turno]
        for g in ordine:
            gia = {c.uid for c in p.creature(g) if c.coperta_da is not None}      # già coperte: non colpite
            vuote = [s for s in p.strutture(g) if not s.coperte]
            for s in vuote:
                candidate = [c for c in p.creature(g) if c.coperta_da is None
                             and s.lane in campo.lane_legali(p, g, c.carta)
                             and all(r(p, c, s) for r in campo.RESTRIZIONI_COPERTURA)]
                if not candidate:
                    continue
                cr = abilita.scegli(p, g, "organigramma", candidate)
                if cr.lane != s.lane:
                    p.giocatori[g].lane[cr.lane].creature.remove(cr)
                    p.giocatori[g].lane[s.lane].creature.append(cr)
                    cr.lane = s.lane
                s.coperte.append(cr)
                cr.coperta_da = s.uid
                cr.dati["turni_coperta"] = 0
                cr.stati.add("Depressa")
                emetti(p, Evento("creatura_coperta", {"creatura": cr, "struttura": s}))
            for cr in [c for c in p.creature(g) if c.coperta_da is None and c.uid not in gia]:
                keyword.manda_al_cimitero(p, cr)
    return EffettiCarta(effetto=effetto)


def _diffondi_attivata():
    def valida(p, g, o, bersagli, scelte):
        return g == o.dati.get("parassita_di") and "Infetta" in o.stati and bool(bersagli) and all(
            isinstance(b, CreaturaInCampo) and b.coperta_da is None and b.controllore == o.controllore
            and b.lane == o.lane for b in bersagli)

    def effetto(p, o, voce, scelte):
        for cr in voce.validi:
            _infetta_da_parassita(p, cr, o.dati["parassita_di"])
    def possibili(p, g, o):
        return [(c.uid,) for c in p.creature(o.controllore) if c is not o and valida(p, g, o, [c], None)]
    return Attivata("diffondi", effetto, costo={"vegetali": 1}, rapida=True, avversario=True, valida=valida,
                    bersagli_possibili=possibili)


def _infetta_da_parassita(p, cr, g):
    keyword.infetta(p, cr)
    cr.dati["parassita_di"] = g
    if not any(a.nome == "diffondi" for a in cr.dati.get("attivate_extra", ())):
        cr.dati.setdefault("attivate_extra", []).append(_diffondi_attivata())


@carta("Parassita del maiale")
def _parassita():
    def effetto(p, voce):
        for cr in voce.validi:
            _infetta_da_parassita(p, cr, voce.g)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta("Duplodiota")
def _duplodiota():
    def morte(p, d, ev):
        cr = ev.dati["creatura"]
        if cr.controllore == d.controllore:
            return
        presenti = ev.dati.setdefault("duplo_snapshot", {x.uid for x in p.creature()
                                                          if x.carta.nome == "Duplodiota" and not x.token})
        if d.uid in presenti and p.trova(d.uid) is d:
            campo.entra_creatura(p, d.controllore, p.carte["Duplodiota"], d.lane, token=True)
    return EffettiCarta(inneschi={"creatura_al_cimitero": morte})


@carta("W.B. Monaco d'alluminio")
def _wb_monaco():
    def entra(p, m):
        for cr in [c for c in p.creature() if c is not m and c.coperta_da is None]:
            if "Robot" in cr.carta.sottotipi:
                cr.danno = 0
                cr.attacco_perm += 1
                cr.vita_perm += 1
            if "Spirito" in cr.carta.sottotipi:
                cr.attacco_perm += 1
                cr.vita_perm += 1
        t = p.giocatori[m.controllore].lane[m.lane].terreno
        if t is not None and t.carta.nome == "Monastero di W.B.":
            m.keyword.add("Doppio colpo")
    return EffettiCarta(entra=entra)


@carta("Axis 001, Macchina di Carne")
def _axis():
    def costo(p, g, c, extra, voce):
        valido = isinstance(extra, CreaturaInCampo) and extra.controllore == g and p.trova(extra.uid) is extra \
            and bool({"Robot", "Bioguerriero"} & set(extra.carta.sottotipi))
        if voce is None:
            return valido and p.giocatori[g].ingranaggi >= 10
        keyword._paga_costo(p, g, {"ingranaggi": 10})
        keyword.sacrifica(p, extra)
        return True
    return EffettiCarta(costo_aggiuntivo=costo, extra_possibili=lambda p, g, c: list(p.creature(g)))


def _modo_giocattolo(p, g, o, scelte, esegui):
    modo = scelte[0] if scelte else None
    if modo not in (1, 2, 3, 4) or not keyword._puo_pagare_costo(p, g, {"Luce": modo}):
        return False
    if esegui:
        keyword._paga_costo(p, g, {"Luce": modo})
    return True


@carta("Giocattolo eterno")
def _giocattolo():
    def valida(p, g, o, bersagli, scelte):
        modo, b = scelte if scelte else (None, None)
        if modo == 1:
            return True
        if modo == 2:
            return (isinstance(b, CreaturaInCampo) and b.coperta_da is None) or b in list(p.strutture())
        if modo == 3:
            return isinstance(b, CreaturaInCampo) and b.coperta_da is None
        return modo == 4 and b is not None and any(ln.terreno is b for ln in p.giocatori[g].lane)

    def effetto(p, o, voce, scelte):
        g = o.controllore
        modo, b = scelte
        if modo == 1:
            abilita.crea_token_oggetto(p, g, p.carte["Miracolo"])
        elif modo == 2:
            if isinstance(b, CreaturaInCampo):
                b.danno = 0
            else:
                campo.cura_struttura(p, b)
        elif modo == 3:
            b.keyword.add("Salute")
        else:
            next(ln for ln in p.giocatori[g].lane if ln.terreno is b).protetta = p.turno + 1

    def modi(p, g, o):
        scoperte = [c for c in p.creature() if c.coperta_da is None]
        return [(1, None), *[(2, ("uid", x.uid)) for x in (*[c for c in scoperte if c.danno],
                                                          *[s for s in p.strutture() if s.colpi])],
                *[(3, ("uid", c.uid)) for c in scoperte],
                *[(4, ("uid", ln.terreno.uid)) for ln in p.giocatori[g].lane if ln.terreno is not None]]
    return EffettiCarta(attivate=[Attivata("modo", effetto, una_volta_per_turno=True, valida=valida,
                                           costo_extra=_modo_giocattolo, scelte_possibili=modi)])


def _protetto(p, g, cr, d):
    return p.giocatori[1 - g].lane[d.lane].protetta == p.turno


if _protetto not in combattimento.RESTRIZIONI_ATTACCO:
    combattimento.RESTRIZIONI_ATTACCO.append(_protetto)


def _fornitore_miracolo(p, evento):
    """Le creature rimesse in campo dal Miracolo tornano al cimitero alla fine del turno."""
    if evento.tipo != "fine_turno":
        return []
    return [(g, _fine_miracolo) for g in (0, 1) if any(c.dati.get("miracolo") for c in p.creature(g))]


def _fine_miracolo(p, ev):
    for cr in [c for c in p.creature() if c.dati.get("miracolo")]:
        keyword.manda_al_cimitero(p, cr)


if _fornitore_miracolo not in FORNITORI:
    FORNITORI.append(_fornitore_miracolo)


@carta("Miracolo")
def _miracolo():
    def valida(p, g, o, bersagli, scelte):
        return scelte in p.giocatori[g].cimitero and scelte.tipo == "Creatura" and scelte.costo_totale <= 3 \
            and bool(campo.lane_legali(p, g, scelte))

    def effetto(p, o, voce, scelte):
        g = o.controllore
        if scelte not in p.giocatori[g].cimitero:
            return
        legali = campo.lane_legali(p, g, scelte)
        if not legali:
            return
        p.giocatori[g].cimitero.remove(scelte)
        cr = campo.entra_creatura(p, g, scelte, campo._scegli_lane(p, g, scelte, legali))
        cr.mal_evocazione = False
        cr.dati["miracolo"] = True
    def possibili(p, g, o):
        nomi = dict.fromkeys(c.nome for c in p.giocatori[g].cimitero)
        return [("carta", n) for n in nomi if valida(p, g, o, (), p.carte[n])]
    return EffettiCarta(attivate=[Attivata("rianima", effetto, sacrifica=True, valida=valida, scelte_possibili=possibili)])


@carta("Plasmic")
def _plasmic():
    def valida(p, g, o, bersagli, scelte):
        return len(bersagli) == 1 and isinstance(bersagli[0], CreaturaInCampo) and bersagli[0] is not o \
            and bersagli[0].controllore == g and bersagli[0].coperta_da is None

    def costo(p, g, o, bersagli):
        c = dict(bersagli[0].carta.costo)
        c["Generico"] = c.get("Generico", 0) + 2
        return c

    def effetto(p, o, voce, scelte):
        for cr in voce.validi:
            keyword.trasforma(p, o, cr.carta)                # niente effetti di entrata

    def entra(p, o):
        o.dati.setdefault("attivate_extra", []).append(
            Attivata("copia", effetto, una_volta_per_turno=True, valida=valida, costo_fn=costo))
    return EffettiCarta(entra=entra)


# ==== Lotto D3 =====================================================================================

import copy  # noqa: E402

from ..regole import mana as _mana  # noqa: E402


@carta("Purghe di Porcupine")
def _purghe():
    def attacco(p, t, ev):
        g, i = _lane_di(p, t)
        cr = ev.dati["attaccante"]
        if g is not None and cr.controllore != g and ev.dati["lane"] == i:
            infliggi_danno(p, t, cr, 1)

    def sigilla(p, t, ev):
        g, i = _lane_di(p, t)
        cr = ev.dati["creatura"]
        if g is None or cr.controllore != g or cr.lane != i or cr.token or cr.carta not in p.giocatori[g].cimitero:
            return
        if keyword.puo_pagare_ora(p, g, {"Sangue": 2}, t) is None:
            return
        vittime = [c for c in p.creature(g) if c is not cr]
        if not vittime or (p.sceglie_pagare is not None and not p.sceglie_pagare(p, g, t)):
            return
        keyword.sigilla(p, g, cr.carta, i, abilita.scegli(p, g, "sacrifica", vittime))
    return EffettiCarta(inneschi={"attacco_dichiarato": attacco, "creatura_al_cimitero": sigilla})


def _snapshot_fine_turno(p, ev):
    g = ev.dati["giocatore"]
    gio = p.giocatori[g]
    if not any(c.nome == "Ripristino del Paesaggio" for c in (*gio.mano, *gio.mazzo)):
        return                                              # nessuno strumento per usarlo: non si registra
    p.effetti.setdefault("snapshot_lane", {})[g] = [_copia_lane(p, ln) for ln in gio.lane]


def _fornitore_snapshot(p, evento):
    return [(evento.dati["giocatore"], _snapshot_fine_turno)] if evento.tipo == "fine_turno" else []


if _fornitore_snapshot not in FORNITORI:
    FORNITORI.append(_fornitore_snapshot)


def _toglie_carta(gio, carta_def):
    for zona in (gio.cimitero, gio.esilio, gio.mano, gio.mazzo):
        if carta_def in zona:
            zona.remove(carta_def)
            return True
    return False


def _oggetti_lane(ln):
    return [o for o in (ln.terreno, *ln.strutture, *ln.creature, *ln.trappole, *ln.incantesimi) if o is not None]


def _e_token(o):
    return bool(getattr(o, "token", False) or o.dati.get("token", False))


def _toglie_dal_campo(p, uid):
    """Toglie dal campo, senza eventi, l'oggetto che il ripristino riporta altrove. Falso se non è in campo."""
    for gio in p.giocatori:
        for ln in gio.lane:
            for s in ln.strutture:
                s.coperte = [c for c in s.coperte if c.uid != uid]
            for zona in (ln.creature, ln.strutture, ln.trappole, ln.incantesimi):
                for o in zona:
                    if o.uid == uid:
                        zona.remove(o)
                        return True
    return False


def _copia_lane(p, ln):
    carte = p.carte
    p.carte = None
    try:
        return copy.deepcopy(ln)
    finally:
        p.carte = carte


@carta("Ripristino del Paesaggio")
def _ripristino():
    def effetto(p, voce):
        g = voce.g
        gio = p.giocatori[g]
        istantanea = p.effetti.get("snapshot_lane", {}).get(g)
        if istantanea is None:
            return
        i = abilita.scegli(p, g, "lane", [0, 1, 2])
        ora, prima = gio.lane[i], istantanea[i]
        uid_prima = {o.uid for o in _oggetti_lane(prima)}
        uid_ora = {o.uid for o in _oggetti_lane(ora)}
        for o in _oggetti_lane(ora):
            if o.uid not in uid_prima and not _e_token(o):
                p.giocatori[getattr(o, "proprietario", g)].cimitero.append(o.carta)   # ciò che non c'era va al cimitero
        nuova = _copia_lane(p, prima)
        for o in _oggetti_lane(nuova):
            if o.uid in uid_ora or _toglie_dal_campo(p, o.uid) or _e_token(o):
                continue                                    # era ancora in campo, magari in un'altra lane
            _toglie_carta(p.giocatori[getattr(o, "proprietario", g)], o.carta)   # torna dalla zona in cui è finita
        gio.lane[i] = nuova
        for o in (*nuova.creature, *nuova.strutture):
            o.lane = i
        emetti(p, Evento("lane_ripristinata", {"giocatore": g, "lane": i}))
    return EffettiCarta(effetto=effetto)


def _nuovi_bersagli(p, voce, originale):
    if isinstance(originale, CreaturaInCampo):
        return [c for c in p.creature() if c is not originale and c.coperta_da is None]
    if isinstance(originale, int):
        return [x for x in (0, 1) if x != originale]
    if hasattr(originale, "colpi"):
        return [s for s in p.strutture() if s is not originale]
    return []


@carta("Levitazione")
def _levitazione():
    def scatta(p, t, ev):
        g = t.controllore
        voce = ev.dati["voce"]
        if not t.coperta or ev.dati["giocatore"] == g or not voce.bersagli:
            return
        opzioni = _nuovi_bersagli(p, voce, voce.bersagli[0])
        if not opzioni:
            return

        def effetto(p):
            voce.bersagli = [abilita.scegli(p, g, "nuovo_bersaglio", opzioni)]
        rivela_trappola(p, g, t, effetto, facoltativa=True)
    return EffettiCarta(inneschi={"magia_giocata": scatta})


@carta("Agorrare")
def _agorrare():
    def scatta(p, t, ev):
        g = t.controllore
        if ev.dati["giocatore"] != g or not t.coperta:
            return
        magie = [c for c in p.giocatori[g].mano if c.tipo.startswith("Magia")]
        if not magie:
            return

        def effetto(p):
            c = abilita.scegli(p, g, "agorrare", magie)
            p.giocatori[g].mano.remove(c)
            p.giocatori[g].esilio.append(c)
            p.effetti.setdefault("gratis_da_esilio", {}).setdefault(g, []).append((c, p.turno + 1))
        rivela_trappola(p, g, t, effetto)
    return EffettiCarta(inneschi={"danno_diretto": scatta})


def _banca_leggi(p, g):
    tot = {}
    for s in p.strutture(g):
        if s.carta.nome == "Banca di mana":
            for k, v in s.dati.get("conservato", {}).items():
                tot[k] = tot.get(k, 0) + v
    return tot


def _banca_consuma(p, g, quanto):
    """Toglie dalla conservazione il mana indicato ({colore: n}); restituisce quanto non ha trovato."""
    resto = 0
    for k, n in quanto.items():
        for s in p.strutture(g):
            if s.carta.nome == "Banca di mana":
                cons = s.dati.get("conservato", {})
                usa = min(n, cons.get(k, 0))
                if usa:
                    cons[k] -= usa
                    n -= usa
                    if not cons[k]:
                        del cons[k]
        resto += n
    return resto


if (_banca_leggi, _banca_consuma) not in _mana.RISERVE_EXTRA:
    _mana.RISERVE_EXTRA.append((_banca_leggi, _banca_consuma))


@carta("Banca di mana")
def _banca():
    def conserva(p, s, ev):
        g = s.controllore
        if ev.dati["giocatore"] != g:                      # 3.6: brucia alla fine del turno avversario
            return
        cons = s.dati.setdefault("conservato", {})
        libero = 3 - sum(cons.values())
        pool = p.giocatori[g].mana
        for k in sorted(pool, key=lambda k: -pool[k]):
            presi = min(libero, pool[k])
            if presi > 0:
                cons[k] = cons.get(k, 0) + presi
                pool[k] -= presi
                libero -= presi
        for k in [k for k, v in pool.items() if not v]:
            del pool[k]

    def restituisci(p, s, ev):
        if ev.dati["fase"] == "produzioni" and ev.dati["giocatore"] == s.controllore:
            aggiungi_mana(p, s.controllore, s.dati.get("conservato", {}))
            s.dati["conservato"] = {}
    return EffettiCarta(inneschi={"prima_di_bruciare": conserva, "inizio_fase": restituisci})


@carta("Prototipo Biolib Mk Ultra: Insuccesso")
def _prototipo():
    def attacca(p, cr, ev):
        if ev.dati["attaccante"] is not cr or ev.dati["secondo"]:
            return
        g = cr.controllore
        if p.rng.randint(1, 6) % 2 == 0:
            if campo.cambia_controllo(p, cr, 1 - g):
                ev.dati["attacco"].annullato = True
            return
        if p.rng.randint(1, 6) % 2 == 0:
            cr.dati.setdefault("keyword_turno", set()).add("Drenaggio")
        else:
            cr.dati.setdefault("keyword_turno", set()).add("Riflesso")

    def danno(p, cr, ev):
        if ev.dati["fonte"] is cr and "Riflesso" in cr.dati.get("keyword_turno", ()):
            perdi_vita(p, cr.controllore, ev.dati["quantita"])
    return EffettiCarta(inneschi={"attacco_dichiarato": attacca, "danno_diretto": danno}, fuori_pila=("danno_diretto",))


@carta("Sito Test Mine Radnite")
def _sito():
    def prione(p, t, ev):
        cr = ev.dati["creatura"]
        g, i = _lane_di(p, t)
        if g is not None and cr.controllore == g and cr.lane == i:
            cr.stati.add("Prione")

    def attacco(p, t, ev):
        cr = ev.dati["attaccante"]
        da = p.giocatori[cr.controllore].lane[cr.lane].terreno is t
        verso = p.giocatori[1 - cr.controllore].lane[ev.dati["lane"]].terreno is t
        if not (da or verso):
            return
        tolti = min(p.rng.randint(1, 6), t.counter.get("Mina", 0))
        if tolti:
            t.counter["Mina"] -= tolti
        t.dati.setdefault("pendenti", []).append((cr.uid, tolti))

    def fine(p, t, ev):
        for uid, tolti in t.dati.pop("pendenti", []):
            cr = p.trova(uid)
            if isinstance(cr, CreaturaInCampo):
                infliggi_danno(p, t, cr, 2 * tolti)
                cr.stati.add("Prione")
    return EffettiCarta(entra=lambda p, t: t.counter.__setitem__("Mina", 6),
                        inneschi={"creatura_entrata": prione, "attacco_dichiarato": attacco,
                                  "fine_combattimento": fine}, fuori_pila=("creatura_entrata", "fine_combattimento"))
