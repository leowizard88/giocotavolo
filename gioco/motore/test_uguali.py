"""Il regolamento è il nucleo: simulatore e gioco usano lo stesso motore, le stesse carte e le stesse decisioni delle IA.
Qui si controlla che sia vero: stessi file, e la stessa partita mossa per mossa."""
import json
import os
import random
import shutil
import subprocess

import pytest
from sessione import MAZZI_PRONTI, Sessione

from paesaggio.carte import tutte  # noqa: F401
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.esegui import carte_predefinite
from paesaggio.esperimenti.partita import gioca_partita
from paesaggio.ia.rapida import IARapida

RADICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


@pytest.mark.skipif(shutil.which("node") is None, reason="serve node per leggere il pacchetto del gioco")
def test_il_gioco_contiene_gli_stessi_file_del_simulatore():
    fuori = subprocess.run(["node", "costruisci.mjs", "--stampa-motore"], cwd=os.path.join(RADICE, "gioco", "web"),
                           capture_output=True, text=True, check=True).stdout
    pacchetto = json.loads(fuori)
    miei = {}
    for cartella, _, file in os.walk(os.path.join(RADICE, "simulatore2", "paesaggio")):
        for f in file:
            if f.endswith((".py", ".json")):
                via = os.path.join(cartella, f)
                miei[os.path.relpath(via, RADICE).replace(os.sep, "/")] = open(via, encoding="utf-8").read()
    miei["carte-testi.json"] = open(os.path.join(RADICE, "carte-testi.json"), encoding="utf-8").read()
    for f in ("sessione.py", "ia_forte.py"):
        miei[f] = open(os.path.join(RADICE, "gioco", "motore", f), encoding="utf-8").read()
    assert set(pacchetto) == set(miei)
    assert [n for n in miei if pacchetto[n] != miei[n]] == []


def _riassunto(p):
    return [(g.vita, len(g.mano), len(g.mazzo), sorted(c.nome for c in g.cimitero), dict(g.mana),
             [(ln.terreno and ln.terreno.carta.nome, [c.carta.nome for c in ln.creature], [s.carta.nome for s in ln.strutture])
              for ln in g.lane]) for g in p.giocatori]


@pytest.mark.parametrize("seme", range(8))
def test_la_stessa_partita_nel_simulatore_e_nel_gioco(seme):
    """Due IA uguali con gli stessi mazzi e lo stesso seme: turni, vincitore, motivo e tavolo finale identici."""
    a, b = random.Random(seme).sample(MAZZI_PRONTI, 2)
    mazzi = ((a["carte"], a["terreno"]), (b["carte"], b["terreno"]))
    e = gioca_partita(FormatoPartita(), carte_predefinite(), mazzi, seme, ia=IARapida, registra=False)
    s = Sessione({"giocatori": [{"tipo": "ia", "mazzo": m["id"], "livello": "normale"} for m in (a, b)], "seme": seme})
    fine = s.avanza()["fine"]
    assert (fine["vincitore"], fine["turni"], fine["motivo"]) == (e.vincitore, e.turni, e.motivo)
    assert _riassunto(s.p) == _riassunto(e.partita)
