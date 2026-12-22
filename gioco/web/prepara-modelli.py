"""Dalle illustrazioni ai modelli delle creature: python3 prepara-modelli.py CARTELLA_RITAGLI [nomi...]

CARTELLA_RITAGLI/<carta>.png è il ritaglio della figura (bianco = figura), della misura dell'illustrazione. Per ogni creatura scrive
  arte/<carta>.c.webp  la figura con lo sfondo trasparente, colori allargati oltre il bordo
  arte/<carta>.f.webp  la forma: quanto sporge ogni punto, da 0 (bordo) a 255
e in src/dati/modelli.json misure, snodi e carattere. Snodi e carattere si scrivono a mano in src/dati/snodi.json, in centesimi
dell'illustrazione; i ritagli si correggono lì con "solo" (riquadro da tenere) e "via" (riquadri da togliere)."""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

QUI = Path(__file__).parent
ARTE = QUI.parent.parent / "assets" / "illustrazioni"
ALTEZZA = 560                                                       # pixel della figura, al massimo


def pulisci(m, q):
    """Toglie i riquadri esclusi e le briciole staccate dal corpo."""
    h, w = m.shape
    if q.get("solo"):
        x0, y0, x1, y1 = (np.array(q["solo"]) / 100 * [w, h, w, h]).round().astype(int)
        k = np.zeros_like(m)
        k[y0:y1, x0:x1] = m[y0:y1, x0:x1]
        m = k
    for v in q.get("via", []):
        x0, y0, x1, y1 = (np.array(v) / 100 * [w, h, w, h]).round().astype(int)
        m[y0:y1, x0:x1] = 0
    n, et, st, _ = cv2.connectedComponentsWithStats((m > .4).astype("uint8"), connectivity=8)
    if n > 2:
        grande = st[1:, cv2.CC_STAT_AREA].max()
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] < grande * q.get("briciole", .02):
                m[cv2.dilate((et == i).astype("uint8"), np.ones((9, 9))) > 0] = 0
    return m


def forma(m, luce, prof, gonfia):
    """Quanto sporge: gonfia verso il centro della sagoma, con il rilievo della profondità e un po' di quello della pittura."""
    pieno = (m > .5).astype("uint8")
    d = cv2.distanceTransform(pieno, cv2.DIST_L2, 5)
    r = max(6.0, min(d.max(), .16 * max(m.shape)))
    k = np.clip(d / r, 0, 1)
    z = np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)) * (r / (.16 * max(m.shape))) ** .5
    dentro = pieno > 0
    lo, hi = np.percentile(prof[dentro], (4, 96))
    p = np.clip((prof - lo) / (hi - lo + 1e-6), 0, 1)
    p = cv2.GaussianBlur(p, (0, 0), m.shape[0] / 90)
    chiaro = cv2.GaussianBlur(luce, (0, 0), 1.6) - cv2.GaussianBlur(luce, (0, 0), m.shape[0] / 28)
    z = z * (.62 + .38 * p) * gonfia + np.clip(chiaro, -.25, .25) * .10 * np.minimum(1, k * 3)
    z = cv2.GaussianBlur(np.clip(z, 0, 1) * dentro, (0, 0), 1.3)
    return z


def modello(nome, ritagli, q):
    im = cv2.imread(str(ARTE / f"{nome}.webp")).astype("float32") / 255
    if q.get("chiaro"):                                                # figure troppo buie per stare sul tavolo: solo la luce, non le tinte
        su = im.max(2, keepdims=True).clip(1e-3)
        im = im * su ** (q["chiaro"] - 1)
    m = cv2.imread(str(ritagli / f"{nome}.png"), 0).astype("float32") / 255
    h, w = im.shape[:2]
    if m.shape != (h, w):
        m = cv2.resize(m, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    m = pulisci(m, q)
    ys, xs = np.nonzero(m > .5)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    lato = round(.05 * max(y1 - y0, x1 - x0)) + 4
    tagliata = y1 >= h - 3                                          # la figura continua sotto il quadro
    a, b, c, e = x0 - lato, y0 - lato, x1 + lato, y1 + (0 if tagliata else lato)
    pad = [max(0, -b), max(0, e - h), max(0, -a), max(0, c - w)]
    im, m = (cv2.copyMakeBorder(x, *pad, t) for x, t in ((im, cv2.BORDER_REPLICATE), (m, cv2.BORDER_CONSTANT)))
    a, c, b, e = a + pad[2], c + pad[2], b + pad[0], e + pad[0]
    prof = cv2.imread(str(QUI / "rilievi" / f"{nome}.webp"))[..., 2].astype("float32") / 255
    prof = cv2.copyMakeBorder(cv2.resize(prof, (w, h), interpolation=cv2.INTER_CUBIC), *pad, cv2.BORDER_REPLICATE)
    im, m, prof = im[b:e, a:c], m[b:e, a:c], prof[b:e, a:c]
    k = min(ALTEZZA / max(im.shape[:2]), 2.0)
    mis = (round(im.shape[1] * k), round(im.shape[0] * k))
    im, m, prof = (cv2.resize(x, mis, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC) for x in (im, m, prof))
    # colori del bordo: quelli del punto interno più vicino, così lo sfondo non sbava
    sicuro = (cv2.erode(m, np.ones((3, 3))) > .82).astype("uint8")
    _, et = cv2.distanceTransformWithLabels(1 - sicuro, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    yy, xx = np.nonzero(sicuro)
    da = np.zeros((et.max() + 1, 2), int)
    da[et[yy, xx]] = np.stack([yy, xx], 1)
    vicino = im[da[et][..., 0], da[et][..., 1]]
    peso = np.clip((m - .55) / .4, 0, 1)[..., None]
    col = im * peso + cv2.GaussianBlur(vicino, (0, 0), 1.2) * (1 - peso)
    alfa = np.clip((m - .28) / .5, 0, 1)
    alfa = alfa * alfa * (3 - 2 * alfa)
    luce = cv2.cvtColor(col.clip(0, 1).astype("float32"), cv2.COLOR_BGR2GRAY)
    z = forma(m, luce, prof, q.get("gonfia", 1))
    fuori = QUI / "arte"
    fuori.mkdir(exist_ok=True)
    cv2.imwrite(str(fuori / f"{nome}.c.webp"), (np.dstack([col, alfa]).clip(0, 1) * 255).round().astype("uint8"), [cv2.IMWRITE_WEBP_QUALITY, 84])
    f = cv2.resize(z, (round(mis[0] / 2), round(mis[1] / 2)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(fuori / f"{nome}.f.webp"), (f.clip(0, 1) * 255).round().astype("uint8"), [cv2.IMWRITE_WEBP_QUALITY, 97])
    # snodi: da centesimi dell'illustrazione a frazioni della figura (y in su)
    X = lambda x: round((x / 100 * w + pad[2] - a) / (c - a), 4)
    Y = lambda y: round(1 - (y / 100 * h + pad[0] - b) / (e - b), 4)
    R = lambda r: round(r / 100 * w / (c - a), 4)
    snodi = [[s[0], X(s[1]), Y(s[2]), X(s[3]), Y(s[4]), R(s[5]), *s[6:]] for s in q.get("snodi", [])]
    piede = 0.0 if tagliata else round(1 - (y1 + pad[0] - b) / (e - b), 4)
    return {"a": round(mis[0] / mis[1], 4), "h": q.get("alto", 1.0), "c": q.get("carattere", "vivo"), "s": snodi, "p": piede,
            **({"t": 1} if tagliata else {}), **({"v": q["vola"]} if q.get("vola") else {}), **({"g": q["gira"]} if q.get("gira") else {})}


def main():
    ritagli = Path(sys.argv[1])
    a_mano = json.loads((QUI / "src/dati/snodi.json").read_text(encoding="utf-8"))
    f = QUI / "src/dati/modelli.json"
    tutti = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for nome in sys.argv[2:] or list(a_mano):
        if not (ritagli / f"{nome}.png").exists():
            print("manca il ritaglio di", nome)
            continue
        tutti[nome] = modello(nome, ritagli, a_mano.get(nome, {}))
    f.write_text("{" + ",\n".join(json.dumps(k) + ":" + json.dumps(v, separators=(",", ":")) for k, v in sorted(tutti.items())) + "}\n", encoding="utf-8")
    print(len(tutti), "modelli")


if __name__ == "__main__":
    main()
