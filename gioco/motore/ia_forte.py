"""L'avversario "Difficile" del gioco. Parte dall'IA rapida del simulatore e la migliora in tre punti:

* di ogni carta prova più lane e più bersagli, e solo le mosse migliori passano all'esame lungo;
* sceglie quali creature mandare all'attacco una per una, non solo "una" o "tutte";
* quando difende simula gli scambi e quello che succede dopo, invece di seguire una regola fissa.

L'esame lungo è lo stesso dell'IA Monte Carlo: alcuni mondi compatibili con ciò che si vede, gli stessi per ogni
mossa, giocati fino alla fine del turno avversario. Non guarda mai le carte nascoste."""
import random

from paesaggio.azioni import PASSA, Azione, dichiarazioni_possibili
from paesaggio.errori import AzioneIllegale
from paesaggio.esperimenti.partita import prova
from paesaggio.ia.euristica import IAEuristica
from paesaggio.ia.montecarlo import IAMonteCarlo
from paesaggio.ia.rapida import EPSILON, difesa_euristica
from paesaggio.ia.scelte import Copione
from paesaggio.ia.valutazione import valuta
from paesaggio.ia.vista import vista_di
from paesaggio.regole import combattimento
from paesaggio.regole.campo import controlla_morti
from paesaggio.regole.preparazione import controlla_fine

GIRI = 2                   # quante volte si ripassano gli attaccanti (o gli attacchi da difendere)


class IAForte(IAMonteCarlo):
    def __init__(self, seme, g, mazzo_avversario, mondi=6, candidati=5, varianti=4, turni=1):
        super().__init__(seme, g, mazzo_avversario, continuazioni=mondi, profondita_turni=turni, candidati=candidati)
        self.varianti = varianti

    # ---- giocare le carte ----
    def candidati_da(self, p, legali, risposta=False):
        """La variante migliore di ogni gesto secondo la valutazione rapida, poi i gesti migliori."""
        gruppi = {}
        for a in legali:
            if a.tipo != "passa":
                gruppi.setdefault(a.gruppo(), []).append(a)
        punti = []
        for k in sorted(gruppi, key=repr):
            lista = gruppi[k]
            if len(lista) > self.varianti:
                lista = self.rng.sample(lista, self.varianti)
            for a in lista:
                v, _ = self._prova(p, a)
                if v is not None:
                    punti.append((v, repr(k), a))
        punti.sort(key=lambda x: (-x[0], x[1]))
        scelti, visti = [], set()
        for _, k, a in punti:
            if k not in visti:
                visti.add(k)
                scelti.append(a)
        return scelti[:self.candidati]

    def agisce(self, p, g, legali, risposta=False):
        if p.fase == "combattimento" and not risposta:
            self._decide_copione(PASSA, [], risposta)
            return self._attacco(p, g, legali)
        return super().agisce(p, g, legali, risposta)

    # ---- attaccare ----
    def _attacco(self, p, g, legali):
        """Dal migliore fra "nessuno", "uno solo" e "tutti", poi si aggiunge o si toglie una creatura alla volta."""
        self.decisioni += 1
        base, memoria = self.seme * 7919 + self.decisioni, {}

        def voto(dati):
            chiave = tuple(sorted(dati))
            if chiave not in memoria:
                a = Azione("attacco", dati=chiave) if chiave else PASSA
                v = [self._valore_continuazione(p, a, k, base) for k in range(self.continuazioni)]
                memoria[chiave] = None if None in v else sum(v) / len(v)
            return memoria[chiave]

        attacchi = [a.dati for a in legali if a.tipo == "attacco"]
        if not attacchi:
            return PASSA
        meglio, vmax = (), voto(())
        for d in attacchi:
            v = voto(d)
            if v is not None and (vmax is None or v > vmax + EPSILON):
                meglio, vmax = tuple(d), v
        possibili = {u: lista for u, lista in dichiarazioni_possibili(p, g).items() if lista}
        for _ in range(GIRI if len(possibili) > 1 else 0):
            prima = meglio
            for u, lista in possibili.items():
                senza = tuple(d for d in meglio if d[0] != u)
                for nuovo in [senza, *[(*senza, d) for d in lista]]:
                    v = voto(nuovo)
                    if v is not None and (vmax is None or v > vmax + EPSILON):
                        meglio, vmax = nuovo, v
            if meglio == prima:
                break
        return Azione("attacco", dati=tuple(sorted(meglio))) if meglio else PASSA

    # ---- difendere ----
    def _valore_difesa(self, p, attacchi, difese, k, base):
        """Nel mondo k risolve i danni con queste difese {uid attaccante: uid difensore} e gioca il seguito."""
        w = self.mondo(p, random.Random(base * 1000 + k))
        self.installa_copione(w, Copione(()))
        nemico = 1 - self.g
        for d in attacchi:
            cr, dif = w.trova(d.attaccante_uid), w.trova(difese.get(d.attaccante_uid, -1))
            if cr is None:
                continue
            if d.attaccante_uid not in difese:
                combattimento._non_difeso(w, nemico, cr, d)
            elif dif is not None and dif.coperta_da is None:
                combattimento._scambio(w, cr, dif)
            controlla_morti(w)
            if controlla_fine(w) is not None:
                break
        self._playout(w, (IAEuristica(base * 31 + k, 0), IAEuristica(base * 31 + k, 1)))
        return valuta(vista_di(w, self.g))

    def difende(self, p, attacchi):
        possibili = {d.attaccante_uid: [c.uid for c in combattimento.difensori_possibili(p, d)] for d in attacchi}
        regola = {a: c.uid for a, c in difesa_euristica(p, attacchi).items()}
        if not any(possibili.values()):
            return {}
        self.decisioni += 1
        base, memoria = self.seme * 7919 + self.decisioni, {}

        def voto(difese):
            chiave = tuple(sorted(difese.items()))
            if chiave not in memoria:
                try:
                    v = [self._valore_difesa(p, attacchi, difese, k, base) for k in range(self.continuazioni)]
                    memoria[chiave] = sum(v) / len(v)
                except AzioneIllegale:
                    memoria[chiave] = None
            return memoria[chiave]

        meglio, vmax = regola, voto(regola)
        if vmax is None:
            return difesa_euristica(p, attacchi)
        for _ in range(GIRI):
            prima = dict(meglio)
            for a, lista in possibili.items():
                for c in [None, *lista]:
                    nuovo = {x: y for x, y in meglio.items() if x != a and y != c}
                    if c is not None:
                        nuovo[a] = c
                    v = voto(nuovo)
                    if v is not None and v > vmax + EPSILON:
                        meglio, vmax = nuovo, v
            if meglio == prima:
                break
        return {a: p.trova(c) for a, c in meglio.items()}
