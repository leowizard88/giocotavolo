"""Resto del pool (Task 16): Mente, generiche e le altre carte non di uno starter."""
from ..dati import ELEMENTI
from ..eventi import Evento, emetti
from ..regole import abilita, campo, combattimento, keyword, pila
from ..regole.keyword import infliggi_danno
from ..regole.mana import aggiungi_mana, espandi_conoscenza, guadagna_vita, perdi_vita
from ..regole.pila import SONO_MAGIE, annulla, rivela_trappola
from ..regole.preparazione import pesca
from ..stato import CartaInCampo, CreaturaInCampo
from .registro import Attivata, EffettiCarta, Modificatore, carta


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
    return any(o.carta.tipo == "Magia reliquia" for o in p.giocatori[g].zona_destra)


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
        for b in voce.validi:
            keyword.ostruisci(p, voce.g, b, lambda mano: abilita.scegli(p, voce.g, "ostruisci", mano))
    return EffettiCarta(effetto=effetto)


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
                keyword.pacifizza(p, cr)
    return EffettiCarta(effetto=effetto)


@carta("Microrivelazione")
def _microrivelazione():
    def effetto(p, voce):
        g = voce.g
        mazzo = p.giocatori[g].mazzo
        viste = list(reversed(mazzo[-4:]))
        if not viste:
            return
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
    return EffettiCarta(effetto=effetto)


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

    def effetto(p, voce):
        aggiungi_mana(p, voce.g, {"Mente": 3})
    return EffettiCarta(effetto=effetto, costo_aggiuntivo=costo)


@carta("Psicoemorragia")
def _psicoemorragia():
    def effetto(p, voce):
        for cr in voce.validi:
            g = cr.controllore
            infliggi_danno(p, voce.carta, cr, 3)
            keyword.macina(p, g, 2)
    return EffettiCarta(effetto=effetto)


@carta("Severance")
def _severance():
    def effetto(p, voce):
        g = voce.g
        perdi_vita(p, g, (p.giocatori[g].vita + 1) // 2)
        for b in voce.validi:
            keyword.macina(p, b, (len(p.giocatori[b].mazzo) + 1) // 2)
    return EffettiCarta(effetto=effetto)


@carta("Elisir abietto")
def _elisir():
    def effetto(p, voce):
        for cr in voce.validi:
            cr.stati.add("Furiosa")
    return EffettiCarta(effetto=effetto)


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
    return EffettiCarta(effetto=effetto, costo_aggiuntivo=costo)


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
        if not keyword._puo_pagare_costo(p, g, {"vita": 3}):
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
        primo = next(x for x in p.giocatori[g].zona_destra if x.carta.nome == "Bisturi di mana")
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
    return EffettiCarta(effetto=effetto)


@carta("Necronegoziare")
def _necronegoziare():
    def effetto(p, voce):
        for v in voce.validi:
            if v in p.pila and v.g != voce.g and v.tipo in SONO_MAGIE:
                annulla(p, v)
                guadagna_vita(p, v.g, _costo_totale(v.carta), voce.carta)
                pesca(p, voce.g)
    return EffettiCarta(effetto=effetto)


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
    def entra(p, cr):
        g = cr.controllore
        modo = abilita.scegli(p, g, "torturatore", ["trappola", "scarta"])
        if modo == "trappola":
            opzioni = [t for ln in p.giocatori[1 - g].lane for t in ln.trappole]
            if opzioni:
                t = abilita.scegli(p, g, "trappola", opzioni)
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
    return EffettiCarta(entra=entra)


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
    return any(o.carta.nome == "Globo della piramide" for gio in p.giocatori for o in gio.zona_destra)


def _legge_in_campo(p):
    return any(o.carta.nome == "Legge imparziale" for gio in p.giocatori for o in gio.zona_destra)


if not getattr(combattimento, "_pool_agganciato", False):
    combattimento.RESTRIZIONI_ATTACCO.append(lambda p, g, cr: _globo_in_campo(p))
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
        cr.keyword |= {"Trascendenza", "Rianimare"}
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
                        attivate=[Attivata("guarda", guarda, una_volta_per_turno=True, costo_extra=costo)])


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
    return EffettiCarta(attivate=[Attivata("sposta", sposta, rapida=True, sacrifica=True)])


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
