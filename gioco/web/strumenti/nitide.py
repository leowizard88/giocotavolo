"""Rende più grandi e nitide le illustrazioni nate piccole, senza mandarle a nessun servizio: tutto sul computer.

Il modello Real-ESRGAN ridisegna i bordi quattro volte più grandi; poi `finisci` rimette colori, visi e segni dell'originale, perché il
modello a volte se li inventa, e la grana della tela. Il modello si legge dai file .param e .bin del pacchetto `realesrgan-ncnn-py` ma gira
con OpenVINO: stesso risultato di ncnn, che su questi processori ogni tanto rendeva riquadri a caso, e una decina di volte più veloce.
Servono numpy, opencv-python-headless e openvino.
Uso: python3 strumenti/nitide.py MODELLI entrata.png uscita.webp [entrata uscita ...]
"""
import sys

import cv2
import numpy as np

BORDO, LATO, AREA = 24, 144, 140e3       # AREA: gli originali sono un po' molli, partendo da più piccoli i bordi vengono più puliti
sfoca = lambda a, g: cv2.GaussianBlur(a, (0, 0), float(g))


def modello(cartella, nome="realesrgan-x4plus"):
    """Rifà in OpenVINO la rete descritta dal .param di ncnn (convoluzioni, somme, unioni e due raddoppi)."""
    import openvino as ov
    import openvino.opset13 as op
    f, v, p = np.float32, {}, 0
    with open(f"{cartella}/{nome}.bin", "rb") as x:
        b = x.read()
    with open(f"{cartella}/{nome}.param") as x:
        righe = [r.split() for r in x.read().split("\n")[2:] if r.strip()]
    for t in righe:
        a, z = int(t[2]), int(t[3])
        da, a_, k = [v.get(x) for x in t[4:4 + a]], t[4 + a:4 + a + z], dict(x.split("=", 1) for x in t[4 + a + z:])
        if t[0] == "Input":
            r = entrata = op.parameter([1, 3, -1, -1], f, name="data")
        elif t[0] == "Split":
            r = da[0]
        elif t[0] == "Concat":
            r = op.concat(da, 1)
        elif t[0] == "BinaryOp":
            r = op.add(*da)
        elif t[0] == "Eltwise":
            c = [f(x) for x in k["-23301"].split(",")[1:]]
            r = op.add(op.multiply(da[0], c[0]), op.multiply(da[1], c[1]))
        elif t[0] == "Interp":
            r = op.interpolate(da[0], np.array([2, 2], f), "nearest", "scales", axes=np.array([2, 3]), coordinate_transformation_mode="asymmetric", nearest_mode="floor")
        elif t[0] == "Convolution":
            n, u = int(k["6"]), int(k["0"])
            w = np.frombuffer(b, np.float16, n, p + 4).astype(f).reshape(u, -1, 3, 3)      # 4 byte di segno, poi mezzi numeri
            p += 4 + (n * 2 + 3) // 4 * 4
            r = op.add(op.convolution(da[0], w, [1, 1], [1, 1], [1, 1], [1, 1]), np.frombuffer(b, f, u, p).reshape(1, u, 1, 1))
            p += u * 4
            if k.get("9") == "2":
                r = op.prelu(r, np.array([float(k["-23310"].split(",")[1])], f))
        else:
            raise ValueError(t[0])
        v.update(dict.fromkeys(a_, r))
    if p != len(b):
        raise ValueError("i pesi non tornano")
    return ov.Core().compile_model(ov.Model([v["output"]], [entrata], nome), "CPU")


def quattro_volte(rete, im):
    h, w = im.shape[:2]
    hh, ww = -(-h // LATO) * LATO, -(-w // LATO) * LATO
    x = cv2.copyMakeBorder(im, BORDO, BORDO + hh - h, BORDO, BORDO + ww - w, cv2.BORDER_REFLECT_101)[..., ::-1].astype(np.float32) / 255
    r, b4 = np.zeros((hh * 4, ww * 4, 3), np.float32), BORDO * 4
    for a in range(0, hh, LATO):
        for b in range(0, ww, LATO):
            t = x[a:a + LATO + 2 * BORDO, b:b + LATO + 2 * BORDO].transpose(2, 0, 1)[None].copy()
            r[a * 4:(a + LATO) * 4, b * 4:(b + LATO) * 4] = rete(t)[0][0].transpose(1, 2, 0)[b4:-b4, b4:-b4]
    return (np.clip(r[:h * 4, :w * 4], 0, 1) * 255).round().astype(np.uint8)[..., ::-1]


def finisci(orig, nuova, visi=(), misto=.3, grana=1.6, netto=.95):
    """`visi`: (x, y, raggio) sull'originale, dove il modello non deve toccare niente."""
    h, w = nuova.shape[:2]
    k = w / orig.shape[1]
    o = cv2.resize(orig, (w, h), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    a = nuova.astype(np.float32)
    f = a + sfoca(o, 4 * k) - sfoca(a, 4 * k)
    f = f + misto * ((sfoca(o, .45 * k) - sfoca(o, 4 * k)) - (sfoca(f, .75 * k) - sfoca(f, 4 * k)))
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    for x, y, r in visi:
        m = np.clip((r * k - np.hypot(xx - x * k, yy - y * k)) / (3 * k) + .5, 0, 1)[..., None]
        f = f * (1 - m) + (o + .9 * (o - sfoca(o, .9 * k))) * m
    caso = np.random.default_rng(w * h)
    fine, larga = (sfoca(caso.normal(0, 1, (h, w)).astype(np.float32), s) for s in (.8, 1.6))
    luce = f.mean(2) / 255
    f += ((fine / fine.std() + .6 * larga / larga.std()) * grana * (.45 + 1.1 * np.sqrt(np.clip(luce * (1 - luce), 0, 1))))[..., None]
    y = np.clip(f, 0, 255).mean(2)                               # contrasto sui segni; dove non ce ne sono non si alza la grana
    segno = y - sfoca(y, 1.3)
    f += np.clip((segno * netto + (y - sfoca(y, 5)) * netto * .35) * np.clip(sfoca(np.abs(segno), 2) / 2.2, .25, 1), -26, 26)[..., None]
    return np.clip(f, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    rete = modello(sys.argv[1])
    for da, a in zip(sys.argv[2::2], sys.argv[3::2]):
        im = cv2.imread(da)
        k = min(1, (AREA / (im.shape[0] * im.shape[1])) ** .5)
        piccola = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else im
        g = quattro_volte(rete, piccola)
        w = min(g.shape[1], 1300)
        g = cv2.resize(g, (w, round(g.shape[0] * w / g.shape[1])), interpolation=cv2.INTER_AREA)
        cv2.imwrite(a, finisci(im, g), [cv2.IMWRITE_WEBP_QUALITY, 93])
        print(a, g.shape[1], g.shape[0])
