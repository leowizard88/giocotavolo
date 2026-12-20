#!/usr/bin/env python3
"""Layout v5 approvato da Leonardo (2026-12-20), applicato a tutte le carte.

Categorie distinte solo da cornice/testata/pannello testo; illustrazione
dominante a tutto campo, soggetto centrato, niente blur, niente etichette
ovvie, niente cerchi dorati, niente forme sopra l'illustrazione.
Severance: zoom ridotto, soggetto intero.
"""
import math, os, re
from PIL import Image, ImageDraw, ImageFont

W, H = 750, 1050
ROOT = os.path.join(os.path.dirname(__file__), "..")
SER = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CREAM = (250, 241, 214); INK = (43, 32, 25); GOLD = (196, 154, 74); DARK = (35, 28, 27)
EL = {"Sangue": (146, 45, 54), "Luce": (196, 148, 40), "Meccanico": (128, 84, 48),
      "Mente": (62, 92, 158), "Botanico": (67, 116, 65), "Generico": (112, 105, 98)}
CATCOL = {"Terreno": (67, 116, 65), "Struttura": (151, 112, 55), "Magia": (105, 83, 145),
          "Reliquia": (146, 45, 54), "Creatura": (58, 112, 82), "Token": (92, 63, 45)}
# Zoom speciali: soggetto intero, meno zoommato (richiesta Leonardo).
# Omini ripristinati dalle facce originali (crop orizzontale): zoom a
# larghezza carta, scena intera, niente rifacimento illustrazioni.
_OMINI_ORIG = ["Ominidi", "Omino divertente", "Omino nero", "Omino del male",
               "Omino del bene", "Re omino", "Omino di cristallo",
               "Omino fantasma", "Coppia di omini", "Omino pazzo",
               "Omino per bene", "Omino amore", "Omino triste",
               "Omino di omini", "Omino vampiro", "Omino obeso", "Omino bianco"]
ZOOM = {"Severance": 0.88, **{n: 0.72 for n in _OMINI_ORIG}}
FOCUS = {"Severance": (500, 430), **{n: (500, 600) for n in _OMINI_ORIG}}
# Override manuali audit visivo 2026-12-20: tagliati/decentrati nonostante salienza
ZOOM.update({"Gigante severo": 0.80, "Fauno performativo": 0.82,
  "Centrale di produzione R-13": 0.85, "Bolla di sangue": 0.78,
  "Contratto vampirico": 0.72, "Piedistallo promateriale": 0.85,
  "Architettare": 1.15, "Sismocronimetro alato": 1.10,
  "Stregone della solitudine": 1.35, "Paladino di Combrance": 1.0,
  "Studioso generico": 1.20, "Ominopoli": 1.10, "Manipolazione": 1.10,
  "Pioggia": 1.10, "Cittadella d'argento": 1.25, "Inciampare": 1.15,
  "Malumaca": 1.10, "Drago volante dei novi pensieri": 1.05,
  "Cataclisma divino": 0.90, "Cristallo di mana": 0.90})
FOCUS.update({"Gigante severo": (500, 380), "Fauno performativo": (500, 420),
  "Centrale di produzione R-13": (500, 400), "Ingegnere": (430, 700),
  "Yorkweather City": (500, 650), "Bolla di sangue": (450, 450),
  "Fossa Aberrante": (500, 620), "Contratto vampirico": (500, 500),
  "Piedistallo promateriale": (500, 550), "Fumatore incallito": (430, 600),
  "Architettare": (500, 300), "Sismocronimetro alato": (500, 300),
  "Neroinina di Gulliver": (600, 350), "Rosario": (620, 500),
  "Naturalizzare": (350, 500), "Omino blu": (620, 500),
  "Manipolazione": (650, 700), "Pioggia": (500, 750),
  "Cittadella d'argento": (520, 680), "Camera di prismi": (580, 550),
  "Fantasma della spazzatura": (580, 650),
  "Decafantasia del prodotto mentale": (600, 500), "Inciampare": (500, 400),
  "Sala studi": (500, 650), "Periodo": (500, 600),
  "Drago volante dei novi pensieri": (600, 350), "Caveau sinistro": (500, 650),
  "Pianura lancinante": (500, 700), "Lande di cemento": (500, 650),
  "Banca della memoria": (600, 600), "Grande tundra piangente": (500, 650),
  "Malumaca": (500, 650), "Richiamo della natura": (500, 600),
  "Valanga di sangue": (500, 550), "Cataclisma divino": (500, 600),
  "Cristallo di mana": (500, 600), "Cava di cristalli": (400, 600),
  "Stregone della solitudine": (500, 800), "Paladino di Combrance": (380, 900),
  "Studioso generico": (500, 650)})


def F(p, s): return ImageFont.truetype(p, s)


def category(c):
    if "token" in c.get("stato", "") or "Token" in c.get("subtype", ""):
        return "Token"
    if c["kind"] == "Magia reliquia":
        return "Reliquia"
    if c["kind"].startswith("Magia") or c["kind"] == "Incantesimo":
        return "Magia"
    return c["kind"]  # Terreno / Struttura / Creatura


def auto_focus(src):
    """Centro di salienza del soggetto (per mille).

    Molte illustrazioni Redon hanno il soggetto nel terzo basso: con la
    focale fissa (500,420) finiva sotto indicatori/pannello testo e la
    finestra visibile restava cielo vuoto (Agricoltore, Fontana).
    Salienza = gradiente + scarto dal fondo sfocato + saturazione.
    """
    try:
        import numpy as np
        from PIL import ImageFilter
        small = src.resize((192, 256)).filter(ImageFilter.GaussianBlur(2))
        a = np.asarray(small, dtype=float)
        gray = a.mean(axis=2)
        sat = a.max(axis=2) - a.min(axis=2)
        grad = (np.abs(np.diff(gray, axis=1, prepend=gray[:, :1])) +
                np.abs(np.diff(gray, axis=0, prepend=gray[:1, :])))
        bg = np.asarray(small.filter(ImageFilter.GaussianBlur(18)), dtype=float)
        dev = np.abs(a - bg).mean(axis=2)
        w = grad * 2 + dev * 1.5 + sat * 0.15
        w = np.maximum(w - np.percentile(w, 70), 0) ** 2
        yy, xx = np.mgrid[0:256, 0:192]
        tot = w.sum()
        if tot <= 0:
            return 500, 420
        cx = float((w * xx).sum() / tot / 191 * 1000)
        cy = float((w * yy).sum() / tot / 255 * 1000)
        # x smorzata: la salienza laterale (spine, sfondo) sposta troppo
        fx = 500 + (cx - 500) * 0.55
        return max(370, min(630, fx)), max(320, min(845, cy))
    except Exception:
        return 500, 420


def focal_art(path, name):
    """Illustrazione a tutto campo, soggetto centrato, nessun blur:
    fuori sorgente si replicano i pixel di bordo (come v5)."""
    src = Image.open(path).convert("RGB")
    fx, fy = FOCUS.get(name, auto_focus(src))
    cover = max(W / src.width, H / src.height)
    # soggetto molto basso/alto: zoom ridotto, resta intero nella finestra
    factor = 0.86 if (fy > 620 or fy < 350) else 0.94
    scale = ZOOM.get(name, cover * factor)
    fg = src.resize((round(src.width * scale), round(src.height * scale)), Image.LANCZOS)
    x = round(375 - fx / 1000 * fg.width)
    y = round(415 - fy / 1000 * fg.height)
    canvas = Image.new("RGB", (W, H))
    flip = fg.transpose(Image.FLIP_LEFT_RIGHT)
    if x > 0:
        canvas.paste(flip.crop((fg.width - x, 0, fg.width, fg.height)), (0, y))
    if x + fg.width < W:
        canvas.paste(flip.crop((0, 0, W - x - fg.width, fg.height)), (x + fg.width, y))
    flop = fg.transpose(Image.FLIP_TOP_BOTTOM)
    if y > 0:
        canvas.paste(flop.crop((0, fg.height - y, fg.width, fg.height)), (x, 0))
    if y + fg.height < H:
        canvas.paste(flop.crop((0, 0, fg.width, H - y - fg.height)), (x, y + fg.height))
    canvas.paste(fg, (x, y))
    return canvas.convert("RGBA")


def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = word
    if cur:
        lines.append(cur)
    return lines


def panel_shape(d, cat, box, fill, outline, width=5):
    x0, y0, x1, y1 = box
    if cat == "Terreno":
        pts = [(x0, y0 + 24)] + [(x0 + i * (x1 - x0) / 24, y0 + 24 - 20 * math.sin(i / 24 * math.pi)) for i in range(25)] + [(x1, y1 - 24), (x1 - 24, y1), (x0 + 24, y1), (x0, y1 - 24)]
    elif cat == "Struttura":
        pts = [(x0 + 28, y0), (x1 - 28, y0), (x1, y0 + 28), (x1, y1 - 18), (x1 - 18, y1), (x0 + 18, y1), (x0, y1 - 18), (x0, y0 + 28)]
    elif cat == "Magia":
        pts = [(x0 + 52, y0), (x1, y0), (x1, y1 - 52), (x1 - 52, y1), (x0, y1), (x0, y0 + 52)]
    elif cat == "Reliquia":
        pts = [(x0, y0 + 34), (W // 2 - 90, y0 + 34), (W // 2, y0), (W // 2 + 90, y0 + 34), (x1, y0 + 34), (x1, y1 - 26), (x1 - 26, y1), (x0 + 26, y1), (x0, y1 - 26)]
    elif cat == "Token":
        pts = [(x0, y0 + 16)] + [(x0 + i * (x1 - x0) / 18, y0 + (8 if i % 2 else 22)) for i in range(19)] + [(x1, y1 - 20), (x1 - 20, y1), (x0 + 20, y1), (x0, y1 - 20)]
    else:
        d.rounded_rectangle([x0 + 5, y0 + 7, x1 + 5, y1 + 7], 42, fill=(25, 16, 12, 95))
        d.rounded_rectangle(box, 42, fill=fill, outline=outline + (255,), width=width)
        return
    d.polygon([(x + 5, y + 7) for x, y in pts], fill=(25, 16, 12, 95))
    d.polygon(pts, fill=fill, outline=outline + (255,), width=width)


def cat_icon(d, cat, x, y, col, s=17):
    if cat == "Terreno":
        d.polygon([(x - s, y + s * .7), (x - s * .25, y - s * .7), (x + s * .25, y + s * .1), (x + s * .65, y - s * .45), (x + s, y + s * .7)], fill=col + (255,))
    elif cat == "Struttura":
        d.polygon([(x - s, y - s * .25), (x, y - s), (x + s, y - s * .25)], fill=col + (255,))
        for dx in [-.65, -.22, .22, .65]:
            d.rectangle([x + dx * s - 3, y - s * .1, x + dx * s + 3, y + s * .75], fill=col + (255,))
        d.rectangle([x - s, y + s * .75, x + s, y + s], fill=col + (255,))
    elif cat == "Magia":
        d.polygon([(x, y - s), (x + 5, y - 5), (x + s, y), (x + 5, y + 5), (x, y + s), (x - 5, y + 5), (x - s, y), (x - 5, y - 5)], fill=col + (255,))
    elif cat == "Reliquia":
        d.arc([x - s, y - s, x + s, y + s * 1.15], 180, 360, fill=col + (255,), width=5)
        d.line([x - s, y, x - s, y + s], fill=col + (255,), width=5)
        d.line([x + s, y, x + s, y + s], fill=col + (255,), width=5)
        d.polygon([(x, y - s * .35), (x + s * .45, y + s * .25), (x, y + s * .8), (x - s * .45, y + s * .25)], fill=GOLD + (255,))
    elif cat == "Creatura":
        d.ellipse([x - s * .62, y - s * .72, x + s * .62, y + s * .35], fill=col + (255,))
        d.polygon([(x - s * .55, y - s * .55), (x - s * .95, y - s * 1.05), (x - s * .15, y - s * .78)], fill=col + (255,))
        d.polygon([(x + s * .55, y - s * .55), (x + s * .95, y - s * 1.05), (x + s * .15, y - s * .78)], fill=col + (255,))
        d.ellipse([x - 9, y - 8, x - 2, y - 1], fill=INK + (255,))
        d.ellipse([x + 3, y - 8, x + 10, y - 1], fill=INK + (255,))
    else:
        d.rounded_rectangle([x - s, y - s * .72, x + s, y + s * .72], 7, outline=col + (255,), width=5)
        d.text((x, y), "T", font=F(SANSB, 25), fill=col, anchor="mm")


def header(im, c, cat):
    d = ImageDraw.Draw(im, "RGBA"); col = CATCOL[cat]
    panel_shape(d, cat, (30, 26, W - 30, 132), DARK + (240,), col, 6)
    pips = list(c["cost"].keys())
    name_w = W - 120 - 80 * len(pips)
    size = 43
    while size > 22 and d.textlength(c["name"], font=F(SER, size)) > name_w:
        size -= 2
    d.text((58, 79), c["name"], font=F(SER, size), fill=CREAM, anchor="lm")
    x = W - 92
    for k in reversed(pips):
        d.ellipse([x - 35, 44, x + 35, 114], fill=EL[k] + (255,), outline=CREAM + (255,), width=5)
        d.text((x, 80), str(c["cost"][k]),
               font=F(SANSB, 34), fill="white", anchor="mm")
        x -= 80
    label = cat.upper()
    tw = d.textlength(label, font=F(SANSB, 28)) + 86
    d.rounded_rectangle([46, 123, 46 + tw, 180], 28, fill=(20, 14, 12, 110))
    d.rounded_rectangle([42, 118, 42 + tw, 175], 28, fill=col + (255,), outline=CREAM + (255,), width=4)
    cat_icon(d, cat, 76, 147, CREAM)
    d.text((104, 147), label, font=F(SANSB, 28), fill="white", anchor="lm")


def frame(im, cat):
    d = ImageDraw.Draw(im, "RGBA"); col = CATCOL[cat]
    d.rounded_rectangle([8, 8, W - 8, H - 8], 48, outline=(30, 22, 20, 255), width=18)
    d.rounded_rectangle([19, 19, W - 19, H - 19], 42, outline=col + (255,), width=10)
    if cat == "Terreno":
        for y in range(230, 760, 66):
            for x, sx in [(19, 1), (W - 19, -1)]:
                d.line([x, y, x + sx * 22, y - 10], fill=col + (255,), width=6)
    elif cat == "Struttura":
        for x in range(90, W - 80, 64):
            d.rectangle([x, 10, x + 34, 30], fill=col + (255,))
            d.rectangle([x, H - 30, x + 34, H - 10], fill=col + (255,))
    elif cat == "Magia":
        for x in range(55, W - 55, 46):
            d.line([x, 34, x + 24, 34], fill=col + (230,), width=5)
            d.line([x, H - 34, x + 24, H - 34], fill=col + (230,), width=5)
        for y in range(210, 790, 46):
            d.line([34, y, 34, y + 24], fill=col + (230,), width=5)
            d.line([W - 34, y, W - 34, y + 24], fill=col + (230,), width=5)
    elif cat == "Reliquia":
        d.rounded_rectangle([W - 38, 205, W - 14, 735], 12, fill=col + (255,), outline=CREAM + (230,), width=3)
        for y in range(270, 710, 88):
            d.polygon([(W - 26, y - 17), (W - 15, y), (W - 26, y + 17), (W - 37, y)], fill=CREAM + (255,))
    elif cat == "Creatura":
        for y in range(235, 760, 72):
            d.polygon([(14, y), (42, y + 18), (14, y + 38)], fill=col + (255,))
            d.polygon([(W - 14, y), (W - 42, y + 18), (W - 14, y + 38)], fill=col + (255,))
    elif cat == "Token":
        for x in range(60, W - 55, 52):
            d.line([x, 32, x + 28, 32], fill=CREAM + (235,), width=5)
            d.line([x, H - 32, x + 28, H - 32], fill=CREAM + (235,), width=5)
        for y in range(220, 790, 52):
            d.line([32, y, 32, y + 28], fill=CREAM + (235,), width=5)
            d.line([W - 32, y, W - 32, y + 28], fill=CREAM + (235,), width=5)


def indicator_icon(d, icon, x, y):
    if icon == "leaf":
        d.polygon([(x - 18, y + 18), (x - 12, y - 14), (x + 18, y - 20), (x + 14, y + 12), (x - 4, y + 22)], fill=CREAM + (255,))
    elif icon == "house":
        d.polygon([(x - 24, y - 2), (x, y - 25), (x + 24, y - 2)], fill=CREAM + (255,))
        d.rectangle([x - 18, y - 2, x + 18, y + 23], fill=CREAM + (255,))
        d.rectangle([x - 6, y + 5, x + 6, y + 23], fill=INK + (255,))
    elif icon == "sword":
        d.line([x - 18, y + 20, x + 18, y - 20], fill=CREAM + (255,), width=8)
        d.polygon([(x + 12, y - 26), (x + 27, y - 27), (x + 20, y - 12)], fill=CREAM + (255,))
        d.line([x - 22, y + 8, x - 8, y + 22], fill=GOLD + (255,), width=7)
    elif icon == "heart":
        d.polygon([(x, y + 27), (x - 27, y - 2), (x - 20, y - 20), (x - 5, y - 24), (x, y - 10),
                   (x + 5, y - 24), (x + 20, y - 20), (x + 27, y - 2)], fill=CREAM + (255,))
    elif icon == "drop":
        d.polygon([(x, y - 28), (x + 20, y + 8), (x + 10, y + 24), (x - 10, y + 24), (x - 20, y + 8)], fill=CREAM + (255,))
    elif icon == "gem":
        d.polygon([(x, y - 26), (x + 20, y - 4), (x, y + 27), (x - 20, y - 4)], fill=CREAM + (255,))


def indicator(im, cat, box, icon, value, label, col):
    d = ImageDraw.Draw(im, "RGBA")
    panel_shape(d, cat, box, (42, 33, 30, 244), col, 5)
    x0, y0, x1, y1 = box; cy = (y0 + y1) // 2
    d.ellipse([x0 + 16, cy - 36, x0 + 88, cy + 36], fill=col + (255,), outline=CREAM + (255,), width=4)
    indicator_icon(d, icon, x0 + 52, cy)
    d.text((x0 + 104, cy - 17), value, font=F(SANSB, 38), fill=CREAM, anchor="lm")
    d.text((x0 + 104, cy + 27), label.upper(), font=F(SANSB, 18), fill=(232, 214, 174), anchor="lm")


def indicators(c, cat):
    out = []
    if cat == "Terreno":
        if c["prod"]:
            label = "produce " + " ".join(f"+{v} {k}" for k, v in c["prod"].items())
            first = next(iter(c["prod"]))
            out.append(("leaf", f"+{sum(c['prod'].values())}", label, EL[first]))
        else:
            out.append(("gem", "+1", "cristallo di mana", EL["Generico"]))
        out.append(("house", str(c["slots"]), "slot Struttura", CATCOL[cat]))
    elif cat in ("Creatura", "Token"):
        atk = "*" if c["name"] == "Coppia di omini" else str(c["atk"])
        hp = "*" if c["name"] == "Coppia di omini" else str(c["hp"])
        out = [("sword", atk, "attacco", EL["Sangue"]), ("heart", hp, "vita", CATCOL["Creatura"])]
    elif cat == "Reliquia":
        m = re.search(r"[Mm]antenimento[^:]*:\s*(\d+)\s*vita", c["text"])
        if m:
            out = [("drop", m.group(1), "mantenimento", EL["Sangue"])]
    return out[:2]


def text_block(im, c, cat):
    d0 = ImageDraw.Draw(im, "RGBA")
    size = 30
    while size > 19:
        lines = wrap(d0, c["text"], F(SANS, size), W - 144)
        if len(lines) * (size + 9) <= 150:
            break
        size -= 1
    lines = wrap(d0, c["text"], F(SANS, size), W - 144)
    top = max(578, 1000 - (185 + len(lines) * (size + 9) + 16))
    box = (42, top, W - 42, 1000)
    d = ImageDraw.Draw(im, "RGBA")
    panel_shape(d, cat, box, (248, 238, 211, 246), CATCOL[cat])
    x0, y0, x1, y1 = box
    dy = 20 if cat in ("Reliquia", "Terreno", "Token") else 0
    typeline = c["kind"] + ((" · " + c["subtype"]) if c.get("subtype") else "")
    size = 24
    while size > 15 and d.textlength(typeline.upper(), font=F(SANSB, size)) > x1 - x0 - 60:
        size -= 1
    d.text((x0 + 30, y0 + 34 + dy), typeline.upper(), font=F(SANSB, size), fill=(104, 72, 42))
    d.line([x0 + 30, y0 + 72 + dy, x1 - 30, y0 + 72 + dy], fill=GOLD + (190,), width=3)
    lines = wrap(d, c["text"], F(SANS, size), x1 - x0 - 60)
    y = y0 + 88 + dy
    for line in lines:
        d.text((x0 + 30, y), line, font=F(SANS, size), fill=INK)
        y += size + 9
    return size, len(lines), top


def make_card_v5(c, slug):
    cat = category(c)
    art = os.path.join(ROOT, "assets/illustrazioni", slug(c["name"]) + ".webp")
    assert os.path.exists(art), ("illustrazione mancante", c["name"], art)
    im = focal_art(art, c["name"])
    header(im, c, cat)
    size, nlines, top = text_block(im, c, cat)
    inds = indicators(c, cat)
    iy1, iy0 = top - 20, top - 110
    if len(inds) == 1:
        indicator(im, cat, (185, iy0, W - 185, iy1), *inds[0])
    elif len(inds) == 2:
        indicator(im, cat, (42, iy0, 362, iy1), *inds[0])
        indicator(im, cat, (388, iy0, W - 42, iy1), *inds[1])
    frame(im, cat)
    # output 600x840: leggibile in carta grande, peso repo contenuto
    out = im.convert("RGB").resize((600, 840), Image.LANCZOS)
    return out.quantize(colors=256, method=Image.MEDIANCUT).convert("RGB"), cat, size, nlines
