"""Task 24: il valore di ogni carta, misurato su mazzi casuali invece che su mazzi scelti a mano.

Si giocano molte partite tra mazzi casuali di un solo elemento; poi una regressione lineare stima quanti punti di
vittoria vale una copia di ogni carta, a parità del resto del mazzo."""
import itertools
import math
import random
from collections import Counter
from dataclasses import dataclass

from ..config import FormatoPartita
from ..dati import ELEMENTI
from ..ia.rapida import IARapida
from .esegui import Compito, carte_predefinite, esegui
from .formato import _massimo_copie

GENERICO = "Generico"
GRUPPI = ELEMENTI + (GENERICO,)
COPPIE = tuple("+".join(x) for x in itertools.combinations(ELEMENTI, 2))       # mazzi a due colori: "Sangue+Luce"
TERNE = tuple("+".join(x) for x in itertools.combinations(ELEMENTI, 3))
TERRENI = (5, 9)
TEMPERATURA = 1.0            # punti di valore che moltiplicano per e la probabilità di entrare in un mazzo competitivo
MIN_CREATURE = 10


def colori(gruppo):
    """Gli elementi di un gruppo: nessuno per Generico, più di uno per un mazzo misto ("Sangue+Luce")."""
    return frozenset() if gruppo == GENERICO else frozenset(gruppo.split("+"))


def radura_di(elemento, carte):
    """La Radura di quell'elemento (1.7)."""
    return min(c.nome for c in carte.values() if c.iniziale and not c.fuori_mazzo and elemento in c.produzione)


def candidati(gruppo, carte):
    """(Terreni, altre carte) che un mazzo di quegli elementi può usare, senza le Radure. Le carte generiche stanno in
    ogni gruppo; il gruppo Generico può usare ogni Terreno, perché le creature generiche stanno in ogni lane (4.13)."""
    suoi = colori(gruppo)
    uniche = {c.nome: c for c in carte.values() if not c.fuori_mazzo and not c.iniziale}
    ordinate = [uniche[n] for n in sorted(uniche)]
    if gruppo == GENERICO:
        return ([c for c in ordinate if c.tipo == "Terreno"],
                [c for c in ordinate if c.tipo != "Terreno" and not c.identita])
    return ([c for c in ordinate if c.tipo == "Terreno" and (suoi & c.identita or not c.identita)],
            [c for c in ordinate if c.tipo != "Terreno" and c.identita <= suoi])


def _estrai(rng, lista, valori):
    """La lista in ordine casuale; con `valori` una carta di valore alto esce prima più spesso (peso esponenziale)."""
    lista = list(lista)
    if valori is None:
        rng.shuffle(lista)
        return lista
    chiave = {c.nome: -math.log(1.0 - rng.random()) / math.exp(valori.get(c.nome, 0.0) / TEMPERATURA) for c in lista}
    return sorted(lista, key=lambda c: (chiave[c.nome], c.nome))


def _iniziale_di_valore(gruppo, propri, valori):
    """Il Terreno con il valore più alto come iniziale (voci "iniziale:nome" di `valori`)."""
    return max(propri, key=lambda c: (valori.get("iniziale:" + c.nome, 0.0),
                                      sum(n for e, n in c.produzione.items() if gruppo in (e, GENERICO)), c.nome)).nome


def _puo_iniziare(c, gruppo, massimo):
    """Un Terreno iniziale è del proprio elemento e, con la variante `max_iniziale`, non produce troppo."""
    return (gruppo == GENERICO or gruppo in c.identita) and (not massimo or sum(c.produzione.values()) <= massimo)


def _aggiungi_carte(nomi, altre, rng, n, terreni, valori):
    """Riempie il mazzo fino a n carte: almeno MIN_CREATURE creature, copie casuali entro i limiti (1.4)."""
    creature = _estrai(rng, [c for c in altre if c.tipo == "Creatura"], valori)
    resto = _estrai(rng, [c for c in altre if c.tipo != "Creatura"], valori)
    n_creature = rng.randint(MIN_CREATURE, min(n - terreni, 20))
    gia = {c.nome for c in creature}
    fino = len(nomi) + max(0, n_creature - sum(x in gia for x in nomi))
    minimo = 1 if valori is None else 3
    for lista, limite in ((creature, min(fino, n)), (resto, n), (creature, n)):
        for c in lista:
            if len(nomi) >= limite:
                break
            if c.nome not in nomi:
                nomi += [c.nome] * min(rng.randint(minimo if _massimo_copie(c) > 1 else 1, _massimo_copie(c)),
                                       limite - len(nomi))
    return nomi


def richiesta_di_mana(nomi, carte):
    """{elemento: pallini di quell'elemento nei costi del mazzo}."""
    conta = Counter()
    for x in nomi:
        conta.update({e: n for e, n in carte[x].costo.items() if e in ELEMENTI})
    return conta


def _terreni_misti(suoi, terreni, altre_carte, carte, k, rng, valori, fonti_minime=0):
    """k Terreni divisi fra i colori in proporzione ai costi del mazzo (metodo D'Hondt), Radura compresa: comincia dal
    colore più richiesto. Un Terreno su quattro è libero, come farebbe chi vuole una carta per il suo testo.
    Prima di tutto ogni colore ha `fonti_minime` Terreni suoi."""
    chiede = richiesta_di_mana(altre_carte, carte)
    primo = max(sorted(suoi), key=lambda e: chiede[e])
    scelti, fonti = [radura_di(primo, carte)], Counter({primo: 1})
    ordine = _estrai(rng, terreni, valori)
    while len(scelti) < k:
        scoperti = [e for e in sorted(suoi) if fonti[e] < fonti_minime]
        serve = max(scoperti or sorted(suoi), key=lambda e: (max(chiede[e], 1) / (fonti[e] + 1)))
        libero = not scoperti and rng.random() < 0.25
        c = next((c for c in ordine if libero or serve in c.identita), ordine[0])
        ordine.remove(c)
        scelti.append(c.nome)
        fonti.update(c.identita & suoi)
    return scelti


def _quote(suoi, altre, rng, minimo, valori, posti):
    """Almeno `minimo` carte per ogni colore, scelte come il resto del mazzo: senza, un mazzo "a due colori" può
    finire con una sola carta del secondo. Restano i posti per MIN_CREATURE creature su `posti` carte."""
    nomi, sue, creature = [], {c.nome: c.identita for c in altre}, {c.nome for c in altre if c.tipo == "Creatura"}
    for e in sorted(suoi):
        for c in _estrai(rng, [c for c in altre if e in c.identita and c.nome not in nomi], valori):
            manca = minimo - sum(e in sue[x] for x in nomi)
            if manca <= 0:
                break
            if c.nome not in creature:
                manca = min(manca, posti - MIN_CREATURE - sum(x not in creature for x in nomi))
            nomi += [c.nome] * min(rng.randint(1, _massimo_copie(c)), manca)
    return nomi


def mazzo_casuale(gruppo, carte, rng, n=30, valori=None, max_iniziale=0, radura=True, minimo=0):
    """(nomi, Terreno iniziale): da 5 a 9 Terreni, almeno 10 creature, copie casuali entro i limiti (1.4). Con
    `valori` ({nome: punti per copia}) il mazzo è "competitivo": le carte migliori escono più spesso e in più copie.
    Con `radura` il Terreno iniziale è la Radura (1.7) e conta fra i Terreni. Un gruppo misto la vuole.
    `minimo`: carte di ogni colore, Terreni esclusi, che il mazzo deve avere; anche un mazzo di un colore, se lo riceve,
    sceglie i Terreni come i misti, e i due tipi si confrontano ad armi pari."""
    terreni, altre = candidati(gruppo, carte)
    k = rng.randint(TERRENI[0], min(TERRENI[1], len(terreni)))
    if len(colori(gruppo)) > 1 or minimo and colori(gruppo):
        primi = _quote(colori(gruppo), altre, rng, minimo, valori, n - k) if minimo else []
        resto = _aggiungi_carte(primi, altre, rng, n - k, 0, valori)
        scelti = _terreni_misti(colori(gruppo), terreni, resto, carte, k, rng, valori,
                                 min(2, k // len(colori(gruppo))) if minimo else 0)
        return scelti + resto, scelti[0]
    if radura:
        iniziale = radura_di(gruppo, carte)
        nomi = [iniziale] + [c.nome for c in _estrai(rng, terreni, valori)[:k - 1]]
        return _aggiungi_carte(nomi, altre, rng, n, k, valori), iniziale
    if gruppo != GENERICO or max_iniziale:
        propri = [c for c in terreni if _puo_iniziare(c, gruppo, max_iniziale)]
        primo = _estrai(rng, propri, valori)[0]
        scelti = [primo] + _estrai(rng, [c for c in terreni if c is not primo], valori)[:k - 1]
    else:
        scelti = _estrai(rng, terreni, valori)[:k]
    # senza valori il Terreno iniziale è estratto tra i propri: se fosse sempre il più ricco, il suo effetto non si
    # potrebbe separare dal valore della carta
    iniziali = [c for c in scelti if _puo_iniziare(c, gruppo, max_iniziale)]
    iniziale = rng.choice(iniziali).nome if valori is None else _iniziale_di_valore(gruppo, iniziali, valori)
    return _aggiungi_carte([c.nome for c in scelti], altre, rng, n, k, valori), iniziale


def compiti_casuali(partite, seme=0, carte=None, formato=None, ia=IARapida, gruppi=GRUPPI, valori=None,
                    contesto=None, minimo=None):
    """`valori`: {gruppo: {nome: punti}} per mazzi competitivi; `contesto`: regole cambiate (vedi Compito);
    `minimo`: {numero di colori: carte di ogni colore} per mazzi davvero misti."""
    pool = carte or carte_predefinite()
    formato = formato or FormatoPartita()
    out = []
    for i in range(partite):
        rng = random.Random(f"casuali {seme} {i}")
        g = (rng.choice(gruppi), rng.choice(gruppi))
        mazzi = tuple(mazzo_casuale(x, pool, rng, valori=valori and valori[x], max_iniziale=formato.max_iniziale,
                                    radura=formato.radura, minimo=(minimo or {}).get(len(colori(x)), 0)) for x in g)
        out.append(Compito(formato, mazzi, seme * 1_000_003 + i, ia, carte=carte, contesto=contesto,
                           etichetta=g))
    return out


def gioca_casuali(partite, seme=0, carte=None, formato=None, ia=IARapida, gruppi=GRUPPI, processi=4,
                  valori=None, contesto=None, minimo=None):
    """Una riga per partita: gruppi, mazzi, vincitore, primo, misure, carte viste in mano e carte giocate."""
    compiti = compiti_casuali(partite, seme, carte, formato, ia, gruppi, valori, contesto, minimo)
    return [{"gruppi": list(c.etichetta), "mazzi": [list(m[0]) for m in c.mazzi], "iniziali": [m[1] for m in c.mazzi],
             "vincitore": e.vincitore, "primo": e.primo, "misure": e.misure,
             "mani": [sorted(set(m)) for m in e.dati_carte.get("mani", ((), ()))],
             "giocate": [sorted(set(m)) for m in e.dati_carte.get("giocate", ((), ()))]}
            for c, e in zip(compiti, esegui(compiti, processi))]


def _inversa(a):
    """Inversa di una matrice quadrata, con pivot parziale."""
    n = len(a)
    m = [list(r) + [1.0 if i == j else 0.0 for j in range(n)] for i, r in enumerate(a)]
    for i in range(n):
        k = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[k] = m[k], m[i]
        d = m[i][i]
        m[i] = [x / d for x in m[i]]
        for r in range(n):
            if r != i and m[r][i]:
                f = m[r][i]
                m[r] = [x - f * y for x, y in zip(m[r], m[i])]
    return [r[n:] for r in m]


def _stima(righe, cresta=1.0):
    """(posizioni, coefficienti, covarianza) dei minimi quadrati, in frazione di vittoria per unità."""
    nomi = sorted({k for x, _ in righe for k in x})
    pos = {k: i for i, k in enumerate(nomi)}
    n = len(nomi)
    xtx = [[0.0] * n for _ in range(n)]
    xty = [0.0] * n
    for x, y in righe:
        voci = [(pos[k], v) for k, v in x.items() if v]
        for i, v in voci:
            xty[i] += v * y
            for j, w in voci:
                xtx[i][j] += v * w
    for i in range(n):
        xtx[i][i] += cresta
    inv = _inversa(xtx)
    beta = [sum(inv[i][j] * xty[j] for j in range(n)) for i in range(n)]
    sse = sum((y - sum(beta[pos[k]] * v for k, v in x.items())) ** 2 for x, y in righe)
    s2 = sse / max(1, len(righe) - n)
    return pos, beta, [[s2 * x for x in r] for r in inv]


def regressione(righe, cresta=1.0):
    """Minimi quadrati su righe (dict variabile -> valore, esito 0 o 1). Restituisce {variabile: (punti di vittoria
    per unità, margine al 95%)}. Senza intercetta: con mazzi di dimensione fissa conta la differenza tra carte."""
    pos, beta, cov = _stima(righe, cresta)
    return {k: (100 * beta[i], 196 * max(cov[i][i], 0.0) ** 0.5) for k, i in pos.items()}


@dataclass
class ValoreCarta:
    gruppo: str
    nome: str
    punti: float          # punti di vittoria per copia rispetto alla carta media del gruppo
    margine: float
    mazzi: int            # mazzi in cui compare


def _regressione_gruppo(partite, gruppo):
    """({variabile: (punti, margine)}, {variabile: mazzi}, {variabile: copie}) per i mazzi del gruppo: "c:nome" le
    copie nel mazzo, "i:nome" il Terreno iniziale, più chi inizia e il gruppo avversario. Le Radure
    restano fuori: ogni mazzo ne ha una, e una colonna costante renderebbe la stima indeterminata."""
    senza = {c.nome for c in carte_predefinite().values() if c.iniziale}
    righe, presenze, copie = [], {}, {}
    for p in partite:
        if p["vincitore"] is None:
            continue
        for s in (0, 1):
            if p["gruppi"][s] != gruppo:
                continue
            x = {}
            for n in p["mazzi"][s]:
                x["c:" + n] = x.get("c:" + n, 0) + 1
            for n in senza:
                x.pop("c:" + n, None)
            if "iniziali" in p and p["iniziali"][s] not in senza:
                x["i:" + p["iniziali"][s]] = 1
            for k, v in x.items():
                presenze[k] = presenze.get(k, 0) + 1
                copie[k] = copie.get(k, 0) + v
            x["primo"] = 1 if p["primo"] == s else -1
            x["contro " + p["gruppi"][1 - s]] = 1
            righe.append((x, 1 if p["vincitore"] == s else 0))
    return _stima(righe), presenze, copie


def _valori(r, gruppo, prefisso):
    """I ValoreCarta delle variabili con quel prefisso, come differenza dalla media (pesata sulle copie); il margine è
    quello della differenza, non del coefficiente da solo."""
    (pos, beta, cov), presenze, copie = r
    chiavi = [k for k in pos if k.startswith(prefisso)]
    if not chiavi:
        return []
    tot = sum(copie[k] for k in chiavi)
    peso = [(pos[k], copie[k] / tot) for k in chiavi]
    media = sum(beta[i] * w for i, w in peso)
    con_media = {k: sum(cov[pos[k]][i] * w for i, w in peso) for k in chiavi}
    var_media = sum(w * sum(cov[i][j] * v for j, v in peso) for i, w in peso)
    return sorted((ValoreCarta(gruppo, k[len(prefisso):], 100 * (beta[pos[k]] - media),
                               196 * max(cov[pos[k]][pos[k]] - 2 * con_media[k] + var_media, 0.0) ** 0.5, presenze[k])
                   for k in chiavi), key=lambda v: -v.punti)


def valori_carte(partite, gruppo):
    """I ValoreCarta di un gruppo, dal più forte, a parità di Terreno iniziale, di chi inizia e di avversario."""
    return _valori(_regressione_gruppo(partite, gruppo), gruppo, "c:")


def valori_iniziali(partite, gruppo):
    """Quanto vale ogni Terreno come iniziale, in più del suo valore nel mazzo, rispetto alla media del gruppo."""
    return _valori(_regressione_gruppo(partite, gruppo), gruppo, "i:")


def tutti_i_valori(partite, gruppo):
    """(valori_carte, valori_iniziali) con una sola regressione."""
    r = _regressione_gruppo(partite, gruppo)
    return _valori(r, gruppo, "c:"), _valori(r, gruppo, "i:")


def restringi(valori):
    """Stima empirica di Bayes: con centinaia di carte molti valori alti sono rumore. Ogni valore è moltiplicato per
    t2 / (t2 + s2), dove s2 è la varianza della stima e t2 quella vera, stimata dai valori stessi."""
    if not valori:
        return []
    s2 = [(v.margine / 1.96) ** 2 for v in valori]
    pesi = [1 / x if x else 1e9 for x in s2]
    t2 = max(0.0, sum(w * (v.punti ** 2 - x) for w, v, x in zip(pesi, valori, s2)) / sum(pesi))
    return [ValoreCarta(v.gruppo, v.nome, v.punti * t2 / (t2 + x) if t2 + x else v.punti, v.margine, v.mazzi)
            for v, x in zip(valori, s2)]


def valori_competitivi(partite, gruppi=GRUPPI):
    """{gruppo: {nome: punti, "iniziale:nome": punti}} da passare a `mazzo_casuale` e `gioca_casuali`."""
    out = {}
    for g in gruppi:
        carte, inizi = tutti_i_valori(partite, g)
        out[g] = {v.nome: v.punti for v in restringi(carte)}
        out[g] |= {"iniziale:" + v.nome: v.punti for v in restringi(inizi)}
    return out


def mazzo_migliore(valori, gruppo, carte, terreni=7, creature=12, n=30):
    """(nomi, Terreno iniziale): la Radura e le carte di valore più alto, con almeno `creature` creature."""
    ordine = [v for v in sorted(valori, key=lambda v: (-v.punti, v.nome)) if not carte[v.nome].iniziale]
    nomi = [radura_di(gruppo, carte)]
    nomi += [v.nome for v in ordine if carte[v.nome].tipo == "Terreno"][:terreni - 1]
    altre = [v.nome for v in ordine if carte[v.nome].tipo != "Terreno"]

    def riempi(elenco, limite):
        for x in elenco:
            while len(nomi) < limite and nomi.count(x) < _massimo_copie(carte[x]):
                nomi.append(x)
    riempi([x for x in altre if carte[x].tipo == "Creatura"], terreni + creature)
    riempi(altre, n)
    return nomi, nomi[0]
