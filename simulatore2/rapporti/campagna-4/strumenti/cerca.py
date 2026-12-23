"""cerca.py MAZZI.json VALORI.pkl USCITA.json SEME [--giri N] [--solo Nome,Nome] [--casuali N] [--senza CARTE.json]
[--base ALTRI.json]: cerca mazzi pronti più forti.

Per ogni mazzo pronto: molti mazzi costruiti con i valori misurati delle carte (più copie delle migliori) più quello di
partenza, poi giri di ritocchi (da 1 a 5 copie cambiate) sui due migliori. Ogni volta si gioca contro tutti gli altri mazzi di
MAZZI.json e passano solo i migliori, con più partite. Tutti i candidati giocano sugli stessi semi.
--mira 50 cerca il mazzo più vicino a quella percentuale invece del più forte (per pareggiare i mazzi).
--piatto 0.5 preferisce i mazzi senza scontri a senso unico (conta quanto ogni avversario si allontana dal 50%).
--pari MATRICE.txt (quello che stampa mat.py) sceglie il mazzo che porta più vicini al 50% tutti i mazzi, non solo il proprio.
--senza toglie dal pool un elenco di carte (il controllo delle carte nuove); --base dà il mazzo da cui partire; un nome come
"Luce+Meccanico" cerca un mazzo a due colori contro tutti quelli di MAZZI.json.
Il risultato di chi vince la ricerca è gonfiato dalla scelta: va rimisurato con mat.py su semi mai usati."""
import argparse, collections, json, os, pickle, random, time
from paesaggio.carte.registro import verifica_mazzo
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.casuali import candidati, mazzo_casuale, nome_radura
from paesaggio.esperimenti.esegui import Compito, carte_predefinite, esegui
from paesaggio.esperimenti.formato import _massimo_copie
from paesaggio.ia.rapida import IARapida
from paesaggio.regole.preparazione import valida_mazzo

A = argparse.ArgumentParser(); A.add_argument('mazzi'); A.add_argument('valori'); A.add_argument('uscita'); A.add_argument('seme', type=int)
A.add_argument('--giri', type=int, default=2); A.add_argument('--solo', default=''); A.add_argument('--casuali', type=int, default=28); A.add_argument('--processi', type=int, default=4); A.add_argument('--senza', default=''); A.add_argument('--mira', type=float, default=0); A.add_argument('--piatto', type=float, default=0); A.add_argument('--base', default=''); A.add_argument('--pari', default=''); a = A.parse_args()
C, F, M, V = carte_predefinite(), FormatoPartita(), json.load(open(a.mazzi)), pickle.load(open(a.valori, 'rb'))
VIETATE = set(json.load(open(a.senza))) if a.senza else set(); BASE = json.load(open(a.base)) if a.base else M; POOL = {n: c for n, c in C.items() if c.nome not in VIETATE}
SENZA_OMINI = {n: c for n, c in POOL.items() if c.identita or not c.nome.startswith('Omino')}     # gli Omini generici stanno solo nel loro mazzo
R = nome_radura(C); rng = random.Random(f'cerca {a.seme}'); t0 = time.time(); seme_n = [a.seme * 10_000_000]
if os.path.exists(a.uscita) and not a.senza: M.update({k: v for k, v in json.load(open(a.uscita)).items() if k in M})
PARI = {}                              # {mazzo: {avversario: % di vittorie}}, dalle righe di mat.py
for riga in open(a.pari) if a.pari else ():
    w = riga.split()
    if w and w[0] in M: PARI[w[0]] = {next(e for e in M if e.startswith(s)): float(x) for s, x in zip(w[2::2], w[3::2])}
FATTI = set(json.load(open(a.uscita))) if os.path.exists(a.uscita) else set()


def gioca(nome, liste, per_avversario):
    """Per ogni lista: percentuale di vittorie contro gli altri mazzi, sugli stessi semi, e quanto i singoli scontri si allontanano dal 50%."""
    altri = [e for e in M if e != nome]; K = []; s0 = seme_n[0]; seme_n[0] += 100_000
    for v, m in enumerate(liste):
        for j, e in enumerate(altri):
            for i in range(per_avversario):
                mio, suo = (m, R), (M[e]['carte'], M[e]['terreno'])
                K.append(Compito(F, (mio, suo) if i % 2 else (suo, mio), s0 + j * 1000 + i, IARapida, etichetta=(v, 1 - i % 2, e)))
    vinte, tot = collections.Counter(), collections.Counter()
    for c, r in zip(K, esegui(K, a.processi)):
        v, mio, e = c.etichetta
        if r.vincitore is not None: tot[v, e] += 1; vinte[v, e] += r.vincitore == mio
    q = [[100 * vinte[v, e] / max(1, tot[v, e]) for e in altri] for v in range(len(liste))]
    return [(sum(x) / len(x), (sum((y - 50) ** 2 for y in x) / len(x)) ** 0.5, squilibrio(nome, dict(zip(altri, x)))) for x in q]


def squilibrio(nome, x):
    """Quanto i sei mazzi restano lontani dal 50% se questo vince x[e] contro e e gli altri scontri restano quelli di --pari."""
    if not PARI: return 0
    medie = [sum(x.values()) / len(x)] + [(100 - x[e] + sum(v for f, v in PARI[e].items() if f != nome)) / len(PARI[e]) for e in x]
    return (sum((m - 50) ** 2 for m in medie) / len(medie)) ** 0.5


def pozzo(nome):
    """(Terreni, altre carte, valori) da cui il mazzo può prendere. Gli Omini sono di ogni elemento: contano sottotipo e testo."""
    if nome in V: return (*candidati(nome, SENZA_OMINI), V[nome])
    if '+' in nome: return (*candidati(nome, SENZA_OMINI), {n: v for e in nome.split('+') for n, v in V[e].items()})
    tutte = [c for c in POOL.values() if not c.fuori_mazzo and not c.iniziale]; val = {n: max(v[n] for v in V.values() if n in v) for n in {n for v in V.values() for n in v}}
    altre = [c for c in tutte if c.tipo != 'Terreno' and ('Omin' in c.testo or 'Omin' in c.nome or not c.identita)]
    return [c for c in tutte if c.tipo == 'Terreno'], altre, val


def valido(m):
    try: valida_mazzo(m, C, F); verifica_mazzo(m, C); return m.count(R) == 1 and not VIETATE & set(m)
    except Exception: return False


def ritocca(nome, m):
    """Toglie da 1 a 5 copie, più spesso quelle di poco valore, e ne mette altrettante, più spesso quelle di molto valore."""
    terreni, altre, val = pozzo(nome); T = {c.nome for c in terreni}
    for _ in range(60):
        n = list(m); k = rng.choice((1, 2, 2, 3, 4, 5))
        for _ in range(k):
            x = [c for c in n if c != R]; n.remove(rng.choices(x, [2.718 ** (-val.get(c, 0) / 2) for c in x])[0])
        while len(n) < F.carte_mazzo:
            q = sum(c in T for c in n); scelte = terreni if q < 7 or (q < 11 and rng.random() < 0.22) else altre
            scelte = [c for c in scelte if n.count(c.nome) < _massimo_copie(c)]; gia = {c for c in n}
            n.append(rng.choices(scelte, [2.718 ** (val.get(c.nome, 0) / 1.5) * (2 if c.nome in gia else 1) for c in scelte])[0].nome)
        if collections.Counter(n) != collections.Counter(m) and valido(n): return n
    return list(m)


def passa(nome, liste, prove):
    """Successive scelte: [(partite per avversario, quanti passano), ...]"""
    for n, q in prove:
        p = gioca(nome, liste, n); ordine = sorted(range(len(liste)), key=lambda i: (p[i][2] if PARI else abs(p[i][0] - a.mira) if a.mira else -p[i][0]) + a.piatto * p[i][1])[:q]; liste = [liste[i] for i in ordine]; voti = [round(p[i][0], 1) for i in ordine] + [round(p[ordine[0]][1])] + ([round(p[ordine[0]][2], 1)] if PARI else [])
    return liste, voti


for nome in (a.solo.split(',') if a.solo else list(M)):
    if nome in FATTI: continue
    terreni, altre, val = pozzo(nome); L = [BASE[nome]['carte']] if nome in BASE else []
    if nome in V or '+' in nome:
        for i in range(a.casuali):
            forza = rng.choice((1.0, 1.5, 2.5)); L.append(mazzo_casuale(nome, SENZA_OMINI, rng, valori={k: v * forza for k, v in val.items()})[0])
    else: L += [ritocca(nome, ritocca(nome, L[0])) for _ in range(a.casuali)]
    L, voti = passa(nome, [m for m in L if valido(m)], [(8, 8), (30, 3)]); print(f'{nome} partenza {voti} {round(time.time() - t0)} s', flush=True)
    for g in range(a.giri):
        L, voti = passa(nome, L + [ritocca(nome, rng.choice(L[:2])) for _ in range(15)], [(16, 5), (80 if a.mira or PARI else 50, 3)]); print(f'{nome} giro {g + 1} {voti} {round(time.time() - t0)} s', flush=True)
    fine = dict(json.load(open(a.uscita))) if os.path.exists(a.uscita) else {}; fine[nome] = {'carte': sorted(L[0], key=lambda c: (c != R, C[c].tipo != 'Terreno', C[c].tipo != 'Struttura', C[c].tipo != 'Creatura', c)), 'terreno': R}
    if nome in M and not VIETATE: M[nome] = fine[nome]       # chi viene dopo affronta già il mazzo nuovo
    json.dump(fine, open(a.uscita + '.tmp', 'w'), ensure_ascii=False, indent=0); os.replace(a.uscita + '.tmp', a.uscita)
    print('  ' + ', '.join(f'{n} {q}' for n, q in collections.Counter(fine[nome]['carte']).items()), flush=True)
