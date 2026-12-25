"""Dal WebP delle reti (rilievi/) a quello che usa il gioco: arte/<carta>.r.webp e src/dati/rilievi.json.

`<carta>.r.webp` è grigio e largo il doppio: a sinistra la profondità, a destra il ritaglio della figura.
In rilievi.json, per ogni file:
  t  [x0, y0, x1, y1]: la parte di dipinto dentro la tavoletta, in frazioni. La figura la riempie e sporge un po' sopra.
  s  1 se la figura si stacca bene dal fondo e può uscire dalla cornice, 0 altrimenti.
  p  [cima, piega, fondo]: solo per i Terreni, le righe del dipinto in cima al fondale, dove comincia il suolo, e in basso.
Le correzioni a occhio stanno in src/dati/rilievi-a-mano.json e vincono."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

QUI = Path(__file__).parent
ASPETTO = {"creatura": 1.16 / 1.60, "struttura": 1.42 / 1.38}      # finestre delle tavolette (tre/tavoletta.js)


def riquadro(m):
    """(x0, y0, x1, y1, qualità) della figura: qualità alta se è compatta, netta e non minuscola."""
    piena = m > .5
    if piena.mean() < .012:
        return None
    ys, xs = np.nonzero(piena)
    h, w = m.shape
    x0, x1 = np.percentile(xs, (.8, 99.2)) / w
    y0, y1 = np.percentile(ys, (.6, 99.4)) / h
    netta = 1 - ((m > .15) & (m < .85)).sum() / max(1, (m > .15).sum())
    return float(x0), float(y0), float(x1), float(y1), float(netta)


def tavoletta(b, fuoco, w, h, asp):
    """La finestra sul dipinto. Con una figura netta la inquadra stretta; altrimenti segue il punto focale."""
    k = asp * h / w                                                 # larghezza in frazioni per un'altezza di 1
    if b:
        x0, y0, x1, y1, _ = b
        alt = max((y1 - y0) / 1.05, (x1 - x0) / 1.08 / k, .42)
        alt = min(alt, 1.0, 1 / k)
        cx, giu = (x0 + x1) / 2, y1 + .05 * alt
        if (y1 - y0) < alt * .8:                                    # figura bassa: resta un po' di aria sopra
            giu = min(1.0, (y0 + y1) / 2 + alt * .56)
    else:
        alt = min(.82, 1 / k)
        cx, giu = fuoco[0], fuoco[1] + alt / 2
    larg = alt * k
    giu = min(1.0, max(alt, giu))
    cx = min(1 - larg / 2, max(larg / 2, cx))
    return [round(float(v), 3) for v in (cx - larg / 2, giu - alt, cx + larg / 2, giu)]


def piega(d, b):
    """La riga dove comincia il suolo: il salto di profondità più forte, o il piede della figura."""
    righe = np.convolve(np.median(d, 1), np.ones(9) / 9, "same")
    h = len(righe)
    salto = np.gradient(righe)
    salto[:int(h * .35)] = 0
    salto[int(h * .82):] = 0
    r = float(np.argmax(salto) / h) + .02
    if b and b[4] > .6 and b[3] > .4:
        r = max(r, min(.8, b[3] - .02))
    return min(.8, max(.45, r))


def main():
    arte = json.loads((QUI / "src/dati/arte.json").read_text())
    elenco = json.loads((QUI / "../../carte-testi.json").read_text())["carte"]
    carte = {c["name"]: c["kind"] for c in elenco}
    a_mano = json.loads((QUI / "src/dati/rilievi-a-mano.json").read_text())
    out = {}
    for nome, a in sorted(arte.items()):
        f = QUI / "rilievi" / f"{a['f']}.webp"
        if not f.exists():
            print("manca", a["f"])
            continue
        img = Image.open(f)
        d, m = img.getchannel(0), img.getchannel(1)
        dd, mm = np.asarray(d, float) / 255, np.asarray(m, float) / 255
        b = riquadro(mm)
        tipo = carte.get(nome, "")
        stacca = bool(b and b[4] > .62)
        r = {"t": tavoletta(b if stacca else None, (a["x"], a["y"]), a["w"], a["h"],
                            ASPETTO["struttura" if tipo == "Struttura" else "creatura"]), "s": int(stacca)}
        if tipo == "Terreno":
            pi = piega(dd, b)
            r["p"] = [round(max(0, pi - .36), 3), round(pi, 3), 1]
            # nel fondale conta solo ciò che sporge rispetto al resto della riga: il suolo è già steso sul tavolo
            dd = np.clip(dd - np.percentile(dd, 25, axis=1, keepdims=True), 0, 1)
            d = Image.fromarray((np.clip(dd * 1.3, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(2))
        r.update(a_mano.get(nome, {}))
        out[a["f"]] = r
        k = 384 / max(img.size)
        s = (round(img.width * k), round(img.height * k))
        doppia = Image.new("L", (s[0] * 2, s[1]))
        doppia.paste(d.resize(s, Image.LANCZOS), (0, 0))
        netto = np.asarray(m.resize(s, Image.LANCZOS), float) / 255                 # senza aloni attorno alla figura
        netto = np.clip((netto - .3) / .4, 0, 1)
        doppia.paste(Image.fromarray((netto * netto * (3 - 2 * netto) * 255).astype("uint8")), (s[0], 0))
        doppia.convert("RGB").save(QUI / "arte" / f"{a['f']}.r.webp", quality=82, method=5)
    ordine = ("Sangue", "Luce", "Meccanico", "Mente", "Botanico")
    colori = {c["name"]: next((e for e in ordine if e in {**c["cost"], **c["produzione"]}), "Generico") for c in elenco}
    (QUI / "src/dati/carte.json").write_text(json.dumps(
        {c["name"]: {"e": colori[c["name"]], **({"l": 1} if "Leggendaria" in c["sottotipo"] or c["testo"].startswith("Leggendaria") else {})} for c in elenco},
        ensure_ascii=False, separators=(",", ":")))
    (QUI / "src/dati/rilievi.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print(len(out), "rilievi;", sum(r["s"] for r in out.values()), "figure che escono dalla cornice")


if __name__ == "__main__":
    main()
