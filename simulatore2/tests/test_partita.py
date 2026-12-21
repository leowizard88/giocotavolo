"""Task 17: azioni legali, partita completa e registro."""
import pytest

from aiuti import CARTE
from paesaggio.azioni import Azione, applica, azioni_legali
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.mazzi import mazzo_starter
from paesaggio.esperimenti.partita import EsitoPartita, gioca_partita
from paesaggio.invarianti import controlla_invarianti

ELEMENTI = ("Botanico", "Mente", "Sangue", "Luce", "Meccanico", "Omini")
FORMATO = FormatoPartita()


def mazzi_per(seme):
    a, b = ELEMENTI[seme % 6], ELEMENTI[(seme * 5 + 1) % 6]
    return (mazzo_starter(a), mazzo_starter(b))


def test_partita_finisce():
    for seme in range(100):
        esito = gioca_partita(FORMATO, CARTE, mazzi_per(seme), seme)
        assert isinstance(esito, EsitoPartita)
        assert esito.vincitore in (0, 1, None)
        assert esito.motivo
        assert 1 <= esito.turni <= FORMATO.max_turni + 1


def test_riproducibile():
    for seme in (3, 17, 42):
        a = gioca_partita(FORMATO, CARTE, mazzi_per(seme), seme)
        b = gioca_partita(FORMATO, CARTE, mazzi_per(seme), seme)
        assert a.hash_registro == b.hash_registro
        assert (a.vincitore, a.turni, a.motivo) == (b.vincitore, b.turni, b.motivo)


def test_semi_diversi_partite_diverse():
    hs = {gioca_partita(FORMATO, CARTE, mazzi_per(s), s).hash_registro for s in range(6)}
    assert len(hs) > 1


def test_invarianti_sempre_vere():
    violazioni = []
    for seme in range(100):
        gioca_partita(FORMATO, CARTE, mazzi_per(seme), seme, controlla=lambda p: violazioni.extend(
            f"seme {seme}: {v}" for v in controlla_invarianti(p)))
    assert violazioni == []


def test_registro_leggibile():
    esito = gioca_partita(FORMATO, CARTE, mazzi_per(5), 5)
    reg = esito.registro
    assert reg and all("turno" in t and "giocatore" in t for t in reg)
    fasi = {f for t in reg for f in t["fasi"]}
    assert {"pesca", "principale", "combattimento", "finale"} <= fasi
    voci = [v for t in reg for v in t["voci"]]
    assert any(v["tipo"] == "gioca" for v in voci)
    assert all("regola" in v and v["regola"] for v in voci)
    testo = esito.testo_registro()
    assert "Turno 1" in testo and "regola" in testo.lower()


def test_passa_sempre_presente():
    from paesaggio.esperimenti.partita import prepara
    p = prepara(FORMATO, CARTE, mazzi_per(1), 1)
    p.turno, p.fase = 1, "principale"
    assert Azione("passa") in azioni_legali(p, p.giocatore_di_turno)


def test_applica_illegale_non_modifica():
    from paesaggio.errori import AzioneIllegale
    from paesaggio.esperimenti.partita import prepara
    p = prepara(FORMATO, CARTE, mazzi_per(1), 1)
    p.turno, p.fase = 1, "principale"
    g = p.giocatore_di_turno
    prima = len(p.giocatori[g].mano)
    with pytest.raises(AzioneIllegale):
        applica(p, Azione("terreno", carta="Carta che non esiste", lane=0))
    assert len(p.giocatori[g].mano) == prima


def test_riproducibile_tra_processi_con_hash_diversi():
    import os
    import subprocess
    import sys
    codice = ("import sys; sys.path[:0]=['.','tests']\n"
              "from aiuti import CARTE\n"
              "from paesaggio.config import FormatoPartita\n"
              "from paesaggio.esperimenti.mazzi import mazzo_starter\n"
              "from paesaggio.esperimenti.partita import gioca_partita\n"
              "print(gioca_partita(FormatoPartita(), CARTE, (mazzo_starter('Mente'), mazzo_starter('Sangue')), 11)"
              ".hash_registro)\n")
    visti = set()
    for h in ("1", "2"):
        r = subprocess.run([sys.executable, "-c", codice], capture_output=True, text=True,
                           env={**os.environ, "PYTHONHASHSEED": h}, cwd=os.path.dirname(os.path.dirname(__file__)))
        assert r.returncode == 0, r.stderr
        visti.add(r.stdout.strip())
    assert len(visti) == 1


def test_le_partite_usano_attacchi_magie_e_abilita():
    tipi = set()
    for seme in range(12):
        for t in gioca_partita(FORMATO, CARTE, mazzi_per(seme), seme).registro:
            tipi |= {v["tipo"] for v in t["voci"]}
    assert {"attacco", "gioca", "attivata", "difesa", "danno", "morte", "copri"} <= tipi


def test_ogni_azione_legale_ha_una_regola_e_passa_e_unica():
    from paesaggio.esperimenti.partita import prepara
    from paesaggio.azioni import REGOLA
    p = prepara(FORMATO, CARTE, mazzi_per(2), 2)
    p.turno, p.fase = 1, "principale"
    legali = azioni_legali(p, p.giocatore_di_turno)
    assert sum(1 for a in legali if a.tipo == "passa") == 1
    assert all(a.tipo in REGOLA for a in legali)
    assert any(a.tipo == "terreno" for a in legali)
