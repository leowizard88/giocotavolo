"""Registro degli effetti delle carte (Task 9).

Una carta si dichiara con il decoratore `@carta("Nome")` su una funzione senza argomenti che restituisce un
`EffettiCarta`. Il motore non conosce le carte: chiede qui, per ogni carta in campo, quali inneschi, abilità
e modificatori ha. Una carta senza voce nel registro non entra in un mazzo (`verifica_mazzo`)."""
import re
from dataclasses import dataclass, field

from ..errori import CartaNonImplementata
from ..eventi import DOPO_EVENTO, FORNITORI, Innesco
from ..regole.combattimento import innesca_trappole
from ..regole.mana import CURE_INVERTITE
from ..regole.preparazione import CONDIZIONI_TESTO, non_perde

_EFFETTI = {}          # nome registrato -> EffettiCarta


@dataclass
class Attivata:
    """Abilità attivata (regola 6.4): effetto(p, oggetto, scelte) dopo aver pagato costo."""
    nome: str
    effetto: object
    costo: dict = field(default_factory=dict)
    condizione: object = None          # (p, oggetto) -> bool
    fasi: tuple = ("principale", "secondaria")
    dal_cimitero: bool = False         # 7.33 Solace
    una_volta_per_turno: bool = False
    rapida: bool = False               # "in qualunque momento": anche fuori dal proprio turno
    di_mana: bool = False              # 6.3: aggiunge mana, non passa dalla pila
    valida: object = None              # (p, g, oggetto, bersagli, scelte) -> bool, controlli sulla scelta
    avversario: bool = False           # la può usare anche chi non controlla la fonte (per esempio liberare)
    costo_fn: object = None            # (p, g, oggetto, bersagli) -> costo dinamico in più (dict)
    costo_extra: object = None         # (p, g, oggetto, scelte, esegui) -> costo speciale (sacrifici); False = controlla
    sacrifica: bool = False            # il costo include sacrificare la fonte
    counter_n: int = 1                 # quanti counter si tolgono
    counter: str = None                # il costo include togliere un counter di questo nome dalla fonte
    scelte_possibili: object = None    # (p, g, oggetto) -> elenco delle `scelte` da provare (azioni legali), scritte come
                                       # dati: ("uid", n) per un oggetto in campo, ("carta", nome), numeri, coppie di questi
    bersagli_possibili: object = None  # (p, g, oggetto) -> elenco di bersagli (tuple); None: l'abilità non ne ha


@dataclass
class Modificatore:
    """Effetto continuo (regola 8.1): modifica(p, oggetto, bersaglio) -> dict con "attacco", "vita", "keyword"
    per ogni creatura bersaglio; vale finché l'oggetto è in campo."""
    modifica: object
    solo_scoperte: bool = True


@dataclass
class EffettiCarta:
    effetto: object = None                                # (p, voce): risoluzione di una Magia
    nasce: object = None                                  # (p, creatura): i valori con cui entra, prima di ogni effetto
    entra: object = None                                  # (p, oggetto): quando la carta entra in campo
    muore: object = None                                  # (p, creatura): quando una creatura va al cimitero
    lascia: object = None                                 # (p, creatura): quando lascia il campo (vedi LASCIA_CAMPO)
    inneschi: dict = field(default_factory=dict)          # tipo_evento -> (p, oggetto, evento)
    attivate: list = field(default_factory=list)
    continui: list = field(default_factory=list)
    # Ciò che una creatura ha per il solo fatto di essere quella carta, non per un Innesco d'entrata: lo prende entrando
    # in campo e anche diventando quella carta (7.38), e lo perde diventandone un'altra.
    mantenimento: dict = None                             # {costo, tipo, cumulativo} per 7.19
    capacita: dict = field(default_factory=dict)          # vegetali o ingranaggi che contiene (3.10, 3.11)
    keyword: frozenset = frozenset()                      # divieti scritti per esteso, per esempio "Solo difendere"
    ferma: bool = False                                   # non entra e non esce da una Struttura con lo spostamento del
                                                          # turno (4.20): la muovono solo gli effetti di altre carte
    condizione_gioco: object = None                       # (p, g) -> bool
    costo_aggiuntivo: object = None                       # (p, g, carta) -> costo extra
    non_bersaglio_di: tuple = ()                          # tipi di carta che non possono prendere questa come bersaglio
    riduzione_costo: object = None                        # (p, oggetto, g, carta) -> mana generico in meno
    vittoria: object = None                               # (p, oggetto) -> Esito|None, regola 1.2
    costo_alternativo: dict = None                        # risorse pagate invece del costo di mana ("puoi pagare")
    extra_possibili: object = None                        # (p, g, carta) -> scelte per il costo aggiuntivo da proporre
    bersagli_possibili: object = None                     # (p, g, extra) -> elenco di bersagli (tuple); None: la Magia
                                                          # non ne ha
    cure_invertite: object = None                         # (p, oggetto, g, fonte) -> bool, regola 1.2
    annuncio: dict = field(default_factory=dict)          # "entra", "muore" o tipo_evento -> (p, oggetto, evento): la scelta
                                                          # fatta quando l'Innesco scatta (6.8); l'effetto la riceve in fondo
    fuori_pila: tuple = ()                                # eventi ascoltati per un effetto continuo o per finire un
                                                          # effetto già cominciato: non sono l'Innesco scritto sulla carta
    anche_coperta: bool = False                           # 4.21: i suoi inneschi parlano della copertura e valgono anche
                                                          # quando la creatura è coperta
    continui_da_coperta: bool = False                     # i suoi effetti continui, che toccano solo lei, valgono da coperta
    temporalizza: int = 0                                 # 7.52
    tolto: object = None                                  # (p, terreno, distrutto): un Terreno distrutto o sostituito
    promessa: object = None                               # (p, struttura, creatura coperta) -> quanto vale restare lì, per l'IA
    gioca_con: object = None                              # (possibili, esegui): un modo in più di giocare una carta dalla
                                                          # mano finché questa è in campo (vedi azioni.py)


def carta(nome):
    """Registra gli effetti della carta `nome` (il nome canonico di carte-testi.json)."""
    def registra(costruttore):
        if nome in _EFFETTI:
            raise ValueError(f"la carta {nome} è già registrata")
        _EFFETTI[nome] = costruttore()
        return costruttore
    return registra


_VUOTI = EffettiCarta()


def _nome_canonico(nome, carte):
    if carte is None:
        return nome
    c = carte.get(nome)
    return c.nome if c is not None else nome


def effetti_registrati(nome):
    """Gli effetti scritti per quella carta, o None se non ne ha."""
    return _EFFETTI.get(nome)


def effetti_di(nome, carte=None):
    """Gli effetti di una carta. Con `carte` si risolvono gli alias e le creature con sole keyword non
    hanno bisogno di voce. Solleva CartaNonImplementata."""
    canonico = _nome_canonico(nome, carte)
    if canonico in _EFFETTI:
        return _EFFETTI[canonico]
    if nome in _EFFETTI:
        return _EFFETTI[nome]
    if carte is not None:
        c = carte.get(nome)
        if c is not None and c.tipo == "Creatura" and c.solo_keyword:
            return _VUOTI
    raise CartaNonImplementata(f"{nome}: nessun effetto registrato")


def prendi_caratteristiche(cr):
    """La creatura prende il mantenimento, i contenitori e i divieti scritti sulla sua carta."""
    e = _EFFETTI.get(cr.carta.nome, _VUOTI)
    if e.mantenimento:
        cr.dati["mantenimento"] = dict(e.mantenimento)
    cr.capacita.update(e.capacita)
    cr.keyword |= e.keyword


def perdi_caratteristiche(cr):
    """L'inverso, un attimo prima di diventare un'altra carta (7.38)."""
    e = _EFFETTI.get(cr.carta.nome, _VUOTI)
    if e.mantenimento:
        cr.dati.pop("mantenimento", None)
    for risorsa in e.capacita:
        cr.capacita.pop(risorsa, None)
    cr.keyword -= e.keyword


def e_ferma(carta):
    """Se la muovono solo gli effetti di altre carte."""
    return _EFFETTI.get(carta.nome, _VUOTI).ferma


def carte_implementate(carte):
    """I nomi (e gli alias) di tutte le carte giocabili. Un nome registrato che non esiste è un errore."""
    nomi = set()
    for nome in _EFFETTI:
        if nome not in carte:
            raise ValueError(f"{nome}: registrata ma non presente in carte-testi.json")
    for nome, c in carte.items():
        try:
            effetti_di(nome, carte)
        except CartaNonImplementata:
            continue
        nomi.add(nome)
        nomi.update(c.alias)
    return nomi


def verifica_mazzo(nomi, carte):
    """Una carta senza effetti implementati blocca il mazzo."""
    mancanti = sorted({n for n in nomi if _manca(n, carte)})
    if mancanti:
        raise CartaNonImplementata("carte senza effetti: " + ", ".join(mancanti))


def _manca(nome, carte):
    try:
        effetti_di(nome, carte)
        return False
    except CartaNonImplementata:
        return True


# ---- Aggancio al bus degli eventi -----------------------------------------------

def _oggetti_in_campo(p):
    for gio in p.giocatori:
        for ln in gio.lane:
            for o in (ln.terreno, *ln.strutture, *ln.creature, *ln.trappole, *ln.incantesimi):
                if o is not None:
                    yield o
        yield from gio.reliquiario


_ENTRA = re.compile(r"Innesco — Quando (?:questa [a-zA-Z]+ |questo [a-zA-Z]+ )?(?:entra in campo|viene giocat[ao])")
_MUORE = re.compile(r"Innesco — Quando [^,.]*?(?:va al cimitero|muore|viene distrutt[ao])")
_LASCIA = re.compile(r"Innesco — Quando [^.]*?lascia il campo")
_MOMENTI = {"entra": _ENTRA, "muore": _MUORE, "lascia": _LASCIA}
# Una creatura lascia il campo in uno di questi modi. Il ritorno di Ossessione non è fra questi (7.21) e nemmeno un
# cambio di controllo. Una carta che ascolta "lascia_campo" li ascolta tutti.
LASCIA_CAMPO = frozenset({"creatura_al_cimitero", "creatura_esiliata", "creatura_in_mano", "creatura_nel_mazzo"})


def e_innesco(carta, momento):
    """Regola 6.5: se quell'effetto è l'"Innesco" scritto sulla carta. momento: "entra", "muore", "lascia" o un tipo di evento."""
    e = _EFFETTI[carta.nome]
    if momento in e.fuori_pila or carta.tipo == "Magia trappola":
        return False
    if carta.edizione == 2:                                # 8.20: ogni "Quando..." è un Innesco
        return True
    return bool(_MOMENTI[momento].search(carta.testo)) if momento in _MOMENTI else "Innesco —" in carta.testo


_E_INNESCO = {}             # (nome, momento) -> bool: il testo di una carta non cambia


def _innesco(funzione, momento, oggetto, evento):
    chiave = (oggetto.carta.nome, momento)
    if chiave not in _E_INNESCO:
        _E_INNESCO[chiave] = e_innesco(oggetto.carta, momento)
    trappola = oggetto.carta.tipo == "Magia trappola"
    return Innesco(funzione, oggetto, evento, solo_oggetto=momento in _MOMENTI, in_pila=_E_INNESCO[chiave],
                   trappola=trappola, vale=innesca_trappole if trappola and momento == "attacco_dichiarato" else None,
                   annuncio=_EFFETTI[chiave[0]].annuncio.get(momento))


def trappola_in_ascolto(p, g, tipo):
    """Se g ha una trappola coperta che ascolta quel tipo di evento."""
    return any(t.coperta and tipo in _EFFETTI[t.carta.nome].inneschi
               for ln in p.giocatori[g].lane for t in ln.trappole if t.carta.nome in _EFFETTI)


def _fornitore_carte(p, evento):
    """Regola 2.3: inneschi delle carte in campo; entra e muore delle creature. Regola 4.21: una creatura coperta non ha
    effetti propri, salvo quelli che parlano della copertura; finisce comunque ciò che ha già cominciato (fuori_pila)."""
    risultato = []
    tipo = evento.tipo
    for o in _oggetti_in_campo(p):
        e = _EFFETTI.get(o.carta.nome)
        if e is None or _tace(o, e) and tipo not in e.fuori_pila or o.dati.get("senza_effetti"):
            continue
        f = e.inneschi.get(tipo)
        if f is not None:                                 # una trappola coperta ascolta, poi decide se rivelarsi
            risultato.append((o.controllore, _innesco(f, tipo, o, evento)))
        if tipo in LASCIA_CAMPO and "lascia_campo" in e.inneschi:
            risultato.append((o.controllore, _innesco(e.inneschi["lascia_campo"], "lascia_campo", o, evento)))
        if "morte" in e.inneschi and (tipo == "creatura_al_cimitero" or tipo == "creatura_esiliata" and evento.dati.get("morta")):
            risultato.append((o.controllore, _innesco(e.inneschi["morte"], "morte", o, evento)))
    if tipo in ("terreno_rimosso", "terreno_sostituito"):
        t = evento.dati["terreno" if tipo == "terreno_rimosso" else "vecchio"]
        f, distrutto = getattr(_EFFETTI.get(t.carta.nome), "tolto", None), evento.dati.get("distrutto", False)
        if f is not None:
            risultato.append((t.controllore, lambda p, ev: f(p, t, distrutto)))
    cr = evento.dati.get("creatura")
    if cr is not None and cr.dati.get("senza_effetti"):
        cr = None
    if cr is not None and (tipo in ("creatura_entrata", "creatura_al_cimitero")
                           or tipo == "creatura_esiliata" and evento.dati.get("morta")):
        e, momento = _EFFETTI.get(cr.carta.nome), "entra" if tipo == "creatura_entrata" else "muore"
        f = getattr(e, momento, None)
        if f is not None:
            risultato.append((cr.controllore, _innesco(f, momento, cr, evento)))
    if cr is not None and tipo in LASCIA_CAMPO:
        f = getattr(_EFFETTI.get(cr.carta.nome), "lascia", None)
        if f is not None:
            risultato.append((cr.controllore, _innesco(f, "lascia", cr, evento)))
    st = evento.dati.get("struttura")
    if st is not None and tipo in ("struttura_giocata", "struttura_caduta"):
        e, momento = _EFFETTI.get(st.carta.nome), "entra" if tipo == "struttura_giocata" else "muore"
        f = getattr(e, momento, None)
        if f is not None:
            risultato.append((st.controllore, _innesco(f, momento, st, evento)))
    for chiave, evento_entrata in (("oggetto", "oggetto_entrato"), ("terreno", "terreno_giocato"),
                                   ("terreno", "terreno_sostituito"), ("terreno", "terreno_iniziale")):
        ogg = evento.dati.get(chiave)
        if ogg is not None and tipo == evento_entrata:
            e = _EFFETTI.get(ogg.carta.nome)
            if e is not None and e.entra is not None:
                risultato.append((ogg.controllore, _innesco(e.entra, "entra", ogg, evento)))
    return risultato


def _tace(o, e):
    """Regola 4.21: una creatura coperta non ha effetti continui né inneschi propri."""
    return getattr(o, "coperta_da", None) is not None and not e.anche_coperta


def _e_trappola_coperta(o):
    """Una Magia trappola coperta non è in gioco finché non si rivela (6.16)."""
    return o.carta.tipo == "Magia trappola" and o.coperta


if _fornitore_carte not in FORNITORI:
    FORNITORI.append(_fornitore_carte)


def protegge_da(p, oggetto, tipo_carta):
    """Un Terreno o una carta che non può essere bersaglio di carte di quel tipo."""
    e = _EFFETTI.get(oggetto.carta.nome)
    return e is not None and tipo_carta in e.non_bersaglio_di


def puo_giocare(p, g, carta):
    """Regola 1.2 e testo della carta: "può essere giocata solo se" (condizione_gioco). Solleva AzioneIllegale."""
    from ..errori import AzioneIllegale
    e = _EFFETTI.get(carta.nome)
    if e is not None and e.condizione_gioco is not None and not e.condizione_gioco(p, g):
        raise AzioneIllegale(f"1.2: {carta.nome} non si può giocare ora (condizione del testo)")


def riduzione_costo(p, g, carta):
    """Mana generico in meno per la carta che g sta giocando, dalle carte in campo (si cumula)."""
    gio = p.giocatori[g]
    tot = 1 if gio.sconti.get(carta.nome) and carta in gio.mano else 0         # Bisturi di mana
    for o in _oggetti_in_campo(p):
        e = _EFFETTI.get(o.carta.nome)
        if e is not None and e.riduzione_costo is not None and o.controllore == g \
                and getattr(o, "coperta_da", None) is None:
            tot += e.riduzione_costo(p, o, g, carta)
    return tot


def _vittoria_da_testo(p):
    """Regola 1.2: una carta in campo può cambiare le condizioni di vittoria."""
    for o in _oggetti_in_campo(p):
        e = _EFFETTI.get(o.carta.nome)
        if e is not None and e.vittoria is not None and not _tace(o, e):
            esito = e.vittoria(p, o)
            if esito is not None and not (esito.vincitore is not None and non_perde(p, 1 - esito.vincitore)):
                return esito                               # chi non può perdere non ferma le altre condizioni
    return None


def ricalcola_continui(p):
    """Regola 8.1: le auree si ricalcolano da zero dopo ogni evento e valgono solo per le creature scoperte.
    Scrivono cr.dati["aura_attacco"], ["aura_vita"] e ["keyword_aura"], letti da campo e da keyword.ha_keyword."""
    creature = list(p.creature())
    for cr in creature:
        cr.dati["aura_attacco"] = cr.dati["aura_vita"] = 0
        cr.dati["keyword_aura"] = set()
        cr.dati.pop("keyword_tolte", None)
    for o in _oggetti_in_campo(p):
        e = _EFFETTI.get(o.carta.nome)
        if e is None or not e.continui or _e_trappola_coperta(o):
            continue
        coperta = getattr(o, "coperta_da", None) is not None and not e.continui_da_coperta
        if coperta or o.dati.get("senza_effetti"):         # 4.21: una creatura coperta non ha effetti continui
            continue
        for mod in e.continui:
            for cr in creature:
                if mod.solo_scoperte and cr.coperta_da is not None:
                    continue
                r = mod.modifica(p, o, cr)
                if not r:
                    continue
                cr.dati["aura_attacco"] += r.get("attacco", 0)
                cr.dati["aura_vita"] += r.get("vita", 0)
                cr.dati["keyword_aura"] |= set(r.get("keyword", ()))
                if "togli" in r:
                    cr.dati.setdefault("keyword_tolte", set()).update(r["togli"])


def _cure_invertite(p, g, fonte):
    """Regola 1.2: una carta in campo può trasformare in perdite le cure di g da certe fonti."""
    for o in _oggetti_in_campo(p):
        e = _EFFETTI.get(o.carta.nome)
        if e is not None and e.cure_invertite is not None and not _tace(o, e) and e.cure_invertite(p, o, g, fonte):
            return True
    return False


if _cure_invertite not in CURE_INVERTITE:
    CURE_INVERTITE.append(_cure_invertite)

if _vittoria_da_testo not in CONDIZIONI_TESTO:
    CONDIZIONI_TESTO.append(_vittoria_da_testo)

if ricalcola_continui not in DOPO_EVENTO:
    DOPO_EVENTO.append(ricalcola_continui)
