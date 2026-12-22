"""Ritagli corretti a mano: python3 ritagli-a-mano.py CARTELLA_RITAGLI

Per le figure che la rete non separa dallo sfondo. Le coordinate sono centesimi dell'illustrazione."""
import sys
from pathlib import Path

import cv2
import numpy as np

ARTE = Path(__file__).parent.parent.parent / "assets" / "illustrazioni"


class Tela:
    def __init__(self, nome):
        self.im = cv2.imread(str(ARTE / f"{nome}.webp"))
        self.h, self.w = self.im.shape[:2]
        self.m = np.zeros((self.h, self.w), "uint8")

    def p(self, L):
        return (np.array(L, float) / 100 * [self.w, self.h]).round().astype(int)

    def pieno(self, L, v=255):
        cv2.fillPoly(self.m, [self.p(L)], v, cv2.LINE_AA)
        return self

    def ovale(self, x, y, rx, ry, v=255):
        cv2.ellipse(self.m, tuple(int(k) for k in self.p([(x, y)])[0]), (round(rx / 100 * self.w), round(ry / 100 * self.h)), 0, 0, 360, v, -1, cv2.LINE_AA)
        return self

    def tratto(self, L, da, a):
        """Linea morbida che passa per i punti; spessore da `da` ad `a`, in centesimi della larghezza."""
        q = np.array(L, float)
        t = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        u = np.linspace(0, t[-1], 90)
        k = np.stack([np.interp(u, t, q[:, i]) for i in (0, 1)], 1)
        for _ in range(3):
            k[1:-1] = (k[:-2] + 2 * k[1:-1] + k[2:]) / 4
        for (x, y), r in zip(self.p(k), np.linspace(da, a, len(k))):
            cv2.circle(self.m, (int(x), int(y)), max(1, round(r / 200 * self.w)), 255, -1, cv2.LINE_AA)
        return self

    def scuro(self, zona, quanto):
        """Dentro `zona` prende i punti più scuri dello sfondo attorno."""
        g = cv2.cvtColor(self.im, cv2.COLOR_BGR2GRAY).astype("float32")
        fondo = cv2.morphologyEx(cv2.GaussianBlur(g, (0, 0), 1.2), cv2.MORPH_CLOSE, np.ones((61, 61)))
        k = np.zeros_like(self.m)
        cv2.fillPoly(k, [self.p(zona)], 255)
        a = np.clip((fondo - cv2.GaussianBlur(g, (0, 0), .8) - quanto) / 18, 0, 1) * 255
        self.m = np.maximum(self.m, np.where(k > 0, a, 0).astype("uint8"))
        return self

    def rifila(self, largo=4, giri=4):
        """Accosta il bordo ai colori veri: dentro e fuori sono certi, decide la fascia di confine."""
        r = round(largo / 100 * self.w)
        n = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r))
        si, no = cv2.erode(self.m, n) > 127, cv2.dilate(self.m, n) < 127
        g = np.where(self.m > 127, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype("uint8")
        g[si], g[no] = cv2.GC_FGD, cv2.GC_BGD
        cv2.grabCut(self.im, g, None, np.zeros((1, 65)), np.zeros((1, 65)), giri, cv2.GC_INIT_WITH_MASK)
        k = ((g == cv2.GC_FGD) | (g == cv2.GC_PR_FGD)).astype("uint8") * 255
        self.m = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((3, 3)))
        return self

    def morbido(self, s=1.5):
        self.m = cv2.GaussianBlur(self.m, (0, 0), s)
        return self


def main():
    dove = Path(sys.argv[1])

    def salva(nome, t):
        cv2.imwrite(str(dove / f"{nome}.png"), t.m)

    def rete(nome):
        return cv2.imread(str(dove / f"{nome}.png"), 0)

    salva("cavalier_arbusto", Tela("cavalier_arbusto").ovale(39.5, 54, 20.5, 20.5).rifila(5).ovale(56.4, 58.9, 9.2, 10)
          .scuro([(17, 11), (27, 11), (54, 21), (64, 34), (60, 42), (50, 36), (17, 46)], 26).scuro([(20, 40), (32, 66), (36, 72), (55, 70), (56, 82), (51, 87.5), (27, 90)], 20)
          .tratto([(20, 12.6), (22.5, 32), (25.5, 58), (30, 88)], 1.5, 1.5).tratto([(37, 72), (37.6, 80), (37, 86)], 3.4, 2.6).tratto([(48.6, 71), (48.6, 80), (49.6, 85.5)], 3.4, 2.6).morbido(1.2))
    salva("drago_volante_dei_novi_pensieri", Tela("drago_volante_dei_novi_pensieri")
          .pieno([(67.5, 24.3), (68, 20), (66.5, 15), (63.5, 10), (58, 4), (50, 1), (42, 2.5), (32, 4.5), (22, 9), (13, 14.5), (17, 16), (9, 23), (4.5, 27.5), (10, 28), (10, 36), (12, 45), (17, 52), (24, 58), (32, 66), (29, 57), (25, 49), (27, 45), (35, 50), (44, 54), (54, 58), (61, 62), (63.5, 66), (62, 70), (55, 75), (44, 79.5), (33, 83), (24, 88), (19.5, 95), (20.5, 97), (30, 90), (33, 90), (30, 100), (39, 100), (37, 93), (42, 87), (54, 82), (66, 76), (74, 69), (75.5, 62), (71, 55), (62, 49.5), (52, 44), (43, 37), (37.5, 30), (36, 22), (40, 16), (47, 14), (53, 16), (58, 20.5), (63, 23.5)])
          .rifila(3, 2).morbido(2.2))
    t = Tela("ragno_delle_fogne").ovale(43.5, 45, 10.5, 6.8).ovale(41.5, 51.5, 6.3, 4.6).ovale(51.5, 52.6, 5.2, 3.7)
    X = lambda L: [(16 + x / 21.43, 36 + y / 28.6) for x, y in L]
    for z in ([(530, 360), (480, 250), (430, 205), (380, 212), (215, 275), (110, 480)], [(560, 460), (430, 330), (380, 325), (220, 455), (145, 580), (10, 645)],
              [(630, 535), (470, 390), (420, 430), (340, 560), (315, 630), (280, 780), (200, 895)], [(690, 550), (600, 365), (580, 395), (545, 640), (550, 800), (530, 930), (500, 980)],
              [(830, 420), (905, 210), (925, 200), (965, 300)], [(860, 470), (1010, 290), (1070, 320), (1130, 400), (1170, 580), (1220, 650)],
              [(860, 560), (1030, 395), (1080, 375), (1255, 485), (1300, 610), (1340, 690), (1420, 732)], [(880, 540), (1020, 410), (1080, 480), (1160, 620), (1190, 760), (1280, 895)]):
        t.tratto(X(z), 2.1, 1.1)
    for z in ([(740, 570), (768, 620), (755, 690)], [(850, 565), (895, 610), (878, 695)]):
        t.tratto(X(z), 1.6, .9)
    salva("ragno_delle_fogne", t.morbido(1))
    salva("omino_vampiro", Tela("omino_vampiro").pieno([(19, 100), (21, 88), (27, 77), (33, 70), (39, 68), (43, 69.5), (48, 72), (51.5, 78), (52, 83), (50.6, 87.5), (48, 84.5), (46.4, 90), (46.4, 95), (48, 97), (48, 100)]).rifila(2.4, 2).morbido(1.6))
    t = Tela("fante_luriano")
    t.m = rete("fante_luriano")
    salva("fante_luriano", t.ovale(49.4, 26, 5.4, 7.4).pieno([(45, 21), (47.5, 17.6), (52, 17.6), (54, 21)]).tratto([(29.2, 3), (29.2, 55)], 1.5, 1.9).morbido(2))
    salva("re_omino", Tela("re_omino").pieno([(29.5, 6), (30.5, 2.5), (33.5, 2.5), (35, 5), (40, 2.8), (50, 1.8), (60, 2.8), (66, 5), (67.5, 2.5), (70.5, 2.5), (71.5, 6), (71, 58), (75.5, 60), (76.5, 66), (75, 72), (75.5, 100), (25.5, 100), (26, 72), (24.8, 66), (26, 60), (30.5, 58)]).morbido(1.6))
    t = Tela("draghetto_del_frutteto")
    t.m = rete("draghetto_del_frutteto")
    fuori = Tela("draghetto_del_frutteto").pieno([(27, 31), (43, 30), (48, 30), (55, 32), (60, 38), (64.5, 44), (64, 50), (58, 51), (54, 53), (51, 57), (51, 62), (57, 61), (58, 66), (54, 72), (46, 73), (36, 70), (30, 64), (28, 55), (29, 46), (32, 43)]).m
    t.m = np.minimum(t.m, fuori)
    salva("draghetto_del_frutteto", t.morbido(1))
    salva("cavaliere_di_kryo", Tela("cavaliere_di_kryo").ovale(51.2, 29.6, 34, 28.4).morbido(4))


if __name__ == "__main__":
    main()
