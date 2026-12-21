"""Sezione 7: keyword. Ogni funzione porta nella docstring la regola che applica."""
from ..eventi import FORNITORI, Evento, emetti
from ..stato import CreaturaInCampo
from . import campo
from .campo import attacco, vita_massima
from .preparazione import pesca

STATI_CHE_BLOCCANO_ABILITA = frozenset({"Imprigionata", "Sospesa"})   # 7.12, 7.35


def ha_keyword(cr, nome):
    """Una keyword stampata, acquisita o data da un'aura (cr.dati["keyword_aura"], aggiornato dalle carte)."""
    return (nome in cr.carta.keyword_stampate or nome in cr.keyword
            or nome in cr.dati.get("keyword_aura", ()))


def _togli_counter(cr, nome):
    cr.counter[nome] -= 1
    if cr.counter[nome] <= 0:
        del cr.counter[nome]


# ---- Danno, distruzione, cimitero ------------------------------------------

def infliggi_danno(p, fonte, cr, n, combattimento=False):
    """Regole 4.16, 7.5, 7.7, 7.17, 7.27, 7.31. Restituisce il danno inflitto (0 se prevenuto)."""
    if n <= 0:
        return 0
    if cr.counter.get("Scudo", 0) > 0:                     # 7.31: si previene tutto il danno
        _togli_counter(cr, "Scudo")
        emetti(p, Evento("scudo_consumato", {"creatura": cr}))
        return 0
    cr.danno += n
    emetti(p, Evento("danno_inflitto", {"fonte": fonte, "bersaglio": cr, "quantita": n}))
    if ha_keyword(cr, "Dolore"):                           # 7.5
        cr.attacco_perm -= 1
        pesca(p, cr.controllore)
    if isinstance(fonte, CreaturaInCampo):
        if ha_keyword(fonte, "Drenaggio"):                 # 7.7: per intero, senza sommarsi
            p.giocatori[fonte.controllore].vita += n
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
    """Regole 7.14, 7.21, 7.31: il sacrificio rimuove anche Indistruttibile e Scudo; vale solo Ossessione."""
    campo._muori(p, cr)


def manda_al_cimitero(p, cr):
    """Regole 7.14, 7.31: un effetto che manda al cimitero senza distruggere né danneggiare (Inciampare)."""
    campo._muori(p, cr)


def ossessione_ritorna(p, cr):
    """Regola 7.21: invece di andare al cimitero torna in campo scoperta, nella stessa lane, con attacco e
    vita massima dimezzati (per difetto, minimo 1), senza counter e con mal d'evocazione. Se è già 1/1 ci va."""
    if not ha_keyword(cr, "Ossessione"):
        return False
    a, v = attacco(cr), vita_massima(cr)
    if a <= 1 and v <= 1:
        return False
    campo.scopri_forzata(p, cr)
    cr.attacco_perm = max(1, a // 2) - cr.carta.attacco
    cr.vita_perm = max(1, v // 2) - cr.carta.vita
    cr.attacco_temp = cr.vita_temp = 0
    cr.danno = 0
    cr.counter = {}
    cr.keyword = set()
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
    for cr in list(p.creature(g)):
        if cr.counter.get("Sospensione"):
            _togli_counter(cr, "Sospensione")
            if "Sospensione" not in cr.counter:
                cr.stati.discard("Sospesa")
        if "Infetta" in cr.stati:
            infliggi_danno(p, None, cr, 1)
        if "Prione" in cr.stati:
            cr.attacco_perm -= 1
            infliggi_danno(p, None, cr, 1)
    campo.controlla_morti(p)


_PER_EVENTO = {"inizio_turno": _inizio_turno}


def _fornitore_turno(p, evento):
    f = _PER_EVENTO.get(evento.tipo)
    return [(evento.dati["giocatore"], f)] if f else []


if _fornitore_turno not in FORNITORI:
    FORNITORI.append(_fornitore_turno)
