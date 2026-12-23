"""conta.py MAZZI.json PARTITE SEME [NOME=Carta1*3,Carta2*3 ...]: quante volte ogni 100 partite succede ciò che fa una carta.

Gioca il mazzo NOME (o una sua copia con le carte indicate al posto di quelle meno utili, quelle in fondo all'elenco) contro gli
altri mazzi e conta: magie giocate, trappole rivelate, Inneschi scattati, abilità attivate, attacchi annullati per Educazione
(chi ha pagato) e le scelte "sì" dentro gli effetti."""
import collections, json, random, sys
from multiprocessing import Pool
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti import partita as P
from paesaggio.esperimenti.esegui import carte_predefinite
from paesaggio.esperimenti.formato import _massimo_copie
from paesaggio.ia.rapida import IARapida

M, N, SEME = json.load(open(sys.argv[1])), int(sys.argv[2]), int(sys.argv[3]); C, F = carte_predefinite(), FormatoPartita()
CONTA = collections.Counter(); DOVE = {'magia_giocata': 'carta', 'trappola_rivelata': 'trappola', 'innesco_scattato': 'fonte', 'abilita_attivata': 'fonte'}


class Registro(P.Registro):
    def osserva(self, p, ev):
        if ev.tipo in DOVE:
            x = ev.dati[DOVE[ev.tipo]]; x = getattr(x, 'carta', x); v = ev.dati.get('voce'); n = getattr(getattr(v, 'abilita', None), 'nome', '') if ev.tipo == 'abilita_attivata' else ''
            CONTA[ev.dati['giocatore'], ev.tipo, x.nome, n] += 1
        elif ev.tipo in ('attacco_annullato', 'creatura_entrata'):
            CONTA[ev.dati.get('giocatore', getattr(ev.dati.get('creatura'), 'controllore', -1)), ev.tipo, '', ''] += 1


class IA(IARapida):
    def scegli(self, p, g, tema, opzioni):
        o = super().scegli(p, g, tema, opzioni)
        if o is not None and None in opzioni: CONTA[g, 'scelta', tema, ''] += 1
        return o


P.Registro = Registro


def una(x):
    m, e, i, s = x; CONTA.clear(); io = i % 2; mazzi = (m, (M[e]['carte'], M[e]['terreno'])); mazzi = mazzi if io == 0 else mazzi[::-1]
    r = P.gioca_partita(F, C, mazzi, s, ia=IA); return r.vincitore == io, [((a == io, *k), n) for (a, *k), n in CONTA.items()]


if __name__ == '__main__':
    for voce in sys.argv[4:]:
        nome, _, agg = voce.partition('='); base = list(M[nome]['carte']); nuove = [n for q in agg.split(',') if q for n in [q.split('*')[0]] * int(q.split('*')[1] if '*' in q else 1)]
        nuove = [n for n in nuove]; via = [n for n in base if C[n].tipo not in ('Terreno', 'Creatura') and n not in nuove][::-1] + [n for n in base if C[n].tipo == 'Creatura' and n not in nuove][::-1]
        for n in set(nuove): nuove[:] = [x for x in nuove if x != n] + [n] * min(nuove.count(n), _massimo_copie(C[n]) - base.count(n))
        for n in via[:len(nuove)]: base.remove(n)
        m = (base + nuove, M[nome]['terreno']); altri = [e for e in M if e != nome]; K = [(m, altri[i % len(altri)], i // len(altri), SEME * 100000 + i) for i in range(N)]
        with Pool(4) as q: R = q.map(una, K, chunksize=8)
        T = collections.Counter(); [T.update({k: n}) for _, l in R for k, n in l]; mie = set(nuove) | {n for n in M[nome]['carte']}
        print(f"\n{voce}: vince {100 * sum(v for v, _ in R) / len(R):.0f}% su {len(R)}")
        for (io, tipo, n, x), q in sorted(T.items(), key=lambda z: -z[1]):
            if (io and (n in nuove or tipo == 'scelta')) or tipo == 'attacco_annullato': print(f"  {'suo' if io else 'avversario'} {tipo} {n} {x}: {100 * q / len(R):.0f} ogni 100 partite")
