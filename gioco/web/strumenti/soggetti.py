"""L'asse, la cima e il fondo della figura in ogni illustrazione, dal ritaglio di prepara-rilievi.py (metà destra di arte/<carta>.r.webp).

Scrive src/dati/soggetti.json: per ogni carta [x, cima, fondo] in frazioni del dipinto. Le correzioni a occhio stanno in
src/dati/soggetti-a-mano.json e vincono. La carta lo usa per non coprire le teste con la targa e per centrare la figura.
Uso: python3 strumenti/soggetti.py   (servono numpy e pillow)
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

QUI = Path(__file__).resolve().parent.parent
arte = json.loads((QUI / "src/dati/arte.json").read_text())
occhio = json.loads((QUI / "src/dati/fuochi.json").read_text())
a_mano = json.loads((QUI / "src/dati/soggetti-a-mano.json").read_text())
fuori = {}
for nome, a in sorted(arte.items()):
    im = np.asarray(Image.open(QUI / f"arte/{a['f']}.r.webp").convert("L"), float) / 255
    m = im[:, im.shape[1] // 2:] > .5
    x, su, giu = a["x"], a["su"], a["giu"]
    if .004 < m.mean() < .62:
        righe, colonne = m.mean(1), m.mean(0)
        ys, xs = np.nonzero(righe > max(.012, righe.max() * .06))[0], np.nonzero(colonne > max(.012, colonne.max() * .08))[0]
        h, w = m.shape
        su, giu = ys[0] / h, (ys[-1] + 1) / h
        if nome not in occhio and abs((xs[0] + xs[-1]) / 2 / w - x) < .13:
            x = (x + (xs[0] + xs[-1]) / 2 / w) / 2
    fuori[nome] = a_mano.get(nome) or [round(float(v), 3) for v in (x, su, giu)]
(QUI / "src/dati/soggetti.json").write_text(json.dumps(fuori, ensure_ascii=False, separators=(",", ":")).replace("],", "],\n") + "\n")
print(len(fuori), "figure,", len(a_mano), "a mano")
