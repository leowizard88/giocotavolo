"""confronta.py CAMPO.json PARTITE SEME ALTRI.json ...: ogni mazzo dei file ALTRI contro i mazzi di CAMPO (tranne quello con lo stesso
nome), PARTITE per avversario, tutti sugli stessi semi. Stampa vittorie, margine al 95% e avversario per avversario."""
import collections, json, math, os, sys
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.esegui import Compito, esegui
from paesaggio.ia.rapida import IARapida

M, N, SEME = json.load(open(sys.argv[1])), int(sys.argv[2]), int(sys.argv[3]); F = FormatoPartita(); K = []
MAZZI = {(os.path.basename(f)[:-5], n): m for f in sys.argv[4:] for n, m in json.load(open(f)).items()}
for (f, nome), m in MAZZI.items():
    for j, e in enumerate(x for x in M if x != nome):
        for i in range(N):
            mio, suo = (m['carte'], m['terreno']), (M[e]['carte'], M[e]['terreno'])
            K.append(Compito(F, (mio, suo) if i % 2 else (suo, mio), SEME * 10000 + j * 1000 + i, IARapida, etichetta=(f, nome, e, 1 - i % 2)))
V, T = collections.Counter(), collections.Counter()
for c, r in zip(K, esegui(K, 4)):
    f, nome, e, mio = c.etichetta
    if r.vincitore is not None: T[f, nome, e] += 1; V[f, nome, e] += r.vincitore == mio
for f, nome in MAZZI:
    q = {e: 100 * V[f, nome, e] / T[f, nome, e] for e in M if e != nome}; n = sum(T[f, nome, e] for e in q)
    print(f"{f:24s} {nome:16s} {sum(q.values()) / len(q):5.1f} ±{98 / math.sqrt(n):.1f}  " + ' '.join(f'{e[:4]} {x:.0f}' for e, x in q.items()), flush=True)
