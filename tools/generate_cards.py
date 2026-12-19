#!/usr/bin/env python3
"""Genera le facce carta dal layout estratto dalla foto placeholder.

Layout coerente per tutte le carte: bordo scuro, pergamena, titolo serif,
tipo ed elemento, finestra illustrazione, box descrizione, costi a pallini
(colorato = elementale, grigio = generico), attacco/vita in basso a sinistra.
"""
import math, os, re
from PIL import Image, ImageDraw, ImageFont

W, H = 600, 840
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "cards")
os.makedirs(OUT, exist_ok=True)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

ELEMENTS = {
    "sangue":    {"color": (165, 30, 35),  "light": (235, 200, 195), "symbol": "✦", "label": "Sangue"},
    "luce":      {"color": (220, 170, 20), "light": (250, 240, 200), "symbol": "☀", "label": "Luce"},
    "meccanico": {"color": (105, 105, 110),"light": (225, 225, 228), "symbol": "⚙", "label": "Meccanico"},
    "mente":     {"color": (35, 110, 170), "light": (205, 228, 245), "symbol": "◎", "label": "Mente"},
    "botanico":  {"color": (45, 140, 60),  "light": (215, 240, 205), "symbol": "❀", "label": "Botanico"},
}
PARCHMENT = (238, 228, 200)
INK = (35, 28, 20)

def slug(name):
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")

def font(path, size):
    return ImageFont.truetype(path, size)

def gradient(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        draw.line([(x0, y), (x1, y)], fill=c)

def art(draw, box, element, kind):
    x0, y0, x1, y1 = box
    el = ELEMENTS[element]
    gradient(draw, box, el["light"], el["color"])
    # colline
    for i, (amp, col) in enumerate([(46, tuple(min(255, c + 25) for c in el["color"])),
                                      (30, el["color"])]):
        pts = [(x0, y1)]
        for x in range(x0, x1 + 1, 12):
            pts.append((x, y1 - 70 - i * 55 + math.sin(x / 85.0 + i * 2.1) * amp))
        pts.append((x1, y1))
        draw.polygon(pts, fill=col)
    # simbolo elemento grande, semitrasparente via colore chiaro
    f = font(SANS, 210)
    draw.text(((x0 + x1) / 2, (y0 + y1) / 2 - 18), el["symbol"], font=f,
              fill=(255, 252, 240), anchor="mm", stroke_width=3, stroke_fill=INK)
    draw.rectangle(box, outline=INK, width=4)

def pips(draw, cx, cy, elem_cost, generic_cost, element):
    total = elem_cost + generic_cost
    r, gap = 17, 42
    x = cx - (total - 1) * gap / 2
    for i in range(total):
        fill = ELEMENTS[element]["color"] if i < elem_cost else (150, 145, 135)
        draw.ellipse([x - r, cy - r, x + r, cy + r], fill=fill, outline=INK, width=3)
        x += gap

def card(name, kind_label, element, cost=0, elem_cost=0, desc="", atk=None, hp=None, prod=None, slots=None):
    img = Image.new("RGB", (W, H), (18, 16, 14))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([14, 14, W - 14, H - 14], 26, fill=PARCHMENT, outline=(90, 70, 45), width=4)
    # titolo
    d.rounded_rectangle([38, 36, W - 38, 112], 12, fill=(248, 242, 222), outline=INK, width=3)
    d.text((W / 2, 74), name.upper(), font=font(SERIF_B, 40), fill=INK, anchor="mm")
    # tipo + elemento
    el = ELEMENTS[element]
    d.text((46, 138), kind_label, font=font(SERIF, 27), fill=INK, anchor="lm")
    d.text((W - 46, 138), f"{el['symbol']} {el['label']}", font=font(SANS, 27),
           fill=el["color"], anchor="rm")
    # illustrazione: foto generata se esiste, altrimenti placeholder dipinto
    art_path = os.path.join(os.path.dirname(__file__), "..", "assets", "art", slug(name) + ".webp")
    if os.path.exists(art_path):
        photo = Image.open(art_path).convert("RGB")
        box = (38, 166, W - 38, 520)
        tw, th = box[2] - box[0], box[3] - box[1]
        scale = max(tw / photo.width, th / photo.height)
        photo = photo.resize((int(photo.width * scale), int(photo.height * scale)), Image.LANCZOS)
        left = (photo.width - tw) // 2
        top = (photo.height - th) // 2
        img.paste(photo.crop((left, top, left + tw, top + th)), (box[0], box[1]))
        d.rectangle(box, outline=INK, width=4)
    else:
        art(d, (38, 166, W - 38, 520), element, kind_label)
    # costi o produzione
    if prod is not None:
        d.text((46, 552), "Produzione", font=font(SERIF, 26), fill=INK, anchor="lm")
        pips(d, W - 120, 552, prod, 0, element)
        d.text((46, 592), "Slot struttura", font=font(SERIF, 26), fill=INK, anchor="lm")
        for i in range(slots):
            x = W - 170 + i * 52
            d.rectangle([x, 574, x + 36, 610], outline=INK, width=3)
    elif cost:
        pips(d, W / 2, 556, elem_cost, cost - elem_cost, element)
    # descrizione
    d.rounded_rectangle([38, 626, W - 38, H - 38], 10, fill=(248, 242, 222), outline=INK, width=3)
    d.multiline_text((W / 2, 716), desc, font=font(SERIF, 27), fill=INK, anchor="mm", align="center", spacing=8)
    # attacco / vita
    if atk is not None:
        for i, val in enumerate([atk, hp]):
            x = 46 + i * 74
            d.rectangle([x, 548, x + 62, 612], fill=(20, 18, 16), outline=PARCHMENT, width=3)
            d.text((x + 31, 580), str(val), font=font(SERIF_B, 38), fill=(248, 242, 222), anchor="mm")
    img.save(os.path.join(OUT, slug(name) + ".jpg"), quality=92)

def retro():
    img = Image.new("RGB", (W, H), (18, 16, 14))
    d = ImageDraw.Draw(img)
    gradient(d, (14, 14, W - 14, H - 14), (205, 222, 238), (95, 140, 70))
    for i in range(3):
        pts = [(14, H - 14)]
        for x in range(14, W - 13, 12):
            pts.append((x, H - 190 - i * 90 + math.sin(x / 95.0 + i * 1.7) * 42))
        pts.append((W - 14, H - 14))
        d.polygon(pts, fill=(70 + i * 22, 125 + i * 18, 58 + i * 10))
    cx, cy = W / 2, H / 2 - 40
    d.line([(cx, cy - 190), (cx, cy + 190)], fill=(12, 12, 12), width=22)
    d.line([(cx - 150, cy), (cx + 150, cy)], fill=(12, 12, 12), width=22)
    for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
        tip = (cx + dx * 215, cy + dy * 215)
        base = (cx + dx * 150, cy + dy * 150)
        perp = (dy * 34, dx * 34)
        d.polygon([tip, (base[0] + perp[0], base[1] + perp[1]),
                   (base[0] - perp[0], base[1] - perp[1])], fill=(12, 12, 12))
    d.rounded_rectangle([14, 14, W - 14, H - 14], 26, outline=(18, 16, 14), width=10)
    img.save(os.path.join(OUT, "retro.jpg"), quality=92)

CARDS = [
    # nome, tipo, elemento, costo, costo elementale, descrizione, atk, hp, prod, slot
    ("Praterie", "Terreno", "botanico", 0, 0, "Un campo aperto.\nQui qualcosa crescerà.", None, None, 1, 3),
    ("Bosco Basso", "Terreno", "botanico", 0, 0, "Alberi bassi,\nombra fitta.", None, None, 1, 3),
    ("Collina Chiara", "Terreno", "luce", 0, 0, "Il sole arriva\nprima qui.", None, None, 1, 3),
    ("Riva Lenta", "Terreno", "mente", 0, 0, "L'acqua pensa\nprima di scorrere.", None, None, 1, 3),
    ("Strada Bianca", "Terreno", "luce", 0, 0, "Qualcuno è passato.\nNon è tornato.", None, None, 1, 3),
    ("Orto di Pietra", "Terreno", "meccanico", 0, 0, "Si coltiva\nciò che resta.", None, None, 1, 3),
    ("Palude Scura", "Terreno", "sangue", 0, 0, "L'acqua è ferma.\nTroppo ferma.", None, None, 1, 3),
    ("Vigna Vecchia", "Terreno", "botanico", 0, 0, "Le radici ricordano\nogni vendemmia.", None, None, 1, 3),
    ("Cava Spenta", "Terreno", "meccanico", 0, 0, "La macchina dorme.\nNon per sempre.", None, None, 1, 3),
    ("Terrazza d'Oro", "Terreno ricco", "luce", 0, 0, "Produce di più.\nCostruisce di meno.", None, None, 2, 2),
    ("Pozzo Nero", "Terreno maledetto", "sangue", 0, 0, "Produce 3.\nOgni turno perdi 1 vita.", None, None, 3, 1),
    ("Granaio", "Struttura", "botanico", 2, 1, "Copre le creature\nche vi entrano.", None, None, None, None),
    ("Torretta", "Struttura", "meccanico", 2, 1, "Copre le creature\nche vi entrano.", None, None, None, None),
    ("Serra", "Struttura", "botanico", 2, 1, "Copre le creature\nche vi entrano.", None, None, None, None),
    ("Cripta", "Struttura", "sangue", 2, 1, "Copre le creature\nche vi entrano.", None, None, None, None),
    ("Officina", "Struttura", "meccanico", 2, 1, "Copre le creature\nche vi entrano.", None, None, None, None),
    ("Altare", "Struttura", "luce", 2, 1, "Copre le creature\nche vi entrano.", None, None, None, None),
    ("Maiale", "Creatura", "botanico", 1, 1, "Non sa niente.\nÈ già qualcosa.", 1, 2, None, None),
    ("Guardiano", "Creatura", "luce", 2, 1, "Sta fermo.\nÈ il suo lavoro.", 2, 3, None, None),
    ("Bestia da Lane", "Creatura", "sangue", 3, 1, "Conosce una sola\nstrada: avanti.", 3, 4, None, None),
    ("Colosso Stanco", "Creatura", "meccanico", 4, 1, "Mantenimento 1.\nSe non paghi, muore.", 4, 5, None, None),
    ("Re Senza Terra", "Creatura", "mente", 5, 1, "Mantenimento 1.\nRegna sul vuoto.", 4, 6, None, None),
    ("Scossa", "Oggetto rapido", "mente", 2, 1, "2 danni alla creatura\nscoperta più forte.", None, None, None, None),
    ("Rosario", "Oggetto rapido", "luce", 1, 1, "Recupera 3 vita.", None, None, None, None),
    ("Confinamento", "Oggetto trappola", "sangue", 2, 1, "Quando una creatura attacca\nin questo lane: 2 danni.", None, None, None, None),
    ("Filo Teso", "Oggetto trappola", "meccanico", 1, 1, "Quando una creatura attacca\nin questo lane: 1 danno.", None, None, None, None),
]

if __name__ == "__main__":
    retro()
    for c in CARDS:
        card(*c)
    print(f"{len(CARDS) + 1} carte generate in {OUT}")
