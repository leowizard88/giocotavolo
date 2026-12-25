"""Task 18: l'IA rapida. Per ogni azione candidata ricostruisce un mondo compatibile con ciò che si vede (la mano
e il mazzo avversari, le carte coperte e l'ordine del proprio mazzo vengono estratti a caso tra le carte non
viste), prova l'azione, valuta il risultato con `valuta` e sceglie la migliore. Non guarda mai le zone nascoste."""
from collections import Counter

from ..azioni import PASSA, applica
from ..errori import AzioneIllegale
from ..esperimenti.partita import IACasuale
from ..regole import campo
from ..regole.combattimento import difensori_possibili
from ..regole.keyword import ha_keyword
from ..regole.pila import finestra_risposte
from ..regole.preparazione import controlla_fine
from .scelte import Copione, lane_predefinita, paga_predefinito, predefinita, scarti
from .valutazione import valuta
from .vista import vista_di

EPSILON = 1e-9
CANDIDATI_MAX = 8          # limite tecnico: gesti diversi provati per decisione
SCELTE_MAX = 3             # quante scelte dentro un effetto si provano a cambiare, e quante alternative per ciascuna
ALTERNATIVE_MAX = 3
VARIANTI_MAX = 3           # altre varianti (lane, bersagli) provate per il gesto migliore


def _valore(cr):
    return campo.attacco(cr) + campo.vita_massima(cr) - cr.danno


def difesa_euristica(p, attacchi):
    """Chi difende per ciascun attacco, con il solo calcolo degli scambi (senza nomi di carta): blocca se il
    difensore uccide l'attaccante e sopravvive, o se lo scambio è alla pari o a favore; sacrifica una creatura
    solo se il danno al giocatore sarebbe pesante. Restituisce {uid attaccante: difensore}."""
    scelte, usati = {}, set()
    for d in sorted(attacchi, key=lambda d: -campo.attacco(p.trova(d.attaccante_uid))):
        a = p.trova(d.attaccante_uid)
        if a is None:
            continue
        h = 1 - a.controllore
        mia_vita = p.giocatori[h].vita
        att_a, vita_a = campo.attacco(a), campo.vita_massima(a) - a.danno
        migliore, punti = None, 0.0
        for c in difensori_possibili(p, d):
            if c.uid in usati:
                continue
            att_c, vita_c = campo.attacco(c), campo.vita_massima(c) - c.danno
            uccide, muore = att_c >= vita_a, att_a >= vita_c
            if uccide and not muore:
                s = 10 + _valore(a)
            elif uccide and muore:
                s = _valore(a) - _valore(c) + 1
            elif not muore:
                s = 1.0
            else:
                s = (att_a / max(1, mia_vita)) * 8 - _valore(c)
            if s > punti:
                migliore, punti = c, s
        if migliore is not None:
            usati.add(migliore.uid)
            scelte[a.uid] = migliore
    return scelte


class IARapida(IACasuale):
    valuta = staticmethod(valuta)
    insiste = 8                # quanti altri bersagli prova prima di passare

    def __init__(self, seme, g, mazzo_avversario, candidati=CANDIDATI_MAX):
        super().__init__(seme, g)
        self.g = g
        self.mazzo_avversario = None if mazzo_avversario is None else list(mazzo_avversario)
        self.candidati = candidati
        self.copione = Copione()                                # le risposte decise per l'azione scelta
        self.provato = None

    # ---- il mondo ricostruito dalla vista ----
    def mondo(self, p, rng=None):
        """Una copia di p in cui tutto ciò che g non vede è estratto a caso tra le carte non viste."""
        g = self.g
        rng = rng or self.rng
        w = p.copia_nuda()
        import random
        w.rng = random.Random(rng.random())
        rng.shuffle(w.giocatori[g].mazzo)                       # l'ordine del proprio mazzo non si vede
        opp = w.giocatori[1 - g]
        coperte = [c for ln in opp.lane for c in ln.creature if c.coperta_da is not None]
        trappole = [t for ln in opp.lane for t in ln.trappole if t.coperta]
        n_mano, n_mazzo = len(opp.mano), len(opp.mazzo)
        if self.mazzo_avversario is None:                            # mazzo ignoto: segnaposto senza effetto
            segnaposto = next(c for c in w.carte.values() if c.tipo == "Terreno")
            opp.mano, opp.mazzo = [segnaposto] * n_mano, [segnaposto] * n_mazzo
            return w
        pool = Counter(self.mazzo_avversario)
        visibili = [*opp.cimitero, *opp.esilio]
        for ln in opp.lane:
            visibili += [o.carta for o in (ln.terreno, *ln.strutture, *ln.incantesimi) if o is not None]
            visibili += [c.carta for c in ln.creature if c.coperta_da is None and not c.token]
            visibili += [t.carta for t in ln.trappole if not t.coperta]
        visibili += [o.carta for o in opp.reliquiario if not o.dati.get("token")]
        for c in visibili:
            if pool[c.nome] > 0:
                pool[c.nome] -= 1
        resto = sorted(n for n, k in pool.items() for _ in range(k))
        rng.shuffle(resto)

        def estrai(tipo=None):
            for i, n in enumerate(resto):
                if tipo is None or w.carte[n].tipo == tipo:
                    return w.carte[resto.pop(i)]
            return w.carte[resto.pop()] if resto and tipo is None else None
        for c in coperte:
            nuova = estrai("Creatura")
            if nuova is not None:
                c.carta = nuova
        for t in trappole:
            nuova = estrai("Magia trappola")
            if nuova is not None:
                t.carta = nuova
        opp.mano = [c for c in (estrai() for _ in range(n_mano)) if c is not None]
        opp.mazzo = [c for c in (estrai() for _ in range(n_mazzo)) if c is not None]
        return w

    def installa_copione(self, w, copione):
        """Nel mondo w le scelte di g seguono il copione, quelle dell'avversario la regola predefinita."""
        import random
        rng, mio = random.Random(1), self.g

        def indice(ww, g, tema, opzioni):
            scelta = predefinita(ww, g, tema, opzioni, rng)
            return next(i for i, o in enumerate(opzioni) if o is scelta or o == scelta)

        def scegli(ww, g, tema, opzioni):
            opzioni = list(opzioni)
            if g != mio:
                return opzioni[indice(ww, g, tema, opzioni)]
            return opzioni[copione.risponde(len(opzioni), lambda: indice(ww, g, tema, opzioni))]

        def scegli_lane(ww, g, carta, legali):
            legali = list(legali)
            pred = legali.index(lane_predefinita(ww, g, legali))
            return legali[pred if g != mio else copione.risponde(len(legali), lambda: pred)]

        def sceglie_pagare(ww, g, o):
            pred = int(not paga_predefinito(ww, g, o))           # 0: paga, 1: non paga
            return (pred if g != mio else copione.risponde(2, lambda: pred)) == 0
        w.scegli, w.scegli_lane, w.sceglie_pagare = scegli, scegli_lane, sceglie_pagare

    def valore_dopo(self, p, azione, risposte=()):
        """Un attacco che dipende da un dado (7.46, 7.51) si prova più volte e se ne fa la media."""
        if azione.tipo != "attacco" or not any(ha_keyword(p.trova(u), k) for u, _, _ in azione.dati for k in ("Follia", "Cieca")):
            return self._valore_una_volta(p, azione, risposte)
        valori = [self._valore_una_volta(p, azione, risposte) for _ in range(5)]
        return None if None in valori else sum(valori) / len(valori)

    def _valore_una_volta(self, p, azione, risposte=()):
        """Valore (dal punto di vista di g) del mondo dopo l'azione; None se le regole la vietano. `risposte`: le
        scelte da fare dentro gli effetti, le altre sono predefinite (tutte finiscono in self.provato)."""
        w = self.mondo(p)
        self.provato = Copione(risposte)
        self.installa_copione(w, self.provato)
        try:
            applica(w, azione, g=self.g, difesa=lambda q, att: difesa_euristica(q, att))
            controlla_fine(w)
        except AzioneIllegale:
            return None
        return self.valuta(vista_di(w, self.g))

    def _valore_passando(self, p):
        """Rispondere si confronta con il passare: in tutti e due i casi ciò che è nella pila si risolve (6.6)."""
        w = self.mondo(p)
        self.installa_copione(w, Copione(()))
        finestra_risposte(w)
        campo.controlla_morti(w)
        controlla_fine(w)
        return self.valuta(vista_di(w, self.g))

    # ---- le decisioni ----
    def vuole_rispondere(self):
        return True

    def rivela(self, p, g, trappola):
        return True

    def ordina(self, p, g, inneschi):
        return inneschi

    def ordina_scambi(self, p, g, ordine, prova):
        return ordine

    def scegli_pagamento(self, p, g, modi, per):
        return modi[0]

    def candidati_da(self, p, legali, risposta=False):
        """I gesti da provare: in Combattimento tutti gli attacchi, altrimenti una variante a caso di ciascuno
        dei primi gesti diversi (limite tecnico)."""
        altre = [a for a in legali if a.tipo != "passa"]
        if p.fase == "combattimento" and not risposta:
            return altre
        gruppi = {}
        for a in altre:
            gruppi.setdefault(a.gruppo(), []).append(a)
        chiavi = sorted(gruppi, key=repr)
        self.rng.shuffle(chiavi)
        return [self.rng.choice(gruppi[k]) for k in chiavi[:self.candidati]]

    def agisce(self, p, g, legali, risposta=False):
        scelte = self.candidati_da(p, legali, risposta)
        migliore, domande = PASSA, []
        vmax = self._valore_passando(p) if p.pila and scelte else self.valuta(vista_di(p, self.g))
        for a in scelte:
            v, d = self._prova(p, a)
            if v is not None and v > vmax + EPSILON:
                migliore, vmax, domande = a, v, d
        if migliore is PASSA and self.insiste and p.fase != "combattimento":
            # prima di passare: un gesto provato su un bersaglio sbagliato può essere buono su un altro
            gruppi = {a.gruppo() for a in scelte}
            altre = [a for a in legali if a.tipo != "passa" and a.gruppo() in gruppi and not any(a is x for x in scelte)]
            self.rng.shuffle(altre)
            for a in altre[:self.insiste]:
                v, d = self._prova(p, a)
                if v is not None and v > vmax + EPSILON:
                    migliore, vmax, domande = a, v, d
        if migliore is not PASSA and p.fase != "combattimento":     # lo stesso gesto, altrove o su altri bersagli
            altre = [a for a in legali if a.tipo != "passa" and a.gruppo() == migliore.gruppo() and a != migliore]
            self.rng.shuffle(altre)
            for a in altre[:VARIANTI_MAX]:
                v = self.valore_dopo(p, a)
                if v is not None and v > vmax + EPSILON:
                    migliore, vmax, domande = a, v, self.provato.domande
        self._decide_copione(migliore, self._migliora_scelte(p, migliore, vmax, domande), risposta)
        return migliore

    def _decide_copione(self, azione, risposte, risposta):
        """Una risposta si risolve prima di ciò che sta sotto nella pila: il suo copione va sopra a quello già deciso, e
        se si passa quello già deciso resta com'è."""
        if risposta and azione is PASSA:
            return
        self.copione = Copione(risposte, sotto=self.copione if risposta else None)

    def _risponde(self, n, altrimenti):
        while self.copione.finito() and self.copione.sotto is not None:
            self.copione = self.copione.sotto
        return self.copione.risponde(n, altrimenti)

    def _prova(self, p, azione):
        """(valore, domande) dell'azione; se l'effetto chiede qualcosa si provano anche altre prime risposte, perché
        una carta buona non sia scartata per una risposta predefinita sbagliata."""
        v = self.valore_dopo(p, azione)
        d = self.provato.domande
        if v is None or not d:
            return v, d
        n, scelto = d[0]
        altri = [i for i in range(n) if i != scelto]
        for i in self.rng.sample(altri, min(len(altri), ALTERNATIVE_MAX - 1)):
            w = self.valore_dopo(p, azione, [i])
            if w is not None and w > v + EPSILON:
                v, d = w, self.provato.domande
        return v, d

    def _migliora_scelte(self, p, azione, vmax, domande):
        """Cambia una scelta alla volta, dalla prima, e tiene quella che dà il valore più alto."""
        k = 0
        while k < min(len(domande), SCELTE_MAX):
            n, scelto = domande[k]
            altri = [i for i in range(n) if i != scelto]
            if len(altri) > ALTERNATIVE_MAX:
                altri = self.rng.sample(altri, ALTERNATIVE_MAX)
            prima = [i for _, i in domande[:k]]
            for i in altri:
                v = self.valore_dopo(p, azione, prima + [i])
                if v is not None and v > vmax + EPSILON:
                    vmax, domande = v, self.provato.domande
            k += 1
        return [i for _, i in domande]

    # ---- le scelte dentro gli effetti: prima il copione, poi la regola predefinita ----
    def scegli(self, p, g, tema, opzioni):
        i = self._risponde(len(opzioni), lambda: opzioni.index(predefinita(p, g, tema, opzioni, self.rng)))
        return opzioni[i]

    def scegli_lane(self, p, g, carta, legali):
        return legali[self._risponde(len(legali), lambda: legali.index(lane_predefinita(p, g, legali)))]

    def sceglie_pagare(self, p, g, o):
        return self._risponde(2, lambda: int(not paga_predefinito(p, g, o))) == 0

    def prima_di_pagare(self, p, g, costi, per):
        """6.3: per una propria carta (mantenimento, "puoi pagare") sì, alle stesse condizioni di sceglie_pagare; per un
        pedaggio chiesto da una carta avversaria no."""
        if getattr(per, "controllore", g) == g and paga_predefinito(p, g, per):
            self._fa_mana(p, g, costi)

    def scarta(self, p, g, mano, n):
        return scarti(p, g, mano, n)

    def difende(self, p, attacchi):
        return difesa_euristica(p, attacchi)
