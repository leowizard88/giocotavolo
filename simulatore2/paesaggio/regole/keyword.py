"""Sezione 7: keyword. Ogni funzione porta nella docstring la regola che applica."""
from ..errori import AzioneIllegale
from ..eventi import DOPO_EVENTO, FORNITORI, Evento, emetti
from ..stato import CreaturaInCampo
from . import campo
from .campo import FASI_PRINCIPALI, attacco, vita_massima
from .mana import guadagna_vita, paga, paga_vita, puo_pagare
from .preparazione import pesca

# Regola 7.2: restrizioni di lane che le carte (per esempio un Terreno che ospita una sola creatura scoperta)
# aggiungono: funzioni (p, creatura, g, lane) -> bool, False se la creatura non può stare in quella lane.
RESTRIZIONI_LANE = []

# Regola 4.17 con le carte che cambiano l'esito di un danno di combattimento: funzioni (p, fonte, bersaglio)
# chiamate subito dopo che il danno è stato segnato (per esempio una creatura che invece di morire resta a 1 vita).
SOSTITUZIONI_DANNO_COMBATTIMENTO = []

# Regola 7.19: carte che permettono di pagare un mantenimento in un altro modo: funzioni (p, g, oggetto) -> costo
# alternativo (dict) o None; si usa solo se il costo normale non è pagabile.
MANTENIMENTI_ALTERNATIVI = []

# Regola 7.35: funzioni (p, creatura) chiamate quando una sospensione finisce (Duplicazione).
FINE_SOSPENSIONE = []

STATI_CHE_BLOCCANO_ABILITA = frozenset({"Imprigionata", "Sospesa"})   # 7.12, 7.35


def ha_keyword(cr, nome):
    """Una keyword stampata, acquisita o data da un'aura (cr.dati["keyword_aura"], aggiornato dalle carte)."""
    return (nome in cr.carta.keyword_stampate or nome in cr.keyword
            or nome in cr.dati.get("keyword_aura", ()) or nome in cr.dati.get("keyword_turno", ()))


def _togli_counter(cr, nome):
    cr.counter[nome] -= 1
    if cr.counter[nome] <= 0:
        del cr.counter[nome]


# ---- Danno, distruzione, cimitero ------------------------------------------

def infliggi_danno(p, fonte, cr, n, combattimento=False):
    """Regole 4.16, 7.5, 7.7, 7.17, 7.27, 7.31. Restituisce il danno inflitto (0 se prevenuto)."""
    if n <= 0:
        return 0
    prevenuto = min(n, cr.dati.get("previeni", 0))         # danno prevenuto da un effetto di carta
    if prevenuto:
        cr.dati["previeni"] -= prevenuto
        n -= prevenuto
        if n <= 0:
            return 0
    if cr.counter.get("Scudo", 0) > 0:                     # 7.31: si previene tutto il danno
        _togli_counter(cr, "Scudo")
        emetti(p, Evento("scudo_consumato", {"creatura": cr}))
        return 0
    cr.danno += n
    emetti(p, Evento("danno_inflitto", {"fonte": fonte, "bersaglio": cr, "quantita": n}))
    if combattimento and isinstance(fonte, CreaturaInCampo):
        for sostituzione in SOSTITUZIONI_DANNO_COMBATTIMENTO:
            sostituzione(p, fonte, cr)
    if ha_keyword(cr, "Dolore"):                           # 7.5
        cr.attacco_perm -= 1
        pesca(p, cr.controllore)
    if isinstance(fonte, CreaturaInCampo):
        if ha_keyword(fonte, "Drenaggio"):                 # 7.7: per intero, senza sommarsi
            guadagna_vita(p, fonte.controllore, n, fonte, controlla=False)
        if combattimento and ("Prione" in fonte.stati or "Prione" in cr.stati):   # 7.27
            fonte.stati.add("Prione")
            cr.stati.add("Prione")
        if ha_keyword(fonte, "Letale"):                    # 7.17
            distruggi(p, cr, fonte)
    return n


def comitato_attivo(p, cr):
    """Regola 7.2: almeno una creatura del Comitato è in campo sotto il controllo di cr."""
    return any(isinstance(c, CreaturaInCampo) and c.controllore == cr.controllore
               for c in (p.trova(u) for u in cr.dati.get("comitato", ())))


def distruggi(p, cr, fonte=None):
    """Regole 7.2, 7.14, 7.31. Restituisce False se la distruzione è prevenuta."""
    if cr.counter.get("Scudo", 0) > 0:
        _togli_counter(cr, "Scudo")
        emetti(p, Evento("scudo_consumato", {"creatura": cr}))
        return False
    if ha_keyword(cr, "Indistruttibile"):
        return False
    if comitato_attivo(p, cr):
        cr.danno = max(0, vita_massima(cr) - 1)            # resta in campo a 1 vita
        return False
    campo._muori(p, cr)
    return True


def vita_zero(p, cr):
    """Regola 4.17 con 7.2 e 7.14: vita 0 o meno. Lo Scudo non c'entra: protegge dal danno, non dalla
    riduzione della vita massima."""
    if ha_keyword(cr, "Indistruttibile") or comitato_attivo(p, cr):
        cr.danno = max(0, vita_massima(cr) - 1)
        return False
    campo._muori(p, cr)
    return True


def sacrifica(p, cr):
    """Regole 7.14, 7.21, 7.31: il sacrificio rimuove anche Indistruttibile e Scudo; vale solo Ossessione. Non è una
    distruzione (8.9)."""
    campo._muori(p, cr, distrutta=False)


def manda_al_cimitero(p, cr):
    """Regole 7.14, 7.31 e 8.9: un effetto che manda al cimitero senza distruggere né danneggiare (Inciampare)."""
    campo._muori(p, cr, distrutta=False)


def danno_che_esilia(p, fonte, cr, n):
    """Regole 6.18 e 7.21: n danni; se per questi danni la creatura andrebbe al cimitero va invece in esilio, quindi non
    torna con Ossessione."""
    cr.dati["esilia_se_muore"] = True
    infliggi_danno(p, fonte, cr, n)
    campo.controlla_morti(p)
    cr.dati.pop("esilia_se_muore", None)


def ossessione_ritorna(p, cr):
    """Regola 7.21: invece di andare al cimitero torna in campo scoperta, nella stessa lane, con attacco e
    vita massima dimezzati (per difetto, minimo 1), senza counter e con mal d'evocazione. Si dimezzano i valori stampati
    più le modifiche permanenti, senza aure né bonus temporanei. Se sono entrambi 1 o meno ci va davvero."""
    if not ha_keyword(cr, "Ossessione") or p.giocatori[cr.controllore].lane[cr.lane].terreno is None:
        return False                                       # 4.13: in una lane senza Terreno non si torna
    a, v = cr.carta.attacco + cr.attacco_perm, cr.carta.vita + cr.vita_perm
    if a <= 1 and v <= 1:
        return False
    campo.scopri_forzata(p, cr)
    cr.attacco_perm = max(1, a // 2) - cr.carta.attacco
    cr.vita_perm = max(1, v // 2) - cr.carta.vita
    cr.attacco_temp = cr.vita_temp = 0
    cr.danno = 0
    cr.counter = {}                                        # le keyword acquisite restano, come le altre modifiche permanenti
    cr.stati = set(cr.carta.stati_stampati)
    cr.mal_evocazione = True
    emetti(p, Evento("ossessione", {"creatura": cr}))
    return True


def nota_distruzione(p, g, lane):
    """Regola 7.8: una distruzione nella lane azzera la Fede alla fine del turno."""
    fede = p.giocatori[g].lane[lane].fede
    if isinstance(fede, dict):
        fede["distrutto"] = True


# ---- Stati ----------------------------------------------------------------

def imprigiona(p, cr):
    """Regola 7.12."""
    cr.stati.add("Imprigionata")


def pacifizza(p, cr):
    """Regola 7.24."""
    cr.stati.add("Pacifizzata")


def infetta(p, cr):
    """Regola 7.15."""
    cr.stati.add("Infetta")


def sospendi(p, cr, x):
    """Regola 7.35: la creatura si scopre e riceve X counter Sospensione."""
    campo.scopri_forzata(p, cr)
    cr.counter["Sospensione"] = cr.counter.get("Sospensione", 0) + x
    cr.stati.add("Sospesa")


def puo_usare_abilita(cr):
    """Regole 7.12, 7.35: Imprigionata e Sospesa non usano le abilità attivate; Pacifizzata sì (7.24)."""
    return not (cr.stati & STATI_CHE_BLOCCANO_ABILITA)


# ---- Inizio e fine turno ----------------------------------------------------

def _inizio_turno(p, evento):
    """Regole 7.15 (Infetta), 7.27 (Prione), 7.35 (Sospensione): all'inizio di ogni turno del controllore."""
    g = evento.dati["giocatore"]
    for ln in p.giocatori[g].lane:                         # 7.8: si contano le distruzioni del proprio turno
        if isinstance(ln.fede, dict):
            ln.fede["distrutto"] = False
    for cr in list(p.creature(g)):
        if cr.counter.get("Sospensione"):
            _togli_counter(cr, "Sospensione")
            if "Sospensione" not in cr.counter:
                cr.stati.discard("Sospesa")
                for f in FINE_SOSPENSIONE:
                    f(p, cr)
        if "Infetta" in cr.stati:
            infliggi_danno(p, None, cr, 1)
        if "Prione" in cr.stati:
            cr.attacco_perm -= 1
            infliggi_danno(p, None, cr, 1)
    campo.controlla_morti(p)


def _fine_turno(p, evento):
    """Regole 7.8 (Fede), 7.25 e 7.36 (turni coperta), 7.30 (Salute): alla fine del turno del controllore."""
    g = evento.dati["giocatore"]
    for cr in p.creature():
        cr.dati.pop("previeni", None)                      # la prevenzione dura fino alla fine del turno
        cr.dati.pop("keyword_turno", None)                 # così le keyword date "fino alla fine del turno"
        cr.dati.pop("attivate_turno", None)                # e le abilità date fino alla fine del turno
        cr.attacco_temp = cr.vita_temp = 0                 # "fino alla fine del turno"
    for cr in list(p.creature()):                          # controllo temporaneo (Cavaliere di Kryo)
        ct = cr.dati.get("controllo_temp")
        if ct and ct["fine_di"] == g:
            if ct["salti"] > 0:
                ct["salti"] -= 1
            else:
                del cr.dati["controllo_temp"]
                lane = ct["lane"] if ct["lane"] in campo.lane_legali(p, ct["restituisci"], cr.carta,
                                                                      movimento=True) else None
                campo.cambia_controllo(p, cr, ct["restituisci"], lane=lane)
    for cr in list(p.creature(g)):
        if cr.coperta_da is None:
            continue
        cr.dati["turni_coperta"] = cr.dati.get("turni_coperta", 0) + 1
        s = p.trova(cr.coperta_da)
        if (s is not None and s.dati.get("salute")) or ha_keyword(cr, "Salute"):
            campo.cura_creatura(p, cr)                     # 7.30 e 8.7: è una cura
    for ln in p.giocatori[g].lane:
        if not isinstance(ln.fede, dict):
            continue
        if ln.fede["distrutto"]:
            ln.fede.update(stadio=1, distrutto=False)
        else:
            ln.fede["stadio"] = min(3, ln.fede["stadio"] + 1)


_PER_EVENTO = {"inizio_turno": _inizio_turno, "fine_turno": _fine_turno,
               "mantenimento_normale": lambda p, e: _mantenimenti(p, e.dati["giocatore"], "normale"),
               "mantenimento_speciale": lambda p, e: _mantenimenti(p, e.dati["giocatore"], "speciale")}


def _vita_persa(p, evento):
    """Per le carte che chiedono "se hai perso vita in questo turno"."""
    p.usi_turno.add((p.turno, ("persa", evento.dati["giocatore"])))


_PER_EVENTO["vita_persa"] = _vita_persa


def _fornitore_turno(p, evento):
    f = _PER_EVENTO.get(evento.tipo)
    return [(evento.dati["giocatore"], f)] if f else []


if _fornitore_turno not in FORNITORI:
    FORNITORI.append(_fornitore_turno)


# ---- Comitato, lane, Leggendaria ---------------------------------------------

def _puo_stare(p, cr, g, lane):
    """Regole 4.13, 7.2 e 7.20 senza l'identità: il Terreno c'è e ospita la creatura, e nessuna restrizione di carta."""
    t = p.giocatori[g].lane[lane].terreno
    if t is None:
        return False
    if t.carta.terreno_marino and not t.carta.terreno_anche_normale and not ha_keyword(cr, "Marino"):
        return False
    return all(r(p, cr, g, lane) for r in RESTRIZIONI_LANE)


def forma_comitato(p, cr, scelte):
    """Regola 7.2. Restituisce True se il Comitato si forma, False se l'effetto non avviene."""
    g = cr.controllore
    scelte = list(scelte)
    if len(scelte) != 3 or len({c.uid for c in scelte}) != 3:
        return False
    for c in scelte:
        if c is cr or c.controllore != g or c.coperta_da is not None or p.trova(c.uid) is not c:
            return False
    if not set.intersection(*(set(c.carta.sottotipi) for c in scelte)):
        return False
    if not all(_puo_stare(p, c, g, cr.lane) for c in scelte):
        return False
    for c in scelte:
        if c.lane != cr.lane:
            p.giocatori[g].lane[c.lane].creature.remove(c)
            p.giocatori[g].lane[cr.lane].creature.append(c)
            c.lane = cr.lane
    cr.dati["comitato"] = [c.uid for c in scelte]
    emetti(p, Evento("comitato_formato", {"creatura": cr}))
    return True


def controlla_leggendaria(p, g, carta):
    """Regola 7.16: non si gioca una Leggendaria con lo stesso nome di una che si controlla già."""
    if not carta.leggendaria:
        return
    ln = p.giocatori[g].lane
    gia = [o for l in ln for o in (l.terreno, *l.strutture, *l.creature, *l.incantesimi) if o is not None]
    gia += list(p.giocatori[g].reliquiario)
    if any(o.carta.nome == carta.nome for o in gia):
        raise AzioneIllegale(f"7.16: controlli già {carta.nome}, che è Leggendaria")


# ---- Fede ------------------------------------------------------------------

NOMI_FEDE = {1: "Agnostico", 2: "Credente", 3: "Devoto"}


def dai_fede(p, g, lane):
    """Regola 7.8: solo un Terreno con creature nella sua lane; parte da Agnostico, e se ha già Fede tiene il suo stadio."""
    ln = p.giocatori[g].lane[lane]
    if ln.terreno is None or not ln.creature:
        raise AzioneIllegale(f"7.8: la lane {lane + 1} non può avere Fede senza un Terreno e creature")
    if not isinstance(ln.fede, dict):
        ln.fede = {"stadio": 1, "distrutto": False}
    ln.fede["propria"] = True                              # resta anche se finisce un effetto continuo che la dava


# Regola 7.8: effetti continui che danno Fede a un Terreno finché durano: funzioni (p, g, lane) -> stadio minimo (1: la dà e
# basta) oppure 0.
FONTI_FEDE = []


def aggiorna_fede(p):
    """Regola 7.8, dopo ogni evento: la Fede scompare appena nella lane non restano creature, oppure se la dava solo un
    effetto continuo che è finito; un effetto continuo può darla e può impedirle di scendere sotto uno stadio."""
    for g in (0, 1):
        for i, ln in enumerate(p.giocatori[g].lane):
            if ln.terreno is None or not ln.creature:
                if isinstance(ln.fede, dict):
                    ln.fede = None
                continue
            minimo = max((f(p, g, i) for f in FONTI_FEDE), default=0)
            if minimo and not isinstance(ln.fede, dict):
                ln.fede = {"stadio": 1, "distrutto": False, "propria": False}
            elif not minimo and isinstance(ln.fede, dict) and not ln.fede.get("propria", True):
                ln.fede = None
            if minimo:
                ln.fede["stadio"] = max(ln.fede["stadio"], minimo)


if aggiorna_fede not in DOPO_EVENTO:
    DOPO_EVENTO.insert(0, aggiorna_fede)                   # prima degli effetti continui, che possono leggerla


def stadio_fede(p, g, lane):
    """Regola 7.8."""
    fede = p.giocatori[g].lane[lane].fede
    return NOMI_FEDE[fede["stadio"]] if isinstance(fede, dict) else None


# ---- Germoglia, Rinvigorisci ------------------------------------------------

def germoglia(p, g):
    """Regola 7.11: le Strutture che il giocatore controlla ora reggono 1, 2, 4... colpi in più."""
    gio = p.giocatori[g]
    bonus = 2 ** gio.germoglia
    for s in p.strutture(g):
        s.colpi_extra += bonus
    gio.germoglia += 1
    emetti(p, Evento("germoglia", {"giocatore": g, "bonus": bonus}))


def ottieni_rinvigorisci(p, g):
    """Regola 7.28: permanente, si somma (la usa mana.aggiungi_vegetali)."""
    p.giocatori[g].rinvigorisci += 1


# ---- Mazzo e mano -----------------------------------------------------------

def macina(p, g, x):
    """Regola 7.18: le prime X carte del mazzo vanno al cimitero; con meno carte si mettono quelle che ci sono."""
    gio = p.giocatori[g]
    for _ in range(x):
        if not gio.mazzo:
            break
        gio.cimitero.append(gio.mazzo.pop())
    emetti(p, Evento("macinato", {"giocatore": g, "quantita": x}))


def osserva(p, g, x, scegli):
    """Regola 7.22. La cima del mazzo è l'ultimo elemento. scegli(viste) riceve le carte dalla cima in giù e
    restituisce quelle da mettere in fondo, nell'ordine in cui le mette: ognuna va sotto le precedenti."""
    mazzo = p.giocatori[g].mazzo
    viste = list(reversed(mazzo[-x:])) if x > 0 else []
    scelte = list(scegli(list(viste)))
    resto = list(viste)
    for c in scelte:
        if c not in resto:
            raise AzioneIllegale(f"7.22: {c.nome} non è fra le carte guardate")
        resto.remove(c)
    del mazzo[len(mazzo) - len(viste):]
    mazzo.extend(reversed(resto))
    for c in scelte:
        mazzo.insert(0, c)


def ostruisci(p, g, bersaglio, scegli):
    """Regola 7.23: g guarda la mano di bersaglio e sceglie una carta, che viene scartata."""
    mano = p.giocatori[bersaglio].mano
    if not mano:
        return None
    carta = scegli(list(mano))
    if carta not in mano:
        raise AzioneIllegale("7.23: la carta scelta non è nella mano")
    mano.remove(carta)
    p.giocatori[bersaglio].cimitero.append(carta)
    emetti(p, Evento("carta_scartata", {"giocatore": bersaglio, "carta": carta}))
    return carta


# ---- Mantenimento -----------------------------------------------------------

def oggetti_con_mantenimento(p, g, tipo):
    """Regola 7.19: le carte di g con un mantenimento di quel tipo, nell'ordine in cui si paga."""
    gio = p.giocatori[g]
    for ln in gio.lane:
        for o in (ln.terreno, *ln.strutture, *ln.creature, *ln.trappole, *ln.incantesimi):
            if o is not None and o.controllore == g:
                m = o.dati.get("mantenimento")
                if m and m.get("tipo", "normale") == tipo:
                    yield o
    for o in gio.reliquiario:
        m = o.dati.get("mantenimento")
        if m and m.get("tipo", "normale") == tipo:
            yield o


_RISORSE = ("vegetali", "ingranaggi", "conoscenza")


def _puo_pagare_costo(p, g, costo):
    gio = p.giocatori[g]
    mana = {}
    for k, n in costo.items():
        if k == "vita":
            if gio.vita < n:
                return False
        elif k in _RISORSE:
            if getattr(gio, k) < n:
                return False
        else:
            mana[k] = n
    return puo_pagare(p, g, mana) if mana else True


def solo_mana(costo):
    """La parte di un costo che si paga in mana, senza vita e risorse."""
    return {k: n for k, n in costo.items() if k != "vita" and k not in _RISORSE}


def puo_pagare_ora(p, g, costi, per):
    """Regola 6.3: davanti a un costo da pagare (uno solo, o più in alternativa) si può prima fare mana con le proprie
    abilità. Restituisce il primo costo pagabile, oppure None."""
    costi = [costi] if isinstance(costi, dict) else list(costi)
    if p.prima_di_pagare is not None and not any(_puo_pagare_costo(p, g, c) for c in costi):
        p.prima_di_pagare(p, g, costi, per)
    return next((c for c in costi if _puo_pagare_costo(p, g, c)), None)


def _paga_costo(p, g, costo, per=None):
    gio = p.giocatori[g]
    mana = {}
    for k, n in costo.items():
        if k == "vita":
            paga_vita(p, g, n)
        elif k in _RISORSE:
            setattr(gio, k, getattr(gio, k) - n)
        else:
            mana[k] = n
    if mana:
        paga(p, g, mana, per=per)


def _perdi_oggetto(p, o):
    """Un mantenimento non pagato: la carta va al cimitero (un Terreno viene distrutto)."""
    g = o.controllore
    if isinstance(o, CreaturaInCampo):
        manda_al_cimitero(p, o)
        return
    for i, ln in enumerate(p.giocatori[g].lane):
        if ln.terreno is o:
            campo.rimuovi_terreno(p, g, i)
            return
        if o in ln.strutture:
            campo._cade(p, o, distrutta=False)             # 7.19: va al cimitero, non è distrutta
            return
        for lista in (ln.trappole, ln.incantesimi):
            if o in lista:
                lista.remove(o)
                campo.al_cimitero(p, o)
                return
    if o in p.giocatori[g].reliquiario:
        p.giocatori[g].reliquiario.remove(o)
        campo.al_cimitero(p, o)


def costo_mantenimento(p, o):
    """Regola 7.19: quanto costa adesso il mantenimento di una carta; il cumulativo raddoppia (1, 2, 4...)."""
    m = o.dati["mantenimento"]
    moltiplicatore = 2 ** m.get("pagati", 0) if m.get("cumulativo") else 1
    return {k: n * moltiplicatore for k, n in (m["costo_fn"](p, o) if m.get("costo_fn") else m["costo"]).items()}


def _mantenimenti(p, g, tipo):
    """Regola 7.19: ogni turno del controllore, nella fase giusta; il cumulativo raddoppia (1, 2, 4...)."""
    if p.giocatore_di_turno != g:
        return
    for o in list(oggetti_con_mantenimento(p, g, tipo)):
        m = o.dati["mantenimento"]
        costo = costo_mantenimento(p, o)
        if not costo:                                      # un mantenimento che adesso non chiede niente
            continue
        opzioni = [costo] + [a for a in (f(p, g, o) for f in MANTENIMENTI_ALTERNATIVI) if a]
        scelto = puo_pagare_ora(p, g, opzioni, o)          # il costo normale per primo, poi quelli alternativi
        if scelto is not None and (p.sceglie_pagare is None or p.sceglie_pagare(p, g, o)):
            _paga_costo(p, g, scelto, o)
            m["pagati"] = m.get("pagati", 0) + 1
        else:
            _perdi_oggetto(p, o)
    campo.controlla_morti(p)


# ---- Abilità: Sigilla, Solace, Upgrade, Viaggiare (Risveglio è in abilita.py) ----

def _abilita_ok(p, g, cr, nome, regola):
    if not ha_keyword(cr, nome):
        raise AzioneIllegale(f"{regola}: {cr.carta.nome} non ha {nome}")
    if cr.controllore != g:
        raise AzioneIllegale(f"{regola}: {nome} si usa solo su una propria creatura")
    if "Imprigionata" in cr.stati:
        raise AzioneIllegale(f"7.12: {cr.carta.nome} è Imprigionata e non usa abilità attivate")
    if "Sospesa" in cr.stati:
        raise AzioneIllegale(f"7.35: {cr.carta.nome} è Sospesa e non usa abilità attivate")


def sigilla(p, g, carta, lane, sacrificio):
    """Regola 7.32: rievoca la creatura dal cimitero in quella lane pagando 2 mana Sangue e sacrificando una
    creatura che si controlla. Se gli inneschi del sacrificio tolgono la carta dal cimitero, non torna niente."""
    if carta not in p.giocatori[g].cimitero:
        raise AzioneIllegale(f"7.32: {carta.nome} non è nel tuo cimitero")
    if sacrificio.controllore != g or p.trova(sacrificio.uid) is not sacrificio:
        raise AzioneIllegale("7.32: si sacrifica una creatura che si controlla")
    costo = {"Sangue": 2}
    if not puo_pagare(p, g, costo):
        raise AzioneIllegale("7.32: servono 2 mana Sangue")
    campo.controlla_lane_creatura(p, g, carta, lane)
    paga(p, g, costo)
    sacrifica(p, sacrificio)
    if carta not in p.giocatori[g].cimitero:
        return None
    p.giocatori[g].cimitero.remove(carta)
    return campo.entra_creatura(p, g, carta, lane)


def solace(p, g, carta, effetto):
    """Regola 7.33: abilità attivata usata dal cimitero, come scritto sulla carta; passa dalla pila."""
    from .pila import annuncia
    if carta not in p.giocatori[g].cimitero:
        raise AzioneIllegale(f"7.33: {carta.nome} deve stare nel tuo cimitero per usare Solace")
    return annuncia(p, g, carta, abilita=True, effetto=effetto)


def upgrade(p, g, cr, nuova, ingranaggi, richiede=None):
    """Regola 7.38: pagando gli ingranaggi la creatura diventa la forma successiva e conserva lane, copertura,
    counter e danno. richiede(cr) è una condizione della carta (per esempio Ingegnere)."""
    if cr.controllore != g or nuova.tipo != "Creatura":
        raise AzioneIllegale("7.38: Upgrade vale per una propria creatura e dà un'altra creatura")
    if richiede is not None and not richiede(cr):
        raise AzioneIllegale(f"7.38: {cr.carta.nome} non soddisfa la condizione di Upgrade")
    if p.giocatori[g].ingranaggi < ingranaggi:
        raise AzioneIllegale(f"7.38: servono {ingranaggi} ingranaggi")
    p.giocatori[g].ingranaggi -= ingranaggi
    trasforma(p, cr, nuova)


def trasforma(p, cr, nuova):
    """Regola 7.38: la creatura diventa un'altra carta e conserva lane, copertura, counter e danno."""
    cr.carta = nuova
    cr.stati |= nuova.stati_stampati
    emetti(p, Evento("upgrade", {"creatura": cr}))


def viaggia(p, g, cr, lane):
    """Regola 7.39: una volta per turno la creatura si sposta in un'altra lane legale e si scopre, senza
    consumare lo spostamento del turno."""
    _abilita_ok(p, g, cr, "Viaggiare", "7.39")
    chiave = (p.turno, ("viaggiare", cr.uid))
    if chiave in p.usi_turno:
        raise AzioneIllegale("7.39: Viaggiare si usa una volta per turno")
    if lane == cr.lane or lane not in campo.lane_legali(p, g, cr.carta):
        raise AzioneIllegale(f"7.39: la lane {lane + 1} non è una lane legale diversa")
    p.usi_turno.add(chiave)
    campo.scopri_forzata(p, cr)
    if cr not in p.giocatori[g].lane[cr.lane].creature:      # uscendo dalla Struttura un innesco l'ha tolta o spostata
        return
    p.giocatori[g].lane[cr.lane].creature.remove(cr)
    p.giocatori[g].lane[lane].creature.append(cr)
    cr.lane = lane
    emetti(p, Evento("creatura_spostata", {"creatura": cr}))
