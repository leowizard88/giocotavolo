"""Task 27: varianti di regola provate nella campagna 2, come parametri del formato. I valori predefiniti sono le
regole attuali."""
import dataclasses

import pytest
from aiuti import CARTE, partita_vuota as partita
from paesaggio.config import FormatoPartita
from paesaggio.errori import AzioneIllegale
from paesaggio.esperimenti.misure import misure_partita
from paesaggio.regole import combattimento as C
from paesaggio.regole.mana import produci
from paesaggio.regole.preparazione import prepara_partita

F = FormatoPartita(radura=False)          # le varianti del Terreno iniziale valgono con la regola di prima


def mazzo(terreno):
    altri = [t for t in ("Praterie", "Campo agricolo") if t != terreno]
    n = 40 - 1 - len(altri)
    m = [terreno, *altri]
    for c in ("Maiale", "Agricoltore solitario", "Bombospino", "Blob di liane", "Bolle d'erba", "Malumaca", "Omino pazzo", "Grande uomo verdura", "Mecenate erbivoro", "Duplodiota"):
        m += [c] * min(4, n - (len(m) - 1 - len(altri)))
    return m


def con(p, **kw):
    p.formato = dataclasses.replace(p.formato, **kw)
    return p


def test_tetto_al_mana_del_terreno_iniziale():
    ricco = mazzo("Grande tundra piangente")
    scelte = (("Grande tundra piangente", 0), ("Praterie", 0))
    prepara_partita(F, CARTE, (ricco, mazzo("Praterie")), scelte, 1)                    # regola attuale: si può
    f = dataclasses.replace(F, max_iniziale=2)
    with pytest.raises(AzioneIllegale, match="1.7"):
        prepara_partita(f, CARTE, (ricco, mazzo("Praterie")), scelte, 1)
    prepara_partita(f, CARTE, (ricco, mazzo("Praterie")), (("Praterie", 0), ("Praterie", 0)), 1)


@pytest.mark.parametrize("turno, atteso", [(1, 2), (2, 2), (3, 3), (5, 4), (9, 5)])
def test_rampa_limita_il_mana_prodotto(turno, atteso):
    """rampa=2: al primo turno proprio al massimo 2 mana, poi 1 in più a turno."""
    p = partita()
    g = (turno - 1) % 2
    p.primo, p.giocatore_di_turno, p.turno = 0, g, turno
    p.metti_terreno(g, 0, CARTE["Giardini superiori"])
    p.metti_terreno(g, 1, CARTE["Praterie"])
    produci(con(p, rampa=2), g)
    assert sum(p.giocatori[g].mana.values()) == atteso


def test_senza_rampa_produce_tutto():
    p = partita()
    p.turno = 1
    p.metti_terreno(0, 0, CARTE["Giardini superiori"])
    produci(p, 0)
    assert sum(p.giocatori[0].mana.values()) == 3


def test_chi_ha_attaccato_non_difende_nel_turno_avversario():
    def scena(**kw):
        p = con(partita(), **kw)
        for g in (0, 1):
            p.metti_terreno(g, 0, CARTE["Praterie"])
        a = p.metti_creatura(0, 0, CARTE["Blob di liane"])
        b = p.metti_creatura(1, 0, CARTE["Omino pazzo"])
        a.mal_evocazione = b.mal_evocazione = False
        p.turno, p.giocatore_di_turno, p.fase = 5, 0, "combattimento"
        C.svolgi_combattimento(p, [C.DichiarazioneAttacco(a.uid, 0, "giocatore")], {})
        p.turno, p.giocatore_di_turno = 6, 1
        d = C.DichiarazioneAttacco(b.uid, 0, "giocatore")
        subito = C.difensori_possibili(p, d)
        p.turno = 8
        return a, subito, C.difensori_possibili(p, d)
    a, subito, dopo = scena()
    assert subito == [a]
    a, subito, dopo = scena(attacco_stanca=True)
    assert subito == [] and dopo == [a]


def test_misure_di_tensione():
    class E:
        vincitore, primo, motivo = 0, 0, "1.10 vita"
        registro = [{"giocatore": i % 2, "vita": list(v), "terreni": 2, "voci": []}
                    for i, v in enumerate([(22, 22), (20, 22), (20, 18), (15, 18), (15, 10), (14, 0)])]
    m = misure_partita(E)
    assert m["cambi_testa"] == 3                                    # avanti 1, poi 0, poi 1, poi 0
    assert m["deciso"] == pytest.approx(4 / 6)                      # dal quinto turno chi vince è sempre avanti
