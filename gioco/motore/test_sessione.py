"""La sessione: una partita vera, con persone o IA, che si ferma a ogni scelta e riprende dalla risposta."""
import json
import random

import pytest
from sessione import MAZZI_PRONTI, Sessione, catalogo, valida

MAZZI = [m["id"] for m in MAZZI_PRONTI]


def s_carte():
    from paesaggio.esperimenti.esegui import carte_predefinite
    return {c.nome: c for c in carte_predefinite().values()}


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


def nomi_in(x, noti):
    """I nomi di carte (tra quelli noti) che compaiono in un pacchetto."""
    if isinstance(x, dict):
        return set().union(*(nomi_in(v, noti) for v in x.values())) if x else set()
    if isinstance(x, (list, tuple)):
        return set().union(*(nomi_in(v, noti) for v in x)) if x else set()
    return {x} if isinstance(x, str) and x in noti else set()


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
        assert not valida(m["carte"], next(n for n in m["carte"] if s_carte()[n].tipo == "Terreno" and n != m["terreno"]))["ok"]
    assert not valida(["Maiale"] * 30, "Praterie")["ok"]
    json.dumps(c)


def test_arrendersi():
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": MAZZI[0]}, {"tipo": "ia", "mazzo": MAZZI[1], "livello": "facile"}], "seme": 5})
    s.avanza()
    s.arrendi(0)
    assert s.avanza()["fine"]["vincitore"] == 1


PUBBLICI = {"mossa", "risposta", "carta_scartata", "macinato", "carta_rivelata", "magia_giocata", "voce_annullata",
            "creatura_al_cimitero", "creatura_esiliata", "creatura_uscita", "struttura_caduta", "terreno_sostituito",
            "terreno_rimosso", "reliquia_distrutta", "trappola_rivelata", "trappola_distrutta", "oggetto_entrato"}


@pytest.mark.parametrize("seme", range(4))
def test_nessun_pacchetto_svela_le_carte_dell_altro(seme):
    """Ciò che arriva al giocatore g (passi, domanda, vista) non nomina mai una carta dell'altro ancora segreta."""
    rng = random.Random(seme)
    a, b = [("mente", "sangue"), ("sangue", "luce"), ("botanico", "mente"), ("omini", "meccanico")][seme]
    tr = [n for n, c in s_carte().items() if c.tipo == "Magia trappola" and not c.fuori_mazzo][:8]
    carte = {}
    for i, k in enumerate((a, b)):                          # nel mazzo di ciascuno anche quattro trappole tutte sue
        m = next(m for m in MAZZI_PRONTI if m["id"] == k)
        nomi = list(m["carte"])
        togli = [n for n in nomi if s_carte()[n].tipo not in ("Terreno", "Struttura")][:4]
        for n, t in zip(togli, tr[4 * i:4 * i + 4]):
            nomi[nomi.index(n)] = t
        carte[k] = nomi
    mazzi = [{"carte": carte[k], "terreno": next(m["terreno"] for m in MAZZI_PRONTI if m["id"] == k)} for k in (a, b)]
    carte = {k: set(v) for k, v in carte.items()}
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": x} for x in mazzi], "seme": 20 + seme})
    solo = {0: carte[b] - carte[a], 1: carte[a] - carte[b]}
    viste_prima, trappole = {0: set(), 1: set()}, 0
    for _ in range(2000):
        r = s.avanza()
        for g in (0, 1):
            pac = s.pacchetto(r, g)
            for passo in pac["passi"]:
                pubblici = nomi_in(passo["vista"], solo[g])
                viste_prima[g] |= pubblici
                nominate = nomi_in(passo["dati"], solo[g])
                if passo["tipo"] in PUBBLICI and passo["dati"].get("azione") != "trappola":
                    viste_prima[g] |= nominate
                assert nominate <= viste_prima[g], (passo["tipo"], passo["dati"])
                trappole += passo["dati"].get("azione") == "trappola" and passo["dati"]["g"] != g
            assert pac["domanda"] is None or pac["domanda"]["g"] == g
        if r["fine"]:
            break
        d = r["domanda"]
        trappola = [x["i"] for x in d.get("azioni", []) if x["tipo"] == "trappola"]
        s.rispondi(d["n"], {"azione": trappola[0]} if trappola else risposta_a_caso(d, rng))
    assert trappole


def test_la_domanda_porta_lo_stato_del_momento():
    """Una risposta si chiede con la carta dell'avversario già in pila, una difesa con gli attacchi già dichiarati."""
    trovate = 0
    for seme in range(8):
        rng = random.Random(seme)
        s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": "sangue"}, {"tipo": "umano", "mazzo": "sangue"}], "seme": seme})
        for _ in range(400):
            r = s.avanza()
            if r["fine"]:
                break
            d = r["domanda"]
            if d["tipo"] == "risposta" and d["pila"]:
                assert d["vista"]["pila"] == d["pila"]
                trovate += 1
            if r["passi"]:                              # la vista della domanda è quella dell'ultimo passo, o più nuova
                ultima = r["passi"][-1]["viste"][d["g"]]
                assert d["vista"]["turno"] == ultima["turno"]
            s.rispondi(d["n"], risposta_a_caso(d, rng))
    assert trovate


def test_fine_turno_non_salta_chi_deve_attaccare(monkeypatch):
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": "sangue"}, {"tipo": "umano", "mazzo": "sangue"}], "seme": 1})
    r = s.avanza()
    while r["domanda"]["tipo"] != "azione":
        s.rispondi(r["domanda"]["n"], {"passa": True})
        r = s.avanza()
    g = r["domanda"]["g"]
    c = s.p.metti_creatura(g, 0, s.carte["Maiale"])
    c.mal_evocazione = False
    c.keyword.add("Furiosa")
    s.p.metti_creatura(1 - g, 0, s.carte["Maiale"])
    s._istantanea()
    s.rispondi(r["domanda"]["n"], {"fine_turno": True})
    r = s.avanza()
    assert r["domanda"]["tipo"] == "attacco" and r["domanda"]["obbligati"] == [c.uid]


def test_una_mossa_dell_ia_vietata_non_blocca_la_partita(monkeypatch):
    """Se la prova su una copia accetta la mossa ma quella vera è vietata, l'IA ne sceglie un'altra."""
    import sessione
    from paesaggio.errori import AzioneIllegale
    vero = sessione.applica
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": MAZZI[0]}, {"tipo": "ia", "mazzo": MAZZI[1], "livello": "normale"}], "seme": 5})

    def rotto(p, az, **k):
        if p is s.p and k.get("g") == 1 and az.tipo == "terreno":
            raise AzioneIllegale("finta")
        return vero(p, az, **k)
    monkeypatch.setattr(sessione, "applica", rotto)
    rng = random.Random(1)
    for _ in range(60):
        r = s.avanza()
        if r["fine"]:
            break
        s.rispondi(r["domanda"]["n"], risposta_a_caso(r["domanda"], rng))
    assert s.p.turno > 2


def test_silenzio_fino_a_fine_turno():
    """Chi passa "fino a fine turno" non riceve altre domande di risposta in quel turno."""
    for seme in range(12):
        s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": "sangue"}, {"tipo": "umano", "mazzo": "sangue"}], "seme": seme})
        rng, zitto = random.Random(seme), None
        for _ in range(300):
            r = s.avanza()
            if r["fine"]:
                break
            d = r["domanda"]
            if d["tipo"] == "risposta":
                assert zitto != (d["g"], d["vista"]["turno"])
                zitto = (d["g"], d["vista"]["turno"])
                s.rispondi(d["n"], {"passa": True, "silenzio": True})
            else:
                s.rispondi(d["n"], risposta_a_caso(d, rng))


def test_l_azione_dice_se_si_paga_il_costo_alternativo():
    """Chi gioca deve vedere che la carta si paga in vegetali e non in mana."""
    from paesaggio.azioni import Azione
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": "botanico"}, {"tipo": "ia", "mazzo": "sangue"}], "seme": 1})
    a, b = s._descrivi_azioni(s.p, 0, [Azione("gioca", carta="Richiamo della natura", alternativo=True),
                                      Azione("gioca", carta="Richiamo della natura")])
    assert a["paga"] == {"vegetali": 4} and b["paga"] is None


def test_risponde_solo_chi_ha_ricevuto_la_domanda():
    """In rete l'altro giocatore non può rispondere al posto mio."""
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": "sangue"}, {"tipo": "umano", "mazzo": "luce"}], "seme": 3})
    d = s.avanza()["domanda"]
    assert s.rispondi(d["n"], {"passa": True}, 1 - d["g"]) is False
    assert s.domanda is not None
    assert s.rispondi(d["n"], {"passa": True}, d["g"]) is True
