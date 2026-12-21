"""Task 21: la diagnosi automatica. Segnala carte rotte, inefficaci o inutili, configurazioni lente e conflitti tra
regole, ciascuno con un seme che mostra il caso e i numeri delle regole coinvolte."""
import dataclasses
from dataclasses import dataclass, field

from ..registro_partita import EVENTI
from .ab import Variante, confronto_ab
from .esegui import carte_predefinite
from .misure import statistiche_carte

SOGLIA_ROTTA = 10.0           # punti di vittoria in più rispetto alla carta neutra
SOGLIA_INEFFICACE = 2.0       # punti sotto i quali la carta non sposta la vittoria
SOGLIA_COPPIA = 0.70          # quota delle vittorie del mazzo in cui due carte compaiono insieme
SOGLIA_INUTILE = 0.05         # quota di partite in cui, avendola in mano, la si gioca
MIN_VITTORIE_COPPIA = 30
PARTITE_PER_REGOLE = 10000    # sotto questa soglia non si dichiara che una regola non scatta mai
DURATA_OBIETTIVO = (8, 14)
GRAVITA = {"contraddittoria": 0, "rotta": 1, "lenta": 2, "inutile": 3, "inefficace": 4}
KEYWORD = ("Dolore", "Doppio colpo", "Drenaggio", "Furiosa", "Furtivo", "Incorruttibile", "Indistruttibile",
           "Letale", "Marino", "Ossessione", "Pacifizzata", "Primo colpo", "Sorpassare", "Trascendenza",
           "Viaggiare", "Comitato")
REGOLE_ATTESE = tuple(sorted({r for _, r in EVENTI.values()} | {"4.20", "6.2", "6.4"}))


@dataclass
class Segnalazione:
    tipo: str                  # rotta, inefficace, inutile, lenta, contraddittoria
    oggetto: str
    numeri: dict
    seme_esempio: object
    regole: tuple = ()


@dataclass
class AbCarta:
    """Il confronto di una carta con una carta neutra dello stesso costo, in un mazzo."""
    mazzo: str
    perc_con: float
    perc_neutra: float
    differenza: float          # perc_con meno perc_neutra, in punti
    margine: float
    partite: int


@dataclass
class DatiDiagnosi:
    esiti: list = field(default_factory=list)            # Riassunto delle partite giocate
    ab_carte: dict = field(default_factory=dict)         # nome carta -> [AbCarta, ...]
    configurazioni: dict = field(default_factory=dict)   # etichetta -> misure aggregate (di `aggrega`)
    min_in_mano: int = 30                                # campione minimo per dichiarare una carta inutile
    partite_per_regole: int = PARTITE_PER_REGOLE
    carte: object = None


def carta_neutra(carta):
    """Una creatura semplice con lo stesso costo della carta, con attacco e vita pari al costo totale (almeno 1)."""
    c = max(1, carta.costo_totale)
    return dataclasses.replace(carta, nome=f"Neutra {c} {'-'.join(sorted(carta.costo))}", tipo="Creatura",
                               attacco=c, vita=c, testo="", alias=(), sottotipi=(), slot=0, difensiva=False,
                               produzione={}, stato="definitiva")


def ab_carta(nome, mazzo, avversari, carte, partite, ia, semi=None, processi=4, formato=None, etichetta="mazzo"):
    """Confronto A/B di una carta: il mazzo con la carta contro lo stesso mazzo con ogni sua copia sostituita da una
    carta neutra dello stesso costo, con gli stessi semi."""
    neutra = carta_neutra(carte[nome])
    nomi, terreno = mazzo
    senza = [neutra.nome if n == nome else n for n in nomi]
    pool = {**carte, neutra.nome: neutra}
    r = confronto_ab(Variante("con", mazzo=(list(nomi), terreno), carte=pool),
                     Variante("neutra", mazzo=(senza, terreno), carte=pool), avversari, partite, ia, semi, processi,
                     formato)
    return AbCarta(etichetta, r.perc_a, r.perc_b, r.perc_a - r.perc_b, r.margine, r.partite)


def _vittorie_per_mazzo(esiti):
    """{starter: [esiti vinti]} per le partite con etichetta (a, b, posto di a) della matrice."""
    out = {}
    for e in esiti:
        et = e.etichetta
        if not (isinstance(et, tuple) and len(et) == 3 and isinstance(et[0], str)) or e.vincitore is None:
            continue
        mazzo = et[0] if e.vincitore == et[2] else et[1]
        out.setdefault(mazzo, []).append(e)
    return out


def diagnosi(dati):
    """Le segnalazioni, ordinate per gravità, con le soglie del piano."""
    carte = dati.carte or carte_predefinite()
    seg = []
    # Contraddittoria: ogni ConflittoRegole sollevato dal motore.
    gruppi = {}
    for e in dati.esiti:
        if getattr(e, "conflitto", None):
            seme, regole, descrizione = e.conflitto
            gruppi.setdefault(tuple(regole), []).append((seme, descrizione))
    for regole, casi in gruppi.items():
        seg.append(Segnalazione("contraddittoria", " e ".join(regole), {"casi": len(casi), "descrizione": casi[0][1]},
                                casi[0][0], regole))
    # Rotta e inefficace dal confronto con la carta neutra.
    for nome, lista in dati.ab_carte.items():
        if any(a.differenza >= SOGLIA_ROTTA for a in lista):
            peggiore = max(lista, key=lambda a: a.differenza)
            seg.append(Segnalazione("rotta", nome, {"differenza": peggiore.differenza, "margine": peggiore.margine,
                                                    "mazzo": peggiore.mazzo, "partite": peggiore.partite}, None))
        elif lista and all(abs(a.differenza) < SOGLIA_INEFFICACE for a in lista):
            seg.append(Segnalazione("inefficace", nome, {"differenza_massima": max(abs(a.differenza) for a in lista),
                                                         "mazzi": [a.mazzo for a in lista]}, None))
    # Rotta: coppie di carte in più del 70% delle vittorie di un mazzo.
    for mazzo, vinte in _vittorie_per_mazzo(dati.esiti).items():
        if len(vinte) < MIN_VITTORIE_COPPIA:
            continue
        presenze = {}
        for e in vinte:
            vincente = e.dati_carte["giocate"][e.vincitore]
            giocate = sorted(n for n in vincente if n in carte and carte[n].tipo != "Terreno")
            for i, a in enumerate(giocate):
                for b in giocate[i + 1:]:
                    presenze.setdefault((a, b), []).append(e.seme)
        for (a, b), semi in sorted(presenze.items()):
            quota = len(semi) / len(vinte)
            if quota > SOGLIA_COPPIA:
                seg.append(Segnalazione("rotta", f"{a} con {b}", {"vittorie_con_la_coppia": 100.0 * quota,
                                                                  "mazzo": mazzo, "vittorie": len(vinte)}, semi[0]))
    # Inutile: carta in mano ma quasi mai giocata.
    stat = statistiche_carte(dati.esiti)
    for nome, s in sorted(stat.items()):
        if nome in carte and s.partite_in_mano >= dati.min_in_mano and carte[nome].tipo != "Terreno" \
                and s.partite_giocata / s.partite_in_mano < SOGLIA_INUTILE:
            seme = next((e.seme for e in dati.esiti if nome in (e.dati_carte or {"mani": [[], []]})["mani"][0]
                         or nome in (e.dati_carte or {"mani": [[], []]})["mani"][1]), None)
            seg.append(Segnalazione("inutile", nome, {"partite_in_mano": s.partite_in_mano,
                                                      "partite_giocata": s.partite_giocata,
                                                      "percentuale_giocata": 100.0 * s.partite_giocata / s.partite_in_mano},
                                    seme))
    # Inutile: keyword o regola che non scatta mai (solo con un campione grande).
    if len(dati.esiti) >= dati.partite_per_regole:
        viste_kw = {kw for e in dati.esiti for (_, kw) in (e.dati_carte or {}).get("scatti", {})}
        viste_regole = {r for e in dati.esiti for r in (e.dati_carte or {}).get("regole", {})}
        for kw in KEYWORD:
            if kw not in viste_kw:
                seg.append(Segnalazione("inutile", f"keyword {kw}", {"partite": len(dati.esiti)}, None))
        for r in REGOLE_ATTESE:
            if r not in viste_regole:
                seg.append(Segnalazione("inutile", f"regola {r}", {"partite": len(dati.esiti)}, None, (r,)))
    # Lenta: durata sopra l'obiettivo e partite in stallo.
    from .misure import aggrega
    configurazioni = dict(dati.configurazioni)
    if dati.esiti:
        configurazioni.setdefault("partite giocate", aggrega([e.misure for e in dati.esiti]))
    for nome, m in configurazioni.items():
        if m.get("durata_mediana", 0) > DURATA_OBIETTIVO[1]:
            seg.append(Segnalazione("lenta", nome, {"durata_mediana": m["durata_mediana"],
                                                    "obiettivo": list(DURATA_OBIETTIVO)}, None))
        if m.get("stallo_pct", 0) > 0:
            seme = next((e.seme for e in dati.esiti if e.misure.get("stallo")), None)
            seg.append(Segnalazione("lenta", f"{nome}: partite in stallo", {"stallo_pct": m["stallo_pct"]}, seme))
    seg.sort(key=lambda s: (GRAVITA[s.tipo], s.oggetto))
    return seg
