"""Task 21: il rapporto, un JSON con tutti i numeri e una pagina HTML leggibile."""
import html
import json
import os
from dataclasses import asdict

from .diagnosi import GRAVITA

TITOLI = {"contraddittoria": "Contraddittorie", "rotta": "Rotte", "lenta": "Lente", "inutile": "Inutili",
          "inefficace": "Inefficaci"}
SPIEGAZIONI = {
    "contraddittoria": "Il motore ha trovato due regole che impongono esiti incompatibili, o un caso che nessuna regola copre.",
    "rotta": "La carta (o la coppia) fa vincere molto più di una carta neutra dello stesso costo.",
    "lenta": "La partita dura più dell'obiettivo o si ferma senza che la vita cambi.",
    "inutile": "La carta, la keyword o la regola quasi mai entra in gioco.",
    "inefficace": "La carta non sposta la vittoria di almeno 2 punti in nessun mazzo.",
}


def _ordina(segnalazioni):
    return sorted(segnalazioni, key=lambda s: (GRAVITA[s.tipo], s.oggetto))


def scrivi_rapporto(risultati, segnalazioni, cartella):
    """Scrive rapporto.json e rapporto.html nella cartella; le segnalazioni vanno per gravità."""
    os.makedirs(cartella, exist_ok=True)
    ordinate = _ordina(segnalazioni)
    with open(os.path.join(cartella, "rapporto.json"), "w", encoding="utf-8") as f:
        json.dump({"risultati": risultati, "segnalazioni": [asdict(s) for s in ordinate]}, f, ensure_ascii=False,
                  indent=1, default=str)
    righe = ["<!DOCTYPE html><html lang='it'><head><meta charset='utf-8'><title>Rapporto del simulatore di Paesaggio</title>",
             "<style>body{font-family:sans-serif;max-width:56rem;margin:2rem auto;padding:0 1rem}"
             "table{border-collapse:collapse;width:100%}td,th{border:1px solid #bbb;padding:.3rem .5rem;text-align:left}"
             "h2{margin-top:2rem}.nota{color:#555}</style></head><body>",
             "<h1>Rapporto del simulatore di Paesaggio</h1>"]
    misure = risultati.get("misure") if isinstance(risultati, dict) else None
    if misure:
        righe.append("<h2>Misure</h2><table>")
        for k, v in misure.items():
            righe.append(f"<tr><th>{html.escape(str(k))}</th><td>{html.escape(str(v))}</td></tr>")
        righe.append("</table>")
    if not ordinate:
        righe.append("<p>Nessuna segnalazione.</p>")
    for tipo in sorted(TITOLI, key=lambda t: GRAVITA[t]):
        gruppo = [s for s in ordinate if s.tipo == tipo]
        if not gruppo:
            continue
        righe.append(f"<h2>{TITOLI[tipo]} ({len(gruppo)})</h2><p class='nota'>{html.escape(SPIEGAZIONI[tipo])}</p>"
                     "<table><tr><th>Oggetto</th><th>Numeri</th><th>Esempio</th><th>Regole</th></tr>")
        for s in gruppo:
            numeri = ", ".join(f"{k}: {v:.1f}" if isinstance(v, float) else f"{k}: {v}" for k, v in s.numeri.items())
            esempio = f"seme {s.seme_esempio}" if s.seme_esempio is not None else ""
            righe.append(f"<tr><td>{html.escape(s.oggetto)}</td><td>{html.escape(numeri)}</td>"
                         f"<td>{html.escape(esempio)}</td><td>{html.escape(', '.join(s.regole))}</td></tr>")
        righe.append("</table>")
    righe.append("</body></html>")
    with open(os.path.join(cartella, "rapporto.html"), "w", encoding="utf-8") as f:
        f.write("\n".join(righe))
