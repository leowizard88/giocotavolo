"""misti.py CARTELLA_DATI USCITA.pdf : l'analisi dei mazzi di più colori. Ogni numero viene dai file delle campagne."""
import json
import sys
from pathlib import Path

from reportlab.graphics.shapes import Circle, Drawing, Line, Rect, String
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, KeepTogether, PageTemplate, Paragraph, Spacer, Table, TableStyle

QUI = Path(__file__).parent
for n, f in {"C": "cormorant-600", "A": "alegreya-500", "AI": "alegreya-500i", "AB": "alegreya-700", "SC": "alegreya-sc-700"}.items():
    pdfmetrics.registerFont(TTFont(n, str(QUI / "caratteri" / f"{f}.ttf")))
pdfmetrics.registerFontFamily("A", normal="A", bold="AB", italic="AI", boldItalic="AB")
NERO, GRIGIO, FILO, ORO, VIOLA, FASCIA = map(HexColor, ("#1b1712", "#6b6255", "#d9ceb8", "#b07d22", "#4b3f9e", "#f1ead9"))
L, H = A4
M = 21 * mm
W = L - 2 * M
E = ["Sangue", "Luce", "Meccanico", "Mente", "Botanico"]
NOMI = {0: "Generico", 1: "Un colore", 2: "Due colori", 3: "Tre colori", 4: "Quattro colori", 5: "Cinque colori"}

stile = lambda n, **k: ParagraphStyle(n, **{"fontName": "A", "fontSize": 10.6, "leading": 15, "textColor": NERO, "spaceAfter": 7, **k})
P, GRANDE = stile("p"), stile("g", fontSize=12.6, leading=18.4, spaceAfter=10)
NOTA = stile("n", fontName="AI", fontSize=9, leading=12.4, textColor=GRIGIO, spaceAfter=8)
TIT = stile("t", fontName="C", fontSize=33, leading=36, spaceAfter=4)
H1 = stile("h", fontName="C", fontSize=19, leading=23, spaceBefore=12, spaceAfter=5)
CEL, CELC = stile("c", fontSize=9.4, leading=12, spaceAfter=0), stile("cc", fontSize=9.4, leading=12, spaceAfter=0, alignment=TA_CENTER)
TES = stile("te", fontName="SC", fontSize=8.6, leading=10.6, textColor=GRIGIO, spaceAfter=0)
TESC = stile("tc", fontName="SC", fontSize=8.6, leading=10.6, textColor=GRIGIO, spaceAfter=0, alignment=TA_CENTER)
ap = lambda t: str(t).replace("'", "’")
p = lambda t, s=P: Paragraph(ap(t), s)


def num(x, d=1, segno=False):
    return ("−" if x < 0 else "+" if segno and x > 0 else "") + f"{abs(x):.{d}f}".replace(".", ",")


def mila(x):
    return f"{x:,}".replace(",", ".")


def testo(d, x, y, s, corpo=8.6, font="A", colore=GRIGIO, ancora="start"):
    d.add(String(x, y, ap(s), fontName=font, fontSize=corpo, fillColor=colore, textAnchor=ancora))


def tabella(testa, righe, larghi, sfondi=None):
    dati = [[Paragraph(ap(x), TES if i == 0 else TESC) for i, x in enumerate(testa)]]
    dati += [[Paragraph(ap(x), CEL if i == 0 else CELC) for i, x in enumerate(r)] for r in righe]
    t = Table(dati, colWidths=[w * W for w in larghi], hAlign="LEFT", repeatRows=1)
    s = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 0), (-1, 0), 0.9, ORO), ("LINEBELOW", (0, 1), (-1, -1), 0.4, FILO),
         ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (0, -1), 0)]
    s += [("BACKGROUND", (c, r + 1), (c, r + 1), HexColor(v)) for (c, r), v in (sfondi or {}).items()]
    t.setStyle(TableStyle(s))
    return t


def punti(voci, serie, mn=25, mx=65, riga=25):
    """Per ogni voce un punto per serie, con il margine; in fondo la fascia 45-55. voci: [(nome, {serie: (valore, margine)})]."""
    sx, h = 104, riga * len(voci) + 46
    d = Drawing(W, h)
    x = lambda v: sx + (v - mn) / (mx - mn) * (W - sx - 14)
    d.add(Rect(x(45), 20, x(55) - x(45), h - 40, fillColor=FASCIA, strokeColor=None))
    for v in range(mn, mx + 1, 5):
        d.add(Line(x(v), 20, x(v), h - 20, strokeColor=FILO if v != 50 else GRIGIO, strokeWidth=0.4 if v != 50 else 0.7))
        testo(d, x(v), 8, f"{v}%", 8, ancora="middle")
    xx = sx
    for nome, col in serie if len(serie) > 1 else ():
        d.add(Circle(xx + 4, h - 7, 3.6, fillColor=col, strokeColor=None)); testo(d, xx + 12, h - 10, nome, 9.2, colore=NERO); xx += 28 + pdfmetrics.stringWidth(nome, "A", 9.2)
    testo(d, x(50), h - 10, "", 8)
    for i, (nome, val) in enumerate(voci):
        y = h - 20 - riga * (i + 0.5)
        testo(d, 0, y - 3.4, nome, 10.4, "A", NERO)
        for k, (s, col) in enumerate(serie):
            if s not in val:
                continue
            v, m = val[s]; yy = y + (4.6 if k == 0 and len(serie) > 1 else -4.6 if len(serie) > 1 else 0)
            d.add(Line(x(v - m), yy, x(v + m), yy, strokeColor=col, strokeWidth=1.5)); d.add(Circle(x(v), yy, 3.7, fillColor=col, strokeColor=HexColor("#ffffff"), strokeWidth=1))
            testo(d, x(v + m) + 5, yy - 3, num(v), 8.8, "AB", col)
    return d


def scala(voci, mn=35, mx=55, alto=118, sotto=""):
    """Colonnine da un minimo comune, con il valore in cima e il margine. voci: [(nome, valore, margine)]."""
    d = Drawing(W, alto + 34); passo = W / len(voci); y = lambda v: 26 + (v - mn) / (mx - mn) * alto
    d.add(Line(0, y(50), W, y(50), strokeColor=GRIGIO, strokeWidth=0.7)); testo(d, W, y(50) + 3, "50%, alla pari", 8, ancora="end")
    d.add(Line(0, 26, W, 26, strokeColor=FILO, strokeWidth=0.6))
    for i, (n, v, m) in enumerate(voci):
        x = passo * (i + 0.5); d.add(Line(x, y(v - m), x, y(v + m), strokeColor=VIOLA, strokeWidth=1.5)); d.add(Circle(x, y(v), 4, fillColor=VIOLA, strokeColor=HexColor("#ffffff"), strokeWidth=1))
        testo(d, x + 8, y(v) - 3, num(v), 9.4, "AB", VIOLA); testo(d, x, 13, n, 9.6, "A", NERO, "middle")
        if i:
            d.add(Line(passo * (i - 0.5) + 4, y(voci[i - 1][1]), x - 4, y(v), strokeColor=VIOLA, strokeWidth=0.8, strokeOpacity=0.35))
    testo(d, W / 2, 1, sotto, 8.6, "AI", ancora="middle")
    return d


def tinta(v):
    """Dal bianco al viola sopra 50, dal bianco all'oro sotto."""
    k = min(1, abs(v - 50) / 18); b = (75, 63, 158) if v > 50 else (176, 125, 34)
    return "#" + "".join(f"{round(255 + (c - 255) * k * 0.5):02x}" for c in b)


class Doc(BaseDocTemplate):
    def __init__(self, f):
        super().__init__(str(f), pagesize=A4, title="Paesaggio, mazzi di più colori", author="Paesaggio", lang="it-IT")
        self.addPageTemplates([PageTemplate("t", [Frame(M, 18 * mm, W, H - 38 * mm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=self.piede)])

    def piede(self, c, _):
        c.saveState(); c.setStrokeColor(ORO); c.setLineWidth(0.6); c.line(M, 14.5 * mm, L - M, 14.5 * mm)
        c.setFont("AI", 8.6); c.setFillColor(GRIGIO); c.drawString(M, 9.8 * mm, "Paesaggio, mazzi di più colori"); c.drawRightString(L - M, 9.8 * mm, str(self.page)); c.restoreState()

    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name == "h":
            k = f"s{id(f)}"; self.canv.bookmarkPage(k); self.canv.addOutlineEntry(f.getPlainText(), k, 0, True)


def main():
    D = Path(sys.argv[1]); leggi = lambda f: json.load(open(D / f, encoding="utf-8"))
    dati = dict(caso=leggi("casuali.json"), bene=leggi("costruiti.json"), sec=leggi("secondo-giro.json"), extra=leggi("controprove.json"))
    ns = dict(globals(), **dati)
    exec(compile((QUI / "misti_testi.py").read_text(encoding="utf-8"), "misti_testi.py", "exec"), ns)
    Doc(sys.argv[2]).build(ns["storia"])


if __name__ == "__main__":
    main()
