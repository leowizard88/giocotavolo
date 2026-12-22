"""Task 17: il registro leggibile di una partita: per ogni turno le fasi, le carte giocate, gli attacchi,
le difese, i danni e il numero della regola che governa ogni passo. Ha un hash stabile per confrontare partite."""
import hashlib
import json

from .azioni import REGOLA

# Evento -> (tipo della voce, regola). Solo gli eventi che un lettore vuole vedere.
EVENTI = {
    "terreno_giocato": ("terreno", "4.2"), "terreno_sostituito": ("terreno", "4.4"),
    "creatura_entrata": ("entra", "4.14"), "struttura_giocata": ("entra", "4.7"),
    "attacco_dichiarato": ("attacco", "5.7"), "difensore_scelto": ("difesa", "5.8"),
    "danno_inflitto": ("danno", "4.16"), "vita_persa": ("vita", "1.10"),
    "creatura_al_cimitero": ("morte", "4.17"), "trappola_rivelata": ("trappola", "6.16"),
    "struttura_caduta": ("caduta", "4.9"), "voce_risolta": ("risolve", "6.6"),
    "ciclo": ("ciclo", "6.19"),
}


def nome(x):
    if x is None:
        return None
    if isinstance(x, (int, str)):
        return x
    c = getattr(x, "carta", None)
    if c is not None and hasattr(c, "nome"):
        return c.nome
    if hasattr(x, "nome"):
        return x.nome
    if hasattr(x, "idx"):
        return f"giocatore {x.idx}"
    return str(x)


class Registro:
    """Schema di ogni turno: turno, giocatore, fasi, voci, vita (di entrambi, aggiornata a ogni evento), terreni (di chi
    gioca, a inizio turno) e vuoto (True se in Fase Principale ha carte non Terreno in mano e nessuna è giocabile)."""

    def __init__(self):
        self.turni = []
        self.mani = [set(), set()]
        self.giocate = [set(), set()]
        self.scatti = {}
        self.regole = {}

    def inizia(self, p):
        """Le carte della mano di partenza contano come viste."""
        for g in (0, 1):
            self.mani[g].update(c.nome for c in p.giocatori[g].mano)

    def dati_carte(self):
        return {"mani": [sorted(m) for m in self.mani], "giocate": [sorted(m) for m in self.giocate],
                "scatti": dict(sorted(self.scatti.items())), "regole": dict(sorted(self.regole.items()))}

    def chiudi(self, p):
        if self.turni:
            self.turni[-1]["vita"] = [g.vita for g in p.giocatori]

    def turno(self, p):
        if not self.turni or self.turni[-1]["turno"] != p.turno:
            g = p.giocatore_di_turno
            self.turni.append({"turno": p.turno, "giocatore": g, "fasi": [], "voci": [],
                               "vita": [x.vita for x in p.giocatori],
                               "terreni": sum(1 for ln in p.giocatori[g].lane if ln.terreno is not None),
                               "vuoto": False})
        return self.turni[-1]

    def _scatti(self, cr):
        from .regole.keyword import ha_keyword
        for kw in ("Dolore", "Doppio colpo", "Drenaggio", "Furiosa", "Furtivo", "Incorruttibile", "Indistruttibile",
                   "Letale", "Marino", "Ossessione", "Pacifizzata", "Primo colpo", "Sorpassare", "Trascendenza",
                   "Viaggiare", "Comitato"):
            if ha_keyword(cr, kw) or (kw == "Comitato" and cr.dati.get("comitato")):
                k = (cr.carta.nome, kw)
                self.scatti[k] = self.scatti.get(k, 0) + 1

    def voce(self, p, tipo, regola, giocatore=None, **dati):
        t = self.turno(p)
        self.regole[regola] = self.regole.get(regola, 0) + 1
        v = {"tipo": tipo, "regola": regola, "fase": p.fase, "giocatore": giocatore}
        v.update({k: d for k, d in dati.items() if d is not None})
        t["voci"].append(v)

    def osserva(self, p, ev):
        d = ev.dati
        if ev.tipo == "inizio_fase":
            t = self.turno(p)
            t["fasi"].append(d["fase"])
            if d["fase"] == "principale":
                from .azioni import azioni_legali
                g = p.giocatore_di_turno
                con_carte = any(c.tipo != "Terreno" for c in p.giocatori[g].mano)
                t["vuoto"] = con_carte and not any(a.tipo in ("gioca", "trappola", "incantesimo")
                                                   for a in azioni_legali(p, g))
            return
        if ev.tipo == "carta_pescata":
            self.mani[d["giocatore"]].add(d["carta"].nome)
        if ev.tipo in ("creatura_entrata", "attacco_dichiarato", "difensore_scelto"):
            self._scatti(d.get("creatura") or d.get("attaccante") or d.get("difensore"))
        self.turno(p)["vita"] = [x.vita for x in p.giocatori]
        if ev.tipo not in EVENTI:
            return
        tipo, regola = EVENTI[ev.tipo]
        if ev.tipo == "danno_inflitto":
            self.voce(p, tipo, regola, carta=nome(d.get("fonte")), bersaglio=nome(d.get("bersaglio")),
                      quantita=d.get("quantita"))
        elif ev.tipo == "vita_persa":
            self.voce(p, tipo, regola, giocatore=d.get("giocatore"), quantita=d.get("quantita"))
        elif ev.tipo == "attacco_dichiarato":
            self.voce(p, tipo, regola, giocatore=d.get("giocatore"), carta=nome(d.get("attaccante")),
                      lane=d.get("lane"))
        elif ev.tipo == "difensore_scelto":
            self.voce(p, tipo, regola, giocatore=d.get("giocatore"), carta=nome(d.get("difensore")),
                      contro=nome(d.get("attaccante")))
        elif ev.tipo == "creatura_al_cimitero":
            self.voce(p, tipo, regola, carta=nome(d.get("creatura")))
        elif ev.tipo in ("creatura_entrata",):
            self.voce(p, tipo, regola, giocatore=d.get("giocatore"), carta=nome(d.get("creatura")))
        elif ev.tipo == "voce_risolta":
            v = d.get("voce")
            self.voce(p, tipo, regola, giocatore=getattr(v, "g", None), carta=nome(getattr(v, "carta", None)),
                      eseguita=bool(d.get("eseguita")))
        else:
            self.voce(p, tipo, regola, carta=nome(d.get("terreno") or d.get("trappola") or d.get("struttura")))

    def azione(self, p, g, az, esito="ok"):
        """L'azione scelta da g (anche quando il motore la rifiuta: esito = il numero di regola che l'ha vietata)."""
        if az.tipo == "passa":
            return
        for prima in az.mana:                                          # 6.3: il mana fatto per pagarla
            self.azione(p, g, prima)
        if az.carta and az.tipo in ("gioca", "terreno", "trappola", "incantesimo", "esilio"):
            self.giocate[g].add(az.carta)
        self.voce(p, "gioca" if az.tipo in ("gioca", "terreno", "trappola", "incantesimo", "esilio") else az.tipo,
                  REGOLA.get(az.tipo, "6.2"), giocatore=g, carta=az.carta or (az.nome if az.uid is None else None),
                  lane=az.lane, abilita=az.nome if az.uid is not None else None, uid=az.uid,
                  bersagli=list(az.bersagli) or None, esito=None if esito == "ok" else esito)

    def hash(self):
        blob = json.dumps(self.turni, sort_keys=True, ensure_ascii=False, default=str)
        return hashlib.sha256(blob.encode()).hexdigest()

    def testo(self):
        righe = []
        for t in self.turni:
            righe.append(f"Turno {t['turno']} (giocatore {t['giocatore']}): fasi {', '.join(t['fasi'])}")
            for v in t["voci"]:
                resto = ", ".join(f"{k} {v[k]}" for k in ("carta", "abilita", "bersaglio", "contro", "lane",
                                                          "quantita", "esito") if k in v)
                righe.append(f"  [{v['fase']}] {v['tipo']}"
                             f"{' g' + str(v['giocatore']) if v.get('giocatore') is not None else ''}"
                             f"{': ' + resto if resto else ''} (regola {v['regola']})")
        return "\n".join(righe)
