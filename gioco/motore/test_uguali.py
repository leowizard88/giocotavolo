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


def _uguali(mazzi, seme):
    """La stessa partita fra due IA uguali, giocata dal simulatore e dal gioco: turni, vincitore, motivo e tavolo finale."""
    e = gioca_partita(FormatoPartita(), carte_predefinite(), tuple((m["carte"], m["terreno"]) for m in mazzi), seme, ia=IARapida, registra=False)
    s = Sessione({"giocatori": [{"tipo": "ia", "mazzo": m, "livello": "normale"} for m in mazzi], "seme": seme})
    fine = s.avanza()["fine"]
    assert (fine["vincitore"], fine["turni"], fine["motivo"]) == (e.vincitore, e.turni, e.motivo)
    assert _riassunto(s.p) == _riassunto(e.partita)


@pytest.mark.parametrize("seme", range(8))
def test_la_stessa_partita_nel_simulatore_e_nel_gioco(seme):
    """Due IA uguali con gli stessi mazzi e lo stesso seme."""
    _uguali([{"carte": m["carte"], "terreno": m["terreno"]} for m in random.Random(seme).sample(MAZZI_PRONTI, 2)], seme)


# Due mazzi trovati per caso: mentre un'IA fa mana per pagare una carta (6.3) si apre una finestra, e lì gioca proprio quella.
OMINI = (("Radura", 1), ("Cava di cristalloidi", 1), ("Monti dei miracoli", 1), ("Ominopoli", 1), ("Omino amore", 1),
         ("Omino blu", 2), ("Omino del bene", 2), ("Omino di cristallo", 2), ("Omino fantasma", 2), ("Omino nero", 2),
         ("Omino obeso", 1), ("Omino pazzo", 1), ("Re omino", 1), ("Affetto reciproco", 1), ("Duplicazione", 1),
         ("Grande tempio di Akranos", 1), ("Omino del bene", 1), ("Boschi di sempricerna", 1), ("Re omino", 1),
         ("Omino del bene", 1), ("Omino del male", 1), ("Omino fantasma", 1), ("Omino del male", 1),
         ("Soldato di pietra", 1), ("Omino pazzo", 1),
         ("Caverna", 1), ("Fiume di sangue", 1), ("Coppia di omini", 2), ("Omino blu", 2), ("Omino di cristallo", 2), ("Soldato di pietra", 2))
SANGUE = (("Radura", 1), ("Caveau sinistro", 1), ("Festa delle baccanti", 1), ("Fiume di sangue", 1),
          ("Lande di cemento", 1), ("Pianura lancinante", 1), ("Cannibale di pietra", 4), ("Duplodiota", 3),
          ("Fumatore incallito", 2), ("Ragno delle fogne", 3), ("Zombo", 2), ("Amuleto spinato", 4), ("Emorragia", 4),
          ("Sacrificio del sangue", 1), ("Valanga di sangue", 1),
          ("Campi di fango", 1), ("Fumatore incallito", 2), ("Ragno delle fogne", 1), ("Zombo", 2), ("Maiale", 4))


def test_una_carta_giocata_mentre_si_fa_il_mana_per_pagarla_non_ferma_la_partita():
    """Difetto trovato il 22 dicembre: l'IA provava a giocarla una seconda volta e la partita si fermava, nel simulatore e nel gioco."""
    _uguali([{"carte": [n for n, q in m for _ in range(q)], "terreno": "Radura"} for m in (OMINI, SANGUE)], 5510202001)
