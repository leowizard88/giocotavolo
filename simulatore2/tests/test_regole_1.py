import pytest

from aiuti import CARTE, mazzo_semplice, partita_vuota
from paesaggio.config import FormatoPartita
from paesaggio.errori import AzioneIllegale
from paesaggio.regole.preparazione import (applica_limite_mano, controlla_fine,
                                           correggi_mano_senza_terreni, deve_pescare, pesca,
                                           prepara_partita, valida_mazzo)

F = FormatoPartita()


def test_1_4_mazzo_30():
    valida_mazzo(mazzo_semplice(), CARTE, F)
    with pytest.raises(AzioneIllegale, match="1.4"):
        valida_mazzo(mazzo_semplice()[:29], CARTE, F)
    with pytest.raises(AzioneIllegale, match="1.4"):
        valida_mazzo(mazzo_semplice() + ["Maiale"], CARTE, F)


def test_1_4_copie():
    m = mazzo_semplice()
    m[-2:] = ["Campo agricolo", "Bolle d'erba"]  # due copie dello stesso Terreno
    with pytest.raises(AzioneIllegale, match="1.4"):
        valida_mazzo(m, CARTE, F)
    m = mazzo_semplice()
    m[-1] = "Maiale"  # cinque Maiale
    with pytest.raises(AzioneIllegale, match="1.4"):
        valida_mazzo(m, CARTE, F)


def test_1_4_leggendaria_una_copia():
    m = mazzo_semplice()
    m[-2:] = ["Akranos sovrano dei cieli"] * 2
    with pytest.raises(AzioneIllegale, match="1.4"):
        valida_mazzo(m, CARTE, F)


def test_1_5_token_fuori_mazzo():
    m = mazzo_semplice()
    m[-1] = "Zombie"
    with pytest.raises(AzioneIllegale, match="1.5"):
        valida_mazzo(m, CARTE, F)


def test_1_7_mano_iniziale():
    p = prepara_partita(F, CARTE, (mazzo_semplice(), mazzo_semplice()),
                        (("Radura botanica", 1), ("Radura botanica", 0)), seme=3, primo=0)
    assert len(p.giocatori[0].mano) == 5 and len(p.giocatori[1].mano) == 6
    assert len(p.giocatori[0].mazzo) == 24 and len(p.giocatori[1].mazzo) == 23
    assert p.giocatore_di_turno == 0


def test_1_7_lane_iniziale_a_scelta():
    p = prepara_partita(F, CARTE, (mazzo_semplice(), mazzo_semplice()),
                        (("Radura botanica", 2), ("Radura botanica", 0)), seme=3, primo=1)
    assert p.giocatori[0].lane[2].terreno.carta.nome == "Radura botanica"
    assert p.giocatori[1].lane[0].terreno.carta.nome == "Radura botanica"
    assert p.giocatore_di_turno == 1


def test_1_7_terreno_iniziale_deve_essere_nel_mazzo():
    with pytest.raises(AzioneIllegale, match="1.7"):
        prepara_partita(F, CARTE, (mazzo_semplice(), mazzo_semplice()),
                        (("Radura di luce", 0), ("Radura botanica", 0)), seme=3)


def test_1_7_primo_a_caso_e_riproducibile():
    primi = {prepara_partita(F, CARTE, (mazzo_semplice(), mazzo_semplice()),
                             (("Radura botanica", 1), ("Radura botanica", 1)), seme=s).giocatore_di_turno
             for s in range(20)}
    assert primi == {0, 1}
    a = prepara_partita(F, CARTE, (mazzo_semplice(), mazzo_semplice()), (("Radura botanica", 1), ("Radura botanica", 1)), seme=7)
    b = prepara_partita(F, CARTE, (mazzo_semplice(), mazzo_semplice()), (("Radura botanica", 1), ("Radura botanica", 1)), seme=7)
    assert [c.nome for c in a.giocatori[0].mano] == [c.nome for c in b.giocatori[0].mano]


def test_1_7_mano_senza_terreni():
    p = partita_vuota()
    g = p.giocatori[0]
    g.mano = [CARTE["Maiale"]] * 5
    g.mazzo = [CARTE["Malumaca"]] * 10 + [CARTE["Campo agricolo"]] + [CARTE["Bombospino"]] * 5
    correggi_mano_senza_terreni(p, 0)
    assert sum(c.tipo == "Terreno" for c in g.mano) == 1
    assert len(g.mano) == 5 and len(g.mazzo) == 16
    assert sum(c.nome == "Maiale" for c in g.mazzo) == 1


def test_1_7_nessun_altro_terreno():
    p = partita_vuota()
    g = p.giocatori[0]
    g.mano = [CARTE["Maiale"]] * 5
    g.mazzo = [CARTE["Malumaca"]] * 10
    correggi_mano_senza_terreni(p, 0)
    assert [c.nome for c in g.mano] == ["Maiale"] * 5


def test_1_8_primo_pesca():
    p = partita_vuota()
    p.primo = 0
    p.turno = 1
    assert deve_pescare(p, 0)
    p2 = partita_vuota(formato=FormatoPartita(primo_pesca=False))
    p2.primo = 0
    p2.turno = 1
    assert not deve_pescare(p2, 0)
    p2.turno = 2
    assert deve_pescare(p2, 0)


def test_1_9_limite_mano():
    p = partita_vuota()
    p.giocatori[0].mano = [CARTE["Maiale"]] * 8
    applica_limite_mano(p, 0, scegli=lambda mano, n: list(range(n)))
    assert len(p.giocatori[0].mano) == 6
    assert len(p.giocatori[0].cimitero) == 2


def test_1_10_vita_zero():
    p = partita_vuota()
    p.giocatori[1].vita = 0
    e = controlla_fine(p)
    assert e.vincitore == 0 and "1.10" in e.motivo


def test_1_11_mazzo_vuoto():
    p = partita_vuota()
    p.giocatori[0].mazzo = []
    assert controlla_fine(p) is None  # macinato a zero: non perde ancora
    pesca(p, 0)
    assert p.esito.vincitore == 1 and "1.11" in p.esito.motivo


def test_1_12_pareggio():
    p = partita_vuota()
    p.giocatori[0].vita = 0
    p.giocatori[1].vita = -2
    e = controlla_fine(p)
    assert e.vincitore is None and "1.12" in e.motivo
