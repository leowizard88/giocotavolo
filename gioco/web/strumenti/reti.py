"""Profondità e ritaglio delle figure per ogni illustrazione, con due reti neurali che girano sul proprio computer.

Serve solo quando si aggiungono o cambiano illustrazioni. Il risultato (gioco/web/rilievi, un WebP per carta: R profondità,
G figura) è il punto di partenza di prepara-rilievi.py.

    pip install onnxruntime opencv-python-headless pillow numpy
    curl -LO https://github.com/isl-org/MiDaS/releases/download/v2_1/model-f6b98070.onnx            # licenza MIT
    curl -LO https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx   # licenza Apache 2.0
    python3 reti.py <cartella dei due file>
"""
import os
import sys
from pathlib import Path

import numpy as np
import onnxruntime
from PIL import Image

QUI = Path(__file__).parent
FONTE = QUI / "../../../assets/illustrazioni"
USCITA = QUI / "../rilievi"
MEDIA, SCARTO = np.array([.485, .456, .406], np.float32), np.array([.229, .224, .225], np.float32)


def rete(file):
    s = onnxruntime.InferenceSession(str(file), providers=["CPUExecutionProvider"])
    nome = s.get_inputs()[0].name
    return lambda a: s.run(None, {nome: a.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()


def tra(a, lo, hi):
    return (np.clip((a - lo) / (hi - lo + 1e-6), 0, 1) * 255).astype("uint8")


def main(cartella):
    profonda, figura = rete(cartella / "model-f6b98070.onnx"), rete(cartella / "isnet-general-use.onnx")
    USCITA.mkdir(exist_ok=True)
    for f in sorted(FONTE.glob("*.webp")):
        q = USCITA / (f.stem + ".webp")
        if q.exists() and q.stat().st_mtime > f.stat().st_mtime:
            continue
        img = Image.open(f).convert("RGB")
        k = 512 / max(img.size)
        misura = (round(img.width * k), round(img.height * k))
        d = profonda((np.asarray(img.resize((384, 384), Image.BICUBIC), np.float32) / 255 - MEDIA) / SCARTO)
        m = figura(np.asarray(img.resize((1024, 1024), Image.BILINEAR), np.float32) / 255 - .5)
        d = Image.fromarray(tra(d, *np.percentile(d, (1, 99)))).resize(misura, Image.BICUBIC)
        m = Image.fromarray(tra(m, m.min(), m.max())).resize(misura, Image.LANCZOS)
        Image.merge("RGB", (d, m, m)).save(q.with_suffix(".tmp"), "WebP")
        os.replace(q.with_suffix(".tmp"), q)
        print(f.stem, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
