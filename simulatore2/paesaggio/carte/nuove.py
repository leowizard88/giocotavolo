"""Le 33 carte approvate il 22 dicembre 2026 e i loro token (Task 54)."""
from ..eventi import Evento, emetti
from ..regole import abilita, campo, keyword
from ..regole.campo import attacco
from ..regole.mana import aggiungi_ingranaggi, perdi_vita
from ..regole.pila import VocePila, annullabili, fra_le_creature, rivela_trappola
from ..regole.preparazione import pesca
from ..stato import CreaturaInCampo
from .pool import _lane_di, _scarta
from .registro import Attivata, EffettiCarta, Modificatore, carta

FRAMMENTO, PESCE, GUERRIERO, MIRACOLO = "Frammento", "Pesce titanio", "Umano Guerriero", "Miracolo"


def _lane_della_creatura(p, cr):
    return p.giocatori[cr.controllore].lane[cr.lane]


def _nella_lane_del_terreno(p, t, cr):
    """Se la creatura è scoperta nella lane di quel Terreno."""
    return cr.coperta_da is None and _lane_della_creatura(p, cr).terreno is t


def _pos_trappola(p, t):
    for g in (0, 1):
        for i, ln in enumerate(p.giocatori[g].lane):
            if t in ln.trappole:
                return g, i
    return None, None


UN_INGRANAGGIO = {"costo": {"ingranaggi": 1}, "tipo": "normale", "cumulativo": False}      # 7.19


@carta(FRAMMENTO)
def _frammento():
    def effetto(p, o, voce, scelte):
        perdi_vita(p, o.controllore, 1)
        if p.esito is None:
            aggiungi_ingranaggi(p, o.controllore, 1)
    return EffettiCarta(attivate=[Attivata("frammento", effetto, sacrifica=True)])


@carta(PESCE)
def _pesce():
    return EffettiCarta()                                 # Marino è una keyword (7.20)


@carta(GUERRIERO)
def _guerriero():
    return EffettiCarta()


# ---- Omini ----------------------------------------------------------------------------------

def _omino(cr):
    return "Omino" in cr.carta.sottotipi


@carta("Omino di cioccolata")
def _cioccolata():
    def muore(p, cr):
        g = cr.controllore
        aggiungi_ingranaggi(p, g, 3)
        altri = [c for c in campo.creature_scoperte(p, g) if c is not cr and _omino(c)]
        if altri:
            campo.metti_counter(p, abilita.scegli(p, g, "omino_counter", altri), fonte=cr)
    return EffettiCarta(muore=muore)


@carta("Omino cannuccia")
def _cannuccia():
    def altro(p, cr, ev):
        uscito = ev.dati["creatura"]
        if uscito is not cr and uscito.controllore == cr.controllore and _omino(uscito) and cr.coperta_da is None:
            abilita.osserva(p, cr.controllore, 3)
    return EffettiCarta(inneschi={"lascia_campo": altro}, lascia=lambda p, cr: abilita.osserva(p, cr.controllore, 3))


@carta("Omino di cavi")
def _cavi():
    return EffettiCarta(continui=[Modificatore(
        lambda p, o, cr: {"vita": 1} if cr is not o and cr.controllore == o.controllore and _omino(cr) else None)])


# ---- Meccanico ------------------------------------------------------------------------------

@carta("Areoplanino di carta di lame")
def _areoplanino():
    def effetto(p, cr, voce, scelte):
        cr.dati.setdefault("keyword_turno", set()).update(("Trascendenza", "Doppio colpo"))
    return EffettiCarta(attivate=[Attivata("lame", effetto, costo={"ingranaggi": 3}, rapida=True)])


@carta("Donna di latta")
def _donna():
    return EffettiCarta(mantenimento=UN_INGRANAGGIO, muore=lambda p, cr: aggiungi_ingranaggi(p, cr.controllore, 3))


@carta("Singolo bestione frammentario")
def _bestione():
    def entra(p, cr):
        aggiungi_ingranaggi(p, cr.controllore, 1)
    return EffettiCarta(mantenimento=UN_INGRANAGGIO, entra=entra,
                        lascia=lambda p, cr: abilita.crea_token_oggetto(p, cr.controllore, p.carte[FRAMMENTO]))


@carta("Babbo Natale Metallizzato")
def _babbo():
    def danno(p, cr, ev):
        g = cr.controllore
        if ev.dati["fonte"] is not cr or not p.giocatori[g].mano:
            return
        c = abilita.scegli(p, g, "babbo_natale", [None, *p.giocatori[g].mano])
        if c is not None:
            _scarta(p, g, c)
            aggiungi_ingranaggi(p, g, 2)
    return EffettiCarta(inneschi={"danno_diretto": danno})


@carta("Ascensore tubolare")
def _ascensore():
    def entra(p, s):
        s.dati["mantenimento"] = {"costo": {}, "costo_fn": lambda p, s: {"ingranaggi": 1} if s.coperte else {},
                                  "tipo": "normale", "cumulativo": False}

    def inizio(p, s, ev):
        if ev.dati["giocatore"] == s.controllore:
            for cr in s.coperte:
                cr.attacco_perm += 1
    return EffettiCarta(entra=entra, inneschi={"inizio_turno": inizio})


@carta("Abaco di lame")
def _abaco():
    def conta(p, o, ev):
        if ev.dati["giocatore"] != o.controllore:
            return
        for _ in range(ev.dati["quantita"]):
            turno, volte = o.dati.get("volte", (p.turno, 0))
            volte = volte if turno == p.turno else 0
            if volte >= 2 or p.esito is not None:
                return
            o.dati["volte"] = (p.turno, volte + 1)
            perdi_vita(p, 1 - o.controllore, 1)
    return EffettiCarta(inneschi={"ingranaggi_ottenuti": conta})


# ---- Terreni --------------------------------------------------------------------------------

@carta("Dreamland Deponia")
def _dreamland():
    def altro(p, t, ev):
        cr = ev.dati["creatura"]
        if ev.dati["fonte"] is not t and cr.controllore == t.controllore and _nella_lane_del_terreno(p, t, cr):
            campo.metti_counter(p, cr, fonte=t)
    return EffettiCarta(inneschi={"counter_messi": altro})


@carta("Lago di pesci titanio")
def _lago():
    def pesce(p, t, ev):
        cr = ev.dati["creatura"]
        g, i = _lane_di(p, t)
        volta = (p.turno, ("lago", t.uid))                     # una volta per turno (6.4)
        if not cr.token and cr.controllore == g and cr.lane == i and volta not in p.usi_turno \
                and i in campo.lane_legali(p, g, p.carte[PESCE]):
            p.usi_turno.add(volta)
            campo.entra_creatura(p, g, p.carte[PESCE], i, token=True)
    return EffettiCarta(inneschi={"creatura_al_cimitero": pesce})


@carta("Poste comunali")
def _poste():
    return EffettiCarta(continui=[Modificatore(
        lambda p, t, cr: {"keyword": {"Viaggiare"}} if _nella_lane_del_terreno(p, t, cr) else None)])


@carta("Ponte sconveniente")
def _ponte():
    def piu(p, t, ev):
        if ev.dati["terreno"] is t:
            extra = sum(2 if s.carta.difensiva else 1 for s in p.giocatori[ev.dati["giocatore"]].lane[ev.dati["lane"]].strutture)
            if extra:
                ev.dati["mana"]["Meccanico"] = ev.dati["mana"].get("Meccanico", 0) + extra

    def forti(p, t, cr):
        return {"attacco": 1, "vita": 1} if "Meccanico" in cr.carta.identita and _nella_lane_del_terreno(p, t, cr) else None
    return EffettiCarta(inneschi={"produzione_terreno": piu}, continui=[Modificatore(forti)])


@carta("Via Boiardo 27")
def _via():
    return EffettiCarta()                                 # il motore legge il testo del Terreno (4.9)


# ---- Magie ----------------------------------------------------------------------------------

@carta("Lucius Infundo")
def _lucius():
    def effetto(p, voce):
        pesca(p, voce.g)
        for cr in voce.validi:
            campo.metti_counter(p, cr, fonte=voce.carta)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature(
        sue=False, se=lambda p, g, c: bool({"Luce", "Meccanico"} & c.carta.identita)))


@carta("Alba di Eternit")
def _alba():
    def effetto(p, voce):
        curate = campo.creature_scoperte(p, voce.g)
        for cr in curate:
            campo.cura_creatura(p, cr)
        if any(gio.esilio for gio in p.giocatori):
            for cr in curate:
                if p.trova(cr.uid) is cr:
                    campo.metti_counter(p, cr, fonte=voce.carta)
    return EffettiCarta(effetto=effetto)


def _dividi(p, g):
    """Il giocatore mette le proprie creature scoperte in due gruppi: sceglie il primo, le altre sono il secondo."""
    resto, primo = campo.creature_scoperte(p, g), []
    while resto:
        c = abilita.scegli(p, g, "griglia_dividi", [None, *resto])
        if c is None:
            break
        resto.remove(c)
        primo.append(c)
    return primo, resto


@carta("Griglia di calcolo")
def _griglia():
    def effetto(p, voce):
        ordine = (p.giocatore_di_turno, 1 - p.giocatore_di_turno)     # come per gli effetti insieme (2.3)
        gruppi = {g: _dividi(p, g) for g in ordine}
        scelti = [abilita.scegli(p, g, "griglia_scegli", list(gruppi[1 - g])) if any(gruppi[1 - g]) else [] for g in ordine]
        for cr in [c for gruppo in scelti for c in gruppo]:
            if p.trova(cr.uid) is cr:
                keyword.manda_al_cimitero(p, cr)
    return EffettiCarta(effetto=effetto)


def _piccola(p, g, cr):
    return cr.carta.costo_totale <= 3


@carta("Ciao!")
def _ciao():
    def effetto(p, voce):
        for cr in voce.validi:
            keyword.manda_al_cimitero(p, cr)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature(se=_piccola))


@carta("Addio!")
def _addio():
    def effetto(p, voce):
        for cr in voce.validi:
            campo.esilia(p, cr)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature(se=_piccola))


def _reliquia_o_oggetto(o):
    """Magia reliquia, Magia oggetto o token reliquia; gli altri token oggetto no (6.12)."""
    c = o.carta
    return c.tipo == "Magia reliquia" or "reliquia" in c.sottotipi or c.tipo == "Magia oggetto" and not c.fuori_mazzo


@carta("Rendere luce")
def _rendere():
    def effetto(p, voce):
        for o in voce.validi:
            abilita.sacrifica_oggetto(p, o)
            emetti(p, Evento("reliquia_distrutta", {"oggetto": o}))
            abilita.crea_token_oggetto(p, o.controllore, p.carte[MIRACOLO])
    return EffettiCarta(effetto=effetto, bersagli_possibili=lambda p, g, extra: [
        (o.uid,) for h in (1 - g, g) for o in p.giocatori[h].reliquiario if _reliquia_o_oggetto(o)])


@carta("Chiedere il permesso")
def _permesso():
    def effetto(p, voce):
        for b in voce.validi:
            if isinstance(b, CreaturaInCampo):
                b.keyword.add("Educazione")
            elif isinstance(b, VocePila):                  # mentre viene giocata: entrerà con Educazione
                b.dati.setdefault("keyword_entrata", set()).add("Educazione")

    def bersagli(p, g, extra):
        return fra_le_creature(mie=False)(p, g) + annullabili(p, g, ("creatura",))
    return EffettiCarta(effetto=effetto, bersagli_possibili=bersagli)


@carta("Serenizzare")
def _serenizzare():
    def effetto(p, voce):
        for t in voce.validi:
            g, i = _lane_di(p, t)
            if g is not None:
                p.giocatori[g].lane[i].protetta = p.turno + 1      # il prossimo turno avversario (5.3)
    return EffettiCarta(effetto=effetto, bersagli_possibili=lambda p, g, extra: [
        (ln.terreno.uid,) for ln in p.giocatori[g].lane if ln.terreno is not None])


# ---- Trappole -------------------------------------------------------------------------------

@carta("Bulloni a sorpresa")
def _bulloni():
    def scatta(p, t, ev):
        g, _ = _pos_trappola(p, t)
        avversario = ev.dati["giocatore"]
        if g is None or not t.coperta or avversario == g:
            return
        if p.fase == "pesca" and p.giocatore_di_turno == avversario:       # la pesca del suo turno
            return

        def effetto(p):
            _scarta(p, avversario)
            perdi_vita(p, avversario, 2)
        rivela_trappola(p, g, t, effetto)
    return EffettiCarta(inneschi={"pesca_finita": scatta})


@carta("Incudine su testa")
def _incudine():
    def scatta(p, t, ev):
        g, i = _pos_trappola(p, t)
        cr = ev.dati["attaccante"]
        if g is None or not t.coperta or cr.controllore == g or ev.dati["lane"] != i \
                or keyword.ha_keyword(cr, "Trascendenza"):
            return
        rivela_trappola(p, g, t, lambda p: keyword.danno_che_esilia(p, None, cr, 10))
    return EffettiCarta(inneschi={"attacco_dichiarato": scatta})


def _quando_attaccano_la_lane(minimo, effetto):
    """Una trappola che guarda insieme tutti gli attacchi avversari alla sua lane (7.34: Sorpassare escluso)."""
    def scatta(p, t, ev):
        g, i = _pos_trappola(p, t)
        attacchi = ev.dati["attacchi"]
        if g is None or not t.coperta or ev.dati["giocatore"] == g or ev.dati["lane"] != i or len(attacchi) < minimo:
            return
        rivela_trappola(p, g, t, lambda p: effetto(p, g, attacchi))
    return EffettiCarta(inneschi={"lane_attaccata": scatta})


@carta("Confinamento")
def _confinamento():
    def effetto(p, g, attacchi):
        for cr in [p.trova(d.attaccante_uid) for d in attacchi]:
            keyword.sospendi(p, cr, 3)
    return _quando_attaccano_la_lane(1, effetto)


@carta("Bomg!")
def _bomg():
    def effetto(p, g, attacchi):
        danni = [(cr, attacco(cr) // 2) for cr in (p.trova(d.attaccante_uid) for d in attacchi)]
        for cr, n in danni:
            keyword.infliggi_danno(p, None, cr, n)
        campo.controlla_morti(p)
    return _quando_attaccano_la_lane(2, effetto)


@carta("Drimaldello di pasticci")
def _drimaldello():
    def effetto(p, g, attacchi):
        for d in attacchi:
            d.annullato = True
            emetti(p, Evento("attacco_annullato", {"attacco": d, "attaccante": p.trova(d.attaccante_uid), "giocatore": g}))
        perdi_vita(p, g, 1)
    return _quando_attaccano_la_lane(1, effetto)


# ---- Fede (7.8) -----------------------------------------------------------------------------

def _da_stadio(bonus):
    """Effetto continuo di una creatura secondo lo stadio di Fede del Terreno della sua lane."""
    def modifica(p, o, cr):
        return bonus.get(keyword.stadio_fede(p, cr.controllore, cr.lane)) if cr is o else None
    return [Modificatore(modifica)]


@carta("Religioso")
def _religioso():
    return EffettiCarta(continui=_da_stadio({"Agnostico": {"attacco": -2}, "Credente": {"attacco": 1},
                                             "Devoto": {"attacco": 2, "vita": 2}}))


@carta("Paladino di Golash")
def _paladino():
    return EffettiCarta(continui=_da_stadio({"Agnostico": {"keyword": {"Non può difendere"}}, "Credente": {"attacco": 1},
                                             "Devoto": {"attacco": 1, "vita": 1, "keyword": {"Doppio colpo"}}}))


@carta("Prete di Golash")
def _prete():
    return EffettiCarta()                                 # la Fede la dà _fonti_di_fede


@carta("Liberatore di Golash")
def _liberatore():
    def cura(p, cr, ev):
        if cr.coperta_da is not None:
            return
        g, token = cr.controllore, p.carte[GUERRIERO]
        legali = campo.lane_legali(p, g, token)
        if legali:
            campo.entra_creatura(p, g, token, campo._scegli_lane(p, g, token, legali), token=True)
    return EffettiCarta(inneschi={"creatura_curata": cura})


@carta("Chiesa diroccata")
def _chiesa():
    def inizio(p, s, ev):
        if ev.dati["giocatore"] != s.controllore:
            return
        stadio = keyword.stadio_fede(p, s.controllore, s.lane)
        for cr in list(s.coperte):
            if stadio == "Credente":
                cr.vita_perm += 1
            elif stadio == "Devoto":
                campo.metti_counter(p, cr, fonte=s)
            elif stadio == "Agnostico":
                keyword.infliggi_danno(p, s, cr, 1)
        campo.controlla_morti(p)
    return EffettiCarta(inneschi={"inizio_turno": inizio})


@carta("Cattedrale di Golash")
def _cattedrale():
    def guardia(p, s):
        g, token = s.controllore, p.carte[GUERRIERO]
        if not p.giocatori[g].lane[s.lane].creature and s.lane in campo.lane_legali(p, g, token):
            campo.entra_creatura(p, g, token, s.lane, token=True)

    def inizio(p, s, ev):
        if ev.dati["giocatore"] == s.controllore:
            guardia(p, s)

    def coperta(p, s, ev):
        if ev.dati["struttura"] is s:
            ev.dati["creatura"].keyword |= {"Risveglio", "Incorruttibile"}
    return EffettiCarta(entra=guardia, inneschi={"inizio_turno": inizio, "creatura_coperta": coperta},
                        fuori_pila=("creatura_coperta",))


def _fonti_di_fede(p, g, lane):
    """Regola 7.8. Prete di Golash scoperto: tutti i Terreni del suo controllore. Cattedrale di Golash: il Terreno della sua
    lane, mai sotto Credente."""
    if any(s.carta.nome == "Cattedrale di Golash" for s in p.giocatori[g].lane[lane].strutture):
        return 2
    return int(any(cr.carta.nome == "Prete di Golash" for cr in campo.creature_scoperte(p, g)))


if _fonti_di_fede not in keyword.FONTI_FEDE:
    keyword.FONTI_FEDE.append(_fonti_di_fede)
