"""Starter Meccanico (Task 14)."""
from itertools import combinations

from ..eventi import Evento, emetti
from ..errori import AzioneIllegale
from ..regole import abilita, campo, keyword
from ..regole.campo import attacco, vita_massima
from ..regole.mana import aggiungi_ingranaggi, perdi_vita, puo_pagare
from ..regole.pila import annuncia, rivela_trappola
from ..stato import CreaturaInCampo, StrutturaInCampo
from .registro import Attivata, EffettiCarta, Modificatore, carta, riduzione_costo

ROTTAMI = "Rottami"


def _lane(p, t):
    for g in (0, 1):
        for ln in p.giocatori[g].lane:
            if ln.terreno is t:
                return ln
    return None


def _pos_trappola(p, t):
    for g in (0, 1):
        for i, ln in enumerate(p.giocatori[g].lane):
            if t in ln.trappole:
                return g, i
    return None, None


def crea_rottami(p, g, lane=None):
    """Token Rottami 0/1 (6.19, 4.22) in una lane legale: quella indicata o, senza indicazione, a scelta."""
    token = p.carte[ROTTAMI]
    legali = campo.lane_legali(p, g, token)
    if lane is not None:
        legali = [lane] if lane in legali else []
    if not legali:
        return None
    return campo.entra_creatura(p, g, token, campo._scegli_lane(p, g, token, legali), token=True)


# ---- Terreni --------------------------------------------------------------------------------

@carta("Big EB 7600")
def _big_eb():
    def piu(p, t, cr):                                        # solo nella sua lane (bilanciamento 2026-12-22)
        nella_lane = cr.controllore == t.controllore and p.giocatori[cr.controllore].lane[cr.lane].terreno is t
        return {"attacco": 1, "vita": 1} if nella_lane else None

    def fine(p, t, ev):
        g = t.controllore
        if ev.dati["giocatore"] != g:
            return
        forti = [cr for cr in p.creature(g) if cr.coperta_da is None and attacco(cr) > 3]
        if not forti:
            return
        if abilita.scegli(p, g, "big_eb", ["distruggi", "vita"]) == "distruggi":
            for cr in forti:
                keyword.distruggi(p, cr, t)
            campo.controlla_morti(p)
        else:
            perdi_vita(p, g, 3 * len(forti))
    return EffettiCarta(continui=[Modificatore(piu)], inneschi={"fine_turno": fine})


def gioca_robot_con_centrale(p, g, carta_robot, lane, sacrificate):
    """Centrale di produzione R-13: mentre giochi una creatura Robot sacrifichi creature coperte tue; costa 1
    Meccanico in meno per ciascuna e la creatura entra con un counter +1/+1 per ciascuna (4.12, 6.4)."""
    if not any(ln.terreno is not None and ln.terreno.carta.nome == "Centrale di produzione R-13"
               for ln in p.giocatori[g].lane):
        raise AzioneIllegale("Centrale di produzione R-13: serve il Terreno in campo")
    if carta_robot.tipo != "Creatura" or "Robot" not in carta_robot.sottotipi:
        raise AzioneIllegale("Centrale di produzione R-13: vale solo per una creatura Robot")
    uids = [c.uid for c in sacrificate]
    if len(set(uids)) != len(uids) or not all(
            isinstance(c, CreaturaInCampo) and c.controllore == g and c.coperta_da is not None
            and p.trova(c.uid) is c for c in sacrificate):
        raise AzioneIllegale("Centrale di produzione R-13: si sacrificano creature coperte che controlli")
    n = len(sacrificate)
    if n > carta_robot.costo.get("Meccanico", 0):
        raise AzioneIllegale("Centrale di produzione R-13: non più mana Meccanico di quello del costo")
    costo = dict(carta_robot.costo)
    if n:
        costo["Meccanico"] -= n
        if costo["Meccanico"] == 0:
            del costo["Meccanico"]
    campo.controlla_lane_creatura(p, g, carta_robot, lane)
    if not puo_pagare(p, g, costo, riduzione_costo(p, g, carta_robot)):
        raise AzioneIllegale(f"3.2: il giocatore {g} non può pagare {costo}")
    for c in sacrificate:
        keyword.sacrifica(p, c)
    if p.esito is not None:                                # 1.10: ha perso mentre pagava
        return None

    def entra(p, voce):
        cr = campo.entra_creatura(p, g, carta_robot, lane, keyword=voce.dati.get("keyword_entrata", ()))
        if cr is not None:
            campo.metti_counter(p, cr, n)
    return annuncia(p, g, carta_robot, pagamento={"costo": costo}, lane=lane, effetto=entra)


@carta("Centrale di produzione R-13")
def _centrale():
    def possibili(p, g, robot):
        """I gruppi di creature coperte da sacrificare che bastano a pagare il Robot."""
        if "Robot" not in robot.sottotipi:
            return []
        coperte = [c for c in p.creature(g) if c.coperta_da is not None]
        meccanico = robot.costo.get("Meccanico", 0)
        return [list(gruppo) for n in range(1, min(len(coperte), meccanico) + 1) for gruppo in combinations(coperte, n)
                if puo_pagare(p, g, {**robot.costo, "Meccanico": meccanico - n}, riduzione_costo(p, g, robot))]
    return EffettiCarta(gioca_con=(possibili, gioca_robot_con_centrale))


@carta("Stazione ferroviaria adiacente")
def _stazione():
    return EffettiCarta()                                 # il motore legge il testo del Terreno (5.3)


@carta("Yorkweather City")
def _york():
    def piu(p, t, cr):
        ln = _lane(p, t)
        if ln is not None and len(ln.strutture) >= t.carta.slot and cr.controllore == t.controllore:
            return {"attacco": 1, "vita": 1}
        return None
    return EffettiCarta(continui=[Modificatore(piu)])


# ---- Strutture ------------------------------------------------------------------------------

@carta("Fonderia BioTech")
def _fonderia():
    def ingranaggi(p, s, ev):
        if ev.dati["giocatore"] != s.controllore:
            return
        ingegnere = any("Ingegnere" in c.carta.sottotipi for c in s.coperte)
        aggiungi_ingranaggi(p, s.controllore, 2 if ingegnere else 1)
    return EffettiCarta(entra=lambda p, s: s.capacita.update(ingranaggi=10),
                        inneschi={"inizio_turno": ingranaggi})


@carta("Raffinamento BioTech")
def _raffinamento():
    def valida(p, g, s, bersagli, scelte):
        return (isinstance(scelte, CreaturaInCampo) and scelte in s.coperte
                and bool({"Robot", "Bioguerriero"} & set(scelte.carta.sottotipi))
                and scelte.dati.get("turni_coperta", 0) >= 2)

    def counter(p, s, voce, scelte):
        campo.metti_counter(p, scelte)
    # La seconda frase ("le creature con Upgrade possono effettuare Upgrade pagando il costo indicato sulla
    # carta") non aggiunge nulla: Upgrade è già un'abilità della creatura (ledger, Task 14).
    return EffettiCarta(entra=lambda p, s: s.capacita.update(ingranaggi=20),
                        attivate=[Attivata("counter", counter, costo={"ingranaggi": 3}, valida=valida,
                                           scelte_possibili=lambda p, g, s: [("uid", c.uid) for c in s.coperte])])


# ---- Creature -------------------------------------------------------------------------------

def _upgrade(forma, ingranaggi, condizione=None):
    def effetto(p, cr, voce, scelte):
        keyword.trasforma(p, cr, p.carte[forma])
    return Attivata("upgrade", effetto, costo={"ingranaggi": ingranaggi}, condizione=condizione)


@carta("G.R. Imperfect Machine")
def _imperfect():
    return EffettiCarta(attivate=[_upgrade("G.R. Evolving Machine 0.1", 3)])


@carta("Ingegnere")
def _ingegnere():
    def coperto_da_meccanico(p, cr):
        s = p.trova(cr.coperta_da) if cr.coperta_da is not None else None
        return s is not None and "Meccanico" in s.carta.identita
    return EffettiCarta(attivate=[_upgrade("Ingegnere Mk II", 5, coperto_da_meccanico)])


@carta("Serie R.Z. Modello d'assalto base")
def _rz():
    return EffettiCarta()


@carta("Volontario Esperimento BioLib")
def _volontario():
    return EffettiCarta()


@carta("Serie S.Z. Modello di supporto tecnico")
def _sz():
    return EffettiCarta()


@carta("V.C. 34 Il Vagabondo")
def _vagabondo():
    def incontro(p, vc, ev):
        att, dif = ev.dati["attaccante"], ev.dati["difensore"]
        visti = vc.dati.setdefault("incontrati", set())
        if att is vc:
            if dif.uid not in visti:                        # contro una creatura mai incontrata: scambio
                a, v = attacco(vc), vita_massima(vc)
                vc.attacco_temp += v - a
                vc.vita_temp += a - v
                vc.dati["scambio"] = (v - a, a - v)
            visti.add(dif.uid)
        elif dif is vc:
            visti.add(att.uid)
            unica = sum(1 for c in p.giocatori[vc.controllore].lane[vc.lane].creature if c.coperta_da is None) == 1
            if unica and not vc.dati.get("vagabondo_attivo"):
                vc.attacco_perm += 2
                vc.vita_perm += 2
                vc.dati["vagabondo_attivo"] = True

    def fine_combattimento(p, vc, ev):
        scambio = vc.dati.pop("scambio", None)
        if scambio:
            vc.attacco_temp -= scambio[0]
            vc.vita_temp -= scambio[1]

    def fine_turno(p, vc, ev):
        if ev.dati["giocatore"] != vc.controllore or not vc.dati.get("vagabondo_attivo"):
            return
        g, lane = vc.controllore, vc.lane
        vc.dati["vagabondo_attivo"] = False
        vc.attacco_perm -= 2
        vc.vita_perm -= 2
        keyword.manda_al_cimitero(p, vc)
        crea_rottami(p, g, lane)
    return EffettiCarta(inneschi={"difensore_scelto": incontro, "fine_combattimento": fine_combattimento,
                                  "fine_turno": fine_turno}, fuori_pila=("fine_combattimento", "fine_turno"))


@carta("Ingegnere Mk II")
def _mk2():
    return EffettiCarta()


@carta(ROTTAMI)
def _rottami():
    return EffettiCarta(ferma=True)


# ---- Magie ----------------------------------------------------------------------------------

@carta("Olio per guarnizioni")
def _olio():
    def effetto(p, voce):
        for b in voce.validi:                               # la modalità è data dal tipo di bersaglio
            if isinstance(b, StrutturaInCampo):
                if b.carta.difensiva:
                    campo.cura_struttura(p, b)
            elif isinstance(b, CreaturaInCampo) and "Robot" in b.carta.sottotipi:
                b.attacco_temp += 1
                b.vita_temp += 1
                b.dati.setdefault("keyword_turno", set()).add("Doppio colpo")

    def bersagli(p, g, extra):
        return [(b.uid,) for h in (g, 1 - g) for b in (
            *[s for s in p.strutture(h) if s.carta.difensiva and s.colpi],
            *[c for c in p.creature(h) if c.coperta_da is None and "Robot" in c.carta.sottotipi])]
    return EffettiCarta(effetto=effetto, bersagli_possibili=bersagli)


@carta("Kit di disassemblaggio")
def _kit():
    def effetto(p, voce):
        for b in voce.validi:
            fatto = False
            if isinstance(b, CreaturaInCampo):
                if {"Robot", "Bioguerriero"} & set(b.carta.sottotipi) and vita_massima(b) - b.danno < 2:
                    keyword.distruggi(p, b, voce.carta)
                    campo.controlla_morti(p)
                    fatto = True
            elif isinstance(b, StrutturaInCampo):
                campo.colpisci_struttura(p, b, voce.carta)
                fatto = True
            if fatto:
                crea_rottami(p, voce.g)
            return

    def bersagli(p, g, extra):
        """Le due modalità; senza bersagli il Kit si gioca lo stesso."""
        deboli = [c.uid for h in (1 - g, g) for c in p.creature(h) if c.coperta_da is None
                  and {"Robot", "Bioguerriero"} & set(c.carta.sottotipi) and vita_massima(c) - c.danno < 2]
        return [(u,) for u in (*deboli, *[s.uid for h in (1 - g, g) for s in p.strutture(h)])] or [()]
    return EffettiCarta(effetto=effetto, bersagli_possibili=bersagli)


@carta("Mina a elettroni Zap")
def _mina():
    def scatta(p, t, ev):
        g, i = _pos_trappola(p, t)
        cr = ev.dati["attaccante"]
        if g is None or not t.coperta or cr.controllore == g or ev.dati["lane"] != i:
            return

        def effetto(p):
            keyword.infliggi_danno(p, None, cr, 1)
            keyword.sospendi(p, cr, 2)
            ev.dati["attacco"].annullato = True
        rivela_trappola(p, g, t, effetto)
    return EffettiCarta(inneschi={"attacco_dichiarato": scatta})
