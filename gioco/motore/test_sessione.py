"""La sessione: una partita vera, con persone o IA, che si ferma a ogni scelta e riprende dalla risposta."""
import json
import random

import pytest
from sessione import MAZZI_PRONTI, Sessione, catalogo, valida

MAZZI = [m["id"] for m in MAZZI_PRONTI]


def risposta_a_caso(d, rng):
    t = d["tipo"]
    if t == "azione":
        k = [a["i"] for a in d["azioni"]]
        return {"azione": rng.choice(k)} if k and rng.random() < 0.8 else {"passa": True}
    if t == "attacco":
        scelti = [[int(u), *rng.choice(v)] for u, v in d["attaccanti"].items() if rng.random() < 0.7 or u in map(str, d["obbligati"])]
        return {"attacchi": scelti}
    if t == "difesa":
        usati, out = set(), {}
        for a in d["attacchi"]:
            liberi = [x for x in a["difensori"] if x not in usati]
            if liberi and rng.random() < 0.6:
                out[str(a["attaccante"])] = rng.choice(liberi)
                usati.add(out[str(a["attaccante"])])
        return {"difese": out}
    if t == "risposta":
        k = [a["i"] for a in d["azioni"]]
        return {"azione": rng.choice(k)} if rng.random() < 0.5 else {"passa": True}
    if t == "scelta":
        return {"scelta": rng.randrange(len(d["opzioni"]))}
    if t == "scarta":
        return {"scarta": rng.sample(range(len(d["carte"])), d["quante"])}
    raise AssertionError(t)


def gioca(s, rng, massimo=3000):
    frames = 0
    for _ in range(massimo):
        r = s.avanza()
        json.dumps(r)                                                   # tutto serializzabile
        frames += len(r["passi"])
        if r["fine"]:
            return r, frames
        s.rispondi(r["domanda"]["n"], risposta_a_caso(r["domanda"], rng))
    raise AssertionError("la partita non finisce")


@pytest.mark.parametrize("seme", range(12))
def test_una_persona_contro_l_ia_fino_alla_fine(seme):
    rng = random.Random(seme)
    a, b = rng.choice(MAZZI), rng.choice(MAZZI)
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": a}, {"tipo": "ia", "mazzo": b, "livello": "facile"}], "seme": seme})
    r, frames = gioca(s, rng)
    assert r["fine"]["vincitore"] in (0, 1, None) and frames > 20


@pytest.mark.parametrize("seme", range(4))
def test_due_persone(seme):
    rng = random.Random(100 + seme)
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": MAZZI[seme]}, {"tipo": "umano", "mazzo": MAZZI[-1]}], "seme": seme})
    gioca(s, rng)


def test_la_risposta_riparte_senza_ripetere_i_passi():
    """La stessa partita con le stesse risposte dà gli stessi passi, ciascuno una volta sola."""
    def corri():
        rng = random.Random(3)
        s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": MAZZI[0]}, {"tipo": "ia", "mazzo": MAZZI[1], "livello": "facile"}], "seme": 9})
        numeri = []
        for _ in range(400):
            r = s.avanza()
            numeri += [p["n"] for p in r["passi"]]
            if r["fine"]:
                break
            s.rispondi(r["domanda"]["n"], risposta_a_caso(r["domanda"], rng))
        return numeri, json.dumps(s.vista(0))
    n1, v1 = corri()
    n2, v2 = corri()
    assert n1 == n2 == list(range(1, len(n1) + 1)) and v1 == v2


def test_la_vista_non_svela_le_carte_nascoste():
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": MAZZI[0]}, {"tipo": "umano", "mazzo": MAZZI[1]}], "seme": 2})
    s.avanza()
    v = s.vista(0)
    io, lui = v["giocatori"][0], v["giocatori"][1]
    assert len(io["mano"]) >= 5 and all(c["nome"] for c in io["mano"])
    assert "mano" not in lui and lui["carte_in_mano"] >= 5
    assert "mazzo_carte" not in io


def test_una_risposta_non_valida_non_rompe_la_partita():
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": MAZZI[0]}, {"tipo": "ia", "mazzo": MAZZI[1], "livello": "facile"}], "seme": 5})
    d = s.avanza()["domanda"]
    prima = json.dumps(s.vista(0))
    s.rispondi(d["n"], {"azione": 9999})
    r = s.avanza()
    assert r["errore"] and r["domanda"]["tipo"] == d["tipo"] and json.dumps(s.vista(0)) == prima
    s.rispondi(d["n"] + 77, {"passa": True})                              # risposta a una domanda vecchia: ignorata
    assert s.avanza()["domanda"]["tipo"] == d["tipo"]


def test_mazzi_e_catalogo():
    c = catalogo()
    nomi = {x["nome"] for x in c["carte"]}
    assert len(nomi) > 200 and {"Maiale", "Praterie"} <= nomi
    for m in MAZZI_PRONTI:
        assert valida(m["carte"], m["terreno"])["ok"], m
    assert not valida(["Maiale"] * 30, "Praterie")["ok"]
    json.dumps(c)


def test_arrendersi():
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": MAZZI[0]}, {"tipo": "ia", "mazzo": MAZZI[1], "livello": "facile"}], "seme": 5})
    s.avanza()
    s.arrendi(0)
    assert s.avanza()["fine"]["vincitore"] == 1
