"""componi.py CARTELLA_DATI USCITA.json : mette insieme numeri e testi del PDF. I numeri vengono dalle campagne, mai scritti a mano."""
import json
import math
import statistics as st
import sys
from pathlib import Path

D = Path(sys.argv[1]); leggi = lambda f: json.load(open(D / f))
ris, provini, prop, cat, F, KW = leggi("finale.json"), leggi("prove.json"), leggi("proposta.json"), leggi("catalogo.json")["carte"], leggi("formula.json"), leggi("keyword.json")
CAT = {c["nome"]: c for c in cat}; PRO = prop["carte"]; E = ["Sangue", "Luce", "Meccanico", "Mente", "Botanico", "Generico"]
pr, do, prc, doc = ris["prima"], ris["dopo"], ris["prima.comp"], ris["dopo.comp"]
def n(x, d=1, segno=False):
    s = f"{abs(x):.{d}f}".replace(".", ","); return ("−" if x < 0 else "+" if segno and x > 0 else "") + s
migliaia = lambda x: f"{x:,}".replace(",", ".")
fo = lambda d: {g: d["forze"][g][0] for g in E}
el = lambda d: {g: v for g, v in fo(d).items() if g != "Generico"}
dist = lambda d: max(el(d).values()) - min(el(d).values())
su = lambda d: max(el(d), key=el(d).get); giu = lambda d: min(el(d), key=el(d).get)
m = lambda d, k: d["misure"][k]
P = lambda nome: provini[nome]
dp = lambda nome: dist(P(nome)); fp = lambda nome, g: n(P(nome)["forze"][g][0], 0) + "%"
tot_partite = sum(ris[k]["partite"] for k in ris) + sum(p["partite"] for p in provini.values()) + leggi("altre.json")["partite"]
terreni = [x for x in PRO if CAT[x]["tipo"] == "Terreno"]; creature = [x for x in PRO if CAT[x]["tipo"] == "Creatura"]; altre = [x for x in PRO if x not in terreni and x not in creature]
PEN = leggi("pendenze.json"); val = lambda a, v, c: PEN["a"] * a + PEN["a2"] * a * a + PEN["v"] * v + PEN["v2"] * v * v + PEN["c"] * c + PEN["c2"] * c * c
def verso(x):
    c, q = CAT[x], PRO[x]; return val(q.get("attacco", c["attacco"]), q.get("vita", c["vita"]), sum(q.get("costo", c["costo"]).values())) - val(c["attacco"], c["vita"], c["costo_totale"])
R = dict(prima=pr, dopo=do, prima_comp=prc, dopo_comp=doc, catalogo=cat, proposta=prop, su=[x for x in creature if verso(x) > 0], giu=[x for x in creature if verso(x) <= 0], testo_cambiato=[x[0] for x in leggi("testi_carte.json")], testi_carte=leggi("testi_carte.json"))
R["mana_iniziale"], R["mana_pescato"] = leggi("mana.json")
R["keyword"] = [(k, v) for k, v, _ in KW]
vit = prop.get("formato", {}).get("vita")
T = {}
R["testi"] = T
exec(open(Path(__file__).parent / "testi.py").read())
json.dump(R, open(sys.argv[2], "w"), ensure_ascii=False)
print("composto", sys.argv[2], "partite", tot_partite)
