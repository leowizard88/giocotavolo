"""Prepara le illustrazioni per il gioco web: due misure per carta e il punto focale di ognuna (src/dati/arte.json).

`python3 prepara-arte.py` dalla cartella gioco/web. I punti corretti a occhio stanno in src/dati/fuochi.json e vincono
su quelli calcolati: [x, y], oppure [x, y, alto, basso]."""
import json
import re
import unicodedata
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

QUI = Path(__file__).parent
FONTE = QUI / "../../assets/illustrazioni"
USCITA = QUI / "arte"
QUALITA = {"g": 76, "p": 84}      # più su di così il peso raddoppia e a occhio non cambia niente (prova-peso.mjs mette il tetto)


def slug(nome):
    s = unicodedata.normalize("NFD", nome.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", s)).strip("_")


def fuoco(img):
    """(x, y, alto, basso) in frazioni: centro e estensione di ciò che stacca dallo sfondo."""
    p = img.convert("RGB").resize((72, 96), Image.LANCZOS)
    a = np.asarray(p.filter(ImageFilter.GaussianBlur(1.2)), float) / 255
    h, w, _ = a.shape
    lati = np.concatenate([a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
    medio, scarto = lati.mean(0), lati.std(0) + 0.08
    dist = np.sqrt((((a - medio) / scarto) ** 2).sum(2))
    g = np.asarray(p.convert("L"), float) / 255
    gy, gx = np.gradient(g)
    bordo = np.asarray(Image.fromarray((np.hypot(gx, gy) * 255 * 2).clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(3)), float) / 255
    satura = a.max(2) - a.min(2)
    s = dist / dist.max() + 1.4 * bordo / (bordo.max() + 1e-6) + 0.4 * satura
    yy, xx = np.mgrid[0:h, 0:w]
    s = s * np.exp(-((xx / w - 0.5) / 0.36) ** 2 - ((yy / h - 0.48) / 0.42) ** 2)
    s = np.clip(s - np.percentile(s, 62), 0, None) ** 1.3
    s /= s.sum()
    cy = np.cumsum(s.sum(1))
    return (round(float((s * xx).sum() / w), 3), round(float((s * yy).sum() / h), 3),
            round(float(np.searchsorted(cy, 0.06) / h), 3), round(float(np.searchsorted(cy, 0.94) / h), 3))


def main():
    mappa = json.loads((QUI / "src/dati/illustrazioni.json").read_text())
    a_mano = json.loads((QUI / "src/dati/fuochi.json").read_text())
    USCITA.mkdir(exist_ok=True)
    out = {}
    for nome, s in sorted(mappa.items()):
        f = next((FONTE / f"{s}.{e}" for e in ("webp", "png", "jpg") if (FONTE / f"{s}.{e}").exists()), None)
        if f is None:
            print("manca", nome)
            continue
        img = Image.open(f).convert("RGB")
        x, y, su, giu = fuoco(img)
        if nome in a_mano:
            x, y, su, giu = (*a_mano[nome], su, giu)[:2] + tuple(a_mano[nome][2:] or (su, giu))
        out[nome] = {"f": s, "w": img.width, "h": img.height, "x": x, "y": y, "su": su, "giu": giu}
        for k, lato in (("g", 1100 if re.search("[★◆]", nome) else 960), ("p", 300)):      # ★ e ◆: varianti a tutta carta
            d = USCITA / f"{s}.{k}.webp"
            if not d.exists() or d.stat().st_mtime < f.stat().st_mtime:
                q = img.copy()
                q.thumbnail((lato, lato * 4 // 3) if img.height >= img.width else (10 ** 4, lato * (7 if k == "g" else 6) // 8), Image.LANCZOS)      # quelle larghe si vedono in altezza
                q.save(d, quality=QUALITA[k], method=6)
                if q.size == img.size and f.suffix == ".webp" and d.stat().st_size > 0.9 * f.stat().st_size:      # il maestro è già leggero: non si ricomprime
                    d.write_bytes(f.read_bytes())
    (QUI / "src/dati/arte.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    storte = [(n, v["x"], v["y"]) for n, v in out.items() if abs(v["x"] - 0.5) > 0.06]
    print(len(out), "illustrazioni;", len(storte), "decentrate", storte[:60])


if __name__ == "__main__":
    main()
