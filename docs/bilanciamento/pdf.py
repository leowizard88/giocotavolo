"""pdf.py RISULTATI.json USCITA.pdf : l'analisi di bilanciamento. Tutti i numeri vengono dai file delle campagne."""
import json
import math
import statistics as st
import sys
from pathlib import Path

from impianto import *

R = json.load(open(sys.argv[1])); USCITA = Path(sys.argv[2])
CAT = {c["nome"]: c for c in R["catalogo"]}
PRO = R["proposta"]["carte"]
E = list(COLORE)
prima, dopo, primac, dopoc = R["prima"], R["dopo"], R["prima_comp"], R["dopo_comp"]
forza = lambda d: {g: d["forze"][g][0] for g in E}
el = lambda d: [d["forze"][g][0] for g in E if g != "Generico"]
dist = lambda d: max(el(d)) - min(el(d))
mis = lambda d, k: d["misure"][k]
F = []
agg = F.append
def dolce(*x):
    F.extend(x)
def ident(c):
    i = CAT[c]["identita"]; return " e ".join(i) if i else "Generico"
SIGLA = {"Sangue": "S", "Luce": "L", "Meccanico": "M", "Mente": "Me", "Botanico": "B", "Generico": "G"}
def costo(c):
    t = sum(c.values())
    return f"{t}" + (" (" + ", ".join(f"{v} {SIGLA[k]}" for k, v in sorted(c.items(), key=lambda x: x[0] == "Generico") if v) + ")" if t else "")
def valore(camp, nome):
    """Media dei valori misurati della carta nei gruppi che possono giocarla, e margine della media."""
    x = R[camp].get("carte", {}).get(nome)
    if not x: return None, None
    return st.mean(v[1] for v in x), math.sqrt(sum(v[2] ** 2 for v in x)) / len(x)

# ---------------------------------------------------------------- pagina 1: verdetto
agg(p("Paesaggio, analisi di bilanciamento", stile("tit", fontName="GB", fontSize=27, leading=31, spaceAfter=9)))
agg(p(R["sottotitolo"], stile("sot", fontSize=10.5, leading=15, textColor=GRIGIO, spaceAfter=12)))
for t in R["testi"]["verdetto"]:
    agg(p(t, GRANDE))
agg(spazio(4))
agg(forza_elementi([forza(primac), forza(dopoc)], ["Oggi", "Con le modifiche"]))
agg(p(R["testi"]["didascalia_verdetto"], PICCOLO))
agg(p("Che cosa ti chiedo di approvare", H2))
agg(tabella(["", "Modifica", "Perché"], R["testi"]["approvare"], [0.05, 0.47, 0.48], grassetto=(0,)))
agg(spazio(5)); agg(p(R["testi"]["approvare_nota"]))
F.extend(sezione())

# ---------------------------------------------------------------- pagelle
agg(p("La pagella del gioco", H1))
agg(p(R["testi"]["pagella"]))
def riga(nome, ob, k, f=lambda x: perc(x), ok=lambda x: True):
    c = []
    for d in (prima, dopo, primac, dopoc):
        v = k(d); c.append(f'<font color="{"#0b7a3b" if ok(v) else "#b4232f"}">{f(v)}</font>')
    return [nome, ob] + c
righe = [
    riga("Distanza fra l'elemento più forte e il più debole", "10 o meno", dist, lambda x: num(x, 1, False) + " punti", lambda x: x <= 10),
    riga("Vittorie di chi comincia", "da 47% a 53%", lambda d: mis(d, "primo_vince_pct"), ok=lambda x: 47 <= x <= 53),
    riga("Durata, turni di ciascuno (mediana)", "da 8 a 14", lambda d: mis(d, "durata_mediana"), lambda x: num(x, 0, False), lambda x: 8 <= x <= 14),
    riga("Turni a vuoto (carte in mano, nessuna giocabile)", "meno del 10%", lambda d: mis(d, "turni_a_vuoto_pct"), ok=lambda x: x < 10),
    riga("Partite senza mana (un solo Terreno al quarto turno)", "meno del 5%", lambda d: mis(d, "mana_rovinato_pct"), ok=lambda x: x < 5),
    riga("Rimonte da 8 vita di svantaggio a metà partita", "almeno 15%", lambda d: mis(d, "rimonte_pct"), ok=lambda x: x >= 15),
    riga("Turni con almeno una difesa, per partita", "almeno 3", lambda d: mis(d, "interazione_media"), lambda x: num(x, 1, False), lambda x: x >= 3),
    riga("Cambi di testa per partita", "almeno 1", lambda d: mis(d, "cambi_testa_media"), lambda x: num(x, 2, False), lambda x: x >= 1),
    riga("Partite ferme (10 turni senza variazioni di vita)", "meno del 5%", lambda d: mis(d, "stallo_pct"), ok=lambda x: x < 5)]
agg(tabella(["Misura", "Obiettivo", "Casuali, oggi", "Casuali, dopo", "Competitivi, oggi", "Competitivi, dopo"], righe, [0.33, 0.15, 0.13, 0.13, 0.13, 0.13], centro=(1, 2, 3, 4, 5)))
agg(spazio(4))
agg(p(R["testi"]["pagella_nota"], PICCOLO))
for t in R["testi"]["pagella_lettura"]: agg(p(t))
agg(insieme(p("Quanto conta ogni gruppo di modifiche", H2), p(R["testi"]["gruppi"]), tabella(["Gioco provato", "Distanza elementi", "Più forte", "Più debole", "Rimonte"], R["tab_gruppi"], [0.44, 0.16, 0.15, 0.15, 0.1], centro=(1, 2, 3, 4), grassetto=(0,)), spazio(3), p(R["testi"]["gruppi_nota"], PICCOLO)))
def incroci(d):
    righe, sf = [], {}
    for r, a in enumerate(E):
        x = [a]
        for c, b in enumerate(E):
            v = d["incroci"].get(f"{a}|{b}") if a != b else None
            x.append(num(v[0], 0, False) if v else "")
            if v: sf[(c + 1, r)] = "#cfe8d6" if v[0] >= 60 else "#e6f4ea" if v[0] >= 55 else "#f7c9cd" if v[0] <= 40 else "#fbe5e6" if v[0] <= 45 else "#ffffff"
        righe.append(x)
    return tabella(["Riga contro colonna"] + E, righe, [0.22] + [0.13] * 6, centro=range(1, 7), grassetto=(0,), sfondi=sf)
agg(insieme(p("Chi batte chi", H2), p(R["testi"]["incroci"]), p("<b>Oggi</b>, mazzi competitivi"), incroci(primac)))
agg(insieme(spazio(8), p("<b>Con le modifiche</b>, mazzi competitivi"), incroci(dopoc), spazio(3), p(R["testi"]["incroci_nota"], PICCOLO)))
F.extend(sezione())

# ---------------------------------------------------------------- Terreno iniziale
agg(p("Il difetto principale: il Terreno iniziale", H1))
for t in R["testi"]["iniziale"]: agg(p(t))
agg(insieme(p("Quanto vale il mana del Terreno iniziale", H2), p(R["testi"]["iniziale_mana"]), curva([("Terreno iniziale", R["mana_iniziale"], "#6a4ce2"), ("Terreno pescato", R["mana_pescato"], "#f47230")], xs=(1, 2, 3, 4, 5), titolo_x="mana prodotto a turno", titolo_y="punti di vittoria", ymin=-10, ymax=20, passi=3), p(R["testi"]["iniziale_mana_nota"], PICCOLO)))
agg(insieme(p("I Terreni di oggi come carta di partenza", H2), p(R["testi"]["iniziale_barre"]), barre([(a, v, "#6a4ce2" if v > 0 else "#ec4647") for a, v in R["barre_iniziali"]], sx=150, riga=14), p(R["testi"]["iniziale_barre_nota"], PICCOLO)))
agg(insieme(p("Il caso Big EB 7600", H2), *[p(t) for t in R["testi"]["bigeb"]], tabella(["Prova, stesse partite", "Meccanico", "Generico", "Mente", "Distanza elementi"], R["tab_bigeb"], [0.44, 0.13, 0.13, 0.12, 0.18], centro=(1, 2, 3, 4)), spazio(3), p(R["testi"]["bigeb_nota"], PICCOLO)))
agg(insieme(p("La stessa carta di partenza, prima e dopo", H2), p(R["testi"]["iniziali_tab"]), tabella(["Elemento", "Terreno iniziale oggi", "Vince", "Terreno iniziale dopo", "Vince"], R["tab_iniziali"], [0.15, 0.28, 0.14, 0.28, 0.15], centro=(2, 4), grassetto=(0,))))
F.extend(sezione())

# ---------------------------------------------------------------- regole
agg(p("Le regole", H1))
agg(p(R["testi"]["regole"]))
agg(p("Da cambiare", H2))
agg(tabella(["Regola", "Oggi", "Proposta", "Prova"], R["regole_si"], [0.08, 0.25, 0.4, 0.27], grassetto=(0,)))
agg(p("Provate e scartate", H2))
agg(tabella(["Idea", "Che cosa succede", "Verdetto"], R["regole_no"], [0.27, 0.5, 0.23], grassetto=(2,)))
agg(spazio(4)); agg(p(R["testi"]["regole_nota"], PICCOLO))
agg(p("Da non toccare", H2))
for t in R["testi"]["regole_ok"]: agg(p(t))
F.extend(sezione())

# ---------------------------------------------------------------- Terreni
agg(p("I Terreni", H1))
for t in R["testi"]["terreni"]: agg(p(t))
righe = []
for n, c in sorted(CAT.items(), key=lambda x: (E.index(x[1]["identita"][0]) if x[1]["identita"] else 9, x[0])):
    if c["tipo"] != "Terreno" or c["token"] or n not in PRO: continue
    def pr(x): return ", ".join(f"{v} {k}" for k, v in x.items()) or "0"
    a, b = valore("prima", n)[0], valore("dopo", n)[0]; f = lambda x: num(x) if x is not None else ""
    if PRO[n].get("produzione", c["produzione"]) == c["produzione"] and n not in R["testo_cambiato"]: continue
    righe.append([n, ident(n), pr(c["produzione"]), pr(PRO[n].get("produzione", c["produzione"])), c["slot"], f(a), f(b)])
agg(tabella(["Terreno", "Elemento", "Produce oggi", "Produce dopo", "Slot", "Valore oggi", "Valore dopo"], righe, [0.27, 0.15, 0.15, 0.15, 0.06, 0.11, 0.11], centro=(4, 5, 6), grassetto=(0,), piccola=True))
agg(spazio(4)); agg(p(R["testi"]["terreni_nota"], PICCOLO))
if R["testi_carte"]:
    agg(insieme(p("Terreni a cui cambiare il testo", H2), *[p(t) for t in R["testi"]["testi_carte"]], tabella(["Terreno", "Testo oggi", "Testo proposto", "Valore oggi", "Valore dopo"], [[a, b, c, num(valore("prima", a)[0]), num(valore("dopo", a)[0])] for a, b, c in R["testi_carte"]], [0.17, 0.31, 0.32, 0.1, 0.1], centro=(3, 4), grassetto=(0,), piccola=True)))
agg(insieme(p("Quanti Terreni nel mazzo", H2), p(R["testi"]["quanti_terreni"]), tabella(["Terreni nel mazzo", "6", "7", "8", "9", "10"], R["tab_terreni_mazzo"], [0.45, 0.11, 0.11, 0.11, 0.11, 0.11], centro=(1, 2, 3, 4, 5))))
F.extend(sezione())

# ---------------------------------------------------------------- formula creature
agg(p("La formula del costo giusto", H1))
for t in R["testi"]["formula"]: agg(p(t))
agg(Riquadro([p(R["testi"]["formula_1"], FORMULA)]))
agg(spazio(4)); agg(p(R["testi"]["formula_nota"], PICCOLO))
agg(p("Attacco più vita giusti per una creatura senza testo", H2))
agg(tabella(["Costo", "1", "2", "3", "4", "5", "6"], R["tab_costi"], [0.4] + [0.1] * 6, centro=range(1, 7), grassetto=(0,)))
agg(spazio(3)); agg(p(R["testi"]["costi_nota"], PICCOLO))
agg(insieme(p("Quanto costa una keyword", H2), p(R["testi"]["keyword"]), barre([(k, v, "#6a4ce2" if v > 0 else "#7d849c") for k, v in R["keyword"]], sx=110, riga=15), p(R["testi"]["keyword_nota"], PICCOLO)))
agg(insieme(p("Che cosa rende di più, per tipo di carta", H2), p(R["testi"]["tipi"]), tabella(["Tipo", "Carte", "Valore medio di una copia", "Dalla peggiore alla migliore"], R["tab_tipi"], [0.28, 0.12, 0.28, 0.32], centro=(1, 2, 3), grassetto=(0,))))
F.extend(sezione())

# ---------------------------------------------------------------- carte
agg(p("Le carte da cambiare", H1))
for t in R["testi"]["carte"]: agg(p(t))
def riga_carta(n):
    c, q = CAT[n], PRO[n]; va, _ = valore("prima", n); vb, _ = valore("dopo", n)
    nc = q.get("costo", c["costo"]); crea = c["tipo"] == "Creatura"
    s0, s1 = f'{c["attacco"]}/{c["vita"]}' if crea else "", f'{q.get("attacco", c["attacco"])}/{q.get("vita", c["vita"])}' if crea else ""
    gr = lambda a, b: f"<b>{b}</b>" if a != b else b
    return [n, costo(c["costo"]), gr(c["costo"], nc) if False else (f"<b>{costo(nc)}</b>" if nc != c["costo"] else costo(nc)), s0, gr(s0, s1), num(va) if va is not None else "", num(vb) if vb is not None else ""]
for titolo, filtro in (("Creature da indebolire", lambda n: CAT[n]["tipo"] == "Creatura" and n in R["giu"]), ("Creature da rinforzare", lambda n: CAT[n]["tipo"] == "Creatura" and n in R["su"]), ("Ritocchi facoltativi: Magie, reliquie e Strutture", lambda n: CAT[n]["tipo"] not in ("Creatura", "Terreno"))):
    ns = sorted((n for n in PRO if CAT[n]["tipo"] != "Terreno" and filtro(n)), key=lambda n: (E.index(CAT[n]["identita"][0]) if CAT[n]["identita"] else 9, n))
    if not ns: continue
    agg(p(titolo, H2))
    if titolo.startswith("Ritocchi"): agg(p(R["testi"]["facoltativi"]))
    if titolo.startswith("Ritocchi"):
        agg(tabella(["Carta", "Costo oggi", "Costo dopo", "Valore oggi", "Valore dopo"], [[*r[:3], *r[5:]] for r in map(riga_carta, ns)], [0.4, 0.19, 0.19, 0.11, 0.11], centro=(3, 4), grassetto=(0,), piccola=True)); continue
    agg(tabella(["Carta", "Costo oggi", "Costo dopo", "Att/vita oggi", "Att/vita dopo", "Valore oggi", "Valore dopo"], [riga_carta(n) for n in ns], [0.31, 0.15, 0.15, 0.1, 0.1, 0.095, 0.095], centro=(3, 4, 5, 6), grassetto=(0,), piccola=True))
agg(spazio(4)); agg(p(R["testi"]["carte_nota"], PICCOLO))
agg(p("Da tenere d'occhio", H2))
for t in R["testi"]["occhio"]: agg(p(t))
agg(p("Carte che non so giudicare", H2)); agg(p(R["testi"]["non_valutate"]))
F.extend(sezione())

# ---------------------------------------------------------------- divertimento
agg(p("È divertente?", H1))
for t in R["testi"]["divertimento"]: agg(p(t))
agg(tabella(["Segnale", "Oggi", "Dopo", "Come lo leggo"], R["tab_divertimento"], [0.3, 0.1, 0.1, 0.5], centro=(1, 2), grassetto=(0,)))
agg(p("Che cosa farei dopo, in ordine", H2))
for t in R["testi"]["dopo"]: agg(p(t))

# ---------------------------------------------------------------- metodo
F.extend(sezione())
agg(p("Come sono stati fatti i conti", H1))
for t in R["testi"]["metodo"]: agg(p(t))
agg(p("Le campagne", H2))
agg(tabella(["Campagna", "Partite", "Pool", "A che cosa serve"], R["campagne"], [0.23, 0.12, 0.3, 0.35], centro=(1,), grassetto=(0,)))
agg(p("Che cosa può essere sbagliato", H2))
for t in R["testi"]["limiti"]: agg(p(t))
F.extend(sezione())

# ---------------------------------------------------------------- appendice
agg(p("Appendice: il valore misurato di ogni carta", H1))
agg(p(R["testi"]["appendice"]))
righe = []
for n in sorted(CAT, key=lambda n: (E.index(CAT[n]["identita"][0]) if CAT[n]["identita"] else 9, -(valore("dopo", n)[0] if valore("dopo", n)[0] is not None else -99))):
    c = CAT[n]; a, ma = valore("prima", n); b, mb = valore("dopo", n)
    if c["token"] or (a is None and b is None): continue
    uso = R["dopo"]["uso"].get(n) or R["prima"]["uso"].get(n)
    righe.append([n + (" *" if n in PRO or n in {x[0] for x in R["testi_carte"]} else ""), ident(n), c["tipo"].replace("Magia ", "").capitalize(), num(a) + f" ±{num(ma, 1, False)}" if a is not None else "", num(b) + f" ±{num(mb, 1, False)}" if b is not None else "", perc(uso, 0) if uso is not None else ""])
agg(tabella(["Carta", "Elemento", "Tipo", "Valore oggi", "Valore dopo", "Giocata"], righe, [0.35, 0.18, 0.13, 0.125, 0.125, 0.09], centro=(3, 4, 5), piccola=True))

Documento(USCITA, "Paesaggio, analisi di bilanciamento").build(F)
print("scritto", USCITA)
