"""Le sei illustrazioni provvisorie della Radura: una scena composta a macchie e poi ridipinta a pennellate.

`python3 strumenti/dipingi_radure.py [cartella]` scrive radura_*.webp (768×1024). Le hanno fatte queste righe, non un pittore:
quando ci saranno quadri veri basta sostituire i file in assets/illustrazioni."""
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


TINTE = {
    # cielo alto, cielo basso, luce, fronde scure, fronde chiare, prato scuro, prato chiaro, tronchi
    "sangue": ["#4a1f2c", "#c9705a", "#ffd9a8", "#2a0d14", "#a32c30", "#3a1719", "#b5593f", "#1d0c10"],
    "luce": ["#b99a6a", "#f2d79a", "#fff6d8", "#6b5128", "#e3b75a", "#8a7238", "#f0dc96", "#5a4428"],
    "meccanico": ["#4c4038", "#c98a55", "#ffdca6", "#2c211a", "#9a5f35", "#3a2c21", "#b98350", "#211812"],
    "mente": ["#231d47", "#7b6cb4", "#efe2ff", "#14102c", "#5b4a95", "#1e1a3a", "#7f74b5", "#100c22"],
    "botanico": ["#2f5148", "#a9c58a", "#f8f3c4", "#12261c", "#4e8a4b", "#1f3a22", "#9dbb62", "#1a2018"],
    "generico": ["#46505c", "#b3b8b4", "#f7eeda", "#1f262d", "#64737a", "#343c3c", "#a5a88e", "#1d2226"],
}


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


def scena(nome, rng):
    alto, basso, luce, fs, fc, ps, pc, tr = (rgb(x) for x in TINTE[nome])
    k = liscio(0, .62, Q + .1 * (nube(rng, 3, 5) - .5))[..., None]
    img = alto * (1 - k) + basso * k
    alone = np.exp(-(((U - .5) / .27) ** 2 + ((Q - .46) / .24) ** 2))
    img = posa(img, alone * .85, luce)
    if nome in ("luce", "sangue", "generico"):                       # il disco dietro gli alberi
        d = np.hypot((U - .5) * W, (Q - .40) * H)
        img = posa(img, liscio(92, 84, d) * .9, luce * 1.02)
    if nome == "mente":                                              # falce di luna
        d1, d2 = np.hypot((U - .5) * W, (Q - .34) * H), np.hypot((U - .535) * W, (Q - .325) * H)
        img = posa(img, liscio(84, 78, d1) * liscio(66, 72, d2), luce)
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
    img = segno(nome, img, rng, luce, basso, fs, fc, pc, tr)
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


def ellisse(cx, cy, a, b, orlo=3):
    return liscio(1 + orlo / (a * W), 1 - orlo / (a * W), np.hypot((U - cx) / a, (Q - cy) / b))


def segno(nome, img, rng, luce, basso, fs, fc, pc, tr):
    """Il soggetto al centro della radura, sempre sull'asse."""
    ps_medio = (basso + pc) / 2
    if nome in ("sangue", "mente"):                                  # uno specchio d'acqua
        c = rgb("#7e141d") if nome == "sangue" else rgb("#3b3278")
        riva = np.hypot((U - .5) / .235, (Q - .735) / .047) + (nube(rng, 10, 16) - .5) * .42
        img = posa(img, liscio(1.22, .98, riva) * .7, tr * 1.6 + ps_medio * .4)
        acqua = np.clip(1 - np.abs(U - .5) / .16, 0, 1) ** 1.5 * (.55 + .45 * np.sin(Q * 420 + 5 * nube(rng, 6, 9)))
        img = posa(img, liscio(1.04, .94, riva), c * (1 - acqua[..., None] * .75) + luce * acqua[..., None] * .75)
        if nome == "mente":                                          # tre pietre sospese
            for x, y, r in ((.5, .565, .062), (.385, .60, .030), (.615, .60, .030)):
                m = ellisse(x, y, r, r * .62)
                img = posa(img, m, (tr * 1.5)[None, None] + (liscio(y + r * .5, y - r * .6, Q) * .55)[..., None] * luce)
    elif nome == "meccanico":                                        # una ruota dentata mezza sepolta
        cx, cy, R = .5, .655, .165
        dx, dy = (U - cx) * W, (Q - cy) * H
        r, a = np.hypot(dx, dy) / W, np.arctan2(dy, dx)
        dente = R + .022 * np.clip(np.sin(a * 14 + np.pi / 2) * 4, -1, 1)
        m = liscio(dente + .004, dente - .004, r) * liscio(.052, .060, r) * (1 - liscio(.092, .097, r) * liscio(.128, .123, r) * (np.abs(np.sin(a * 3)) > .28))
        m *= liscio(.715, .70, Q + .01 * np.sin(U * 60))
        img = posa(img, m, rgb("#5e3a22")[None, None] * (1 + .9 * (liscio(-.9, .9, -np.sin(a + .7)))[..., None]) + luce * .12)
        img = posa(img, np.exp(-(((U - .5) / .22) ** 2 + ((Q - .712) / .018) ** 2)) * .8, tr * 1.4)
    elif nome == "botanico":                                         # l'alberello che fa luce
        m = np.zeros((H, W), np.float32)
        cv2.line(m, (W // 2, int(.725 * H)), (W // 2, int(.56 * H)), 1, 15, cv2.LINE_AA)
        for s in (-1, 1):
            for y, l in ((.63, .07), (.60, .09), (.575, .055)):
                cv2.line(m, (W // 2, int(y * H)), (int((.5 + s * l) * W), int((y - l * .7) * H)), 1, 7, cv2.LINE_AA)
        img = posa(img, m, tr * 1.6)
        n, f = nube(rng, 13, 16, 4), nube(rng, 34, 44, 2)
        b = np.hypot((U - .5) / .155, (Q - .495) / .098) + (n - .5) * .95
        sole = liscio(.42, .60, f) * liscio(.56, .42, Q + .18 * np.abs(U - .5)) * .85 + liscio(.62, .8, f) * .3
        img = posa(img, liscio(1.06, .92, b) * (1 - .7 * liscio(.66, .72, f) * liscio(.5, .9, b)), fc * .62 + fs * .25 + sole[..., None] * (luce * .92 - fc * .5))
    elif nome == "luce":                                             # un cerchio di fiori bianchi nel prato
        for i in range(260):
            a = rng.uniform(0, 2 * np.pi)
            r = rng.normal(1, .07)
            x, y = .5 + np.cos(a) * .25 * r, .745 + np.sin(a) * .062 * r
            cv2.circle(img, (int(x * W), int(y * H)), int(2 + 4 * (y - .66) * 8), [float(v) for v in luce * rng.uniform(.88, 1)], -1, cv2.LINE_AA)
        img = posa(img, np.exp(-(((U - .5) / .12) ** 2 + ((Q - .735) / .028) ** 2)) * .75, luce)
    else:                                                            # tre pietre ritte
        for x, y, a, b in ((.5, .725, .058, .20), (.36, .735, .043, .135), (.64, .735, .043, .135)):
            dx = np.abs(U - x) / (a * (1 - .22 * np.clip((y - Q) / b, 0, 1)))
            m = liscio(1.04, .96, dx) * liscio(y - b - .012 * np.cos((U - x) * 40), y - b + .012, Q) * liscio(y + .004, y - .004, Q)
            luce_l = liscio(1.1, -.6, (U - x) / a * (1 if x >= .5 else -1) * (0 if x == .5 else 1) + (.35 if x == .5 else 0))
            img = posa(img, np.exp(-(((U - x) / (a * 1.7)) ** 2 + ((Q - y) / .012) ** 2)) * .75, tr)
            img = posa(img, m, tr[None, None] * 1.4 + luce_l[..., None] * (rgb("#8e979c") - tr) * (.55 + .5 * nube(rng, 14, 18, 3)[..., None]))
    return img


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
    dove = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "../../../assets/illustrazioni"
    for i, nome in enumerate(TINTE):
        rng = np.random.default_rng(70 + i)
        img = ridipingi(scena(nome, rng).astype(np.float32), rng)
        fine = {"sangue": "radura_di_sangue", "luce": "radura_di_luce", "mente": "radura_della_mente"}.get(nome, None)
        fine = fine or {"meccanico": "radura_meccanica", "botanico": "radura_botanica", "generico": "radura_generica"}[nome]
        cv2.imwrite(str(dove / f"{fine}.webp"), (img[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
        print(fine)


if __name__ == "__main__":
    main()
