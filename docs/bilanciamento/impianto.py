"""Impianto grafico del PDF: caratteri, stili, tabelle e grafici vettoriali (reportlab)."""
from pathlib import Path

from reportlab.graphics.shapes import Drawing, Line, Path as Tratto, Rect, String
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, CondPageBreak, PageBreak, Flowable, Frame, KeepTogether, PageTemplate, Paragraph, Spacer, Table, TableStyle

QUI = Path(__file__).parent
for nome, file in {"T": "tab-400", "TM": "tab-500", "TS": "tab-600", "TB": "tab-700", "TI": "inter-400i", "G": "grandstander-700", "GB": "grandstander-800"}.items():
    pdfmetrics.registerFont(TTFont(nome, str(QUI / "caratteri" / f"{file}.ttf")))
pdfmetrics.registerFontFamily("T", normal="T", bold="TS", italic="TI", boldItalic="TS")

INCHIOSTRO, GRIGIO, FILO, CARTA, VIOLA = map(HexColor, ("#2a1638", "#6b6278", "#e4dfe9", "#fbf8f2", "#5b3bb8"))
COLORE = {"Sangue": "#ec4647", "Luce": "#f2a600", "Meccanico": "#f47230", "Mente": "#6a4ce2", "Botanico": "#008a17", "Generico": "#7d849c"}
BENE, MALE = HexColor("#0b7a3b"), HexColor("#b4232f")
L, A = A4
MARGINE = 18 * mm
LARGO = L - 2 * MARGINE

def stile(n, **k):
    return ParagraphStyle(n, **{"fontName": "T", "fontSize": 9.6, "leading": 14, "textColor": INCHIOSTRO, **k})
P = stile("p", spaceAfter=6)
PICCOLO = stile("piccolo", fontSize=8, leading=11, textColor=GRIGIO, spaceAfter=6)
H1 = stile("h1", fontName="GB", fontSize=21, leading=24, spaceAfter=8, textColor=INCHIOSTRO)
H2 = stile("h2", fontName="G", fontSize=13, leading=16, spaceBefore=10, spaceAfter=4)
GRANDE = stile("grande", fontSize=11.4, leading=16.6, spaceAfter=8)
FORMULA = stile("formula", fontName="TS", fontSize=11, leading=17, alignment=TA_CENTER)
CEL, CELB, CELC, CELR = stile("c", fontSize=8.2, leading=10.4), stile("cb", fontName="TS", fontSize=8.2, leading=10.4), stile("cc", fontSize=8.2, leading=10.4, alignment=TA_CENTER), stile("cr", fontSize=8.2, leading=10.4, alignment=TA_RIGHT)
TES = stile("tes", fontName="TS", fontSize=7.6, leading=9.4, textColor=GRIGIO)
TESC = stile("tesc", fontName="TS", fontSize=7.6, leading=9.4, textColor=GRIGIO, alignment=TA_CENTER)

apo = lambda t: str(t).replace("'", "’")
p = lambda t, s=P: Paragraph(apo(t), s)
def num(x, d=1, segno=True):
    s = f"{abs(x):.{d}f}".replace(".", ",")
    return (("+" if x > 0 else "−" if x < 0 else "") if segno else ("−" if x < 0 else "")) + s
perc = lambda x, d=1: num(x, d, False) + "%"

def tabella(testa, righe, larghi, centro=(), grassetto=(), righello=True, piccola=False, evidenzia=(), sfondi=None):
    """Tabella con testata ripetuta; `centro` e `grassetto` sono indici di colonna."""
    def cella(x, i, testata=False):
        if not isinstance(x, (str, int, float)):
            return x
        if testata:
            return Paragraph(apo(x), TESC if i in centro else TES)
        return Paragraph(apo(x), CELB if i in grassetto and i not in centro else CELC if i in centro else CEL)
    dati = [[cella(x, i, True) for i, x in enumerate(testa)]] + [[cella(x, i) for i, x in enumerate(r)] for r in righe]
    t = Table(dati, colWidths=[w * LARGO for w in larghi], repeatRows=1, hAlign="LEFT")
    s = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 0), (-1, 0), 0.9, INCHIOSTRO), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
         ("TOPPADDING", (0, 0), (-1, -1), 1.6 if piccola else 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2 if piccola else 3.6)]
    if righello:
        s.append(("LINEBELOW", (0, 1), (-1, -1), 0.4, FILO))
    s += [("BACKGROUND", (0, r + 1), (-1, r + 1), HexColor("#fff3d1")) for r in evidenzia]
    for (c, r), col in (sfondi or {}).items():
        s.append(("BACKGROUND", (c, r + 1), (c, r + 1), HexColor(col)))
    t.setStyle(TableStyle(s))
    return t

class Riquadro(Flowable):
    """Un blocco su fondo tenue con un testo e, se serve, un titolo."""
    def __init__(self, contenuto, fondo="#f3eefb", largo=LARGO, spazio=9):
        super().__init__(); self.c, self.f, self.l, self.s = contenuto, HexColor(fondo), largo, spazio
    def wrap(self, w, h):
        self.h = sum(c.wrap(self.l - 2 * self.s - 4, h)[1] + c.getSpaceAfter() for c in self.c) - self.c[-1].getSpaceAfter() + 2 * self.s; return self.l, self.h
    def draw(self):
        self.canv.setFillColor(self.f); self.canv.roundRect(0, 0, self.l, self.h, 7, stroke=0, fill=1); y = self.h - self.s
        for c in self.c:
            hh = c.wrap(self.l - 2 * self.s - 4, 9999)[1]; c.drawOn(self.canv, self.s + 2, y - hh); y -= hh + c.getSpaceAfter()

def testo(d, x, y, s, corpo=7.6, font="T", colore=GRIGIO, ancora="start"):
    d.add(String(x, y, apo(s), fontName=font, fontSize=corpo, fillColor=colore, textAnchor=ancora))

def barra(d, x0, x1, y, h, colore):
    """Barra orizzontale sottile, punta arrotondata dal lato del dato, base dritta."""
    if abs(x1 - x0) < 0.5:
        return
    r = min(3.2, abs(x1 - x0), h / 2); v = 1 if x1 > x0 else -1; q = Tratto(fillColor=HexColor(colore), strokeColor=None)
    q.moveTo(x0, y); q.lineTo(x1 - v * r, y); q.curveTo(x1 - v * r * 0.45, y, x1, y + r * 0.45, x1, y + r); q.lineTo(x1, y + h - r); q.curveTo(x1, y + h - r * 0.45, x1 - v * r * 0.45, y + h, x1 - v * r, y + h); q.lineTo(x0, y + h); q.closePath(); d.add(q)

def forza_elementi(serie, titoli, largo=LARGO, mn=25, mx=75):
    """Un pannello per situazione: quanto vince ogni elemento, con la fascia obiettivo fra 45 e 55."""
    n = len(serie); sx, gap = 56, 14; w = (largo - sx - gap * (n - 1)) / n; riga, h = 17, 17 * 6 + 34; d = Drawing(largo, h); nomi = list(COLORE)
    for i, g in enumerate(nomi):
        testo(d, 0, h - 31 - riga * i, g, 8.4, "TM", INCHIOSTRO)
    for k, (s, t) in enumerate(zip(serie, titoli)):
        x0 = sx + k * (w + gap); X = lambda v: x0 + (min(mx, max(mn, v)) - mn) / (mx - mn) * w
        d.add(Rect(X(45), 13, X(55) - X(45), riga * 6 + 2, fillColor=HexColor("#e6f4ea"), strokeColor=None)); testo(d, x0, h - 10, t, 8.6, "TS", INCHIOSTRO)
        d.add(Line(X(50), 13, X(50), 15 + riga * 6, strokeColor=GRIGIO, strokeWidth=0.6))
        for v in (30, 50, 70):
            testo(d, X(v), 3, f"{v}%", 7, ancora="middle")
        for i, g in enumerate(nomi):
            y = h - 34 - riga * i; v = s[g]; barra(d, X(50), X(v), y, 9, COLORE[g]); testo(d, X(v) + (3 if v >= 50 else -3), y + 1.7, num(v, 1, False), 7.4, "TM", INCHIOSTRO, "start" if v >= 50 else "end")
    return d

def barre(voci, largo=LARGO, sx=150, colore="#6a4ce2", unita="", mx=None, mn=0, riga=16, d_=1, segno=True):
    """Barre orizzontali con etichetta e valore. voci = [(etichetta, valore, colore facoltativo)]"""
    vs = [v[1] for v in voci]; mx = mx or max(max(vs), 0); mn = min(mn, min(vs)); h = riga * len(voci) + 4; d = Drawing(largo, h); w = largo - sx - 40 - (30 if mn < 0 else 0); o = sx + (30 if mn < 0 else 0); X = lambda v: o + (v - mn) / (mx - mn) * w
    d.add(Line(X(0), 0, X(0), h, strokeColor=GRIGIO, strokeWidth=0.6))
    for i, v in enumerate(voci):
        y = h - riga * (i + 1) + 3; testo(d, 0, y + 2, v[0], 8.4, "T", INCHIOSTRO); barra(d, X(0), X(v[1]), y, 9, v[2] if len(v) > 2 else colore); testo(d, X(v[1]) + (4 if v[1] >= 0 else -4), y + 1.7, num(v[1], d_, segno) + unita, 7.8, "TM", INCHIOSTRO, "start" if v[1] >= 0 else "end")
    return d

def curva(serie, largo=LARGO * 0.62, alto=170, xs=(1, 2, 3, 4, 5, 6), titolo_x="", titolo_y="", ymin=None, ymax=None, passi=4):
    """Linee con punti: serie = [(nome, [valori], colore)]; il nome sta in fondo alla linea."""
    d = Drawing(largo, alto); x0, y0, x1, y1 = 30, 26, largo - 96, alto - 16; vv = [v for s in serie for v in s[1] if v is not None]; a = ymin if ymin is not None else min(vv); b = ymax if ymax is not None else max(vv); X = lambda i: x0 + (i / (len(xs) - 1)) * (x1 - x0); Y = lambda v: y0 + (v - a) / (b - a) * (y1 - y0)
    for k in range(passi + 1):
        v = a + (b - a) * k / passi; d.add(Line(x0, Y(v), x1, Y(v), strokeColor=FILO, strokeWidth=0.6)); testo(d, x0 - 5, Y(v) - 2.6, num(v, 0 if float(v).is_integer() else 1, False), 7.4, ancora="end")
    for i, x in enumerate(xs):
        testo(d, X(i), y0 - 12, str(x), 7.6, ancora="middle")
    testo(d, (x0 + x1) / 2, 2, titolo_x, 7.8, ancora="middle"); testo(d, 0, alto - 7, titolo_y, 7.8)
    for nome, val, col in serie:
        q = Tratto(strokeColor=HexColor(col), strokeWidth=2, fillColor=None, strokeLineCap=1, strokeLineJoin=1); primo = True; fine = None
        for i, v in enumerate(val):
            if v is None: continue
            (q.moveTo if primo else q.lineTo)(X(i), Y(v)); primo = False; fine = (X(i), Y(v))
        d.add(q)
        for i, v in enumerate(val):
            if v is not None: d.add(Rect(X(i) - 3.4, Y(v) - 3.4, 6.8, 6.8, rx=3.4, ry=3.4, fillColor=HexColor(col), strokeColor=HexColor("#ffffff"), strokeWidth=1.2))
        testo(d, fine[0] + 8, fine[1] - 2.6, nome, 7.8, "TM", INCHIOSTRO)
    return d

class Documento(BaseDocTemplate):
    def __init__(self, file, titolo):
        super().__init__(str(file), pagesize=A4, leftMargin=MARGINE, rightMargin=MARGINE, topMargin=19 * mm, bottomMargin=17 * mm, title=titolo, author="Paesaggio", lang="it-IT")
        f = Frame(MARGINE, 17 * mm, LARGO, A - 36 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0); self.addPageTemplates([PageTemplate("tutte", [f], onPage=self.piede)])
    def piede(self, c, _):
        c.saveState(); c.setFont("T", 7.6); c.setFillColor(GRIGIO); c.drawString(MARGINE, 9.5 * mm, "Paesaggio, analisi di bilanciamento"); c.drawRightString(L - MARGINE, 9.5 * mm, str(self.page)); c.restoreState()
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("tit", "h1", "h2"):
            k = f"s{id(f)}"; self.canv.bookmarkPage(k); self.canv.addOutlineEntry(f.getPlainText(), k, 1 if f.style.name == "h2" else 0, True)
insieme = lambda *x: KeepTogether(list(x))
spazio = lambda h=6: Spacer(1, h)
def sezione():
    """Salta pagina solo se resta meno di metà foglio."""
    return [Spacer(1, 16), CondPageBreak(125 * mm)]
__all__ = [n for n in dir() if not n.startswith("_")] + ["CELR"]
