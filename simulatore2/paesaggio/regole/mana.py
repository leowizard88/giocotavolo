"""Sezione 3: mana, risorse; regola 4.3 (produzione)."""
from ..dati import ELEMENTI, GENERICO
from ..errori import AzioneIllegale
from ..eventi import DOPO_EVENTO, Evento, emetti
from .preparazione import controlla_fine


def aggiungi_mana(p, g, mana):
    pool = p.giocatori[g].mana
    for k, v in mana.items():
        if v:
            pool[k] = pool.get(k, 0) + v


def _piano(pool, costo, riduzione):
    """Regole 3.2, 3.3, 3.5. Restituisce il pool dopo il pagamento, o None."""
    resto = dict(pool)
    for k, v in costo.items():
        if k == GENERICO:
            continue
        if resto.get(k, 0) < v:
            return None
        resto[k] = resto.get(k, 0) - v
    generico = max(0, costo.get(GENERICO, 0) - riduzione)
    for k in [GENERICO] + sorted((k for k in resto if k != GENERICO), key=lambda k: -resto[k]):
        usa = min(generico, resto.get(k, 0))
        resto[k] = resto.get(k, 0) - usa
        generico -= usa
    if generico > 0:
        return None
    return {k: v for k, v in resto.items() if v}


def pagamenti(pool, costo, riduzione=0):
    """Regola 3.2: tutti i modi di pagare, scritti come il mana che resta. La parte generica si paga con il mana che si
    vuole; quello Generico paga solo lei (3.3), quindi si usa per primo. Il primo modo è quello di chi non sceglie."""
    primo = _piano(pool, costo, riduzione)
    if primo is None:
        return []
    resto = {k: v - (costo.get(k, 0) if k != GENERICO else 0) for k, v in pool.items()}
    da_pagare = max(0, max(0, costo.get(GENERICO, 0) - riduzione) - resto.pop(GENERICO, 0))
    avanzo = primo.get(GENERICO, 0)
    modi = [{}]
    for k in sorted(resto):
        modi = [{**m, k: u} for m in modi for u in range(min(resto[k], da_pagare - sum(m.values())) + 1)]
    restano = [{k: resto[k] - u for k, u in m.items() if resto[k] - u} for m in modi if sum(m.values()) == da_pagare]
    if avanzo:
        restano = [{**m, GENERICO: avanzo} for m in restano]
    return [primo] + [m for m in restano if m != primo]


# Regola 3.6: mana conservato fuori dalla riserva ma spendibile (Banca di mana). Coppie di funzioni:
# leggi(p, g) -> dict del mana disponibile; consuma(p, g, dict) -> toglie quel mana dalla conservazione.
RISERVE_EXTRA = []


def _disponibile(p, g):
    pool = dict(p.giocatori[g].mana)
    for leggi, _ in RISERVE_EXTRA:
        for k, v in leggi(p, g).items():
            pool[k] = pool.get(k, 0) + v
    return pool


def puo_pagare(p, g, costo, riduzione=0):
    return _piano(_disponibile(p, g), costo, riduzione) is not None


def manca(p, g, costo, riduzione=0):
    """Quanto mana manca per pagare: 0 se si può già."""
    pool = _disponibile(p, g)
    colori = sum(max(0, v - pool.get(k, 0)) for k, v in costo.items() if k != GENERICO)
    resto = sum(pool.values()) - sum(min(v, pool.get(k, 0)) for k, v in costo.items() if k != GENERICO)
    return colori + max(0, max(0, costo.get(GENERICO, 0) - riduzione) - resto)


def paga(p, g, costo, riduzione=0, per=None):
    """Regole 3.2 e 3.3. Se ci sono più modi di pagare la parte generica sceglie il giocatore (p.scegli_pagamento). per: la
    carta o l'oggetto per cui si paga."""
    disponibile = _disponibile(p, g)
    nuovo = _piano(disponibile, costo, riduzione)
    if nuovo is None:
        raise AzioneIllegale(f"3.2: il giocatore {g} non può pagare {costo}")
    if p.scegli_pagamento is not None and nuovo:
        modi = pagamenti(disponibile, costo, riduzione)
        if len(modi) > 1:
            nuovo = p.scegli_pagamento(p, g, modi, per)
            if nuovo not in modi:
                raise AzioneIllegale(f"3.2: {nuovo} non è un modo di pagare {costo}")
    pool = p.giocatori[g].mana
    for k, v in disponibile.items():
        usato = v - nuovo.get(k, 0)
        dalla_riserva = max(0, usato - pool.get(k, 0))      # prima si spende la riserva vera e propria
        pool[k] = pool.get(k, 0) - (usato - dalla_riserva)
        if not pool[k]:
            del pool[k]
        if dalla_riserva:
            for _, consuma in RISERVE_EXTRA:
                dalla_riserva = consuma(p, g, {k: dalla_riserva})


def brucia_mana(p):
    """Regola 3.6: alla fine di ogni turno brucia il mana di chi non è di turno; quello avanzato a chi è di turno resta
    fino alla fine del turno avversario. Prima agiscono gli effetti che conservano il mana di quel giocatore."""
    g = 1 - p.giocatore_di_turno
    emetti(p, Evento("prima_di_bruciare", {"giocatore": g}))
    p.giocatori[g].mana = {}


def paga_vita(p, g, n):
    """Regola 3.8."""
    gio = p.giocatori[g]
    if n > gio.vita:
        raise AzioneIllegale(f"3.8: il giocatore {g} ha {gio.vita} vita e non può pagarne {n}")
    gio.vita -= n
    emetti(p, Evento("vita_persa", {"giocatore": g, "quantita": n, "pagata": True}))
    controlla_fine(p)


# Funzioni (p, g, fonte) -> bool: una carta in campo che trasforma le cure di g in perdite di vita (regola 1.2).
CURE_INVERTITE = []


def identita_di(fonte):
    """Identità di mana (3.9) di una carta o di un oggetto in campo; vuota se la fonte non è una carta."""
    carta = getattr(fonte, "carta", fonte)
    return getattr(carta, "identita", frozenset())


def perdi_vita(p, g, n, controlla=True):
    """Regola 1.10: perdere vita per un effetto o per un danno. Segnala "vita_persa" (non pagata)."""
    if n <= 0:
        return
    p.giocatori[g].vita -= n
    emetti(p, Evento("vita_persa", {"giocatore": g, "quantita": n, "pagata": False}))
    if controlla:
        controlla_fine(p)


def guadagna_vita(p, g, n, fonte=None, controlla=True):
    """Regola 1.2: guadagnare vita. Se una carta in campo inverte le cure da questa fonte (Angelus Novus per
    le carte Luce), il giocatore perde invece altrettanta vita."""
    if n <= 0:
        return
    if any(f(p, g, fonte) for f in CURE_INVERTITE):
        perdi_vita(p, g, n, controlla)
        return
    p.giocatori[g].vita += n
    emetti(p, Evento("vita_guadagnata", {"giocatore": g, "quantita": n, "fonte": fonte}))
    if controlla:
        controlla_fine(p)


def _aggiungi_risorsa(p, g, risorsa, n):
    gio = p.giocatori[g]
    cap = p.capacita(g, risorsa)
    totale = getattr(gio, risorsa) + n
    if totale > cap:
        emetti(p, Evento(f"eccesso_{risorsa}", {"giocatore": g, "eccesso": totale - cap}))
        cap = p.capacita(g, risorsa)                       # un innesco può aver tolto un contenitore
    prima = getattr(gio, risorsa)
    setattr(gio, risorsa, min(cap, totale))
    return max(0, getattr(gio, risorsa) - prima)


# Regola 3.10: carte che aggiungono vegetali a ogni effetto che ne produce: funzioni (p, g) -> quanti in più.
VEGETALI_EXTRA = []


def aggiungi_vegetali(p, g, n, da_effetto=True):
    """Regole 3.10 e 7.28 (Rinvigorisci)."""
    if n <= 0:
        return
    if da_effetto:
        n += p.giocatori[g].rinvigorisci + sum(f(p, g) for f in VEGETALI_EXTRA)
    ottenuti = _aggiungi_risorsa(p, g, "vegetali", n)
    if ottenuti:
        emetti(p, Evento("vegetali_ottenuti", {"giocatore": g, "quantita": ottenuti}))


# Carte che aggiungono ingranaggi a quelli dati da certe carte: funzioni (p, g, n) -> quanti in più.
INGRANAGGI_EXTRA = []


def aggiungi_ingranaggi(p, g, n):
    """Regola 3.11: quelli oltre la capacità si perdono e non contano come ottenuti. Segnala "ingranaggi_ottenuti" con
    quanti ne ha tenuti e li restituisce."""
    if n > 0:
        n += sum(f(p, g, n) for f in INGRANAGGI_EXTRA)
    ottenuti = _aggiungi_risorsa(p, g, "ingranaggi", n) if n > 0 else 0
    if ottenuti:
        emetti(p, Evento("ingranaggi_ottenuti", {"giocatore": g, "quantita": ottenuti}))
    return ottenuti


def rispetta_capacita(p, g):
    """Regola 3.12."""
    gio = p.giocatori[g]
    gio.vegetali = min(gio.vegetali, p.capacita(g, "vegetali"))
    gio.ingranaggi = min(gio.ingranaggi, p.capacita(g, "ingranaggi"))


def _rispetta_dopo_evento(p):
    """Regola 3.12: quando la capacità di una risorsa scende (un contenitore lascia il campo), quel che supera
    la nuova capacità si perde. Si confronta con l'ultima capacità osservata."""
    visti = p.effetti.setdefault("capacita_vista", {})
    for g in (0, 1):
        for risorsa in ("vegetali", "ingranaggi"):
            cap = p.capacita(g, risorsa)
            prima = visti.get((g, risorsa))
            if prima is not None and cap < prima:
                setattr(p.giocatori[g], risorsa, min(getattr(p.giocatori[g], risorsa), cap))
            visti[(g, risorsa)] = cap


if _rispetta_dopo_evento not in DOPO_EVENTO:
    DOPO_EVENTO.append(_rispetta_dopo_evento)


def espandi_conoscenza(p, g):
    """Regola 3.13."""
    gio = p.giocatori[g]
    gio.espansioni += 1
    gio.conoscenza += gio.espansioni
    emetti(p, Evento("espandi", {"giocatore": g}))


def quante_guardare(p, g):
    """Regola 3.13: quante delle prime carte del proprio mazzo g può guardare adesso, al massimo (0: nessuna)."""
    gio = p.giocatori[g]
    if (p.turno, ("conoscenza", g)) in p.usi_turno:
        return 0
    return max(0, min(gio.conoscenza, gio.vita, len(gio.mazzo)))


def guarda_mazzo(p, g, x):
    """Regola 3.13: una volta per turno, in qualunque momento, si pagano x vita e si guardano le prime x carte del
    proprio mazzo, che restano dove sono. Restituisce le carte, dalla prima che si pescherà."""
    if not 1 <= x <= quante_guardare(p, g):
        raise AzioneIllegale(f"3.13: il giocatore {g} non può guardare {x} carte del suo mazzo ora")
    p.usi_turno.add((p.turno, ("conoscenza", g)))
    carte = tuple(reversed(p.giocatori[g].mazzo[-x:]))
    paga_vita(p, g, x)
    emetti(p, Evento("mazzo_guardato", {"giocatore": g, "carte": carte}))
    return carte


def _applica_rampa(p, g, prima):
    """Variante di 4.3: nel suo turno numero n un giocatore ottiene dai Terreni al massimo rampa + n - 1 mana. Il mana
    di troppo si perde dagli elementi più abbondanti."""
    pool = p.giocatori[g].mana
    limite = p.formato.rampa + (p.turno + 1) // 2 - 1
    troppo = sum(pool.values()) - sum(prima.values()) - limite
    while troppo > 0:
        k = max(sorted(pool), key=lambda k: pool[k] - prima.get(k, 0))
        pool[k] -= 1
        if not pool[k]:
            del pool[k]
        troppo -= 1


def produzione_stampata(p, t):
    """Il mana scritto sul Terreno, prima degli altri effetti. Se l'elemento è a scelta, si sceglie adesso (4.3)."""
    mana = dict(t.carta.produzione)
    if t.carta.elemento_a_scelta and mana.get(GENERICO):
        from .abilita import scegli
        elemento = scegli(p, t.controllore, "produce", ELEMENTI)
        mana[elemento] = mana.get(elemento, 0) + mana.pop(GENERICO)
    return mana


def produci(p, g):
    """Regola 4.3: producono i Terreni già in campo all'inizio del turno. Quelli con l'elemento a scelta per ultimi: chi
    sceglie sa già quanto mana ha dagli altri."""
    senza = p.effetti.get("senza_produzione", {})
    if senza.get(g, 0) > 0:                            # un effetto a durata: questa fase Produzioni è saltata
        senza[g] -= 1
        return
    prima = dict(p.giocatori[g].mana)
    pronti = [(i, ln.terreno) for i, ln in enumerate(p.giocatori[g].lane)
              if ln.terreno is not None and ln.terreno.dati.get("entrato_turno", -1) < p.turno]
    for i, t in sorted(pronti, key=lambda x: (x[1].carta.elemento_a_scelta, x[0])):
        p.effetti["lane_che_produce"] = i
        e = emetti(p, Evento("produzione_terreno",
                             {"giocatore": g, "lane": i, "terreno": t, "mana": produzione_stampata(p, t)}))
        mana, n = e.dati["mana"], p.effetti.get("nucleare")
        if n is not None and n["dal"] <= p.turno <= n["fino"]:             # 7.57
            mana = {GENERICO: sum(mana.values())}
        aggiungi_mana(p, g, mana)
    p.effetti.pop("lane_che_produce", None)
    if p.formato.rampa:
        _applica_rampa(p, g, prima)
