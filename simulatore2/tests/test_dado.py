"""Il tiro di un dado: chi guarda la partita lo vede, e alla partita non cambia niente."""
import random
import re
from pathlib import Path

import pytest

from aiuti import CARTE, partita_vuota
from paesaggio.carte import tutte  # noqa: F401
from paesaggio.dati import ELEMENTI
from paesaggio.eventi import Evento, emetti
from paesaggio.regole import campo
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.dado import tira_dado
from paesaggio.regole.pila import piazza_trappola
from test_seconda import Dado, cr, st, tavolo


def guarda(p):
    """Tutti gli eventi visti da chi osserva la partita."""
    visti = []
    p.osservatore = lambda pp, ev: visti.append(ev)
    return visti


def dadi(visti):
    return [(e.dati["numero"], e.dati["conta"], e.dati["per"]) for e in visti if e.tipo == "dado_tirato"]


def test_il_numero_e_quello_del_caso_e_chi_guarda_non_lo_cambia():
    p, q = partita_vuota(), partita_vuota()
    p.rng, q.rng = random.Random(5), random.Random(5)
    visti = guarda(p)
    usciti = [tira_dado(p, None) for _ in range(40)]
    assert usciti == [q.rng.randint(1, 6) for _ in range(40)] and set(usciti) == {1, 2, 3, 4, 5, 6}
    assert [n for n, _, _ in dadi(visti)] == usciti and p.rng.getstate() == q.rng.getstate()


def test_un_tiro_non_e_un_evento_del_turno_e_senza_osservatore_non_succede_niente():
    p = partita_vuota()
    prima = p.eventi_turno
    assert 1 <= tira_dado(p, None) <= 6
    guarda(p)
    tira_dado(p, None)
    assert p.eventi_turno == prima


@pytest.mark.parametrize("nome", ["Follia", "Cieca"])
def test_follia_e_cieca_tirano_un_dado_per_la_keyword(nome):
    """Regole 7.46 e 7.51: il dado è della creatura che attacca."""
    p = tavolo()
    p.rng = Dado(p.rng, 4)
    a = cr(p, 0, 0, "Maiale")
    a.keyword.add(nome)
    visti = guarda(p)
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})
    assert dadi(visti) == [(4, "parità", nome)]
    assert [e.dati["oggetto"] for e in visti if e.tipo == "dado_tirato"] == [a]


@pytest.mark.parametrize("nome,n,attesi", [
    ("Omino pazzo", 3, [(3, "parità", None)]), ("Omino pazzo", 4, [(4, "parità", None)]),
    ("Prototipo Biolib Mk Ultra: Insuccesso", 2, [(2, "parità", None)]),
    ("Prototipo Biolib Mk Ultra: Insuccesso", 5, [(5, "parità", None)] * 2)])
def test_le_creature_che_tirano_quando_attaccano(nome, n, attesi):
    p = tavolo()
    p.rng = Dado(p.rng, n)
    a = cr(p, 0, 0, nome)
    visti = guarda(p)
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})
    assert dadi(visti) == attesi


def test_le_mine_tolte_sono_quante_ne_dice_il_dado():
    p = tavolo("Sito Test Mine Radnite")
    t = p.giocatori[0].lane[0].terreno
    t.counter["Mina"] = 6
    p.rng = Dado(p.rng, 4)
    a = cr(p, 0, 0, "Maiale")
    visti = guarda(p)
    p.fase = "combattimento"
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 0)], {})
    assert dadi(visti) == [(4, "numero", None)] and t.counter["Mina"] == 2
    assert [e.dati["oggetto"] for e in visti if e.tipo == "dado_tirato"] == [t]


def test_la_trappola_tira_da_scoperta():
    p = tavolo()
    p.rng = Dado(p.rng, 2)
    p.giocatori[0].mana = {e: 12 for e in ELEMENTI}
    t = piazza_trappola(p, 0, CARTE["Nanoparticella involontaria"], 0)
    visti = guarda(p)
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert dadi(visti) == [(2, "parità", None)] and not t.coperta
    tipi = [e.tipo for e in visti]
    assert tipi.index("trappola_rivelata") < tipi.index("dado_tirato")


@pytest.mark.parametrize("n,diventa", [(4, False), (5, True)])
def test_il_frassino_tira_solo_dopo_tre_turni(n, diventa):
    p = tavolo()
    p.rng = Dado(p.rng, n)
    s = st(p, 0, 0, "Frassino dell'impiccato")
    a = cr(p, 0, 0, "Maiale")
    campo.copri(p, 0, a, s, gratis=True)
    a.dati["turni_coperta"] = 2
    visti = guarda(p)
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert dadi(visti) == []
    a.dati["turni_coperta"] = 5
    emetti(p, Evento("inizio_turno", {"giocatore": 0}))
    assert dadi(visti) == [(n, "5 o 6", None)] and (a.carta.nome != "Maiale") is diventa


def test_ogni_dado_passa_di_qui():
    """Un tiro scritto altrove non si vedrebbe nel gioco."""
    radice = Path(__file__).resolve().parents[1] / "paesaggio"
    altrove = [f.name for f in radice.rglob("*.py")
               if "esperimenti" not in f.parts and re.search(r"randint\(1, *\d+\)", f.read_text(encoding="utf-8"))]
    assert altrove == ["dado.py"]
