"""Riscrivere il testo di una carta non deve cambiare come gioca. Il motore ricava dai testi keyword, Ciclo, durate, Terreni
Aperti e Marini, quali effetti sono un Innesco, e cerca alcune frasi esatte: qui tutto questo è congelato.

Se una carta cambia davvero effetto:   python3 tests/test_testi_e_motore.py --aggiorna   e si controlla la differenza."""
import ast
import json
import os
import re
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
if __name__ == "__main__":
    sys.path[:0] = [os.path.join(QUI, ".."), QUI]

import paesaggio.esperimenti.mazzi  # noqa: E402,F401   carica gli effetti di tutte le carte
from paesaggio.carte.registro import _EFFETTI, e_innesco  # noqa: E402
from paesaggio.dati import carica_carte, percorso_carte_predefinito  # noqa: E402

CONGELATI = os.path.join(QUI, "dati", "testi-e-motore.json")
PROPRIETA = ("keyword_stampate", "ciclo", "solo_keyword", "stati_stampati", "terreno_marino", "terreno_anche_normale",
             "ospita_tutti", "elemento_a_scelta", "durata", "senza_trappole", "leggendaria")
MANA_PAGATO = re.compile(r"[Pp]ag[^.:]*?(\d+) mana (Sangue|Luce|Meccanico|Mente|Botanico)")   # gioco/motore/sessione.py


def frasi_cercate():
    """Le frasi che il motore cerca dentro un testo: "..." in x.testo, lette dal codice."""
    trovate = set()
    for cartella, _, nomi in os.walk(os.path.join(QUI, "..", "paesaggio")):
        for n in sorted(x for x in nomi if x.endswith(".py")):
            with open(os.path.join(cartella, n), encoding="utf-8") as f:
                albero = ast.parse(f.read())
            for x in ast.walk(albero):
                if isinstance(x, ast.Compare) and isinstance(x.ops[0], (ast.In, ast.NotIn)) and isinstance(x.left, ast.Constant) \
                        and isinstance(x.comparators[0], ast.Attribute) and x.comparators[0].attr == "testo":
                    trovate.add(x.left.value)
    return sorted(trovate - {"Innesco —"})


def ricavati():
    """Per ogni carta, solo ciò che è diverso dal caso comune."""
    frasi, tutto = frasi_cercate(), {}
    for nome, c in carica_carte(percorso_carte_predefinito()).items():
        if nome != c.nome or c.edizione != 1:     # il file congelato fotografa la prima edizione
            continue
        d = {k: sorted(v) if isinstance(v, frozenset) else v for k in PROPRIETA if (v := getattr(c, k))}
        e = _EFFETTI.get(nome)
        if e is not None:
            d["inneschi"] = [m for m in ("entra", "muore", "lascia", *sorted(e.inneschi)) if e_innesco(c, m)]
        d["frasi"] = [f for f in frasi if f in c.testo]
        d["mana"] = [list(x) for x in MANA_PAGATO.findall(c.testo)]
        tutto[nome] = {k: v for k, v in d.items() if v}
    return tutto


def test_i_testi_dicono_al_motore_le_stesse_cose_di_prima():
    with open(CONGELATI, encoding="utf-8") as f:
        prima = json.load(f)
    ora = json.loads(json.dumps(ricavati()))
    assert {n: (prima.get(n), ora.get(n)) for n in {*prima, *ora} if prima.get(n) != ora.get(n)} == {}


def test_ogni_frase_cercata_dal_motore_sta_su_almeno_una_carta():
    testi = [c.testo for c in carica_carte(percorso_carte_predefinito()).values()]
    frasi = frasi_cercate()
    assert len(frasi) >= 14 and [f for f in frasi if not any(f in t for t in testi)] == []


if __name__ == "__main__" and "--aggiorna" in sys.argv:
    with open(CONGELATI, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(f"{json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in ricavati().items()) + "\n}\n")
