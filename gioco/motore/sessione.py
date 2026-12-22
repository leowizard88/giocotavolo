"""La sessione di gioco: una partita del motore `paesaggio` che si ferma ogni volta che tocca a una persona.

Il motore chiama delle funzioni quando serve una decisione (difendere, scegliere, rispondere...). Qui quelle funzioni,
se la risposta non c'è ancora, sollevano `ServeRisposta`: si torna all'istantanea presa all'inizio dell'unità di gioco e
si manda la domanda all'interfaccia. Quando la risposta arriva l'unità si rigioca, uguale perché tutto è deterministico,
fino alla domanda dopo. I passi già mandati non si ripetono."""
import copy
import random
import re

from paesaggio.azioni import PASSA, Azione, applica, azioni_legali, dichiarazioni_possibili, sguardi_possibili
from paesaggio.carte import tutte  # noqa: F401  (registra gli effetti)
from paesaggio.carte.registro import effetti_di
from paesaggio.config import FormatoPartita
from paesaggio.errori import AzioneIllegale, CicloInfinito, ConflittoRegole
from paesaggio.esperimenti.esegui import carte_predefinite
from paesaggio.esperimenti.mazzi import STARTER_DECKS, mazzo_starter
from paesaggio.esperimenti.partita import MAX_AZIONI_FASE, MAX_PILA, prepara
from paesaggio.eventi import Evento, emetti
from paesaggio.ia.rapida import IARapida
from paesaggio.regole import campo, keyword
from paesaggio.regole.combattimento import difensori_possibili
from paesaggio.regole.preparazione import Esito, controlla_fine, valida_mazzo
from paesaggio.regole.mana import puo_pagare
from paesaggio.regole.turno import COSTO_PESCA, FASI, chiudi_turno, inizia_turno, svolgi_fase
from paesaggio.stato import Partita

from ia_forte import IAForte

FASI_DI_AZIONE = ("principale", "combattimento", "secondaria")
RADURE = -2                                                       # fase_i mentre si sceglie dove mettere la Radura (1.7)
MUTI = {"inizio_fase", "prima_di_bruciare", "mantenimento_speciale", "mantenimento_normale", "produzioni",
        "fine_combattimento", "voce_risolta"}                   # eventi senza un'animazione propria


AGGANCI = ("osservatore", "scegli", "scegli_lane", "sceglie_pagare", "sceglie_rivelare", "scegli_scarti", "rispondi",
           "ordina_inneschi")


class ServeRisposta(Exception):
    """Tocca a una persona: la domanda porta già la vista del momento in cui è nata."""

    def __init__(self, domanda):
        super().__init__(domanda["tipo"])
        self.domanda = domanda


# ---- mazzi e catalogo ---------------------------------------------------------------------------------------------

TITOLI = {"Botanico": "Orto selvaggio", "Mente": "Pensieri profondi", "Sangue": "Patto di sangue",
          "Luce": "Ordine della Luce", "Meccanico": "Officina BioTech", "Omini": "Marcia degli Omini"}


def _pronti():
    out = []
    for e in STARTER_DECKS:
        carte, terreno = mazzo_starter(e)
        out.append({"id": e.lower(), "nome": TITOLI.get(e, e), "elemento": e, "carte": carte, "terreno": terreno})
    return out


MAZZI_PRONTI = _pronti()


def descrivi_carta(c):
    return {"nome": c.nome, "tipo": c.tipo, "costo": dict(c.costo), "costo_totale": c.costo_totale,
            "attacco": c.attacco, "vita": c.vita, "produzione": dict(c.produzione), "slot": c.slot,
            "sottotipi": list(c.sottotipi), "testo": c.testo, "identita": sorted(c.identita),
            "keyword": sorted(c.keyword_stampate), "leggendaria": c.leggendaria, "difensiva": c.difensiva,
            "iniziale": c.iniziale,
            "token": c.fuori_mazzo, "copie": 1 if c.leggendaria or c.tipo in ("Terreno", "Struttura") else 4}


def catalogo():
    carte = carte_predefinite()
    viste = {}
    for c in carte.values():
        viste.setdefault(c.nome, descrivi_carta(c))
    return {"carte": sorted(viste.values(), key=lambda c: c["nome"]), "mazzi": MAZZI_PRONTI,
            "formato": {"vita": FormatoPartita().vita, "carte_mazzo": FormatoPartita().carte_mazzo}}


def valida(nomi, terreno):
    """Controlla un mazzo: {"ok": bool, "motivo": str}."""
    carte = carte_predefinite()
    try:
        valida_mazzo(nomi, carte, FormatoPartita())
        if terreno not in nomi or not carte[terreno].iniziale:
            return {"ok": False, "motivo": "Si comincia dalla Radura del proprio mazzo."}
    except (AzioneIllegale, KeyError) as e:
        return {"ok": False, "motivo": str(e)}
    return {"ok": True, "motivo": ""}


class IAFacile(IARapida):
    """Guarda una mossa sola alla volta e ogni tanto passa: perde 4 partite su 5 contro "normale"."""

    def __init__(self, seme, g, mazzo):
        super().__init__(seme, g, mazzo, candidati=1)

    def agisce(self, p, g, legali, risposta=False):
        if risposta or self.rng.random() < 0.25:
            return PASSA
        return super().agisce(p, g, legali, risposta)


LIVELLI = {"facile": IAFacile, "normale": IARapida, "difficile": IAForte}


# ---- descrizioni per l'interfaccia ----------------------------------------------------------------------------------

def _uid(x):
    return getattr(x, "uid", None)


def _nome(x):
    if x is None:
        return None
    c = getattr(x, "carta", x)
    return getattr(c, "nome", None)


# Le scelte dentro gli effetti: tema -> (domanda, testo delle opzioni scritte nel codice delle carte).
_ELEMENTO, _RIANIMA = ("Scegli un elemento", {}), ("Chi torna in campo?", {})
TEMI = {
    "agorrare": ("Quale Magia esili, per giocarla gratis nel tuo prossimo turno?", {}),
    "attaccante": ("Scegli un attaccante", {}),
    "becchino": _RIANIMA, "rianimare": _RIANIMA, "omino_rianimato": _RIANIMA,
    "big_eb": ("Fine del turno: scegli", {"distruggi": "Distruggi le tue creature scoperte con attacco superiore a 3",
                                         "vita": "Perdi 3 vita per ciascuna"}),
    "carta": ("Quale carta prendi?", {}),
    "cerca_nel_mazzo": ("Che cosa cerchi nel mazzo?", {}), "contratto": ("Che cosa cerchi nel mazzo?", {}),
    "colore": _ELEMENTO, "elemento": _ELEMENTO,
    "comitato": ("Chi forma il Comitato?", {}),
    "converti": ("Quanto mana converti in vegetali?", {}),
    "distruggi": ("Che cosa distruggi?", {}),
    "giocatore": ("Scegli un giocatore", {}),
    "guerriero": ("Quale Guerriero prende il counter +1/+1?", {}),
    "in_fondo": ("Quale carta metti in fondo al mazzo?", {}),
    "osserva_in_fondo": ("Quale carta metti in fondo al mazzo?", {}),
    "lane": ("Scegli una lane", {}),
    "malumaca": ("Scegli", {"cristallo": "Crea un Cristallo di mana", "vegetale": "Ottieni 1 vegetale"}),
    "mana_pioggia": ("Quale mana produce in meno?", {}), "tipo_mana": ("Che tipo di mana?", {}),
    "modo": ("Che cosa fai con le altre carte?", {1: "Ne prendi una e scarti le altre",
                                                 2: "Ne prendi una, metti le altre in fondo al mazzo e scarti una carta"}),
    "nuovo_bersaglio": ("Scegli il nuovo bersaglio", {}),
    "omino_bersaglio": ("Quale Omino diventa Indistruttibile?", {}),
    "omino_divertente": ("Scegli", {"indistruttibile": "Un Omino diventa Indistruttibile",
                                    "counter": "I tuoi Omini scoperti in questa lane prendono +1/+1",
                                    "rianima": "Rianima un Omino dal tuo cimitero"}),
    "organigramma": ("Chi entra nella Struttura?", {}),
    "ostruisci": ("Quale carta gli fai scartare?", {}),
    "reliquia": ("Scegli una reliquia", {}),
    "rovine": ("Fine del turno: scegli", {"vita": "Perdi 2 vita", "creatura": "Distruggi una tua creatura",
                                         "struttura": "Distruggi una tua Struttura"}),
    "sacrifica": ("Chi sacrifichi?", {}),
    "scarta": ("Quale carta scarti?", {}),
    "stregone": ("Chi entra in una Struttura?", {}),
    "terreno": ("Scegli un Terreno", {}),
    "torturatore": ("Scegli", {"trappola": "Distruggi una trappola avversaria",
                               "scarta": "L'avversario scarta una carta a caso"}),
    "trappola": ("Scegli una trappola", {}),
    "vegetali": ("Quanti vegetali paghi?", {}),
}


def _frase(testo, n):
    """La frase numero n di una carta che elenca i suoi effetti: "1: crea un token. 2: cura..."."""
    m = re.search(rf"\b{n}: ([^.]*)", testo)
    return f"{n}: {m.group(1)}" if m else str(n)


def _descrivi_opzione(p, o):
    """Un'opzione di una scelta: testo, carta e oggetto in campo quando ci sono."""
    if o is None:
        return {"testo": "Nessuna"}
    if isinstance(o, bool):
        return {"testo": "Sì" if o else "No"}
    if hasattr(o, "uid"):
        return {"testo": _nome(o), "carta": _nome(o), "uid": o.uid, "giocatore": o.controllore}
    if hasattr(o, "costo_totale"):
        return {"testo": o.nome, "carta": o.nome}
    if hasattr(o, "terreno") and hasattr(o, "creature"):
        return {"testo": _nome(o.terreno) or "Lane vuota", "uid": _uid(o.terreno)}
    if isinstance(o, (list, tuple)):
        return {"testo": ", ".join(_descrivi_opzione(p, x)["testo"] for x in o),
                "uid_multipli": [x.uid for x in o if hasattr(x, "uid")]}
    return {"testo": str(o)}


def _keyword(cr):
    return sorted(set(cr.carta.keyword_stampate) | set(cr.keyword) | set(cr.dati.get("keyword_aura", ()))
                  | set(cr.dati.get("keyword_turno", ())))


def _vista_creatura(p, cr, nascosta):
    if nascosta:
        return {"uid": cr.uid, "nascosta": True, "g": cr.controllore, "lane": cr.lane, "coperta_da": _uid(cr.coperta_da)}
    vm = campo.vita_massima(cr)
    return {"uid": cr.uid, "nome": cr.carta.nome, "g": cr.controllore, "lane": cr.lane, "attacco": campo.attacco(cr),
            "vita": max(0, vm - cr.danno), "vita_massima": vm, "base": [cr.carta.attacco, cr.carta.vita],
            "keyword": _keyword(cr), "stati": sorted(cr.stati), "counter": {k: v for k, v in cr.counter.items() if v},
            "mal": cr.mal_evocazione, "coperta_da": _uid(cr.coperta_da), "token": cr.token}


def _vista_giocatore(p, gio, per):
    mia = gio.idx == per
    lane = []
    for ln in gio.lane:
        t = ln.terreno
        lane.append({
            "terreno": None if t is None else {"uid": t.uid, "nome": t.carta.nome,
                                               "counter": {k: v for k, v in getattr(t, "counter", {}).items() if v},
                                               "nuovo": t.dati.get("entrato_turno", -1) >= p.turno},
            "fede": _nome(ln.fede) if hasattr(ln.fede, "carta") else (str(ln.fede) if ln.fede else None),
            "counter": {k: v for k, v in ln.counter.items() if v},
            "strutture": [{"uid": s.uid, "nome": s.carta.nome, "g": s.controllore, "capienza": s.capienza,
                           "colpi": max(0, campo.colpi_necessari(s, p) - s.colpi), "colpi_max": campo.colpi_necessari(s, p),
                           "counter": {k: v for k, v in s.counter.items() if v},
                           "coperte": [c.uid for c in s.coperte]} for s in ln.strutture],
            "creature": [_vista_creatura(p, c, not mia and c.coperta_da is not None) for c in ln.creature],
            "trappole": [{"uid": x.uid, "coperta": x.coperta, "nome": x.carta.nome if mia or not x.coperta else None}
                         for x in ln.trappole],
            "incantesimi": [{"uid": x.uid, "nome": x.carta.nome} for x in ln.incantesimi]})
    v = {"vita": gio.vita, "mana": {k: n for k, n in gio.mana.items() if n}, "carte_in_mano": len(gio.mano),
         "mazzo": len(gio.mazzo), "cimitero": [c.nome for c in gio.cimitero], "esilio": [c.nome for c in gio.esilio],
         "vegetali": [gio.vegetali, p.capacita(gio.idx, "vegetali")],
         "ingranaggi": [gio.ingranaggi, p.capacita(gio.idx, "ingranaggi")], "conoscenza": gio.conoscenza,
         "spostamento_usato": gio.spostamento_usato, "terreno_giocato": gio.terreno_giocato, "lane": lane,
         "reliquiario": [{"uid": o.uid, "nome": o.carta.nome, "counter": {k: n for k, n in getattr(o, "counter", {}).items() if n}}
                      for o in gio.reliquiario]}
    if mia:
        v["mano"] = [{"nome": c.nome} for c in gio.mano]
    return v


class Sessione:
    """config: {"giocatori": [{"tipo": "umano" | "ia", "nome", "mazzo": id oppure {"carte": [...], "terreno": nome},
    "livello"}, {...}], "seme": intero}."""

    def __init__(self, config):
        self.config = config
        self.seme = int(config.get("seme", random.randrange(2 ** 31)))
        self.carte = carte_predefinite()
        mazzi = []
        for gio in config["giocatori"]:
            m = gio["mazzo"]
            if isinstance(m, str):
                m = next(x for x in MAZZI_PRONTI if x["id"] == m)
            mazzi.append((list(m["carte"]), m["terreno"]))
        self.mazzi = tuple(mazzi)
        self.umani = {g for g, x in enumerate(config["giocatori"]) if x["tipo"] == "umano"}
        self.p = prepara(FormatoPartita(), self.carte, self.mazzi, self.seme) if not self.umani else self._tavolo_vuoto()
        self.ia = {g: LIVELLI[config["giocatori"][g].get("livello", "normale")](self.seme, g, list(mazzi[1 - g][0]))
                   for g in (0, 1) if g not in self.umani}
        self.passo_n = 0
        self.domanda_n = 0
        self.passi = []
        self.domanda = None
        self.fine = None
        self.fase_i = RADURE if self.umani else -1   # indice in FASI; -1: il turno deve ancora cominciare
        self.dentro = False                # True: siamo in una fase di azione già aperta
        self.salta = False                 # la persona ha chiesto di finire il turno
        self.azioni_ia = 0
        self.rifiutate = []
        self.scelta_ia = None
        self.silenzio = {}                 # giocatore -> turno in cui non vuole altre domande di risposta
        self._collega()
        self._istantanea()

    # ---- la preparazione (1.7) ----
    def _tavolo_vuoto(self):
        """Prima di scegliere le lane: si sa già chi comincia, il resto è vuoto."""
        p = Partita.nuova(FormatoPartita(), self.carte, self.seme)
        p.primo = p.giocatore_di_turno = p.rng.randrange(2)            # lo stesso sorteggio di prepara_partita
        for g, (carte, radura) in enumerate(self.mazzi):               # le 29 carte da mescolare: se ne vede solo il numero
            resto = list(carte)
            resto.remove(radura)
            p.giocatori[g].mazzo = [self.carte[n] for n in resto]
        return p

    def _mette_le_radure(self, p):
        """Regola 1.7: ogni persona sceglie la lane della sua Radura senza sapere che cosa ha scelto l'altra."""
        lane = [None, None]
        for g in sorted(self.umani):
            r = self._chiedi(g, {"tipo": "scelta", "tema": "radura", "carta": self.mazzi[g][1],
                                 "opzioni": [{"testo": f"Lane {i + 1}", "lane": i, "giocatore": g} for i in range(3)]})
            i = r.get("scelta")
            lane[g] = i if i in (0, 1, 2) else 1
        self.p = prepara(FormatoPartita(), self.carte, self.mazzi, self.seme, lane=tuple(lane))
        self._collega()
        self._annuncia("radure", lane=[next(i for i, ln in enumerate(x.lane) if ln.terreno) for x in self.p.giocatori])

    # ---- istantanee e risposte ----
    def _collega(self):
        p = self.p
        p.osservatore = self._osserva
        p.scegli = lambda pp, g, tema, o: self._scegli(pp, g, tema, list(o))
        p.scegli_lane = lambda pp, g, carta, legali: self._scegli_lane(pp, g, carta, list(legali))
        p.sceglie_pagare = lambda pp, g, o: self._si_no(pp, g, "paga", o)
        p.sceglie_rivelare = lambda pp, g, t: self._si_no(pp, g, "rivela", t)
        p.scegli_scarti = lambda mano, n: self._scarti(self.p, self.p.giocatore_di_turno, mano, n)
        p.rispondi = self._rispondi
        # 2.3: l'IA ordina i suoi inneschi; quelli di una persona vanno nell'ordine in cui stanno sul tavolo
        p.ordina_inneschi = lambda pp, g, lista: self.ia[g].ordina(pp, g, lista) if g in self.ia else lista

    def _copia_nuda(self, p):
        """Una copia senza agganci: nessuna domanda, nessun passo (e la sessione non si copia con lei)."""
        tenuti = {a: getattr(p, a) for a in AGGANCI}
        for a in AGGANCI:
            setattr(p, a, None)
        try:
            return p.copia()
        finally:
            for a, f in tenuti.items():
                setattr(p, a, f)

    def _stato(self):
        return (self.fase_i, self.dentro, self.salta, self.azioni_ia, list(self.rifiutate), self.scelta_ia,
                dict(self.silenzio))

    def _istantanea(self):
        self._foto = (self._copia_nuda(self.p), {g: copy.deepcopy(x) for g, x in self.ia.items()}, self._stato())
        self._foto_passo = self.passo_n
        self._risposte, self._usate = [], 0

    def _ripristina(self):
        p, ia, stato = self._foto
        self.p = p.copia()
        self.ia = {g: copy.deepcopy(x) for g, x in ia.items()}
        self.fase_i, self.dentro, self.salta, self.azioni_ia, rif, self.scelta_ia, sil = stato
        self.rifiutate, self.silenzio = list(rif), dict(sil)
        self._collega()
        self._usate, self._n = 0, self._foto_passo

    def _chiedi(self, g, domanda):
        """La risposta già data a questo punto dell'unità, oppure ferma tutto e chiede."""
        if self._usate < len(self._risposte):
            self._usate += 1
            return self._risposte[self._usate - 1]
        raise ServeRisposta(dict(domanda, g=g, vista=self.vista(g)))

    # ---- i passi (eventi con la foto dello stato, per le animazioni) ----
    def _osserva(self, p, ev):
        if ev.tipo in MUTI:
            return
        self._n += 1
        if self._n <= self.passo_n:                                  # già mandato prima di una domanda
            return
        self.passo_n = self._n
        self._registra(ev.tipo, {g: self._dati_per(p, ev, g) for g in self._spettatori()})

    def _dati_per(self, p, ev, g):
        """I dati dell'evento come li vede g: niente carte pescate dall'altro, niente trappole coperte dell'altro."""
        d = {}
        for k, v in ev.dati.items():
            if isinstance(v, (int, str, bool)) or v is None:
                d[k] = v
            elif hasattr(v, "attaccante_uid"):
                d[k] = {"uid": v.attaccante_uid, "lane": v.lane, "bersaglio": v.bersaglio}
            elif hasattr(v, "uid"):
                d[k] = {"uid": v.uid, "g": v.controllore, "lane": getattr(v, "lane", None)}
                coperto = getattr(v, "coperta", False) or getattr(v, "coperta_da", None) is not None
                d[k]["carta"] = None if coperto and v.controllore != g and ev.tipo != "creatura_coperta" else _nome(v)
            elif hasattr(v, "costo_totale"):
                d[k] = {"carta": None if ev.tipo == "carta_pescata" and ev.dati.get("giocatore") != g else v.nome}
            elif hasattr(v, "idx"):
                d[k] = {"giocatore": v.idx}
            elif isinstance(v, dict) and all(isinstance(x, (int, str)) for x in v.values()):
                d[k] = {str(c): x for c, x in v.items()}
        if ev.tipo == "mano_guardata" and ev.dati["giocatore"] == g:
            d["carte"] = [c.nome for c in p.giocatori[ev.dati["bersaglio"]].mano]
        if ev.tipo == "mazzo_guardato":                              # 3.13: le carte le vede solo chi ha pagato
            d["quante"] = len(ev.dati["carte"])
            if ev.dati["giocatore"] == g:
                d["carte"] = [c.nome for c in ev.dati["carte"]]
        return d

    def _registra(self, tipo, dati):
        self.passi.append({"n": self._n, "tipo": tipo, "dati": dati, "viste": {g: self.vista(g) for g in dati}})

    def _annuncia(self, passo, segreto_di=None, **dati):
        """Un passo che non è un evento del motore (inizio turno, fase, carta giocata). `segreto_di`: chi può leggere il
        nome della carta (una trappola coperta); None: tutti."""
        self._n += 1
        if self._n > self.passo_n:
            self.passo_n = self._n
            self._registra(passo, {g: dati if segreto_di in (None, g) else dict(dati, carta=None)
                                   for g in self._spettatori()})

    def _spettatori(self):
        return sorted(self.umani) or [0]

    def vista(self, g):
        p = self.p
        return {"io": g, "turno": p.turno, "fase": p.fase, "di_turno": p.giocatore_di_turno, "primo": p.primo,
                "giocatori": [_vista_giocatore(p, x, g) for x in p.giocatori],
                "pila": [{"carta": _nome(v), "g": v.g} for v in p.pila if hasattr(v, "g")]}

    # ---- le decisioni ----
    def _scegli(self, p, g, tema, opzioni):
        if g not in self.umani:                                        # anche con un'opzione sola, come nel simulatore
            return self.ia[g].scegli(p, g, tema, opzioni)
        if len(opzioni) == 1:
            return opzioni[0]
        r = self._chiedi(g, {"tipo": "scelta", "tema": tema, "titolo": TEMI.get(tema, ("Scegli",))[0], "opzioni": [self._opzione(p, tema, g, o) for o in opzioni]})
        i = r.get("scelta")
        return opzioni[i] if isinstance(i, int) and 0 <= i < len(opzioni) else opzioni[0]

    def _opzione(self, p, tema, g, o):
        if isinstance(o, tuple) and len(o) == 2 and o[0] in (0, 1) and hasattr(o[1], "uid"):
            o = o[1]                                                   # (giocatore, carta): conta la carta
        if getattr(o, "coperta", None) is True and o.controllore != g:
            return {"testo": "Trappola coperta", "uid": o.uid}         # 6.15: si sa solo che c'è
        testi = TEMI.get(tema, ("", {}))[1]
        if isinstance(o, (str, int)) and o in testi:
            return {"testo": testi[o]}
        d = _descrivi_opzione(p, o)
        if tema == "giocatore" and isinstance(o, int):
            d = {"testo": "Tu" if o == g else "L'avversario", "giocatore": o}
        elif tema in ("lane", "terreno") and isinstance(o, int):
            d = {"testo": f"Lane {o + 1}", "lane": o, "giocatore": g}
        return d

    def _scegli_lane(self, p, g, carta, legali):
        if g not in self.umani:
            return self.ia[g].scegli_lane(p, g, carta, legali)
        if len(legali) == 1:
            return legali[0]
        r = self._chiedi(g, {"tipo": "scelta", "tema": "lane", "carta": _nome(carta),
                             "opzioni": [{"testo": f"Lane {i + 1}", "lane": i, "giocatore": g} for i in legali]})
        i = r.get("scelta")
        return legali[i] if isinstance(i, int) and 0 <= i < len(legali) else legali[0]

    def _si_no(self, p, g, tema, o):
        if g not in self.umani:
            return self.ia[g].sceglie_pagare(p, g, o) if tema == "paga" else self.ia[g].rivela(p, g, o)
        costo = None
        m = getattr(o, "dati", {}).get("mantenimento") if tema == "paga" else None
        if m:
            costo = dict(m["costo_fn"](p, o)) if m.get("costo_fn") else dict(m["costo"])
        r = self._chiedi(g, {"tipo": "scelta", "tema": tema, "carta": _nome(o), "uid": _uid(o), "costo": costo,
                             "opzioni": [{"testo": "Paga" if tema == "paga" else "Rivela"},
                                         {"testo": "Non pagare" if tema == "paga" else "Tieni coperta"}]})
        return r.get("scelta", 0) == 0

    def _scarti(self, p, g, mano, n):
        if g not in self.umani:
            return self.ia[g].scarta(p, g, mano, n)
        r = self._chiedi(g, {"tipo": "scarta", "quante": n, "carte": [c.nome for c in mano]})
        scelti = [i for i in dict.fromkeys(r.get("scarta", [])) if isinstance(i, int) and 0 <= i < len(mano)][:n]
        return scelti + [i for i in range(len(mano) - 1, -1, -1) if i not in scelti][:n - len(scelti)]

    def _difende(self, p, g, attacchi):
        if g not in self.umani:
            return self.ia[g].difende(p, attacchi)
        lista = [{"attaccante": d.attaccante_uid, "lane": d.lane, "bersaglio": d.bersaglio,
                  "difensori": [c.uid for c in difensori_possibili(p, d)]} for d in attacchi]
        if not any(x["difensori"] for x in lista):
            return {}
        r = self._chiedi(g, {"tipo": "difesa", "attacchi": lista})
        out, usati = {}, set()
        for x in lista:
            u = (r.get("difese") or {}).get(str(x["attaccante"]))
            if u in x["difensori"] and u not in usati:
                usati.add(u)
                out[x["attaccante"]] = p.trova(u)
        return out

    def _rispondi(self, p, g):
        if len(p.pila) >= MAX_PILA:
            return False
        if g not in self.umani and not self.ia[g].vuole_rispondere():
            return False
        legali = [a for a in azioni_legali(p, g, risposta=True) if a.tipo != "passa"]
        if not legali:
            return False
        if g in self.umani:
            if self.silenzio.get(g) == p.turno:
                return False
            legali = self._possibili(p, g, legali, rapide=True)
            if not legali:
                return False
            legali += sguardi_possibili(p, g)                          # 3.13, se la finestra c'è già
            r = self._chiedi(g, {"tipo": "risposta", "azioni": self._descrivi_azioni(p, g, legali),
                                 "pila": self.vista(g)["pila"]})
            if r.get("silenzio"):
                self.silenzio[g] = p.turno
            i = r.get("azione")
            if not isinstance(i, int) or not 0 <= i < len(legali):
                return False
            az = legali[i]
        else:
            for _ in range(4):
                az = self.ia[g].agisce(p, g, [PASSA, *legali], risposta=True)
                if az.tipo == "passa":
                    return False
                if self._possibili(p, g, [az], rapide=True):
                    break
                legali = [a for a in legali if a != az]
            else:
                return False
        applica(p, az, g=g, risolvi=False)
        if az.tipo != "conoscenza":
            self._annuncia("risposta", g=g, carta=self._carta_azione(p, az))
        return True

    # ---- azioni legali, provate davvero ----
    def _possibili(self, p, g, legali, rapide=False):
        """Solo le azioni che il motore accetta: ciascuna è provata su una copia."""
        buone = []
        for a in legali:
            w = self._copia_nuda(p)
            try:
                applica(w, a, g=g, risolvi=False, difesa={})
            except AzioneIllegale:
                continue
            except (CicloInfinito, ConflittoRegole):
                pass
            buone.append(a)
        return buone

    def _carta_azione(self, p, a):
        if a.carta:
            return a.carta
        o = p.trova(a.uid) if a.uid is not None else None
        return _nome(o)

    def _bersaglio(self, p, b):
        if isinstance(b, tuple):
            if b[0] == "c":                                            # una carta in un cimitero
                return {"nome": b[2], "carta": b[2], "cimitero": b[1]}
            return {"giocatore": b[1]} if b[0] == "g" else {"pila": b[1], "nome": _nome(p.pila[b[1]].carta)}
        o = p.trova(b)
        return {"uid": b, "nome": _nome(o)}

    def _extra(self, p, x):
        if x is None or isinstance(x, bool):
            return [{"testo": "Paga anche il costo in più"}] if x else None
        if isinstance(x, tuple) and x and x[0] == "uid":
            o = p.trova(x[1])
            return [{"uid": x[1], "nome": _nome(o)}]
        if isinstance(x, tuple) and x and x[0] == "carta":
            return [{"nome": x[1]}]
        return [y for i in x for y in (self._extra(p, i) or [])]

    def _descrivi_azioni(self, p, g, azioni):
        out = []
        for i, a in enumerate(azioni):
            d = {"i": i, "tipo": a.tipo, "carta": self._carta_azione(p, a), "uid": a.uid, "lane": a.lane,
                 "bersagli": [self._bersaglio(p, b) for b in a.bersagli], "nome": a.nome,
                 "extra": self._extra(p, a.extra), "paga": self._paga_altro(a)}
            if a.tipo == "conoscenza":
                n = a.scelte
                d["scelta"] = {"testo": "1 carta per 1 vita" if n == 1 else f"{n} carte per {n} vite", "quante": n}
            elif isinstance(a.scelte, tuple) and len(a.scelte) == 2 and type(a.scelte[0]) is int:
                modo, su = a.scelte                                    # un effetto numerato sulla carta e il suo bersaglio
                d["modo"] = {"testo": _frase(self.carte[d["carta"]].testo, modo)}
                d["scelta"] = None if su is None else self._descrivi_scelta(p, su)
            elif a.scelte is not None:
                d["scelta"] = self._descrivi_scelta(p, a.scelte)
            out.append(d)
        return out

    @staticmethod
    def _paga_altro(a):
        """Regola 6.2: le risorse pagate al posto del mana, se l'azione usa il costo alternativo."""
        return dict(effetti_di(a.carta).costo_alternativo) if a.alternativo else None

    def _descrivi_scelta(self, p, x):
        if isinstance(x, int) and not isinstance(x, bool):
            o = p.trova(x)
            return {"testo": _nome(o), "uid": x} if o is not None else {"testo": str(x)}
        if isinstance(x, tuple) and len(x) == 2 and x[0] in ("uid", "g", "carta"):
            if x[0] == "uid":
                return {"testo": _nome(p.trova(x[1])), "uid": x[1]}
            return {"testo": str(x[1]), "giocatore": x[1]} if x[0] == "g" else {"testo": x[1], "carta": x[1]}
        return _descrivi_opzione(p, x)

    # ---- il ciclo di gioco, un'unità alla volta ----
    def avanza(self):
        """Gioca finché serve una persona o la partita finisce: {"passi", "domanda", "fine", "errore"}."""
        errore, vista_ora = None, {}
        while self.domanda is None and self.fine is None:
            self._usate, self._n, self.scelta_ia_in_corso = 0, self._foto_passo, None
            try:
                self._unita()
            except ServeRisposta as q:
                self._ripristina()
                self.domanda_n += 1
                self.domanda = dict(q.domanda, n=self.domanda_n)
                vista_ora = {g: q.domanda["vista"] if g == q.domanda["g"] else None for g in self._spettatori()}
                break
            except AzioneIllegale as e:
                rifiutata, umana = self.scelta_ia_in_corso, bool(self._risposte)
                self._ripristina()
                if umana:                                              # la risposta della persona non è legale
                    self._risposte, errore = [], str(e)
                elif rifiutata is not None:                            # la mossa dell'IA: ne sceglierà un'altra
                    self.rifiutate.append(rifiutata)
                    self.scelta_ia = None
                    self._istantanea()
                else:
                    raise
                continue
            except (CicloInfinito, ConflittoRegole) as e:
                self.p.esito = Esito(None, str(e))
            self._istantanea()
            if self.p.esito is not None:
                self.fine = {"vincitore": self.p.esito.vincitore, "motivo": self.p.esito.motivo, "turni": self.p.turno}
        passi, self.passi = self.passi, []
        return {"passi": passi, "domanda": self.domanda, "fine": self.fine, "errore": errore,
                "viste": {g: vista_ora.get(g) or self.vista(g) for g in self._spettatori()}}

    def pacchetto(self, r, g):
        """Il risultato di `avanza` come va mandato al giocatore g: solo ciò che g può vedere."""
        d = r["domanda"]
        return {"passi": [{"n": x["n"], "tipo": x["tipo"], "dati": x["dati"][g], "vista": x["viste"][g]} for x in r["passi"]],
                "domanda": d if d is not None and d["g"] == g else None, "in_attesa": None if d is None else d["g"],
                "fine": r["fine"], "errore": r["errore"] if d is not None and d["g"] == g else None, "vista": r["viste"][g]}

    def rispondi(self, n, risposta, da=None):
        """La risposta alla domanda numero n; si ignorano quelle a domande vecchie o date da un altro giocatore."""
        if self.domanda is None or n != self.domanda["n"] or (da is not None and da != self.domanda["g"]):
            return False
        self.domanda = None
        self._risposte.append(risposta)
        return True

    def arrendi(self, g):
        self.domanda = None
        self.fine = {"vincitore": 1 - g, "motivo": "resa", "turni": self.p.turno}

    def _unita(self):
        p = self.p
        if self.fase_i == RADURE:
            self._mette_le_radure(p)
            self.fase_i = -1
            return
        if self.fase_i < 0:
            inizia_turno(p)
            self.salta = False
            self.fase_i = 0
            self._annuncia("turno", g=p.giocatore_di_turno, turno=p.turno)
            return
        if self.fase_i >= len(FASI) or p.esito is not None:
            chiudi_turno(p)
            self.fase_i = -1
            return
        fase = FASI[self.fase_i]
        if fase not in FASI_DI_AZIONE:
            svolgi_fase(p, fase, None)
            self.fase_i += 1
            return
        g = p.giocatore_di_turno
        if not self.dentro:
            p.fase = fase
            emetti(p, Evento("inizio_fase", {"fase": fase, "giocatore": g}))
            self.dentro, self.azioni_ia, self.rifiutate, self.scelta_ia = True, 0, [], None
            self._annuncia("fase", g=g, fase=fase)
            return
        continua = (self._agisce_umano if g in self.umani else self._agisce_ia)(p, g, fase)
        if not continua:
            controlla_fine(p)
            self.dentro = False
            self.fase_i += 1

    def _agisce_umano(self, p, g, fase):
        """True se la fase continua."""
        if fase == "combattimento":
            return self._attacca_umano(p, g)
        if self.salta:
            return False
        legali = self._possibili(p, g, [a for a in azioni_legali(p, g) if a.tipo != "passa"])
        if not legali and fase == "secondaria":
            return False
        legali += sguardi_possibili(p, g)                              # 3.13
        r = self._chiedi(g, {"tipo": "azione", "fase": fase, "azioni": self._descrivi_azioni(p, g, legali),
                             "puo_attaccare": fase == "principale" and self._ha_attaccanti(p, g),
                             "pesca_dopo": fase == "principale" and bool(p.giocatori[g].mazzo)      # 2.6, in Secondaria
                             and puo_pagare(p, g, COSTO_PESCA)})
        if r.get("fine_turno"):
            self.salta = True
            return False
        if r.get("passa"):
            return False
        i = r.get("azione")
        if not isinstance(i, int) or not 0 <= i < len(legali):
            raise AzioneIllegale("Questa mossa non è più possibile.")
        self._applica(p, g, legali[i])
        return True

    def _ha_attaccanti(self, p, g):
        fase, p.fase = p.fase, "combattimento"
        try:
            return any(dichiarazioni_possibili(p, g).values())
        finally:
            p.fase = fase

    def _attacca_umano(self, p, g):
        per = {u: l for u, l in dichiarazioni_possibili(p, g).items() if l}
        if not per or (p.turno, "combattimento") in p.usi_turno:
            return False
        obbligati = [u for u in per if keyword.ha_keyword(p.trova(u), "Furiosa") or "Furiosa" in p.trova(u).stati]
        if self.salta and not obbligati:                               # 7.9: chi deve attaccare attacca comunque
            return False
        r = self._chiedi(g, {"tipo": "attacco", "obbligati": obbligati,
                             "attaccanti": {str(u): [[lane, b] for _, lane, b in l] for u, l in per.items()}})
        dati = tuple((int(u), int(lane), b) for u, lane, b in r.get("attacchi", []))
        if not dati and not obbligati:
            return False
        if any((u, lane, b) not in per.get(u, ()) for u, lane, b in dati):
            raise AzioneIllegale("Questo attacco non è possibile.")
        self._applica(p, g, Azione("attacco", dati=dati))
        return False

    def _agisce_ia(self, p, g, fase):
        """Prima unità: l'IA decide. Seconda: la mossa si applica (e può fare domande a una persona)."""
        if self.scelta_ia is None:
            if self.azioni_ia >= MAX_AZIONI_FASE:
                return False
            legali = [a for a in azioni_legali(p, g) if a not in self.rifiutate]
            az = self.ia[g].agisce(p, g, legali)
            if az.tipo == "passa":
                return False
            w = self._copia_nuda(p)
            try:
                applica(w, az, g=g, difesa={})
            except AzioneIllegale:
                self.rifiutate.append(az)
                return True
            except (CicloInfinito, ConflittoRegole):
                self.rifiutate.append(az)
                return True
            self.scelta_ia = az
            return True
        az, self.scelta_ia = self.scelta_ia, None
        self.scelta_ia_in_corso = az
        self.azioni_ia += 1
        self.rifiutate = []
        self._applica(p, g, az)
        return az.tipo != "attacco"

    def _applica(self, p, g, az):
        if az.tipo != "attacco":
            self._annuncia("mossa", segreto_di=g if az.tipo == "trappola" else None, g=g, azione=az.tipo, carta=self._carta_azione(p, az), uid=az.uid, lane=az.lane,
                           bersagli=[self._bersaglio(p, b) for b in az.bersagli])
        applica(p, az, g=g, difesa=lambda q, att: self._difende(q, 1 - g, att))
