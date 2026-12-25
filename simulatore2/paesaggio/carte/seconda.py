"""Le 115 carte della seconda edizione, le due forme e i token (copia privata, solo per le prove)."""
from ..dati import GENERICO
from ..eventi import DOPO_EVENTO, FORNITORI, Evento, emetti
from ..regole import abilita, campo, keyword, mana
from ..regole.campo import attacco, e_reliquia, vita_massima
from ..regole.keyword import ha_keyword, infliggi_danno
from ..regole.mana import (aggiungi_ingranaggi, aggiungi_mana, aggiungi_vegetali, espandi_conoscenza, guadagna_vita,
                           perdi_vita)
from ..regole.pila import VocePila, bersaglio_valido, fra_le_creature, rivela_trappola
from ..regole.preparazione import perde, pesca
from ..stato import CreaturaInCampo, StrutturaInCampo
from .nuove import UN_INGRANAGGIO, _pos_trappola
from .pool import _scarta
from .registro import Attivata, EffettiCarta, Modificatore, carta

RELIQUIE_DA_CIBO = ("Vino", "Focaccia", "Munizioni")
ESCREMENTO, MIRACOLO, CRISTALLO, VASO, RICORDO = "Escremento", "Miracolo", "Cristallo di mana", "Vaso della memoria", "Ricordo"
MAX_ESCREMENTI = 64            # limite tecnico: il raddoppio ripetuto non ha un tetto nelle regole
NON_TIPI = frozenset({"Token", "Leggendaria", "reliquia"})


# ---- aiuti ----------------------------------------------------------------------------------

def tipi(cr):
    """I tipi di una creatura in campo o di una carta."""
    via = getattr(cr, "dati", {}).get("tipi_tolti", ())
    return {t for t in getattr(cr, "carta", cr).sottotipi if t not in NON_TIPI and t not in via}


def _lane(p, o):
    """(giocatore, lane) di un oggetto in campo, oppure (None, None)."""
    n = getattr(o, "lane", None)
    if n is not None:
        return o.controllore, n
    for gio in p.giocatori:
        for i, ln in enumerate(gio.lane):
            if ln.terreno is o or o in ln.incantesimi or o in ln.trappole:
                return gio.idx, i
    return None, None


def _qui(p, o, cr):
    return (cr.controllore, cr.lane) == _lane(p, o)


def _token(p, g, nome, n=1):
    for _ in range(n):
        abilita.crea_token_oggetto(p, g, p.carte[nome])


def _creatura(p, g, nome, lane, n=1):
    for _ in range(n):
        campo.entra_creatura(p, g, p.carte[nome], lane, token=True)


def _quante(p, g, nome):
    return sum(o.carta.nome == nome for o in p.giocatori[g].reliquiario)


def _cibo(p, g):
    _token(p, g, abilita.scegli(p, g, "cibo", list(RELIQUIE_DA_CIBO)))


def _mio(o, ev):
    return ev.dati["giocatore"] == o.controllore


def _bersagli(p, g, mie=True, sue=True):
    v = VocePila(g, None, "abilita", [], None)
    return [c for h, si in ((1 - g, sue), (g, mie)) if si for c in p.creature(h) if bersaglio_valido(p, c, v)]


def _danno_a_una(p, g, n, fonte):
    altre = _bersagli(p, g)
    if altre:
        infliggi_danno(p, fonte, abilita.scegli(p, g, "danno_nemico", altre), n)
        campo.controlla_morti(p)


def distribuisci(p, g, n, opzioni, colpisci, tema="danno_sparso"):
    """n punti uno alla volta fra le opzioni; ognuna riceve poi il suo totale in una volta sola."""
    conto = {}
    for _ in range(n):
        ora = opzioni(conto)
        if not ora:
            break
        x = abilita.scegli(p, g, tema, ora)
        k = x if isinstance(x, tuple) else x.uid
        conto[k] = conto.get(k, 0) + 1
        p.effetti["gia_dati"] = dict(conto)
    p.effetti.pop("gia_dati", None)
    for k, quanti in conto.items():
        x = k if isinstance(k, tuple) else p.trova(k)
        if x is not None:
            colpisci(x, quanti)
    campo.controlla_morti(p)


def _pompa(cr, a=1, v=1):
    cr.attacco_temp += a
    cr.vita_temp += v


def _vuota(*nomi):
    for n in nomi:
        carta(n)(EffettiCarta)


_vuota("Gigante obeso brasiliano", "Polvere", "Capra depressa verde", "Incubo")


# ---- effetti che continuano fuori dalle carte in campo ---------------------------------------------

def _dopo(p, evento):
    t, d = evento.tipo, evento.dati
    if t in ("creatura_al_cimitero", "creatura_esiliata") and (t == "creatura_al_cimitero" or d.get("morta")):
        p.usi_turno.add((p.turno, ("morta", d["creatura"].controllore)))
        out = []
        for uid, h in d["creatura"].dati.get("villa", {}).items():
            out.append((h, lambda p, e, h=h: aggiungi_vegetali(p, h, max(0, vita_massima(e.dati["creatura"])))))
        return out
    if t == "fine_turno":
        return [(d["giocatore"], _fine_turno)] if p.effetti.get("lettere") or p.effetti.get("fuga") or p.effetti.get("nascere") \
            or p.effetti.get("collasso") else []
    if t == "carta_pescata" and d["carta"].nome == "Mimic di ferro" and p.effetti.get("mimic", {}).get(d["giocatore"]):
        return [(d["giocatore"], _mimic_morde)]
    if t == "voce_risolta" and d["eseguita"] and d["voce"].tipo == "creatura" and p.effetti.get("nascere", {}).get(d["voce"].g):
        return [(d["voce"].g, _nasce)]
    return []


def _nasce(p, ev):
    g = ev.dati["voce"].g
    nate = [c for c in p.creature(g) if c.carta is ev.dati["voce"].carta]
    if nate:
        cr = max(nate, key=lambda c: c.uid)
        for _ in range(p.effetti["nascere"].pop(g)):
            cr.keyword.add("Salute")
            cr.attacco_perm += 1


def _mimic_morde(p, ev):
    g = ev.dati["giocatore"]
    p.effetti["mimic"][g] -= 1
    perdi_vita(p, g, 1)


def _fine_turno(p, ev):
    g = ev.dati["giocatore"]
    for x in list(p.effetti.get("lettere", ())):
        p.effetti["lettere"].remove(x)
        h, uid = x
        cr = p.trova(uid)
        if cr is not None:
            campo.nel_mazzo(p, cr)
        gio, lettera = p.giocatori[h], p.carte["Lettera di guerra"]
        if lettera in gio.cimitero:
            gio.cimitero.remove(lettera)
            gio.mazzo.append(lettera)
            p.rng.shuffle(gio.mazzo)
    fuga = p.effetti.get("fuga", {})
    if g in fuga and p.turno > fuga[g]:
        del fuga[g]
        p.effetti.setdefault("radiazioni", set()).add(g)
    if p.effetti.pop("collasso", None):
        gio, permessi = p.giocatori[g], p.effetti.get("gratis_da_esilio", {}).get(g, [])
        for x in [x for x in permessi if len(x) > 2]:
            permessi.remove(x)
            if x[0] in gio.cimitero:
                gio.cimitero.remove(x[0])
                gio.esilio.append(x[0])


FORNITORI.append(_dopo)


# ---- creature -------------------------------------------------------------------------------

@carta("Omino soldato")
def _():
    def attacca(p, cr, ev):
        if ev.dati["attaccante"] is not cr:
            return
        altri = [c for c in (p.trova(u) for u, _ in p.attacchi_in_corso) if c is not None and c is not cr and "Omino" in tipi(c)]
        if altri:
            abilita.scegli(p, cr.controllore, "omino", altri).attacco_temp += 1
    return EffettiCarta(inneschi={"attacco_dichiarato": attacca})


@carta("Robot servitore")
def _():
    return EffettiCarta(muore=lambda p, cr: _cibo(p, cr.controllore))


@carta("Assassino d’ombra")
def _():
    return EffettiCarta(muore=lambda p, cr: _scarta(p, cr.controllore))


@carta("Ghast cannibale")
def _():
    def mangia(p, cr, ev):
        if ev.dati["creatura"] is not cr and ev.dati["creatura"].dati.get("colpita_da") == cr.uid:
            cr.vita_perm += 1
    return EffettiCarta(inneschi={"creatura_al_cimitero": mangia})


def _danno_a_giocatore(effetto):
    def scatta(p, cr, ev):
        if ev.dati["fonte"] is cr:
            effetto(p, cr, ev.dati["giocatore"])
    return {"danno_diretto": scatta}


@carta("Ghast oscuro")
def _():
    return EffettiCarta(inneschi=_danno_a_giocatore(lambda p, cr, g: _scarta(p, g)))


@carta("Ghast benedetto")
def _():
    return EffettiCarta(muore=lambda p, cr: _token(p, cr.controllore, MIRACOLO))


@carta("Biblioghast")
def _():
    return EffettiCarta(muore=lambda p, cr: _token(p, cr.controllore, "Bibbia"))


@carta("Padre Ghast")
def _():
    return EffettiCarta(muore=lambda p, cr: _creatura(p, cr.controllore, "Minighast", cr.lane, 2))


@carta("Mimoghast")
def _():
    return EffettiCarta(muore=lambda p, cr: keyword.macina(p, cr.controllore, len(p.giocatori[cr.controllore].mano)))


MORATH = "Morath, signore dell’incubo"


@carta(MORATH)
def _():
    def fantasmi(p, o, cr):
        if cr.controllore == o.controllore and "Fantasma" in tipi(cr):
            return {"vita": 1, "keyword": {"Trascendenza"}}

    def piu(p, o, ev):
        if _mio(o, ev):
            ev.dati["mana"]["Mente"] = ev.dati["mana"].get("Mente", 0) + 1
    return EffettiCarta(continui=[Modificatore(fantasmi)], inneschi={"produzione_terreno": piu})


@carta("Duchesse de Caca")
def _():
    return EffettiCarta(entra=lambda p, cr: _token(p, cr.controllore, ESCREMENTO,
                                                   sum("Guerriero" in tipi(c) for c in p.creature(cr.controllore))))


@carta("Balan Flamenco")
def _():
    def studiato(p, o, cr):
        if cr is o and "Studiata" in o.stati:
            return {"attacco": 2 if o.dati.get("arti_oscure") else 1, "vita": 2}

    def lascia(p, cr):
        g = cr.controllore
        keyword.ostruisci(p, g, 1 - g, lambda mano: abilita.scegli(p, g, "ostruisci", mano))
    return EffettiCarta(continui=[Modificatore(studiato)], lascia=lascia)


@carta("Servitore di Golash")
def _():
    def entra(p, cr):
        for c in campo.creature_scoperte(p, cr.controllore):
            if c is not cr and "Umano" in tipi(c):
                c.dati.setdefault("keyword_turno", set()).add("Indistruttibile")
    return EffettiCarta(entra=entra)


def _danneggia(effetto):
    def scatta(p, cr, ev):
        if ev.dati["fonte"] is cr:
            effetto(p, cr, ev.dati["bersaglio"])
    return {"danno_inflitto": scatta}


@carta("Deuterohiggins")
def _():
    return EffettiCarta(inneschi=_danneggia(lambda p, cr, b: b.stati.add("Prione") if "Umano" in tipi(b) else None))


CAPRA = "Suonatore con capra verde"
PSICO = "Psicocaccia nucleotemporale"


@carta(CAPRA)
def _():
    return EffettiCarta()                                 # Sinfonia è una keyword; l'esilio lo fa _invece_del_cimitero


@carta(PSICO)
def _():
    return EffettiCarta()                                 # vedi _invece_del_cimitero


def _invece_del_cimitero(p, cr):
    if not cr.dati.get("senza_effetti") and cr.coperta_da is None:
        g = cr.controllore
        if cr.carta.nome == CAPRA:
            campo.esilia(p, cr)
            _creatura(p, g, "Capra depressa verde", cr.lane)
            return True
        if cr.carta.nome == PSICO and vita_massima(cr) > 0:
            costo = {"ingranaggi": 3}
            if keyword.puo_pagare_ora(p, g, costo, cr) is not None and (p.sceglie_pagare is None or p.sceglie_pagare(p, g, cr)):
                keyword._paga_costo(p, g, costo, cr)
                cr.danno = min(cr.danno, vita_massima(cr) - 1)
                return True
    t = p.giocatori[cr.controllore].lane[cr.lane].terreno
    if t is not None and t.carta.nome == "Campagna spoglia":
        campo.esilia(p, cr)
        return True
    return False


campo.SOSTITUZIONI_CIMITERO.append(_invece_del_cimitero)
campo.SOSTITUZIONI_CHE_CHIEDONO.append(lambda p, cr: cr.carta.nome == PSICO)


@carta("Donnine succinte")
def _():
    return EffettiCarta(continui=[Modificatore(
        lambda p, o, cr: {"keyword": {"Ossessione"}} if "Guerriero" in tipi(cr) and _qui(p, o, cr) else None)])


@carta("Generale V.")
def _():
    return EffettiCarta(continui=[Modificatore(
        lambda p, o, cr: {"keyword": {"Educazione"}} if cr.controllore != o.controllore and cr.lane == o.lane else None)])


@carta("Campagnola volgare")
def _():
    return EffettiCarta(continui=[Modificatore(lambda p, o, cr: {"togli": {"Educazione"}} if _qui(p, o, cr) else None)])


@carta("Arciduca Dros")
def _():
    def lascia(p, cr):
        _token(p, cr.controllore, "Vino")
        keyword.macina(p, cr.controllore, 1)
    return EffettiCarta(lascia=lascia)


@carta("Agricoltore sanguinario")
def _():
    def paga(p, cr, _g):
        g = cr.controllore
        if p.giocatori[g].vita > 2 and p.giocatori[g].vegetali < p.capacita(g, "vegetali") \
                and abilita.scegli(p, g, "vita_per_vegetale", [False, True]):
            mana.paga_vita(p, g, 2)
            aggiungi_vegetali(p, g, 1)
    return EffettiCarta(inneschi=_danno_a_giocatore(paga))


@carta("Comandante Du Bois")
def _():
    def via(p, o, ev):
        if "Guerriero" in tipi(ev.dati["creatura"]) and ev.dati["creatura"] is not o:
            _token(p, o.controllore, MIRACOLO)
    return EffettiCarta(continui=[Modificatore(lambda p, o, cr: {"vita": 1} if "Guerriero" in tipi(cr) and _qui(p, o, cr) else None)],
                        inneschi={"lascia_campo": via}, lascia=lambda p, cr: _token(p, cr.controllore, MIRACOLO))


@carta("Stoner")
def _():
    def costo(p, g, o, scelte, esegui):
        if esegui:
            infliggi_danno(p, None, o, 1)
        return True

    def effetto(p, o, voce, scelte):
        for c in voce.validi:
            keyword.pacifizza(p, c)
    return EffettiCarta(attivate=[Attivata("canna", effetto, costo={"ingranaggi": 1}, costo_extra=costo, una_volta_per_turno=True,
                                           bersagli_possibili=fra_le_creature())])


@carta("Dragorosa mangiaorsi")
def _():
    def muore(p, cr):
        keyword.ottieni_rinvigorisci(p, cr.controllore)
        perdi_vita(p, cr.controllore, 2)
    return EffettiCarta(muore=muore)


@carta("Bloodhunter Model 028")
def _():
    return EffettiCarta(mantenimento=UN_INGRANAGGIO)


@carta("Prezius Malhorn")
def _():
    def attacca(p, cr, ev):
        if ev.dati["attaccante"] is cr:
            keyword.macina(p, 1 - cr.controllore, p.giocatori[cr.controllore].conoscenza)

    def espandi(p, cr):
        espandi_conoscenza(p, cr.controllore)
    return EffettiCarta(entra=espandi, lascia=espandi, inneschi={"attacco_dichiarato": attacca})


@carta("Golash pontefice rovinato")
def _():
    def costo(p, g, o, scelte, esegui):
        if scelte is None or scelte.controllore != g or p.trova(scelte.uid) is not scelte:
            return False
        if esegui:
            keyword.sacrifica(p, scelte)
        return True

    def effetto(p, o, voce, scelte):
        o.dati.setdefault("keyword_turno", set()).add("Indistruttibile")

    def muore(p, cr):
        gio = p.giocatori[cr.proprietario]
        if cr.carta in gio.cimitero:
            gio.cimitero.remove(cr.carta)
            gio.esilio.append(cr.carta)
        _token(p, cr.controllore, MIRACOLO, 3)
    return EffettiCarta(muore=muore, attivate=[Attivata(
        "sacrificio", effetto, costo_extra=costo, scelte_possibili=lambda p, g, o: [("uid", c.uid) for c in p.creature(g)])])


@carta("Paggio di Lucernia")
def _():
    return EffettiCarta(continui=[Modificatore(
        lambda p, o, cr: {"keyword": {"Trascendenza", "Salute"}}
        if cr is o and keyword.stadio_fede(p, o.controllore, o.lane) == "Devoto" else None, solo_scoperte=False)], continui_da_coperta=True)       # Salute cura solo una creatura coperta (7.30)


@carta("Studioso suicida")
def _():
    def effetto(p, o, voce, scelte):
        pesca(p, o.controllore)
        espandi_conoscenza(p, o.controllore)
    return EffettiCarta(attivate=[Attivata("suicidio", effetto, sacrifica=True, condizione=lambda p, o: "Studiata" in o.stati)])


@carta("Marciatore infallibile")
def _():
    return EffettiCarta(muore=lambda p, cr: perdi_vita(p, cr.controllore, 3))


@carta("Addetto ai disastri")
def _():
    def magia(p, o, ev):
        if _mio(o, ev) and ev.dati["carta"].tipo == "Magia reliquia":
            _danno_a_una(p, o.controllore, 1, o)
    return EffettiCarta(inneschi={"magia_giocata": magia})


@carta("Mangialetame")
def _():
    def costo(p, g, o, scelte, esegui):
        x = next((r for r in p.giocatori[g].reliquiario if r.carta.nome == ESCREMENTO), None)
        if x is not None and esegui:
            abilita.sacrifica_oggetto(p, x)
        return x is not None
    return EffettiCarta(attivate=[Attivata("mangia", lambda p, o, voce, scelte: _pompa(o), costo_extra=costo,
                                           condizione=lambda p, o: _quante(p, o.controllore, ESCREMENTO) > 0)])


@carta("Scrofa gigante")
def _():
    def muore(p, cr):
        _token(p, cr.controllore, ESCREMENTO, 3)
        _creatura(p, cr.controllore, "Maiale", cr.lane)
    return EffettiCarta(keyword=frozenset({"Solo difendere"}), muore=muore)


@carta("Povdonte di Turro")
def _():
    return EffettiCarta(entra=lambda p, cr: cr.counter.update(Scudo=cr.counter.get("Scudo", 0) + 1))


@carta("Omino di merda")
def _():
    return EffettiCarta(inneschi=_danneggia(lambda p, cr, b: keyword.infetta(p, b)))


@carta("Unicorno fucilato")
def _():
    def muore(p, cr):
        gio = p.giocatori[cr.controllore]
        aggiungi_vegetali(p, gio.idx, len(gio.mano))
        if sum(e_reliquia(o.carta) for o in gio.reliquiario) > 3:
            keyword.ottieni_rinvigorisci(p, gio.idx)
    return EffettiCarta(muore=muore)


@carta("Mangrew Alexander")
def _():
    def scambia(p, cr, _g):
        a, v = attacco(cr), vita_massima(cr) - cr.danno
        cr.attacco_perm += v - a
        cr.vita_perm += a - v
        campo.controlla_morti(p)
    return EffettiCarta(inneschi=_danno_a_giocatore(scambia))


@carta("Bobblino")
def _():
    return EffettiCarta(attivate=[Attivata("vegetali", lambda p, o, voce, s: aggiungi_vegetali(p, o.controllore, 2), sacrifica=True)])


# ---- Strutture ------------------------------------------------------------------------------

def _copre(p, s):
    return any(c.controllore == s.controllore for c in s.coperte)


def _quando_copre(effetto):
    def scatta(p, s, ev):
        if ev.dati["struttura"] is s:
            effetto(p, s, ev.dati["creatura"])
    return {"creatura_coperta": scatta}


def _premi(premi, **altro):
    """premi: {turni: effetto(p, creatura)}; ognuno si prende una volta sola."""
    def turno(p, s, ev):
        cr = ev.dati["creatura"]
        if ev.dati["struttura"] is not s:
            return
        presi = cr.dati.setdefault("premi", [])
        for n in sorted(premi):
            if ev.dati["turni"] >= n and (s.uid, n) not in presi:
                presi.append((s.uid, n))
                premi[n](p, cr)
    return EffettiCarta(inneschi={"turno_coperta": turno}, fuori_pila=("turno_coperta",), **altro)


def _impara(*nomi, attacco_=0, vita=0):
    def dai(p, cr):
        cr.keyword.update(nomi)
        cr.attacco_perm += attacco_
        cr.vita_perm += vita
    return dai


def _manca(valori):
    """Quanto valgono i premi non ancora presi."""
    return lambda p, s, cr: sum(v for n, v in valori.items() if (s.uid, n) not in cr.dati.get("premi", ()))


@carta("Accademia di guerra")
def _():
    return _premi({1: _impara("Rinforzo"), 2: _impara("Stratega")}, promessa=_manca({1: .3, 2: .7}))


@carta("Campo militare")
def _():
    def scudo(p, s, cr):
        if not ha_keyword(cr, "Corrotta"):
            cr.counter["Scudo"] = cr.counter.get("Scudo", 0) + 1
    return EffettiCarta(inneschi=_quando_copre(scudo))


@carta("Torre di Morath")
def _():
    return _premi({1: _impara(attacco_=1), 2: _impara("Letale", vita=2), 3: _impara("Indistruttibile", "Follia")},
                  entra=lambda p, s: s.dati.update(studia="arti oscure"), promessa=_manca({1: .8, 2: 2.5, 3: 1.0}))


@carta("Corte di Belisar")
def _():
    return _premi({1: _impara("Presagio")}, entra=lambda p, s: s.dati.update(studia="arti oscure", turni_studio=1), promessa=_manca({1: .9}))


@carta("PTSD house")
def _():
    def psicologia(p, cr):
        cr.attacco_perm += 3
        cr.keyword.add("Solo difendere")
        if cr.dati.get("ferita"):
            cr.keyword.add("Trascendenza")
    return _premi({2: psicologia}, entra=lambda p, s: s.dati.update(studia="psicologia"), promessa=_manca({2: 1.5}))


@carta("Osservatorio")
def _():
    def mostra(p, s, voce, scelte):
        emetti(p, Evento("mano_guardata", {"giocatore": s.controllore, "bersaglio": 1 - s.controllore}))
    return EffettiCarta(promessa=lambda p, s, cr: .8, attivate=[
        Attivata("osserva", lambda p, s, voce, sc: abilita.osserva(p, s.controllore, 2), costo={GENERICO: 1}, condizione=_copre),
        Attivata("rivela", mostra, costo={GENERICO: 2}, condizione=_copre, una_volta_per_turno=True)])


@carta("Bunker")
def _():
    return EffettiCarta(inneschi=_quando_copre(lambda p, s, cr: cr.keyword.add("Sopravvivenza")))


@carta("Trincea")
def _():
    def entra(p, s):
        s.capienza = 2
        s.dati["difendono_coperte"] = True
    return EffettiCarta(entra=entra, promessa=lambda p, s, cr: .7)


def _spara(danno, giocatori):
    def effetto(p, s, voce, scelte):
        for b in voce.validi:
            if isinstance(b, CreaturaInCampo):
                infliggi_danno(p, s, b, danno)
            elif isinstance(b, StrutturaInCampo):
                campo.colpisci_struttura(p, b, s)
            else:
                perdi_vita(p, b.idx, danno)
        campo.controlla_morti(p)

    def bersagli(p, g, s):
        return fra_le_creature(giocatori=giocatori)(p, g) + ([(x.uid,) for h in (1 - g, g) for x in p.strutture(h)] if giocatori else [])
    return Attivata("spara", effetto, una_volta_per_turno=True, condizione=_copre, bersagli_possibili=bersagli)


def _migliora(nuova, costo):
    def effetto(p, s, voce, scelte):
        s.carta = p.carte[nuova]                          # 7.38: conserva lane, creature coperte e colpi subiti
        emetti(p, Evento("upgrade", {"struttura_nuova": s}))
    return Attivata("upgrade", effetto, costo={"ingranaggi": costo})


@carta("Cannone")
def _():
    return EffettiCarta(attivate=[_spara(1, True), _migliora("Mortaio", 3)], promessa=lambda p, s, cr: 2.2)


@carta("Mortaio")
def _():
    return EffettiCarta(attivate=[_spara(3, False), _migliora("Testata biologica", 6)], promessa=lambda p, s, cr: 4.0)


@carta("Testata biologica")
def _():
    return EffettiCarta(attivate=[_spara(5, False)], promessa=lambda p, s, cr: 5.5,
                        muore=lambda p, s: keyword.inizia_nuclearizzazione(p) if s.dati.get("distrutta") else None)


def _reliquie_vere(p, g):
    return [o for o in p.giocatori[g].reliquiario if o.carta.tipo == "Magia reliquia" and not o.dati.get("token")]


@carta("Cavauomini")
def _():
    def costo(p, g, s, scelte, esegui):
        if scelte not in _reliquie_vere(p, g):
            return False
        if esegui:
            abilita.sacrifica_oggetto(p, scelte)
        return True

    def effetto(p, s, voce, scelte):
        if p.trova(s.uid) is not s or s.coperte:
            return
        for cr in voce.validi:
            cr.dati["cavato"] = p.turno
            s.coperte.append(cr)
            cr.coperta_da = s.uid
            cr.keyword.add("Follia")
            if "Umano" in tipi(cr):
                cr.dati["senza_effetti"], cr.dati["tipi_tolti"] = True, {"Umano"}
                cr.dati.pop("mantenimento", None)

    def torna(p, s, ev):
        for cr in list(s.coperte):
            if cr.controllore != s.controllore and cr.dati.get("cavato", p.turno) < p.turno:
                campo.scopri_forzata(p, cr)
    return EffettiCarta(inneschi={"inizio_turno": torna}, fuori_pila=("inizio_turno",), attivate=[Attivata(
        "cava", effetto, costo_extra=costo, condizione=lambda p, s: not s.coperte,
        scelte_possibili=lambda p, g, s: [("uid", o.uid) for o in _reliquie_vere(p, g)],
        bersagli_possibili=lambda p, g, s: fra_le_creature(mie=False, se=lambda p, g, c: not c.carta.leggendaria)(p, g))])


@carta("Trivella emergenza")
def _():
    def turno(p, s, ev):
        if _mio(s, ev):
            if _copre(p, s):
                abilita.crea_cristalli(p, s.controllore, 1)
            else:
                aggiungi_mana(p, s.controllore, {GENERICO: 1})
    return EffettiCarta(inneschi={"produzioni": turno}, fuori_pila=("produzioni",), promessa=lambda p, s, cr: .7)


@carta("Villa diroccata")
def _():
    def dentro(p, s, cr):
        g = s.controllore
        keyword.ostruisci(p, g, 1 - g, lambda mano: abilita.scegli(p, g, "ostruisci", mano))
        cr.dati.setdefault("villa", {})[s.uid] = g
    return EffettiCarta(inneschi=_quando_copre(dentro))


@carta("Mattatoio")
def _():
    def puo(p, s):
        return any(not {"Umano", "Congegno"} & tipi(c) for c in s.coperte)

    def effetto(p, s, voce, scelte):
        cr = next(c for c in s.coperte if not {"Umano", "Congegno"} & tipi(c))
        costo = dict(cr.carta.costo)
        keyword.sacrifica(p, cr)
        aggiungi_mana(p, s.controllore, costo)
    return EffettiCarta(inneschi=_quando_copre(lambda p, s, cr: cr.keyword.add("Resiliente")),
                        attivate=[Attivata("macella", effetto, condizione=puo, di_mana=True, rapida=True)])


@carta("Trattoria")
def _():
    def turno(p, s, ev):
        if _mio(s, ev) and _copre(p, s):
            _token(p, s.controllore, abilita.scegli(p, s.controllore, "cibo", ["Vino", "Focaccia"]))
    return EffettiCarta(inneschi={"inizio_turno": turno}, promessa=lambda p, s, cr: 1.3)


# ---- Terreni --------------------------------------------------------------------------------

def _aura(se, solo_scoperte=True, **cosa):
    return Modificatore(lambda p, t, cr: cosa if _qui(p, t, cr) and se(cr) else None, solo_scoperte=solo_scoperte)


@carta("Landa dell’incubo")
def _():
    return EffettiCarta(continui=[_aura(lambda c: "ghast" in c.carta.nome.lower(), keyword={"Primo colpo"})])


@carta("Landa dei misteri")
def _():
    return EffettiCarta(continui=[_aura(lambda c: bool({"Guerriero", "Mago"} & tipi(c)), vita=1)])


@carta("Landa delle atrocità")
def _():
    return EffettiCarta(continui=[_aura(lambda c: bool({"Guerriero", "Congegno"} & tipi(c)), False,
                                        keyword={"Insonnia", "Trascendenza"})])


def _muore_qui(effetto, token=True):
    def scatta(p, t, ev):
        cr = ev.dati["creatura"]
        if _qui(p, t, cr) and (token or not cr.token):
            effetto(p, t, cr)
    return {"morte": scatta}


@carta("Landa del progresso")
def _():
    return EffettiCarta(inneschi=_muore_qui(lambda p, t, cr: _token(p, t.controllore, "Contenitore di vegechiodi")))


@carta("Landa degli angeli")
def _():
    def entra(p, t, ev):
        cr, g = ev.dati["creatura"], t.controllore
        if _qui(p, t, cr) and abilita.scegli(p, g, "angeli", [False, True] if vita_massima(cr) - cr.danno < 2 else [True, False]):
            if infliggi_danno(p, t, cr, 1):
                aggiungi_ingranaggi(p, g, 1)
                guadagna_vita(p, g, 1, t)
            campo.controlla_morti(p)
    return EffettiCarta(inneschi={"creatura_entrata": entra})


@carta("Landa delle aberrazioni")
def _():
    def effetto(p, t, voce, scelte):
        for cr in campo.creature_scoperte(p, t.controllore):
            if _qui(p, t, cr):
                _pompa(cr)
    return EffettiCarta(attivate=[Attivata("aberra", effetto, costo={"vegetali": 1, "vita": 1})])


STUDIO = "Landa dello studio"


@carta(STUDIO)
def _():
    def cade(p, t, ev):
        if ev.dati["distrutta"] and _qui(p, t, ev.dati["struttura"]):
            aggiungi_vegetali(p, t.controllore, 2)
    return EffettiCarta(inneschi={"struttura_caduta": cade})


def _su(p, s, nome):
    t = p.giocatori[s.controllore].lane[s.lane].terreno
    return t is not None and t.carta.nome == nome


campo.MODIFICHE_COLPI.append(lambda p, s: int(_su(p, s, STUDIO)))


@carta("Landa dei verdetti")
def _():
    def effetto(p, t, voce, scelte):
        for cr in voce.validi:
            campo.cura_creatura(p, cr)
    return EffettiCarta(attivate=[Attivata("cura", effetto, costo={"vita": 1}, una_volta_per_turno=True,
                                           bersagli_possibili=fra_le_creature(se=lambda p, g, c: c.danno > 0))])


COSTRUZIONI = "Landa delle costruzioni"


@carta(COSTRUZIONI)
def _():
    return EffettiCarta()                                 # vedi _un_ingranaggio_in_piu


def _un_ingranaggio_in_piu(p, g, n):
    if not any(ln.terreno is not None and ln.terreno.carta.nome == COSTRUZIONI for ln in p.giocatori[g].lane):
        return 0
    fonti = p.effetti.get("fonti")
    if not fonti:
        return 0
    uid, h, lane = fonti[-1]
    if lane is None:
        o = p.trova(uid)
        h, lane = _lane(p, o) if o is not None else (None, None)
    t = p.giocatori[g].lane[lane].terreno if h == g and lane is not None else None
    return n if t is not None and t.carta.nome == COSTRUZIONI else 0


mana.INGRANAGGI_EXTRA.append(_un_ingranaggio_in_piu)


@carta("Landa della felicità")
def _():
    def vita(p, t, ev):
        if _mio(t, ev) and any(_qui(p, t, c) and (c.counter or c.dati.get("counter_piu")) for c in p.creature(t.controllore)):
            guadagna_vita(p, t.controllore, 1, t)
    return EffettiCarta(inneschi={"vegetali_ottenuti": vita})


@carta("Lande di Morath")
def _():
    def ossessione(p, t, cr):
        if "Sangue" in cr.carta.identita and any(c.carta.nome == MORATH and _qui(p, t, c) for c in p.creature(t.controllore)):
            return {"keyword": {"Ossessione"}}
    return EffettiCarta(inneschi=_muore_qui(lambda p, t, cr: _creatura(p, t.controllore, "Incubo", cr.lane), token=False),
                        continui=[_aura(lambda c: True, False, keyword={"Insonnia"}), Modificatore(ossessione)])


@carta("Lande di Golash")
def _():
    def benedetta(p, t, cr):
        if _qui(p, t, cr) and keyword.stadio_fede(p, cr.controllore, cr.lane) == "Devoto":
            return {"keyword": {"Benedetta"}}
    return EffettiCarta(continui=[Modificatore(benedetta)])


@carta("Cromoutopia")
def _():
    def produce(p, t, ev):
        if ev.dati["terreno"] is t:
            t.dati["prodotto"] = dict(ev.dati["mana"])

    def brucia(p, t, ev):
        if _mio(t, ev):
            pool, suo = p.giocatori[t.controllore].mana, t.dati.pop("prodotto", {})
            perdi_vita(p, t.controllore, sum(min(pool.get(k, 0), n) for k, n in suo.items()))

    def tolto(p, t, distrutto):
        if distrutto:
            perde(p, t.controllore, "1.2: Cromoutopia è stata distrutta")

    def promessa(p, t, _):                                 # il mana non speso brucerà a fine turno avversario
        pool, suo = p.giocatori[t.controllore].mana, t.dati.get("prodotto", {})
        return -1.5 - .7 * sum(min(pool.get(k, 0), n) for k, n in suo.items())
    return EffettiCarta(promessa=promessa, inneschi={"produzione_terreno": produce, "prima_di_bruciare": brucia}, tolto=tolto,
                        fuori_pila=("produzione_terreno", "prima_di_bruciare"))


@carta("Librerie bagnate")
def _():
    return EffettiCarta(continui=[_aura(lambda c: bool({"Umano", "Mago"} & tipi(c)), keyword={"Trascendenza"})])


GIARDINI = "Giardini del filosofo"


@carta(GIARDINI)
def _():
    return EffettiCarta()


keyword.STUDI_PIU_BREVI.append(lambda p, s: int(_su(p, s, GIARDINI)))


@carta("Ponte di Miravia")
def _():
    return EffettiCarta(tolto=lambda p, t, distrutto: pesca(p, t.controllore, 3))


@carta("Cimitero sacro di Rea")
def _():
    def cresce(p, t, cr):
        t.dati["extra"] = t.dati.get("extra", 0) + 1

    def piu(p, t, ev):
        if ev.dati["terreno"] is t and t.dati.get("extra"):
            ev.dati["mana"][GENERICO] = ev.dati["mana"].get(GENERICO, 0) + t.dati["extra"]
    return EffettiCarta(inneschi={**_muore_qui(cresce, token=False), "produzione_terreno": piu}, fuori_pila=("produzione_terreno",))


@carta("Campi bruciati")
def _():
    def reliquia(p, t, ev):
        if _mio(t, ev):
            aggiungi_vegetali(p, t.controllore, 1)
    return EffettiCarta(inneschi={**_muore_qui(lambda p, t, cr: aggiungi_mana(p, t.controllore, {"Botanico": 1})),
                                  "reliquia_al_cimitero": reliquia})


@carta("Campagna spoglia")
def _():
    return EffettiCarta()                                 # vedi _invece_del_cimitero


@carta("Uliveto")
def _():
    def gioca(p, t, ev):
        if not _mio(t, ev) and ev.dati["carta"].tipo == "Magia reliquia":
            aggiungi_vegetali(p, t.controllore, 1)

    def usa(p, t, ev):
        if not _mio(t, ev) and e_reliquia(ev.dati["fonte"]):
            aggiungi_vegetali(p, t.controllore, 1)
    return EffettiCarta(inneschi={"magia_giocata": gioca, "abilita_attivata": usa})


@carta("Landa devastata")
def _():
    return EffettiCarta(continui=[_aura(lambda c: True, attacco=3, keyword={"Cieca"})])


@carta("Distretto di fabbriche")
def _():
    def vita(p, t, ev):
        if not _mio(t, ev):
            aggiungi_ingranaggi(p, t.controllore, 1)
    return EffettiCarta(inneschi={"vita_guadagnata": vita})


# ---- Magie normali ---------------------------------------------------------------------------

@carta("Collasso")
def _():
    def costo(p, g, c, x, voce):
        if not isinstance(x, int) or not 0 < x <= p.giocatori[g].vita:
            return False
        if voce is not None:
            mana.paga_vita(p, g, x)
            voce.dati["x"] = x
        return True

    def effetto(p, voce):
        g, gio = voce.g, p.giocatori[voce.g]
        carte = [gio.mazzo.pop() for _ in range(min(voce.dati.get("x", 0), len(gio.mazzo)))]
        gio.cimitero += carte
        emetti(p, Evento("macinato", {"giocatore": g, "quantita": len(carte)}))
        for c in carte:
            if c in gio.cimitero:                         # si giocano da qui; chi resta è esiliato a fine turno
                p.effetti.setdefault("gratis_da_esilio", {}).setdefault(g, []).append((c, p.turno, {"Mente": 1}))
        p.effetti["collasso"] = True
    return EffettiCarta(effetto=effetto, costo_aggiuntivo=costo, extra_possibili=lambda p, g, c: [
        x for x in range(1, min(p.giocatori[g].vita - 1, len(p.giocatori[g].mazzo)) + 1)])


@carta("Ser polvo")
def _():
    def effetto(p, voce):
        for o in voce.validi:
            g = o.controllore
            if isinstance(o, CreaturaInCampo):
                campo.scopri_forzata(p, o)
                p.giocatori[g].lane[o.lane].creature.remove(o)
            elif isinstance(o, StrutturaInCampo):
                p.giocatori[g].lane[o.lane].strutture.remove(o)
                for cr in list(o.coperte):
                    cr.coperta_da = None
                o.coperte = []
            else:
                for lista in (x for gio in p.giocatori for x in (             # un Incantesimo sta anche nelle lane dell'altro
                        gio.reliquiario, *(y for ln in gio.lane for y in (ln.trappole, ln.incantesimi)))):
                    if o in lista:
                        lista.remove(o)
            if not (getattr(o, "token", False) or o.dati.get("token")):
                p.giocatori[o.proprietario].esilio.append(o.carta)
            _token(p, g, "Polvere")

    def bersagli(p, g, extra):
        return fra_le_creature()(p, g) + [(o.uid,) for gio in (p.giocatori[1 - g], p.giocatori[g]) for o in (
            *(x for ln in gio.lane for x in (*ln.strutture, *ln.trappole, *ln.incantesimi)), *gio.reliquiario)]
    return EffettiCarta(effetto=effetto, bersagli_possibili=bersagli)


@carta("Spegnere la notte")
def _():
    def effetto(p, voce):
        for cr in campo.creature_scoperte(p):
            cr.keyword.add("Cieca")
    return EffettiCarta(effetto=effetto)


@carta("Nascere sani e forti")
def _():
    def effetto(p, voce):
        n = p.effetti.setdefault("nascere", {})
        n[voce.g] = n.get(voce.g, 0) + 1
    return EffettiCarta(effetto=effetto)


@carta("Espatriare")
def _():
    def effetto(p, voce):
        for g in (1 - voce.g, voce.g):
            sue = list(p.creature(g))
            if sue:
                keyword.sospendi(p, abilita.scegli(p, g, "sospende_la_sua", sue), 2)
    return EffettiCarta(effetto=effetto)


@carta("Ne quid nimis")
def _():
    def effetto(p, voce):
        def pari(conta, togli):
            a, b = conta(0), conta(1)
            g = 0 if a > b else 1
            for _ in range(abs(a - b)):
                prima = conta(g)
                if prima <= min(a, b):                     # un sacrificio ne ha portate via altre
                    break
                togli(g)
                if conta(g) >= prima:
                    break

        def terreno(g):
            lane = [i for i, ln in enumerate(p.giocatori[g].lane) if ln.terreno is not None]
            t = abilita.scegli(p, g, "sacrifica", [p.giocatori[g].lane[i].terreno for i in lane])
            campo.rimuovi_terreno(p, g, _lane(p, t)[1], distrutto=False)

        def trappola(g):
            t = abilita.scegli(p, g, "sacrifica", [t for ln in p.giocatori[g].lane for t in ln.trappole])
            p.giocatori[g].lane[_lane(p, t)[1]].trappole.remove(t)
            campo.al_cimitero(p, t)

        def reliquie(g):
            return [o for o in p.giocatori[g].reliquiario if e_reliquia(o.carta)]
        pari(lambda g: sum(ln.terreno is not None for ln in p.giocatori[g].lane), terreno)
        pari(lambda g: len(list(p.strutture(g))),
             lambda g: campo._cade(p, abilita.scegli(p, g, "sacrifica", list(p.strutture(g))), distrutta=False))
        pari(lambda g: len(list(p.creature(g))),
             lambda g: keyword.sacrifica(p, abilita.scegli(p, g, "sacrifica", list(p.creature(g)))))
        pari(lambda g: len(reliquie(g)),
             lambda g: abilita.sacrifica_oggetto(p, abilita.scegli(p, g, "sacrifica", reliquie(g))))
        pari(lambda g: sum(len(ln.trappole) for ln in p.giocatori[g].lane), trappola)
        pari(lambda g: len(p.giocatori[g].mano), lambda g: _scarta(p, g))
        a, b = (len(p.giocatori[g].mazzo) for g in (0, 1))
        if a != b:
            keyword.macina(p, 0 if a > b else 1, abs(a - b))
        a, b = (p.giocatori[g].vita for g in (0, 1))
        if a != b:
            perdi_vita(p, 0 if a > b else 1, abs(a - b))
    return EffettiCarta(effetto=effetto)


@carta("Antivigilia del massacro")
def _():
    def effetto(p, voce):
        keyword.macina(p, 1 - voce.g, len(p.giocatori[1 - voce.g].cimitero))
        pesca(p, voce.g)
    return EffettiCarta(effetto=effetto, temporalizza=2)


@carta("Terrorismo mentale")
def _():
    def effetto(p, voce):
        distribuisci(p, voce.g, p.giocatori[voce.g].conoscenza, lambda conto: _bersagli(p, voce.g),
                     lambda x, n: infliggi_danno(p, None, x, n))
    return EffettiCarta(effetto=effetto, temporalizza=1)


@carta("Laurea in violenza")
def _():
    def effetto(p, voce):
        for cr in voce.validi:
            cr.keyword.update(("Follia", "Educazione"))
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature())


@carta("Fuga di Morath")
def _():
    def effetto(p, voce):
        p.effetti.setdefault("non_perde", {})[voce.g] = p.turno
        p.effetti.setdefault("fuga", {})[voce.g] = p.turno
    return EffettiCarta(effetto=effetto)


@carta("Bombardamento invisibile")
def _():
    def effetto(p, voce):
        def colpisci(s, n):
            for _ in range(n):
                if p.trova(s.uid) is s:
                    campo.colpisci_struttura(p, s, None)
        distribuisci(p, voce.g, 3, lambda conto: [*p.strutture(1 - voce.g), *p.strutture(voce.g)], colpisci, "colpi_sparsi")
    return EffettiCarta(effetto=effetto, condizione_gioco=lambda p, g: any(True for _ in p.strutture()))


@carta("Reclamo naturale")
def _():
    def effetto(p, voce):
        for t in voce.validi:
            g, i = _lane(p, t)
            if g is None:
                continue
            ln = p.giocatori[g].lane[i]
            if any(c.coperta_da is None for c in ln.creature):
                continue
            for cr in list(ln.creature):
                campo.torna_in_mano(p, cr)
            for o in list(ln.trappole):
                ln.trappole.remove(o)
                if not o.dati.get("token"):
                    p.giocatori[o.proprietario].mano.append(o.carta)
            if ln.terreno is t:
                campo.rimuovi_terreno(p, g, i)
    return EffettiCarta(effetto=effetto, bersagli_possibili=lambda p, g, extra: [
        (ln.terreno.uid,) for h in (1 - g, g) for ln in p.giocatori[h].lane
        if ln.terreno is not None and all(c.coperta_da is not None for c in ln.creature)])


# ---- Magie rapide ----------------------------------------------------------------------------

@carta("Dente del giudizio")
def _():
    def effetto(p, voce):
        for cr in voce.validi:
            mia, vita = cr.controllore == voce.g, max(0, vita_massima(cr) - cr.danno)
            keyword.manda_al_cimitero(p, cr)
            perdi_vita(p, voce.g, vita)
            if mia and p.esito is None:
                pesca(p, voce.g)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature(se=lambda p, g, c: not c.carta.leggendaria))


def _ha_creature(p, g):
    return any(True for _ in p.creature(g))


@carta("In guerra tocca")
def _():
    def effetto(p, voce):
        g, h = voce.g, 1 - voce.g
        if not _ha_creature(p, g):
            return
        costo = {GENERICO: 3}
        if keyword.puo_pagare_ora(p, h, costo, voce.carta) is not None and (p.sceglie_pagare is None or p.sceglie_pagare(p, h, voce.carta)):
            keyword._paga_costo(p, h, costo)
            pesca(p, g)
            return
        cr = abilita.scegli(p, g, "sacrifica", list(p.creature(g)))
        vita = max(0, vita_massima(cr) - cr.danno)
        keyword.sacrifica(p, cr)
        guadagna_vita(p, g, vita, voce.carta)
    return EffettiCarta(effetto=effetto, condizione_gioco=_ha_creature)


@carta("Sbudellare")
def _():
    def effetto(p, voce):
        for cr in voce.validi:
            keyword.distruggi(p, cr)
            _creatura(p, cr.controllore, "Cubo di carne", cr.lane)
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature(se=lambda p, g, c: c.carta.costo_totale <= 4))


@carta("Ultima siga")
def _():
    def effetto(p, voce):
        if _ha_creature(p, voce.g):
            keyword.sacrifica(p, abilita.scegli(p, voce.g, "sacrifica", list(p.creature(voce.g))))
            guadagna_vita(p, voce.g, 3, voce.carta)
    return EffettiCarta(effetto=effetto, condizione_gioco=_ha_creature)


# ---- Magie trappola --------------------------------------------------------------------------

@carta("Muffa nera")
def _():
    def scatta(p, t, ev):
        g, i = _pos_trappola(p, t)
        cr = ev.dati["fonte"]
        if g is None or not t.coperta or ev.dati["giocatore"] != g or not isinstance(cr, CreaturaInCampo) \
                or dict(p.attacchi_in_corso).get(cr.uid) != i or ha_keyword(cr, "Sorpassare"):
            return

        def muffa(p):
            keyword.trasforma(p, cr, p.carte["Muffa"])
            cr.keyword.clear()
            for k in ("mantenimento", "attivate_extra", "attivate_turno", "keyword_turno"):
                cr.dati.pop(k, None)
            campo.controlla_morti(p)
        rivela_trappola(p, g, t, muffa)
    return EffettiCarta(inneschi={"danno_diretto": scatta})


@carta("Muffa")
def _():
    def turno(p, cr, ev):
        if _mio(cr, ev) and len(p.giocatori[cr.controllore].lane[cr.lane].creature) > 1:
            perdi_vita(p, cr.controllore, 1)
    return EffettiCarta(inneschi={"inizio_turno": turno})


@carta("Mostruosità")
def _():
    def turno(p, cr, ev):
        if _mio(cr, ev):
            perdi_vita(p, cr.controllore, 1)
    return EffettiCarta(inneschi={"inizio_turno": turno})


@carta("Ingerire informazioni")
def _():
    def scatta(p, t, ev):
        g, _i = _pos_trappola(p, t)
        if g is not None and t.coperta and ev.dati["giocatore"] != g:
            rivela_trappola(p, g, t, lambda p: pesca(p, g))
    return EffettiCarta(inneschi={"magia_giocata": scatta})


@carta("Perdere un fratello")
def _():
    def scatta(p, t, ev):
        g, i = _pos_trappola(p, t)
        cr = ev.dati["creatura"]
        if g is None or not t.coperta or (cr.controllore, cr.lane) != (g, i):
            return
        comuni = sorted({x for c in p.creature(g) if c is not cr for x in tipi(c) & tipi(cr)})
        if comuni:
            def furia(p):
                tipo = abilita.scegli(p, g, "tipo", comuni)
                for c in campo.creature_scoperte(p):
                    if tipo in tipi(c):
                        c.keyword.add("Follia")
                        c.attacco_perm += 2
            rivela_trappola(p, g, t, furia)
    return EffettiCarta(inneschi={"morte": scatta})


@carta("Mina di rose")
def _():
    def scatta(p, t, ev):
        g, i = _pos_trappola(p, t)
        h = ev.dati["giocatore"]
        if g is None or not t.coperta or h == g or ev.dati["lane"] != i:
            return

        def paga(p):
            if p.giocatori[h].mano and abilita.scegli(p, h, "vita_o_scarta", ["vita", "scarta"]) == "scarta":
                _scarta(p, h)
            else:
                perdi_vita(p, h, 2)
        rivela_trappola(p, g, t, paga)
    return EffettiCarta(inneschi={"attacco_dichiarato": scatta})


# ---- Magie oggetto ---------------------------------------------------------------------------

@carta("Fucile")
def _():
    def effetto(p, voce):
        g = voce.g

        def colpisci(x, n):
            if isinstance(x, tuple):
                perdi_vita(p, x[1], n)
            else:
                infliggi_danno(p, None, x, n)
        distribuisci(p, g, 3, lambda conto: _bersagli(p, g) + [("g", 1 - g), ("g", g)], colpisci)
    return EffettiCarta(effetto=effetto)


@carta("Lettera di guerra")
def _():
    def trovate(p, g, cr):
        return [c for c in p.giocatori[g].mazzo if c.tipo == "Creatura" and tipi(c) & tipi(cr)
                and cr.lane in campo.lane_legali(p, g, c)]

    def effetto(p, voce):
        for cr in voce.validi:
            opzioni = trovate(p, voce.g, cr)
            if opzioni:
                c = abilita.scegli(p, voce.g, "cerca_nel_mazzo", opzioni)
                p.giocatori[voce.g].mazzo.remove(c)
                p.rng.shuffle(p.giocatori[voce.g].mazzo)
                nuova = campo.entra_creatura(p, voce.g, c, cr.lane)
                if nuova is not None:
                    nuova.mal_evocazione = False
                    p.effetti.setdefault("lettere", []).append((voce.g, nuova.uid))
    return EffettiCarta(effetto=effetto, bersagli_possibili=fra_le_creature(sue=False, se=lambda p, g, c: bool(trovate(p, g, c))))


# ---- Magie reliquia --------------------------------------------------------------------------

@carta(VASO)
def _():
    def apri(p, o, voce, scelte):
        if p.trova(o.uid) is not o:
            return
        perdi_vita(p, o.controllore, 2)
        abilita.sacrifica_oggetto(p, o)
        _token(p, o.controllore, RICORDO)
    return EffettiCarta(attivate=[Attivata("apri", apri, costo={GENERICO: 3})])


@carta(RICORDO)
def _():
    def pescata(p, o, ev):
        g = o.controllore
        if _mio(o, ev) and p.trova(o.uid) is o and p.giocatori[g].mazzo and abilita.scegli(p, g, "ricordo", [True, False]):
            abilita.sacrifica_oggetto(p, o)
            pesca(p, g)
            vaso, gio = p.carte[VASO], p.giocatori[g]
            if vaso in gio.cimitero and abilita.scegli(p, g, "vaso", [True, False]):
                gio.cimitero.remove(vaso)
                gio.mazzo.append(vaso)
                p.rng.shuffle(gio.mazzo)
    return EffettiCarta(inneschi={"carta_pescata": pescata})


@carta("Scorta di armi")
def _():
    def effetto(p, o, voce, scelte):
        for cr in voce.validi:
            cr.attacco_perm += 1
    return EffettiCarta(entra=lambda p, o: o.counter.update(Arma=3), attivate=[Attivata(
        "arma", effetto, counter="Arma", una_volta_per_turno=True,
        bersagli_possibili=fra_le_creature())])


@carta("Globo di luce")
def _():
    def effetto(p, o, voce, lane):
        if lane in campo.lane_legali(p, o.controllore, p.carte["Guerriero di luce"]):
            _creatura(p, o.controllore, "Guerriero di luce", lane)
    return EffettiCarta(attivate=[Attivata("guerriero", effetto, costo={"Luce": 2},
                                           scelte_possibili=lambda p, g, o: campo.lane_legali(p, g, p.carte["Guerriero di luce"]))])


@carta("Moltiplicatore fecale")
def _():
    def raddoppia(p, o, ev):
        g = o.controllore
        if ev.dati["creatura"].controllore == g:
            n = _quante(p, g, ESCREMENTO)
            _token(p, g, ESCREMENTO, min(n, max(0, MAX_ESCREMENTI - n)))
    return EffettiCarta(inneschi={"morte": raddoppia})


@carta("Armi sepolte")
def _():
    def arma(p, o, ev):
        if ev.dati["creatura"].controllore == o.controllore:
            o.counter["Arma"] = o.counter.get("Arma", 0) + 1

    def effetto(p, o, voce, scelte):
        for cr in voce.validi:
            _pompa(cr)
    return EffettiCarta(inneschi={"creatura_al_cimitero": arma, "creatura_esiliata": arma}, attivate=[Attivata(
        "arma", effetto, costo={"vita": 1}, counter="Arma", bersagli_possibili=fra_le_creature())])


@carta("Nequidditas")
def _():
    def effetto(p, o, voce, scelte):
        g = o.controllore
        gio = p.giocatori[g]
        if gio.vita > 1:
            perdi_vita(p, g, gio.vita - 1)
        else:
            gio.vita = 1
        for cr in list(p.creature(1 - g)):
            if p.trova(cr.uid) is cr:
                keyword.sacrifica(p, cr)
        espandi_conoscenza(p, g)
    return EffettiCarta(attivate=[Attivata("pareggia", effetto, sacrifica=True)])


@carta("Pacco di risorse")
def _():
    def effetto(p, o, voce, scelte):
        for n in RELIQUIE_DA_CIBO:
            _token(p, o.controllore, n)
    return EffettiCarta(attivate=[Attivata("apri", effetto, sacrifica=True,
                                           condizione=lambda p, o: (p.turno, ("morta", o.controllore)) in p.usi_turno)])


@carta("Testata nucleare")
def _():
    def inizio(p, o, ev):
        if _mio(o, ev) and not o.dati.get("esplosa"):
            o.dati["esplosa"] = True
            keyword.inizia_nuclearizzazione(p)
    return EffettiCarta(inneschi={"inizio_turno": inizio})


@carta("Mimic di ferro")
def _():
    def effetto(p, o, voce, scelte):
        g = o.controllore
        gio = p.giocatori[g]
        if o not in gio.reliquiario:
            return
        gio.reliquiario.remove(o)
        aggiungi_ingranaggi(p, g, sum(1 for _ in p.creature()))
        gio.mazzo.append(o.carta)
        p.rng.shuffle(gio.mazzo)
        m = p.effetti.setdefault("mimic", {})
        m[g] = m.get(g, 0) + 1
    return EffettiCarta(attivate=[Attivata("rimescola", effetto)])


# ---- Incantesimi ------------------------------------------------------------------------------

@carta("Pioggia di coltelli")
def _():
    def turno(p, inc, ev):
        g, i = _lane(p, inc)
        if g == ev.dati["giocatore"]:
            for cr in [c for c in p.giocatori[g].lane[i].creature if c.coperta_da is None]:
                infliggi_danno(p, inc, cr, 1)
            campo.controlla_morti(p)

    def promessa(p, inc, creature):
        n = max(1, inc.counter.get("turni", 3))
        return -0.4 - sum(.45 * (attacco(c) + vita_massima(c)) if vita_massima(c) - c.danno <= n else .5 * n
                          for c in creature if not ha_keyword(c, "Resiliente"))
    return EffettiCarta(inneschi={"inizio_turno": turno}, promessa=promessa)


@carta("Trombe di guerra")
def _():
    return EffettiCarta(continui=[Modificatore(lambda p, o, cr: {"attacco": 1})])


REDENZIONE = "Nessuna redenzione"


@carta(REDENZIONE)
def _():
    return EffettiCarta(promessa=lambda p, inc, creature: -.35 - .35 * sum(c.danno > 0 for c in creature))


def _senza_redenzione(p, o):
    return any(i.carta.nome == REDENZIONE for i in p.giocatori[o.controllore].lane[o.lane].incantesimi)


campo.CURE_BLOCCATE.append(_senza_redenzione)


def _niente_vita_ottenuta(p):
    """"Né ottenere vita": finché è lì, la vita massima di una creatura può solo scendere (8.18: ciò che "ottiene" resta).
    Auree ed effetti "fino a fine turno" sono vita che "ha", e valgono."""
    for cr in p.creature():
        if not _senza_redenzione(p, cr):
            cr.dati.pop("tetto_vita", None)
            continue
        piu = cr.dati.get("counter_piu", 0)
        tetto, prima = cr.dati.get("tetto_vita", (cr.vita_perm, piu))
        if cr.vita_perm > tetto:
            persa = min(cr.vita_perm - tetto, max(0, piu - prima))
            cr.dati["counter_senza_vita"] = cr.dati.get("counter_senza_vita", 0) + persa
            cr.vita_perm = tetto
        cr.dati["tetto_vita"] = (cr.vita_perm, piu)


DOPO_EVENTO.append(_niente_vita_ottenuta)


# ---- token reliquia -----------------------------------------------------------------------------

@carta("Bibbia")
def _():
    def effetto(p, o, voce, scelte):
        abilita.osserva(p, o.controllore, 3)
        guadagna_vita(p, o.controllore, 2, o)
    return EffettiCarta(attivate=[Attivata("leggi", effetto, sacrifica=True)])


@carta(ESCREMENTO)
def _():
    def effetto(p, o, voce, scelte):
        for cr in voce.validi:
            infliggi_danno(p, o, cr, 1)
        campo.controlla_morti(p)
    return EffettiCarta(attivate=[Attivata("lancia", effetto, sacrifica=True,
                                           bersagli_possibili=fra_le_creature())])


@carta("Contenitore di vegechiodi")
def _():
    def effetto(p, o, voce, scelte):
        aggiungi_vegetali(p, o.controllore, 1)
        aggiungi_ingranaggi(p, o.controllore, 1)
    return EffettiCarta(attivate=[Attivata("apri", effetto, costo={"vita": 1}, sacrifica=True)])


@carta("Vino")
def _():
    def reliquie(p, g, o=None):
        return [("carta", n) for n in dict.fromkeys(c.nome for c in p.giocatori[g].cimitero if c.tipo == "Magia reliquia")]

    def effetto(p, o, voce, scelta):
        gio = p.giocatori[o.controllore]
        if scelta in gio.cimitero:
            gio.cimitero.remove(scelta)
            gio.mazzo.append(scelta)
    return EffettiCarta(attivate=[Attivata("bevi", effetto, costo={"vita": 1}, sacrifica=True, scelte_possibili=reliquie,
                                           condizione=lambda p, o: bool(reliquie(p, o.controllore)))])


def _dalla_mano(zona):
    def costo(p, g, o, scelta, esegui):
        gio = p.giocatori[g]
        if scelta not in gio.mano:
            return False
        if esegui:
            if zona == "cimitero":
                _scarta(p, g, scelta)
            else:
                gio.mano.remove(scelta)
                gio.esilio.append(scelta)
        return True
    return costo


@carta("Focaccia")
def _():
    return EffettiCarta(attivate=[Attivata(
        "mangia", lambda p, o, voce, c: guadagna_vita(p, o.controllore, c.attacco, o), sacrifica=True, costo_extra=_dalla_mano("esilio"),
        scelte_possibili=lambda p, g, o: [("carta", n) for n in dict.fromkeys(c.nome for c in p.giocatori[g].mano if c.attacco > 0)])])


@carta("Munizioni")
def _():
    def effetto(p, o, voce, c):
        for cr in voce.validi:
            _pompa(cr, c.costo_totale, c.costo_totale)
    return EffettiCarta(attivate=[Attivata(
        "carica", effetto, sacrifica=True, costo_extra=_dalla_mano("cimitero"),
        bersagli_possibili=fra_le_creature(),
        scelte_possibili=lambda p, g, o: [("carta", n) for n in dict.fromkeys(c.nome for c in p.giocatori[g].mano if c.costo_totale)])])
