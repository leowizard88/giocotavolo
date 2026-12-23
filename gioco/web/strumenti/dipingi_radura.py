"""L'illustrazione provvisoria della Radura: una scena composta a macchie e poi ridipinta a pennellate.

`python3 strumenti/dipingi_radura.py [cartella]` scrive radura.webp (768×1024) e il suo rilievo. L'hanno fatta queste righe, non un pittore:
quando ci sarà un quadro vero basta sostituire il file in assets/illustrazioni. Cinque pietre in cerchio, una per elemento,
simmetriche rispetto all'asse: la Radura è la stessa per tutti i mazzi e dà mana di qualunque elemento."""
import sys
from pathlib import Path

import cv2
import numpy as np

W, H = 768, 1024
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
U, Q = xx / W, yy / H


def rgb(x):
    return np.array([int(x[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def nube(rng, sx, sy, ott=5):
    a = np.zeros((H, W), np.float32)
    for o in range(ott):
        k = (max(2, int(sx * 2 ** o)) + 1, max(2, int(sy * 2 ** o)) + 1)
        a += cv2.resize(rng.random(k[::-1]).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) / 2 ** o
    return (a - a.min()) / (a.max() - a.min())


def liscio(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def posa(img, m, c):
    c = np.asarray(c, np.float32)
    return img * (1 - m[..., None]) + (c if c.ndim == 3 else c[None, None]) * m[..., None]


# cielo alto, cielo basso, luce, fronde scure, fronde chiare, prato scuro, prato chiaro, tronchi
TINTE = ["#2f5560", "#a9cdb4", "#fff3cc", "#14302c", "#4f8f6a", "#1f3f30", "#a3c070", "#1a2422"]
# (scostamento dall'asse, base, mezza larghezza, altezza, colore della runa)
PIETRE = [(-.115, .690, .037, .118, "#4f8bff"), (.115, .690, .037, .118, "#ff9040"),
          (-.225, .742, .046, .150, "#ff4a4a"), (.225, .742, .046, .150, "#6fe06a"), (0, .672, .043, .165, "#ffd84a")]


def alberi(img, rng, tinta, nebbia, n, largo, alto, buco, base):
    """Una quinta di tronchi, più fitta ai lati: `buco` è il vano libero al centro."""
    m = np.zeros((H, W), np.float32)
    for i in range(n):
        lato = 1 if i % 2 else -1
        d = buco + (0.52 - buco) * (i // 2 + rng.uniform(.1, .9)) / max(1, n // 2)
        x = .5 + lato * d
        g = largo * rng.uniform(.7, 1.3)
        pende = rng.uniform(-.03, .03) + lato * .015
        pti = []
        for k in range(24):
            t = k / 23
            pti.append((x + pende * t + .006 * np.sin(t * 9 + i), base - t * alto, g * (1 - .55 * t) * (1 + 1.1 * max(0, .1 - t) * 6)))
        for (xa, ya, ga), (xb, yb, _) in zip(pti, pti[1:]):
            cv2.line(m, (int(xa * W), int(ya * H)), (int(xb * W), int(yb * H)), 1, max(1, int(ga * W)), cv2.LINE_AA)
        for _ in range(5):
            k = rng.integers(9, 22)
            xa, ya, ga = pti[k]
            v = rng.choice([-1, 1])
            q = [(xa, ya)]
            for s in range(6):
                xa += v * rng.uniform(.008, .022)
                ya -= rng.uniform(.004, .022)
                q.append((xa, ya))
            for s, (a, b) in enumerate(zip(q, q[1:])):
                cv2.line(m, (int(a[0] * W), int(a[1] * H)), (int(b[0] * W), int(b[1] * H)), 1, max(1, int(ga * W * (.5 - .07 * s))), cv2.LINE_AA)
    m = np.clip(m, 0, 1)
    lume = np.exp(-((U - .5) / .3) ** 2) * .5
    return posa(img, m, tinta * (1 - nebbia[0]) + nebbia[1] * nebbia[0] + lume[..., None] * .22)


def fronde(img, rng, scuro, chiaro, apertura, forza=1.0):
    """La volta di foglie: un arco simmetrico attorno al vuoto."""
    n = nube(rng, 7, 9)
    r = np.hypot((U - .5) / apertura, (Q - .56) / (apertura * 1.18))
    m = liscio(.92, 1.18, r + (n - .5) * .55) * liscio(.80, .62, Q)
    luce = liscio(1.5, .95, r) * (.35 + .65 * nube(rng, 22, 28, 3))
    return posa(img, m * forza, scuro * (1 - luce[..., None]) + chiaro * luce[..., None])


def scena(rng):
    alto, basso, luce, fs, fc, ps, pc, tr = (rgb(x) for x in TINTE)
    k = liscio(0, .62, Q + .1 * (nube(rng, 3, 5) - .5))[..., None]
    img = alto * (1 - k) + basso * k
    alone = np.exp(-(((U - .5) / .27) ** 2 + ((Q - .46) / .24) ** 2))
    img = posa(img, alone * .85, luce)
    d = np.hypot((U - .5) * W, (Q - .36) * H)                         # il disco dietro gli alberi
    img = posa(img, liscio(96, 88, d) * .9, luce * 1.02)
    img = alberi(img, rng, tr, (.72, basso * .55 + luce * .45), 26, .009, .62, .09, .63)
    img = fronde(img, rng, fs * .4 + basso * .6, fc * .4 + luce * .6, .36, .55)
    img = alberi(img, rng, tr, (.38, basso), 14, .02, .7, .19, .67)
    # il prato: chiaro al centro, dove cade la luce
    on = nube(rng, 5, 14)
    terra = liscio(.605, .64, Q + .02 * (nube(rng, 6, 3) - .5))
    lume = np.exp(-(((U - .5) / .36) ** 2 + ((Q - .74) / .12) ** 2))
    prato = ps * (1 - lume[..., None]) + pc * lume[..., None]
    prato = prato * (.78 + .5 * on[..., None])
    img = posa(img, terra, prato)
    img = posa(img, np.exp(-(((U - .5) / .22) ** 2 + ((Q - .70) / .05) ** 2)) * .5 * terra, luce)
    img = pietre(img, rng, luce, tr)
    raggi = np.zeros((H, W), np.float32)
    for i in range(7):
        a = (i - 3) * .15 + rng.uniform(-.02, .02)
        x = .5 + a * .2 + (Q - .1) * a * .9
        raggi += np.exp(-((U - x) / (.012 + .03 * Q)) ** 2) * rng.uniform(.4, 1)
    img = posa(img, np.clip(raggi, 0, 1) * liscio(.95, .3, Q) * liscio(.0, .25, Q) * .22, luce)
    img = alberi(img, rng, tr * .8, (.0, basso), 6, .055, 1.1, .36, .86)
    img = fronde(img, rng, fs, fc, .47)
    # erbe in primo piano
    m = np.zeros((H, W), np.float32)
    for _ in range(420):
        x = rng.random()
        y = .84 + .18 * rng.random() + .05 * (1 - abs(x - .5) * 2)
        l = rng.uniform(.03, .08)
        cv2.line(m, (int(x * W), int(y * H)), (int((x + rng.uniform(-.02, .02)) * W), int((y - l) * H)), float(rng.uniform(.5, 1)), int(rng.integers(1, 4)), cv2.LINE_AA)
    img = posa(img, np.clip(m, 0, 1) * .8, ps * .55 + fc * .15)
    v = np.hypot((U - .5) / .62, (Q - .5) / .66)
    return np.clip(img * (1.06 - .55 * liscio(.62, 1.25, v))[..., None], 0, 1)


def pietre(img, rng, luce, tr):
    """Cinque pietre ritte in cerchio: ognuna ha la runa del colore di un elemento e ne tinge il prato."""
    for dx, base, a, h, colore in PIETRE:
        x, c = .5 + dx, rgb(colore)
        l = np.abs(U - x) / (a * (1 - .24 * np.clip((base - Q) / h, 0, 1)))
        m = liscio(1.04, .96, l) * liscio(base - h - .014 * np.cos((U - x) / a * 1.5), base - h + .010, Q) * liscio(base + .004, base - .004, Q)
        verso = 0 if dx == 0 else np.sign(dx)                          # il lato verso l'asse prende il sole
        chiara = liscio(1.1, -.7, (U - x) / a * verso + (.25 if dx == 0 else 0)) * (.6 + .5 * nube(rng, 14, 18, 3))
        img = posa(img, np.exp(-(((U - x) / (a * 1.8)) ** 2 + ((Q - base) / .013) ** 2)) * .8, tr)
        img = posa(img, np.exp(-(((U - x) / (a * 1.6)) ** 2 + ((Q - base - .016) / .016) ** 2)) * .55, c)
        img = posa(img, m, tr[None, None] * 1.5 + chiara[..., None] * (rgb("#a9b0a2") - tr))
        cy, s = base - h * .52, h * .30                                 # la runa: un rombo col suo alone
        rombo = np.abs(U - x) / (s * .52 * H / W) + np.abs(Q - cy) / s
        img = posa(img, np.exp(-((rombo / 1.5) ** 2)) * m * .75, c)
        img = posa(img, liscio(1.05, .85, rombo) * liscio(.38, .52, rombo) * m, c * .55 + .45)
        img = posa(img, liscio(.30, .20, rombo) * m, c * .4 + .6)
    return img


def rilievo():
    """Profondità e ritaglio nel formato di strumenti/reti.py (R profondità, G e B figura): qui la scena si conosce già."""
    d = .10 + .75 * liscio(.60, 1.0, Q) + .55 * liscio(.30, .40, np.abs(U - .5)) * (1 - .4 * liscio(.60, 1.0, Q))
    figura = np.zeros((H, W), np.float32)
    for dx, base, a, h, _ in PIETRE:
        l = np.abs(U - .5 - dx) / (a * (1 - .24 * np.clip((base - Q) / h, 0, 1)))
        m = liscio(1.04, .96, l) * liscio(base - h - .004, base - h + .004, Q) * liscio(base + .004, base - .004, Q)
        d = d * (1 - m) + m * (.42 + 2.2 * (base - .67))
        figura = np.maximum(figura, m)
    return np.dstack([np.clip(cv2.GaussianBlur(d.astype(np.float32), (0, 0), 4), 0, 1), figura, figura])


def ridipingi(base, rng):
    """Dalle pennellate larghe a quelle fini, ognuna col colore che trova sotto; solo dove serve ancora dettaglio."""
    tela = cv2.GaussianBlur(base, (0, 0), 30) * .92 + .03
    rilievo = np.zeros((H, W), np.float32)
    for passo, (largo, lungo, quante, sfuma) in enumerate(((40, 90, 1500, 14), (22, 58, 4600, 7), (12, 36, 12000, 3.5), (6, 22, 26000, 1.6), (3, 12, 30000, .7))):
        rif = cv2.GaussianBlur(base, (0, 0), sfuma)
        g = cv2.GaussianBlur(base.mean(2), (0, 0), max(2, sfuma))
        gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
        flusso = (nube(rng, 3, 4, 3) - .5) * 2.4 + .55
        errore = np.abs(rif - tela).mean(2)
        soglia = [0, .012, .022, .03, .045][passo]
        xs, ys = rng.integers(0, W, quante), rng.integers(0, H, quante)
        for x, y in zip(xs, ys):
            if errore[y, x] < soglia * rng.uniform(.4, 1.6):
                continue
            f = np.hypot(gx[y, x], gy[y, x])
            a = np.arctan2(gx[y, x], -gy[y, x]) if f > .004 else flusso[y, x]
            l = lungo * rng.uniform(.55, 1.15)
            c = np.clip(rif[y, x] * rng.uniform(.93, 1.08) + rng.normal(0, .014, 3), 0, 1)
            dx, dy = np.cos(a) * l / 2, np.sin(a) * l / 2
            cu = rng.uniform(-.25, .25) * l
            p = np.array([[x - dx, y - dy], [x - dy / l * cu, y + dx / l * cu], [x + dx, y + dy]], np.float32).round().astype(np.int32)
            cv2.polylines(tela, [p], False, [float(v) for v in c], int(max(1, largo * rng.uniform(.6, 1.05))), cv2.LINE_AA)
            cv2.polylines(rilievo, [p], False, float(rng.uniform(.2, 1)), int(max(1, largo * .5)), cv2.LINE_AA)
    r = cv2.GaussianBlur(rilievo, (0, 0), 1.0)
    luce = cv2.Sobel(r, cv2.CV_32F, 1, 0) + cv2.Sobel(r, cv2.CV_32F, 0, 1)
    grana = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8)
    tela = cv2.GaussianBlur(tela, (0, 0), .7) * (1 + np.clip(luce * .035, -.06, .07) + grana * .03)[..., None]
    return np.clip(tela, 0, 1)


def main():
    qui = Path(__file__).parent
    dove, fondo = (Path(sys.argv[1]),) * 2 if len(sys.argv) > 1 else (qui / "../../../assets/illustrazioni", qui / "../rilievi")
    rng = np.random.default_rng(70)
    img = ridipingi(scena(rng).astype(np.float32), rng)
    cv2.imwrite(str(dove / "radura.webp"), (img[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
    piccolo = cv2.resize(rilievo(), (384, 512), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(fondo / ("rilievo.webp" if fondo == dove else "radura.webp")), (piccolo[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92])


if __name__ == "__main__":
    main()
