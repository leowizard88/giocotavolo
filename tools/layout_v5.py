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
ZOOM = {"Severance": 0.88, **{n: 0.86 for n in _OMINI_ORIG}}
FOCUS = {"Severance": (500, 430), **{n: (500, 500) for n in _OMINI_ORIG}}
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


# Elenco Leonardo 2026-12-20 23:25: soggetto centrato, intero, non minuscolo.
_LEO = {
 "Accumulatore": ((500,620),1.15), "Affetto reciproco": ((500,680),1.25),
 "Agricoltore solitario": ((390,800),1.60), "Ansiolitico d'emergenza": ((600,600),1.20),
 "Banca di mana": ((500,640),1.30), "Bolle d'erba": ((480,680),1.20),
 "Campi di fango": ((540,600),1.80), "Casa di cura": ((560,520),1.60),
 "Cavalier Arbusto": ((380,560),1.10), "Caveau sinistro": ((430,700),1.15),
 "Cittadella d'argento": ((560,660),1.45), "Congegno per malati": ((540,500),0.92),
 "Contratto vampirico": ((480,520),1.00), "Deformazione innaturale": ((500,700),1.15),
 "Drago marino": ((500,680),1.15), "Drago volante dei novi pensieri": ((560,380),0.85),
 "Emorragia": ((500,380),0.95), "Falciatore per disabilitazioni": ((400,480),1.15),
 "Fantasma della spazzatura": ((580,480),1.15), "Festa delle baccanti": ((500,560),1.20),
 "Florucertola": ((500,560),1.10), "Fonderia BioTech": ((500,600),1.05),
 "Fontana della beatitudine": ((500,620),1.20), "Fumatore incallito": ((560,480),1.05),
 "G.R. Imperfect Machine": ((380,620),1.20), "Inciampare": ((520,680),1.30),
 "Ingegnere": ((520,640),1.00), "Lago di ghiacciavite": ((580,520),1.00),
 "Landa Laida": ((520,640),1.30), "Legge imparziale": ((500,720),1.25),
 "Luria (Citta)": ((500,680),1.30), "Maiale": ((540,680),1.15),
 "Malumaca": ((420,480),1.05), "Mangiapietrame": ((480,520),1.05),
 "Multa mentale": ((520,480),1.05), "Necronegoziare": ((520,520),1.10),
 "Obliterare": ((380,700),1.15), "Omino fantasma": ((500,260),0.80),
 "Omino obeso": ((500,780),1.05), "Paladino di Combrance": ((500,780),1.60),
 "Pianura lancinante": ((500,720),1.10), "Piccolo uomo verdura": ((500,680),1.20),
 "Pira di Zusan": ((500,720),1.25), "Pioggia": ((520,700),1.15),
 "Praterie": ((500,680),1.15), "Prigioni di Saegan": ((500,560),1.05),
 "Ripristino creature": ((540,780),1.25), "Ripristino del Paesaggio": ((500,560),1.05),
 "Sala studi": ((500,700),1.15), "Sentiero dei miracoli": ((500,600),1.10),
 "Sentinella metaforica": ((540,380),0.95), "Sfondacatrami": ((500,560),1.10),
 "Simulatore di finzioni": ((500,600),1.20), "Spinomostro": ((500,560),1.00),
 "Stregone della solitudine": ((480,680),1.80), "Studioso generico": ((620,700),1.35),
 "Testuggine temporale": ((460,640),1.10), "Torre di controllo": ((500,460),1.10),
 "V.C. 34 Il Vagabondo": ((500,680),1.30), "Vegefabbrica di vegetorture": ((500,560),1.00),
 "Viadotto qualunque": ((480,720),1.20), "Yorkweather City": ((500,400),0.95),
}
FOCUS.update({k: v[0] for k, v in _LEO.items()})
ZOOM.update({k: v[1] for k, v in _LEO.items()})

# Fix Leonardo 2026-12-20 23:41: Re omino soggetto sopra il pannello,
# Ominidi/Omino fantasma illustrazioni nuove centrate nella meta' alta.
FOCUS.update({"Re omino": (500, 620), "Ominidi": (500, 430),
              "Omino fantasma": (500, 380)})
ZOOM.update({"Re omino": 0.95, "Ominidi": 1.08, "Omino fantasma": 1.00})


# Fix approvate Leonardo 2026-12-21 (prove-fix-86): decentrate/assenti,
# Giocattolo/Paladino corretti. Simulatore di finzioni: originale, escluso.
_FIX86 = {
 'Yorkweather City': ((500,435),0.78),
 'Triste castello di Caroto': ((500,475),0.78),
 'Agricoltore solitario': ((340,850),1.5),
 'Ingegnere': ((500,660),0.75),
 'Naturalizzare': ((360,565),0.72),
 'Bonosmaitropekia': ((510,480),0.66),
 "Bolle d'erba": ((400,780),1.0),
 'G.R. Evolving Machine 0.1': ((600,723),1.05),
 'Ingegnere Mk II': ((480,700),0.7),
 'Aberrazione filiforme': ((640,480),0.62),
 'Cannibale di pietra': ((470,540),0.88),
 'Decafantasia del prodotto mentale': ((480,620),0.72),
 'Sentinella metaforica': ((440,430),0.72),
 'Studioso generico': ((470,730),1.45),
 'Neroinina di Gulliver': ((640,440),0.68),
 'Bomba mentale': ((560,430),0.85),
 'Golem schizofrenico': ((500,450),0.72),
 'Fantasma della spazzatura': ((590,710),0.85),
 'Agorrare': ((450,470),0.72),
 'Drago volante dei novi pensieri': ((500,430),0.78),
 'Igiene mentale': ((500,485),0.82),
 "Ansiolitico d'emergenza": ((540,720),1.1),
 'Zombo': ((460,460),0.75),
 'Crescita disumana': ((500,465),0.8),
 'Pietra di Shekara': ((470,490),0.78),
 'Deformazione innaturale': ((580,650),0.78),
 'Becchino Benson': ((450,510),0.82),
 'Severance': ((520,460),0.82),
 'Fumatore incallito': ((450,525),0.7),
 'Omino verde': ((530,500),0.72),
 'Omino blu': ((480,410),0.82),
 'Omino di cristallo': ((560,490),0.72),
 'Coppia di omini': ((340,690),0.92),
 'Omino per bene': ((590,630),0.7),
 'Omino amore': ((340,660),0.88),
 'Catapulta di omini': ((470,530),0.82),
 'Cava di cristalli': ((470,460),0.8),
 'Serra di Yuva': ((520, 520),1.35),
 'Giardini superiori': ((520, 450),1.2),
 'Promontorio Fatato': ((360, 460),1.55),
 'Serenità': ((500, 520),1.6),
 "Frassino dell'impiccato": ((500, 650),1.0),
 'Florastasia Papvonka': ((540, 320),1.6),
 "Bollicine d'erba": ((500, 600),1.3),
 'Obliterare': ((480, 740),1.5),
 'Biblioliblioteca': ((500, 480),1.2),
 'Camera di prismi': ((480, 600),1.4),
 'Osservare il noumeno': ((380, 580),1.5),
 'Stregone della solitudine': ((500, 470),1.05),
 'Pioggia': ((650, 680),1.5),
 'Pianura lancinante': ((500, 800),1.9),
 'Landa Laida': ((660, 650),1.35),
 'Rianimare': ((480, 390),1.3),
 'Paura': ((500, 450),1.0),
 'Campi di fango': ((560, 380),1.05),
 'Boschi di sempricerna': ((520, 480),1.2),
 'Lande di cemento': ((460, 440),1.05),
 'Banca della memoria': ((500, 660),1.6),
 'Grande tundra piangente': ((500, 440),1.05),
 'Villa Morte': ((520, 480),1.15),
 'Paladino di Combrance': ((350, 890),3.2),
 'Cataclisma divino': ((500, 720),1.2),
 'Tempesta mentale': ((450, 520),1.25),
 "Ritorno all'humus": ((500, 520),1.35),
 'Macina omini': ((500, 520),1.25),
 'Stampante di omini': ((540, 560),1.3),
 'Casa di cura': ((380, 580),1.9),
 'Omino triste': ((500, 720),1.35),
 'Omino vampiro': ((420, 780),1.5),
 'Omino bianco': ((520, 575),1.6),
 'Giocattolo eterno': ((500, 630),1.25),
}
FOCUS.update({k: v[0] for k, v in _FIX86.items()})
ZOOM.update({k: v[1] for k, v in _FIX86.items()})

# Set 15 carte R.Z./Luce 2026-12-21: testa tagliata dalla barra nome
# in Serie R.Z. e Prototipo Biolib (audit visivo contact sheet).
FOCUS.update({"Serie R.Z. Modello d'assalto base": (500, 450),
              "Prototipo Biolib Mk Ultra: Insuccesso": (500, 440),
              "Predicatore": (500, 460)})
ZOOM.update({"Serie R.Z. Modello d'assalto base": 0.80,
             "Prototipo Biolib Mk Ultra: Insuccesso": 0.80,
             "Predicatore": 0.85})


# Rifacimento Redon grezzo 15 carte 2026-12-21: soggetti centrati meta' alta
FOCUS.update({"Kit di disassemblaggio": (500, 430), "Mina a elettroni Zap": (500, 380),
  "Stazione ferroviaria adiacente": (500, 500), "Monastero di W.B.": (500, 480),
  "Sito Test Mine Radnite": (500, 620), "Fante luriano": (500, 520),
  "Volontario Esperimento BioLib": (500, 450), "Serie S.Z. Modello di supporto tecnico": (500, 420),
  "W.B. Monaco d'alluminio": (500, 480), "Axis 001, Macchina di Carne": (500, 500),
  "Cavaliere di Dyo": (500, 500), "Cavaliere di Kryo": (500, 460)})
ZOOM.update({"Kit di disassemblaggio": 0.92, "Mina a elettroni Zap": 0.88,
  "Stazione ferroviaria adiacente": 0.92, "Monastero di W.B.": 0.92,
  "Sito Test Mine Radnite": 0.88, "Fante luriano": 0.92,
  "Volontario Esperimento BioLib": 0.92, "Serie S.Z. Modello di supporto tecnico": 0.90,
  "W.B. Monaco d'alluminio": 0.92, "Axis 001, Macchina di Carne": 0.92,
  "Cavaliere di Dyo": 0.92, "Cavaliere di Kryo": 0.92})



def identity(c):
    ids = [k for k in c["cost"] if k != "Generico"]
    for k in c["prod"]:
        if k not in ids:
            ids.append(k)
    return ids or ["Generico"]


def id_colors(c):
    return [EL[k] for k in identity(c)][:2]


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
    d = ImageDraw.Draw(im, "RGBA"); col = id_colors(c)[0]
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


def frame(im, cat, c=None):
    d = ImageDraw.Draw(im, "RGBA")
    cols = id_colors(c) if c else [CATCOL[cat]]
    d.rounded_rectangle([8, 8, W - 8, H - 8], 48, outline=(30, 22, 20, 255), width=18)
    if len(cols) == 1:
        d.rounded_rectangle([19, 19, W - 19, H - 19], 42, outline=cols[0] + (255,), width=10)
    else:
        # doppia identita': meta' sinistra primo colore, destra secondo
        d.rounded_rectangle([19, 19, W - 19, H - 19], 42, outline=cols[1] + (255,), width=10)
        left = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(left)
        ld.rounded_rectangle([19, 19, W - 19, H - 19], 42, outline=cols[0] + (255,), width=10)
        im.paste(left.crop((0, 0, W // 2, H)), (0, 0), left.crop((0, 0, W // 2, H)))
        d = ImageDraw.Draw(im, "RGBA")
    col = cols[0]
    # solo decorazioni alto/basso: bordi destro/sinistro puliti (Leonardo)
    if cat == "Struttura":
        for x in range(90, W - 80, 64):
            d.rectangle([x, 10, x + 34, 30], fill=col + (255,))
            d.rectangle([x, H - 30, x + 34, H - 10], fill=col + (255,))
    elif cat == "Magia":
        for x in range(55, W - 55, 46):
            d.line([x, 34, x + 24, 34], fill=col + (230,), width=5)
            d.line([x, H - 34, x + 24, H - 34], fill=col + (230,), width=5)
    elif cat == "Token":
        for x in range(60, W - 55, 52):
            d.line([x, 32, x + 28, 32], fill=CREAM + (235,), width=5)
            d.line([x, H - 32, x + 28, H - 32], fill=CREAM + (235,), width=5)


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
    d.ellipse([x0 + 10, cy - 24, x0 + 58, cy + 24], fill=col + (255,), outline=CREAM + (255,), width=3)
    ov = Image.new("RGBA", (90, 90), (0, 0, 0, 0))
    indicator_icon(ImageDraw.Draw(ov, "RGBA"), icon, 45, 45)
    ov = ov.resize((44, 44), Image.LANCZOS)
    im.paste(ov, (x0 + 12, cy - 22), ov)
    d = ImageDraw.Draw(im, "RGBA")
    d.text((x0 + 68, cy - 12), value, font=F(SANSB, 30), fill=CREAM, anchor="lm")
    lsize = 14
    while lsize > 9 and d.textlength(label.upper(), font=F(SANSB, lsize)) > x1 - x0 - 84:
        lsize -= 1
    d.text((x0 + 68, cy + 19), label.upper(), font=F(SANSB, lsize), fill=(232, 214, 174), anchor="lm")


def indicators(c, cat):
    out = []
    if cat == "Terreno":
        if c["prod"]:
            abbr = {"Meccanico": "Mecc.", "Botanico": "Bot.", "Generico": "Gen."}
            if len(c["prod"]) > 1:  # etichetta intera tagliata dal box (Monastero/Sito)
                label = "produce " + " ".join(
                    f"+{v} {abbr.get(k, k)}" for k, v in c["prod"].items())
            else:
                label = "produce " + " ".join(f"+{v} {k}" for k, v in c["prod"].items())
            first = next(iter(c["prod"]))
            out.append(("leaf", f"+{sum(c['prod'].values())}", label, EL[first]))
        else:
            out.append(("gem", "+1", "cristallo di mana", EL["Generico"]))
        out.append(("house", str(c["slots"]), "slot Struttura", EL[identity(c)[0]]))
    elif cat in ("Creatura", "Token"):
        atk = "*" if c["name"] == "Coppia di omini" else str(c["atk"])
        hp = "*" if c["name"] == "Coppia di omini" else str(c["hp"])
        out = [("sword", atk, "attacco", EL["Sangue"]), ("heart", hp, "vita", EL[identity(c)[0]])]
    elif cat == "Reliquia":
        m = re.search(r"[Mm]antenimento[^:]*:\s*(\d+)\s*vita", c["text"])
        if m:
            out = [("drop", m.group(1), "mantenimento", EL["Sangue"])]
    return out[:2]



KEYWORDS = ["Mantenimento cumulativo", "Primo colpo", "Doppio colpo",
  "Incorruttibile", "Indistruttibile", "Trascendenza", "Rinvigorisci",
  "Germoglia", "Pacifizzata", "Pacifizza", "Imprigionata", "Sorpassare",
  "Viaggiare", "Furtivo", "Letale", "Scudo", "Salute", "Drenaggio",
  "Patto di sangue", "Comitato 3", "Solace", "Sigilla", "Upgrade",
  "Mantenimento", "Ostruisci", "Ossessione", "Prione", "Depressa",
  "Furiosa", "Studia", "Dolore", "Marino", "Aperta", "Aperto",
  "Difensiva", "Counter", "Esilio", "Macina", "Ciclo 1", "Osserva",
  "Innesco", "Attivata", "Continuo", "Rapida", "Trappola", "Incantesimo"]
_KW_RE = re.compile(r"\b(" + "|".join(re.escape(k) for k in KEYWORDS) + r")\b")


def format_text(c):
    """Testo faccia: abilita' a capo, modalita' in lista, tagli ridondanti.
    Solo presentazione: fonte regole intatta, nessuna regola persa."""
    t = c["text"].strip()
    if c["name"] == "Re omino":
        # Presentazione compatta, stesse regole: pannello basso, non copre
        # corona/volto/illustrazione (Leonardo 2026-12-20 23:41).
        return ("Giocabile solo senza Omino del male.\n"
                "Continuo — Se lo controlli, va al cimitero.\n"
                "Comitato 3 — Innesco: entrando, prendi il controllo di 3 "
                "creature scoperte con un tipo in comune e spostale scoperte "
                "nel suo Terreno. Finché una resta in campo, Re omino non "
                "va al cimitero.")
    # ridondanze con testata/tipo gia' sulla carta
    t = re.sub(r"^Reliquia\.\s*", "", t)
    t = re.sub(r"^Token fuori dal mazzo: non può stare nel mazzo\.\s*", "", t)
    t = re.sub(r"^Leggendaria\.\s*", "", t)
    t = t.replace("questa reliquia", "questa carta").replace("su questa reliquia", "su questa carta")
    # modalita' numerate: una per riga
    t = re.sub(r"\s+(\d+):\s+", r"\n• \1 Luce — ", t) if "modalità" in t else t
    t = re.sub(r"\s+(\d+):\s+", r"\n• \1 — ", t)
    # ogni abilita' etichettata a capo
    t = re.sub(r"\s+(Innesco|Attivata|Continuo|Upgrade|Solace|Comitato 3|Mantenimento(?: cumulativo)?|Costo aggiuntivo)\b",
               r"\n\1", t)
    return t.strip()


def rich_lines(d, text, size, maxw):
    """Wrap con segmenti (parola, grassetto) per keyword/etichette."""
    out = []
    for para in text.split("\n"):
        words = []
        for tok in para.split(" "):
            if not tok:
                continue
            bold = bool(_KW_RE.search(tok.strip(".,:;—()"))) or tok == "•"
            words.append((tok, bold))
        cur, curw = [], 0
        for tok, bold in words:
            f = F(SANSB, size) if bold else F(SANS, size)
            w = d.textlength(tok, font=f) + d.textlength(" ", font=F(SANS, size))
            if cur and curw + w > maxw:
                out.append(cur); cur, curw = [], 0
            cur.append((tok, bold)); curw += w
        if cur:
            out.append(cur)
    return out


def text_block(im, c, cat):
    d0 = ImageDraw.Draw(im, "RGBA")
    text = format_text(c)
    size = 30
    while size > 18:
        lines = rich_lines(d0, text, size, W - 144)
        if len(lines) * (size + 8) <= 168:
            break
        size -= 1
    lines = rich_lines(d0, text, size, W - 144)
    top = max(560, 1000 - (185 + len(lines) * (size + 8) + 16))
    if c["name"] == "Re omino":
        # pannello compatto in basso: illustrazione libera sopra
        top = max(top, 688)
    box = (42, top, W - 42, 1000)
    d = ImageDraw.Draw(im, "RGBA")
    panel_shape(d, cat, box, (248, 238, 211, 246), id_colors(c)[0])
    x0, y0, x1, y1 = box
    dy = 20 if cat in ("Reliquia", "Terreno", "Token") else 0
    typeline = c["kind"] + ((" · " + c["subtype"]) if c.get("subtype") else "")
    tsize = 24
    while tsize > 15 and d.textlength(typeline.upper(), font=F(SANSB, tsize)) > x1 - x0 - 60:
        tsize -= 1
    d.text((x0 + 30, y0 + 34 + dy), typeline.upper(), font=F(SANSB, tsize), fill=(104, 72, 42))
    d.line([x0 + 30, y0 + 72 + dy, x1 - 30, y0 + 72 + dy], fill=GOLD + (190,), width=3)
    lines = rich_lines(d, text, size, x1 - x0 - 60)
    y = y0 + 88 + dy
    space = d.textlength(" ", font=F(SANS, size))
    for line in lines:
        x = x0 + 30
        for tok, bold in line:
            f = F(SANSB, size) if bold else F(SANS, size)
            d.text((x, y), tok, font=f, fill=INK)
            x += d.textlength(tok, font=f) + space
        y += size + 8
    return size, len(lines), top


def make_card_v5(c, slug):
    cat = category(c)
    art = os.path.join(ROOT, "assets/illustrazioni", slug(c["name"]) + ".webp")
    assert os.path.exists(art), ("illustrazione mancante", c["name"], art)
    im = focal_art(art, c["name"])
    header(im, c, cat)
    size, nlines, top = text_block(im, c, cat)
    inds = indicators(c, cat)
    iy1, iy0 = top - 14, top - 74
    if len(inds) == 1:
        indicator(im, cat, (225, iy0, W - 225, iy1), *inds[0])
    elif len(inds) == 2:
        indicator(im, cat, (96, iy0, 356, iy1), *inds[0])
        indicator(im, cat, (394, iy0, W - 96, iy1), *inds[1])
    frame(im, cat, c)
    # output 600x840: leggibile in carta grande, peso repo contenuto
    out = im.convert("RGB").resize((600, 840), Image.LANCZOS)
    return out.quantize(colors=256, method=Image.MEDIANCUT).convert("RGB"), cat, size, nlines
