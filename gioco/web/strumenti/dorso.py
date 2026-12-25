"""Il dorso delle carte: da assets/card_retro.jpg a src/materia/dorso.webp.

L'originale è largo 413 punti. Qui si toglie la stella di frecce (che disegni-carta.js ridisegna in vettoriale) riempiendo il buco con pezzi
di dipinto simili, si ingrandisce con i due modelli di nitide.py e si rimettono i colori e i fiori dell'originale.
Uso: python3 strumenti/dorso.py MODELLI   (servono numpy, opencv-python-headless e openvino)
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from nitide import modello, quattro_volte, sfoca

QUI = Path(__file__).resolve().parent.parent
SU, SX, W, H = 111, 10, 1200, 1680


def buco(im):
    """La stella, più un margine per l'alone, e il puntino bianco in basso a sinistra."""
    h, w = im.shape[:2]
    cy, cx = 390 - SU, 217 - SX
    _, zone = cv2.connectedComponents((cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) < 70).astype(np.uint8), connectivity=4)
    stella = (zone == zone[cy, cx]).astype(np.uint8)
    yy, xx = np.mgrid[:h, :w]
    stella[(abs(yy - cy) > 140) | (abs(xx - cx) > 140)] = 0
    m = cv2.dilate(stella, np.ones((5, 5), np.uint8))
    punto = np.zeros_like(m)
    punto[660 - SU:692 - SU, 56 - SX:74 - SX] = 1
    return m | cv2.dilate((im.min(2) > 135).astype(np.uint8) & punto, np.ones((7, 7), np.uint8))


def riempi(im, m, b=9):
    """Copia nel buco, dal bordo verso il centro, i pezzi del dipinto più simili a quello che c'è intorno."""
    h, w = im.shape[:2]
    m, r, vol = m.astype(bool), b // 2, im.astype(np.float32)
    buona = ~cv2.dilate(m.astype(np.uint8), np.ones((b, b), np.uint8)).astype(bool)
    while m.any():
        bordo = m & cv2.dilate((~m).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        noto = cv2.boxFilter((~m).astype(np.float32), -1, (b, b))
        y, x = max(zip(*np.nonzero(bordo)), key=lambda q: noto[q])
        y, x = min(max(y, r), h - r - 1), min(max(x, r), w - r - 1)
        qui = np.s_[y - r:y + r + 1, x - r:x + r + 1]
        k = (~m[qui]).astype(np.float32)
        y0, y1, x0, x1 = max(0, y - 90), min(h, y + 91), max(0, x - 90), min(w, x + 91)
        e = cv2.matchTemplate(vol[y0:y1, x0:x1], vol[qui], cv2.TM_SQDIFF, mask=np.repeat(k[..., None], 3, 2))
        by, bx = np.arange(e.shape[0]) + y0 + r, np.arange(e.shape[1]) + x0 + r
        e = np.where(buona[np.ix_(by, bx)], e, 1e18) + ((by[:, None] - y) ** 2 + (bx[None] - x) ** 2) * k.sum() * .06
        j, i = np.unravel_index(e.argmin(), e.shape)
        q = m[qui].copy()
        vol[qui][q] = vol[by[j] - r:by[j] + r + 1, bx[i] - r:bx[i] + r + 1][q]
        m[qui] = False
    return vol.astype(np.uint8)


def componi(base, dipinta, foto):
    misura = lambda i, come: cv2.resize(i, (W, H), interpolation=come).astype(np.float32)
    b = misura(cv2.fastNlMeansDenoisingColored(base, None, 2, 5, 5, 15), cv2.INTER_CUBIC)
    a, r = misura(dipinta, cv2.INTER_AREA), misura(foto, cv2.INTER_AREA)
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    # nel fregio in alto il modello da illustrazione inventa una faccia: lì vale l'altro
    e = np.clip((1 - np.hypot((xx - W * .5) / (W * .21), (yy - H * .09) / (H * .17))) * 5, 0, 1)[..., None]
    a = a * (1 - e) + r * e
    o = a + sfoca(b, 14) - sfoca(a, 14)
    o += .75 * ((sfoca(b, 1.2) - sfoca(b, 14)) - (sfoca(o, 2.6) - sfoca(o, 14))) + .45 * (r - sfoca(r, 2.2))
    asse = round(W * 207.5 / 413)                                            # il fregio è simmetrico, come nell'originale
    specchio = o.copy()
    specchio[:, 2 * asse - W:asse] = o[:, asse:][:, ::-1]
    k = (np.clip((xx - W * .215) / 40, 0, 1) * np.clip((H * .30 - yy) / 60, 0, 1) * (xx < asse))[..., None]
    o = o * (1 - k) + specchio * k
    n = sfoca(np.random.default_rng(3).normal(0, 1, (H, W)).astype(np.float32), .8)
    hsv = cv2.cvtColor(np.clip(o + (n / n.std() * 2)[..., None], 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] *= 1.12
    return cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)


if __name__ == "__main__":
    im = cv2.imread(str(QUI.parent.parent / "assets/card_retro.jpg"))[SU:700, SX:423]     # solo il dipinto, senza bordo nero
    base = riempi(im, buco(im))
    dipinta = quattro_volte(modello(sys.argv[1], "realesrgan-x4plus-anime"), cv2.fastNlMeansDenoisingColored(base, None, 4, 8, 5, 15))
    foto = quattro_volte(modello(sys.argv[1]), base)
    cv2.imwrite(sys.argv[2] if len(sys.argv) > 2 else str(QUI / "src/materia/dorso.webp"), componi(base, dipinta, foto), [cv2.IMWRITE_WEBP_QUALITY, 88])
