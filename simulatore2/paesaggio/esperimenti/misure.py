"""Task 20: le misure dell'esperienza di gioco (tabella del piano), per partita e aggregate."""
import math
import statistics
from collections import Counter
from dataclasses import dataclass, field

SOGLIA_RIMONTA = 8          # vita di svantaggio a metà partita
TURNI_STALLO = 10           # turni di fila senza variazione di vita di nessuno dei due
QUARTO_TURNO = 4
MAX_TERRENI_ROVINATA = 1


def margine95(vittorie, n):
    """Margine di errore al 95% sulla percentuale di vittorie, in punti percentuali."""
    if n <= 0:
        return 100.0
    p = vittorie / n
    return 1.96 * math.sqrt(p * (1 - p) / n) * 100


def _fine(motivo):
    if motivo.startswith("1.10"):
        return "vita"
    if motivo.startswith("1.11"):
        return "mazzo"
    if motivo.startswith("1.12"):
        return "pareggio"
    if motivo.startswith("1.2") or motivo.startswith("1.13"):
        return "testo"
    if motivo.startswith("ciclo"):
        return "ciclo"
    if motivo.startswith("conflitto"):
        return "conflitto"
    return "turni"


def _stallo(reg):
    """True se per TURNI_STALLO turni di fila la vita dei due giocatori non cambia."""
    corsa, prima = 0, [22, 22] if not reg else None
    for t in reg:
        if prima is not None and t["vita"] == prima:
            corsa += 1
            if corsa >= TURNI_STALLO:
                return True
        else:
            corsa = 0
        prima = t["vita"]
    return False


def _tensione(reg, vincitore):
    """(quante volte cambia chi è avanti di vita, frazione della partita dopo la quale chi vince resta sempre avanti)."""
    cambi, avanti, ultimo = 0, None, 0
    for n, t in enumerate(reg):
        a, b = t["vita"]
        chi = None if a == b else (0 if a > b else 1)
        if chi is not None and chi != avanti:
            cambi += avanti is not None
            avanti = chi
        if vincitore is not None and chi != vincitore:
            ultimo = n + 1
    return cambi + 0, (ultimo / len(reg) if reg and vincitore is not None else None)


def misure_partita(esito):
    """Misure di una partita dal suo registro (vedi `Registro` per lo schema dei turni)."""
    reg = esito.registro
    durata = tuple(sum(1 for t in reg if t["giocatore"] == g) for g in (0, 1))
    vuoti = sum(1 for t in reg if t.get("vuoto"))
    rovinata = []
    for g in (0, 1):
        suoi = [t for t in reg if t["giocatore"] == g]
        rovinata.append(None if len(suoi) < QUARTO_TURNO else suoi[QUARTO_TURNO - 1]["terreni"] <= MAX_TERRENI_ROVINATA)
    rimonta = None
    if reg and esito.vincitore is not None:
        meta = reg[len(reg) // 2]["vita"]
        sotto = [g for g in (0, 1) if meta[1 - g] - meta[g] >= SOGLIA_RIMONTA]
        if sotto:
            rimonta = esito.vincitore == sotto[0]
    cambi, deciso = _tensione(reg, esito.vincitore)
    return {
        "cambi_testa": cambi,
        "deciso": deciso,
        "durata": durata,
        "primo_vince": None if esito.vincitore is None else esito.vincitore == esito.primo,
        "turni_a_vuoto": (vuoti, len(reg)),
        "rovinata_dal_mana": tuple(rovinata),
        "rimonta": rimonta,
        "interazione": sum(1 for t in reg if any(v["tipo"] == "difesa" for v in t["voci"])),
        "fine": _fine(esito.motivo),
        "vincitore": esito.vincitore,
        "stallo": _stallo(reg),
    }


def aggrega(lista):
    """Aggrega le misure di molte partite (lista di dict di `misure_partita`)."""
    n = len(lista)
    if n == 0:
        return {"partite": 0}
    durate = [d for m in lista for d in m["durata"]]
    decisi = [m for m in lista if m["primo_vince"] is not None]
    vuoti = sum(m["turni_a_vuoto"][0] for m in lista)
    turni = sum(m["turni_a_vuoto"][1] for m in lista)
    rov = [x for m in lista for x in m["rovinata_dal_mana"] if x is not None]
    rim = [m["rimonta"] for m in lista if m["rimonta"] is not None]
    fine = Counter(m["fine"] for m in lista)
    return {
        "partite": n,
        "durata_mediana": statistics.median(durate),
        "primo_vince_pct": 100.0 * sum(1 for m in decisi if m["primo_vince"]) / len(decisi) if decisi else None,
        "primo_vince_margine": margine95(sum(1 for m in decisi if m["primo_vince"]), len(decisi)) if decisi else None,
        "turni_a_vuoto_pct": 100.0 * vuoti / turni if turni else 0.0,
        "mana_rovinato_pct": 100.0 * sum(rov) / len(rov) if rov else 0.0,
        "rimonte_pct": 100.0 * sum(rim) / len(rim) if rim else None,
        "rimonte_campione": len(rim),
        "interazione_media": sum(m["interazione"] for m in lista) / n,
        "cambi_testa_media": sum(m.get("cambi_testa", 0) for m in lista) / n,
        "deciso_pct": 100.0 * statistics.mean(dec) if (dec := [m["deciso"] for m in lista
                                                               if m.get("deciso") is not None]) else None,
        "stallo_pct": 100.0 * sum(1 for m in lista if m.get("stallo")) / n,
        "fine": {k: 100.0 * v / n for k, v in sorted(fine.items())},
    }


@dataclass
class StatCarta:
    partite_in_mano: int = 0
    partite_giocata: int = 0
    vittorie_quando_giocata: int = 0
    scatti_per_keyword: dict = field(default_factory=dict)


def statistiche_carte(esiti):
    """Per ogni carta: in quante partite è stata in mano, in quante giocata, con quante vittorie del giocatore che
    l'ha giocata, e quante volte una creatura con una keyword è entrata, ha attaccato o difeso. È una correlazione,
    non una causa: le cause si misurano con `confronto_ab`."""
    out = {}
    for e in esiti:
        d = e.dati_carte
        if not d:
            continue
        for g in (0, 1):
            for nome in d["mani"][g]:
                out.setdefault(nome, StatCarta()).partite_in_mano += 1
            for nome in d["giocate"][g]:
                s = out.setdefault(nome, StatCarta())
                s.partite_giocata += 1
                if e.vincitore == g:
                    s.vittorie_quando_giocata += 1
        for (nome, kw), n in d["scatti"].items():
            s = out.setdefault(nome, StatCarta())
            s.scatti_per_keyword[kw] = s.scatti_per_keyword.get(kw, 0) + n
    return out
