"""Il dorso delle carte: da assets/card_retro.jpg a src/materia/dorso.webp.

Toglie la scritta, il bordo e la stella di frecce (che disegni-carta.js ridisegna in vettoriale sopra, così resta netta anche in
grande), il puntino bianco in basso a sinistra e la grana del JPEG, poi raddoppia.
Uso: python3 strumenti/dorso.py   (servono numpy, pillow e opencv-python-headless)
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageFilter

QUI = Path(__file__).resolve().parent.parent
SU, SX = 111, 10
im = cv2.imread(str(QUI.parent.parent / "assets/card_retro.jpg"))[SU:700, SX:423]     # solo il dipinto, senza bordo nero
h, w = im.shape[:2]
# la stella: il nero attaccato al centro, più un margine per l'alone
nero = (cv2.cvtColor(im, cv2.COLOR_BGR2GRAY) < 70).astype(np.uint8)
_, zone = cv2.connectedComponents(nero, connectivity=4)
stella = np.zeros((h, w), np.uint8)
cy, cx = 390 - SU, 217 - SX
stella[zone == zone[cy, cx]] = 1
yy, xx = np.mgrid[:h, :w]
stella[(abs(yy - cy) > 140) | (abs(xx - cx) > 140)] = 0
print("stella: righe", np.nonzero(stella.any(1))[0][[0, -1]] / h, "colonne", np.nonzero(stella.any(0))[0][[0, -1]] / w)
maschera = cv2.dilate(stella, np.ones((7, 7), np.uint8))
puntino = np.zeros_like(maschera)
puntino[660 - SU:692 - SU, 56 - SX:74 - SX] = 1
chiaro = (im.min(2) > 135).astype(np.uint8) & puntino
maschera |= cv2.dilate(chiaro, np.ones((7, 7), np.uint8))
im = cv2.inpaint(im, maschera, 5, cv2.INPAINT_TELEA)
im = cv2.fastNlMeansDenoisingColored(im, None, 3, 6, 5, 15)
f = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).resize((800, 1120), Image.LANCZOS)
f = f.filter(ImageFilter.UnsharpMask(2.2, 60, 2))
f.save(QUI / "src/materia/dorso.webp", quality=82, method=6)
print("dorso.webp", f.size, (QUI / "src/materia/dorso.webp").stat().st_size // 1024, "KB")
