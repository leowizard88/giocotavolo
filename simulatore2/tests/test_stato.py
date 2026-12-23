from paesaggio.config import FormatoPartita
from paesaggio.dati import carica_carte, percorso_carte_predefinito
from paesaggio.invarianti import controlla_invarianti
from paesaggio.stato import Partita

CARTE = carica_carte(percorso_carte_predefinito())


def partita_vuota():
    return Partita.nuova(FormatoPartita(), CARTE, seme=1)


def test_copia_indipendente():
    p = partita_vuota()
    p.metti_terreno(0, 1, CARTE["Praterie"])
    c = p.copia()
    c.giocatori[0].vita = 5
    c.metti_creatura(0, 1, CARTE["Maiale"])
    assert p.giocatori[0].vita == 22
    assert p.giocatori[0].lane[1].creature == []
    assert len(c.giocatori[0].lane[1].creature) == 1


def test_uid_unici():
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Praterie"])
    a = p.metti_creatura(0, 0, CARTE["Maiale"])
    b = p.metti_creatura(0, 0, CARTE["Maiale"])
    assert a.uid != b.uid


def test_invariante_lane_senza_terreno():
    p = partita_vuota()
    p.giocatori[0].lane[2].creature.append(p.nuova_creatura(0, 2, CARTE["Maiale"]))
    assert any(v.startswith("4.5") for v in controlla_invarianti(p))


def test_invariante_slot():
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Campo agricolo"])  # 2 slot
    for _ in range(3):
        p.metti_struttura(0, 0, CARTE["Granaio"])
    assert any(v.startswith("4.6") for v in controlla_invarianti(p))


def test_invariante_capienza():
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Praterie"])
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    for _ in range(2):
        cr = p.metti_creatura(0, 0, CARTE["Maiale"])
        cr.coperta_da = s.uid
        s.coperte.append(cr.uid)
    assert any(v.startswith("4.11") for v in controlla_invarianti(p))


def test_invariante_coperta_stessa_lane():
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Praterie"])
    p.metti_terreno(0, 1, CARTE["Praterie"])
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    cr = p.metti_creatura(0, 1, CARTE["Maiale"])
    cr.coperta_da = s.uid
    s.coperte.append(cr.uid)
    assert any(v.startswith("4.20") for v in controlla_invarianti(p))


def test_invariante_capacita_vegetali():
    p = partita_vuota()
    p.giocatori[0].vegetali = 6  # capacità di base 5 e nessun contenitore
    assert any(v.startswith("3.10") for v in controlla_invarianti(p))
    p.metti_terreno(0, 0, CARTE["Praterie"])
    s = p.metti_struttura(0, 0, CARTE["Granaio"])
    s.capacita["vegetali"] = 10
    assert not any(v.startswith("3.10") for v in controlla_invarianti(p))


def test_invariante_capacita_ingranaggi():
    p = partita_vuota()
    p.giocatori[1].ingranaggi = 5
    assert not any(v.startswith("3.11") for v in controlla_invarianti(p))
    p.giocatori[1].ingranaggi = 6
    assert any(v.startswith("3.11") for v in controlla_invarianti(p))


def test_stato_coerente_senza_violazioni():
    p = partita_vuota()
    p.metti_terreno(0, 0, CARTE["Praterie"])
    p.metti_creatura(0, 0, CARTE["Maiale"])
    assert controlla_invarianti(p) == []
