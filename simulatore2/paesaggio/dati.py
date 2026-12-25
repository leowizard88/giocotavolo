"""Caricamento delle carte da carte-testi.json (fonte dei dati)."""
import json
import os
import re
from dataclasses import dataclass, field
from functools import cached_property

ELEMENTI = ("Sangue", "Luce", "Meccanico", "Mente", "Botanico")
GENERICO = "Generico"

# Regola 7: keyword che una carta stampa come frase a sé ("Letale.", "Trascendenza, Doppio colpo.").
KEYWORD_STAMPABILI = frozenset({"Comitato 3", "Dolore", "Doppio colpo", "Drenaggio", "Furiosa", "Furtivo",
                                "Incorruttibile", "Indistruttibile", "Leggendaria", "Letale", "Marino", "Ossessione",
                                "Pacifizzata", "Primo colpo", "Salute", "Sorpassare", "Trascendenza",
                                "Viaggiare",
                                "Liminale", "Corrotta", "Rinforzo", "Stratega", "Resiliente", "Follia",
                                "Insonnia", "Benedetta", "Pesante", "Presagio", "Cieca", "Sopravvivenza", "Sinfonia", "Scudo"})
STATI_STAMPABILI = frozenset({"Furiosa", "Pacifizzata"})   # keyword che sono anche stati della creatura


@dataclass(frozen=True)
class CartaDef:
    nome: str
    tipo: str
    costo: dict = field(hash=False)
    attacco: int
    vita: int
    produzione: dict = field(hash=False)
    slot: int
    sottotipi: tuple
    difensiva: bool
    testo: str
    stato: str
    alias: tuple
    iniziale: bool = False       # regola 1.7: è una Radura, il Terreno da cui si comincia
    edizione: int = 0            # regola 1.14: il numero stampato in basso a destra; 0 se la carta non è ancora in un'edizione

    @cached_property
    def costo_totale(self):
        """Regola 3.4."""
        return sum(self.costo.values())

    @cached_property
    def identita(self):
        """Regola 3.9: elementi del costo; per un Terreno, elementi prodotti."""
        fonte = self.produzione if self.tipo == "Terreno" else self.costo
        return frozenset(k for k, v in fonte.items() if k in ELEMENTI and v > 0)

    @cached_property
    def keyword_stampate(self):
        """Regola 7: le keyword stampate sulla carta (frasi fatte solo di nomi di keyword)."""
        trovate = set()
        for frase in re.split(r"\.\s+|\.$", self.testo):
            parti = [x.strip() for x in frase.split(",")]
            if parti and all(x in KEYWORD_STAMPABILI for x in parti):
                trovate.update(parti)
        return frozenset(x.split()[0] if x == "Comitato 3" else x for x in trovate)

    @cached_property
    def ciclo(self):
        """Regola 6.19: X di "Ciclo X", 0 se la carta non ha Ciclo."""
        m = re.search(r"\bCiclo (\d+)\b", self.testo)
        return int(m.group(1)) if m else 0

    @cached_property
    def solo_keyword(self):
        """Un testo fatto solo di keyword: la carta gioca con le statistiche e con le regole della sezione 7."""
        if not self.testo.strip():
            return True
        frasi = [f for f in re.split(r"\.\s+|\.$", self.testo) if f.strip()]
        return bool(frasi) and all(all(x.strip() in KEYWORD_STAMPABILI for x in f.split(",")) for f in frasi)

    @cached_property
    def stati_stampati(self):
        return self.keyword_stampate & STATI_STAMPABILI

    @cached_property
    def terreno_marino(self):
        """Regola 7.20."""
        return self.tipo == "Terreno" and "Terreno Marino" in self.testo

    @cached_property
    def ospita_tutti(self):
        """Un Terreno che ospita creature di qualsiasi identità di mana (Viadotto qualunque)."""
        return self.tipo == "Terreno" and "qualsiasi identità di mana" in self.testo \
            and "creature Marine di qualsiasi identità" not in self.testo

    @cached_property
    def elemento_a_scelta(self):
        """Regola 4.3: un Terreno che a ogni fase Produzioni dà mana di un elemento scelto dal suo controllore."""
        return self.tipo == "Terreno" and "mana di un elemento a tua scelta" in self.testo

    @cached_property
    def tipi_prodotti(self):
        """I tipi di mana che un Terreno produce o potrebbe produrre."""
        return ELEMENTI if self.elemento_a_scelta else tuple(k for k, v in self.produzione.items() if v)

    @cached_property
    def terreno_anche_normale(self):
        return self.terreno_marino and "Marino e normale" in self.testo

    @cached_property
    def durata(self):
        """Regola 6.13: il numero di turni scritto sulla carta (Incantesimo)."""
        m = re.search(r"(?:per|Dura) (\d+) turni", self.testo) if self.tipo == "Incantesimo" else None
        return int(m.group(1)) if m else None

    @cached_property
    def senza_trappole(self):
        """Regola 6.14: un Terreno Aperto non può avere Magie trappola."""
        return self.tipo == "Terreno" and bool(re.match(r"Apert[oa]\b", self.testo))

    @cached_property
    def leggendaria(self):
        return "Leggendaria" in self.sottotipi or self.testo.startswith("Leggendaria")

    @cached_property
    def fuori_mazzo(self):
        """Regola 1.5."""
        return self.stato != "definitiva"


def percorso_carte_predefinito():
    qui = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(qui, "..", "..", "carte-testi.json")


def carica_carte(percorso):
    with open(percorso, encoding="utf-8") as f:
        grezze = json.load(f)["carte"]
    carte = {}
    for c in grezze:
        costo = dict(c.get("cost") or {})
        if c["kind"] == "Terreno":
            costo = {}  # Regola 4.2: i Terreni si giocano a costo 0, Ominopoli compreso.
        d = CartaDef(
            nome=c["name"], tipo=c["kind"], costo=costo,
            attacco=int(c.get("atk") or 0), vita=int(c.get("hp") or 0),
            produzione=dict(c.get("produzione") or {}), slot=int(c.get("slot_struttura") or 0),
            sottotipi=tuple((c.get("sottotipo") or "").split()), difensiva=bool(c.get("difensiva")),
            testo=c.get("testo") or "", stato=c.get("stato") or "definitiva",
            alias=tuple(c.get("alias") or ()), iniziale=bool(c.get("iniziale")),
            edizione=int(c.get("edizione") or 0),
        )
        carte[d.nome] = d
        for a in d.alias:
            carte[a] = d
    return carte
