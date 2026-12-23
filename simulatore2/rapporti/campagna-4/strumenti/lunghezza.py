"""Durata e affollamento delle partite: per ogni mazzo, contro gli altri cinque, sugli stessi semi."""
import json, sys, time, statistics as st, collections
from multiprocessing import Pool
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.esegui import carte_predefinite
from paesaggio.esperimenti.partita import gioca_partita
from paesaggio.ia.rapida import IARapida
F, C = FormatoPartita(), carte_predefinite()
class Occhio(IARapida):
    def agisce(self, p, g, legali, risposta=False):
        n = max(sum(len(l.creature) for l in x.lane) for x in p.giocatori); K['max'] = max(K['max'], n); K['turno'] = max(K['turno'], p.turno); return super().agisce(p, g, legali, risposta)
def una(a):
    global K; K = collections.Counter(); (x, y, dx, dy, s) = a; t = time.time(); r = gioca_partita(F, C, (dx, dy), s, ia=lambda q, g, m: Occhio(q, g, m)); return x, y, time.time() - t, K['turno'], K['max'], r.motivo
if __name__ == '__main__':
    n = int(sys.argv[1])
    for f in sys.argv[2:]:
        M = {k: (v['carte'], v['terreno']) for k, v in json.load(open(f)).items()}; E = list(M); L = [(a, b, M[a], M[b], 700000 + s) if s % 2 else (b, a, M[b], M[a], 700000 + s) for i, a in enumerate(E) for b in E[i + 1:] for s in range(n)]
        with Pool(4) as p: R = p.map(una, L, 8)
        q = lambda v, k: sorted(v)[int(len(v) * k)]; v = lambda i, e=None: [r[i] for r in R if e is None or e in r[:2]]
        print(f.split('/')[-1], len(R), 'partite | turni medi %.1f, 95%% entro %d, massimo %d | creature di un giocatore: medio %.1f, 95%% entro %d, massimo %d | secondi %.2f, 95%% %.2f, max %.1f' % (st.mean(v(3)), q(v(3), .95), max(v(3)), st.mean(v(4)), q(v(4), .95), max(v(4)), st.mean(v(2)), q(v(2), .95), max(v(2))), collections.Counter(v(5)).most_common(4))
        for e in E: print('   %-10s turni %.1f  creature %.1f (95%% %d)  secondi %.2f' % (e, st.mean(v(3, e)), st.mean(v(4, e)), q(v(4, e), .95), st.mean(v(2, e))))
