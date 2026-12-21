"""Task 18: l'IA rapida. Per ogni azione candidata ricostruisce un mondo compatibile con ciò che si vede (la mano
e il mazzo avversari, le carte coperte e l'ordine del proprio mazzo vengono estratti a caso tra le carte non
viste), prova l'azione, valuta il risultato con `valuta` e sceglie la migliore. Non guarda mai le zone nascoste."""
from collections import Counter

from ..azioni import PASSA, applica
from ..errori import AzioneIllegale
from ..esperimenti.partita import IACasuale
from ..regole import campo
from ..regole.combattimento import difensori_possibili
from ..regole.preparazione import controlla_fine
from .valutazione import valuta
from .vista import vista_di

EPSILON = 1e-9
CANDIDATI_MAX = 8          # limite tecnico: gesti diversi provati per decisione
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
    def __init__(self, seme, g, mazzo_avversario, candidati=CANDIDATI_MAX):
        super().__init__(seme, g)
        self.g = g
        self.mazzo_avversario = None if mazzo_avversario is None else list(mazzo_avversario)
        self.candidati = candidati

    # ---- il mondo ricostruito dalla vista ----
    def mondo(self, p, rng=None):
        """Una copia di p in cui tutto ciò che g non vede è estratto a caso tra le carte non viste."""
        g = self.g
        rng = rng or self.rng
        w = p.copia()
        for nome in ("rispondi", "osservatore", "verifica", "scegli", "scegli_lane", "sceglie_pagare",
                     "sceglie_rivelare", "scegli_scarti", "ordina_inneschi"):
            setattr(w, nome, None)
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
        visibili += [o.carta for o in opp.zona_destra if not o.dati.get("token")]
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

    def valore_dopo(self, p, azione):
        """Valore (dal punto di vista di g) del mondo dopo l'azione; None se le regole la vietano."""
        w = self.mondo(p)
        try:
            applica(w, azione, g=self.g, difesa=lambda q, att: difesa_euristica(q, att))
            controlla_fine(w)
        except AzioneIllegale:
            return None
        return valuta(vista_di(w, self.g))

    # ---- le decisioni ----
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
        migliore, vmax = PASSA, valuta(vista_di(p, self.g))
        for a in scelte:
            v = self.valore_dopo(p, a)
            if v is not None and v > vmax + EPSILON:
                migliore, vmax = a, v
        if migliore is not PASSA and p.fase != "combattimento":     # lo stesso gesto, altrove o su altri bersagli
            altre = [a for a in legali if a.tipo != "passa" and a.gruppo() == migliore.gruppo() and a != migliore]
            self.rng.shuffle(altre)
            for a in altre[:VARIANTI_MAX]:
                v = self.valore_dopo(p, a)
                if v is not None and v > vmax + EPSILON:
                    migliore, vmax = a, v
        return migliore

    def difende(self, p, attacchi):
        return difesa_euristica(p, attacchi)
