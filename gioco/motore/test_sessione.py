"""La sessione: una partita vera, con persone o IA, che si ferma a ogni scelta e riprende dalla risposta."""
import json
import random

import pytest
from paesaggio.errori import AzioneIllegale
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
    if t == "ordina":
        return {"ordine": rng.sample(range(len(d["voci"])), len(d["voci"]))}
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
    fino_ad_azione(s)
    v = s.vista(0)
    io, lui = v["giocatori"][0], v["giocatori"][1]
    assert len(io["mano"]) >= 5 and all(c["nome"] for c in io["mano"])
    assert "mano" not in lui and lui["carte_in_mano"] >= 5
    assert "mazzo_carte" not in io


def test_la_vista_dice_di_chi_e_ogni_carta_anche_se_la_controlla_l_altro():
    """Serve all'interfaccia: la carta si mostra come la vuole chi la possiede, non chi la controlla in quel momento."""
    s = umani(4)
    fino_ad_azione(s)
    c = s.p.metti_creatura(0, 1, s.carte["Fante della resistenza"])
    c.proprietario = 1
    v = next(x for l in s.vista(0)["giocatori"][0]["lane"] for x in l["creature"] if x["uid"] == c.uid)
    assert (v["g"], v["di"]) == (0, 1)


def fino_ad_azione(s, lane=0):
    """Risponde alla scelta della Radura e a tutto il resto passando, fino alla prima domanda di azione."""
    r = s.avanza()
    while r["domanda"]["tipo"] != "azione":
        s.rispondi(r["domanda"]["n"], {"scelta": lane} if r["domanda"]["tipo"] == "scelta" else {"passa": True})
        r = s.avanza()
    return r


def umani(seme, a="sangue", b="luce"):
    return Sessione({"giocatori": [{"tipo": "umano", "mazzo": a}, {"tipo": "umano", "mazzo": b}], "seme": seme})


def test_1_7_ognuno_sceglie_in_segreto_la_lane_della_radura():
    s = umani(4)
    r = s.avanza()
    prima = r["domanda"]
    assert prima["tema"] == "radura" and [o["lane"] for o in prima["opzioni"]] == [0, 1, 2]
    assert prima["carta"] == s.mazzi[prima["g"]][1]
    s.rispondi(prima["n"], {"scelta": 2})
    r = s.avanza()
    seconda = r["domanda"]
    assert seconda["tema"] == "radura" and seconda["g"] == 1 - prima["g"]
    altro = s.pacchetto(r, seconda["g"])
    assert not any(ln["terreno"] for g in altro["vista"]["giocatori"] for ln in g["lane"])   # la prima resta segreta
    assert not any(p["tipo"] == "radure" for p in altro["passi"])
    s.rispondi(seconda["n"], {"scelta": 0})
    s.avanza()
    dove = {g: [i for i, ln in enumerate(s.p.giocatori[g].lane) if ln.terreno] for g in (0, 1)}
    assert dove == {prima["g"]: [2], seconda["g"]: [0]}


def test_1_7_contro_l_ia_sceglie_solo_la_persona_e_il_resto_e_come_nel_simulatore():
    from paesaggio.config import FormatoPartita
    from paesaggio.esperimenti.partita import prepara
    config = {"giocatori": [{"tipo": "umano", "mazzo": "mente"}, {"tipo": "ia", "mazzo": "sangue"}], "seme": 11}
    s = Sessione(config)
    d = s.avanza()["domanda"]
    vera = prepara(FormatoPartita(), s.carte, s.mazzi, 11)
    s.rispondi(d["n"], {"scelta": 1})
    passo = next(x for x in s.avanza()["passi"] if x["tipo"] == "radure")
    assert s.p.primo == vera.primo == d["vista"]["primo"]
    assert passo["dati"][0]["lane"] == [1, next(i for i, ln in enumerate(vera.giocatori[1].lane) if ln.terreno)]
    assert [x["nome"] for x in passo["viste"][0]["giocatori"][0]["mano"]] == [c.nome for c in vera.giocatori[0].mano]


def _secondaria(s, r, mana):
    g = r["domanda"]["g"]
    s.p.giocatori[g].mano = []
    s.p.giocatori[g].mana = dict(mana)
    s._istantanea()
    return g


def test_2_6_la_pesca_a_pagamento_si_annuncia_dalla_principale_e_si_fa_in_secondaria():
    s = umani(1)
    r = fino_ad_azione(s)
    g = _secondaria(s, r, {"Sangue": 3, "Generico": 1})
    s.domanda = None
    d = s.avanza()["domanda"]
    assert d["fase"] == "principale" and d["pesca_dopo"] and not [a for a in d["azioni"] if a["tipo"] == "pesca_pagata"]
    s.rispondi(d["n"], {"passa": True})
    d = s.avanza()["domanda"]
    assert d["fase"] == "secondaria"
    i = next(a["i"] for a in d["azioni"] if a["tipo"] == "pesca_pagata")
    s.rispondi(d["n"], {"azione": i})
    s.avanza()
    assert len(s.p.giocatori[g].mano) == 1 and not s.p.giocatori[g].mana


def test_2_6_con_meno_di_4_mana_non_si_annuncia():
    s = umani(1)
    _secondaria(s, fino_ad_azione(s), {"Sangue": 3})
    s.domanda = None
    assert not s.avanza()["domanda"]["pesca_dopo"]


def test_3_6_il_mana_avanzato_si_usa_per_rispondere_nel_turno_avversario():
    from paesaggio.regole.pila import annuncia
    s = umani(1)
    r = fino_ad_azione(s)
    g = r["domanda"]["g"]
    s.p.giocatori[g].mana = {"Sangue": 3}
    s.p.giocatori[g].mano = [s.carte["Emorragia"]]
    s.p.metti_creatura(1 - g, 0, s.carte["Maiale"])
    s._istantanea()
    s.rispondi(r["domanda"]["n"], {"fine_turno": True})
    for _ in range(12):
        r = s.avanza()
        d = r["domanda"]
        if d["g"] != g and d["tipo"] == "azione":
            break
        s.rispondi(d["n"], {"passa": True})
    assert s.vista(g)["giocatori"][g]["mana"] == {"Sangue": 3}                 # si vede ancora
    s.p.giocatori[1 - g].mano.append(s.carte["Maiale"])
    s.p.giocatori[1 - g].mana = {"Botanico": 1, "Generico": 1}
    annuncia(s.p, 1 - g, s.carte["Maiale"], lane=campo_libero(s, 1 - g))
    assert [a for a in azioni_legali_di(s, g) if a.carta == "Emorragia"]


def campo_libero(s, g):
    from paesaggio.regole import campo
    for i in range(3):
        if s.p.giocatori[g].lane[i].terreno is None:
            s.p.metti_terreno(g, i, s.carte["Cava di cristalli"])
    return campo.lane_legali(s.p, g, s.carte["Maiale"])[0]


def azioni_legali_di(s, g):
    from paesaggio.azioni import azioni_legali
    return azioni_legali(s.p, g, risposta=True)


def test_3_13_la_persona_puo_guardare_le_prime_carte_e_le_vede_solo_lei():
    s = umani(1)
    r = fino_ad_azione(s)
    g = r["domanda"]["g"]
    s.p.giocatori[g].conoscenza = 2
    s._istantanea()
    s.domanda = None
    d = s.avanza()["domanda"]
    a = [x for x in d["azioni"] if x["tipo"] == "conoscenza"]
    assert [x["scelta"]["testo"] for x in a] == ["1 carta per 1 vita", "2 carte per 2 vite"]
    vere = [c.nome for c in reversed(s.p.giocatori[g].mazzo[-2:])]
    s.rispondi(d["n"], {"azione": a[1]["i"]})
    r = s.avanza()
    miei = [p for p in s.pacchetto(r, g)["passi"] if p["tipo"] == "mazzo_guardato"]
    suoi = [p for p in s.pacchetto(r, 1 - g)["passi"] if p["tipo"] == "mazzo_guardato"]
    assert miei[0]["dati"]["carte"] == vere and "carte" not in suoi[0]["dati"]
    assert not [x for x in r["domanda"]["azioni"] if x["tipo"] == "conoscenza"]


def test_4_4_la_persona_puo_sostituire_un_terreno_con_creature_e_strutture_sopra():
    s = umani(1)
    r = fino_ad_azione(s)
    g = r["domanda"]["g"]
    s.p.giocatori[g].mano = [s.carte["Cava di cristalli"]]
    s.p.giocatori[g].terreno_giocato = False
    cr = s.p.metti_creatura(g, 0, s.carte["Maiale"])
    st = s.p.metti_struttura(g, 0, s.carte["Granaio"])
    s._istantanea()
    s.domanda = None
    d = s.avanza()["domanda"]
    a = next(x for x in d["azioni"] if x["tipo"] == "terreno" and x["lane"] == 0)
    s.rispondi(d["n"], {"azione": a["i"]})
    r = s.avanza()
    ln = s.vista(g)["giocatori"][g]["lane"][0]
    assert ln["terreno"]["nome"] == "Cava di cristalli"
    assert [c["uid"] for c in ln["creature"]] == [cr.uid] and [x["uid"] for x in ln["strutture"]] == [st.uid]
    assert "terreno_sostituito" in [p["tipo"] for p in r["passi"]]


def test_7_21_ossessione_dimezza_i_valori_stampati_piu_i_cambi_permanenti():
    from paesaggio.regole import keyword
    s = umani(1)
    fino_ad_azione(s)
    cr = s.p.metti_creatura(0, 0, s.carte["Maiale"])
    cr.keyword.add("Ossessione")
    cr.attacco_perm, cr.attacco_temp = 4, 5
    keyword.sacrifica(s.p, cr)
    tornata = next(c for ln in s.vista(0)["giocatori"][0]["lane"] for c in ln["creature"])
    assert (tornata["attacco"], tornata["vita_massima"]) == ((s.carte["Maiale"].attacco + 4) // 2, 1)


def test_6_6_dopo_un_gesto_che_non_va_nella_pila_si_puo_ancora_rispondere():
    """Guardare il mazzo (3.13) o fare mana dentro una finestra non è passare."""
    from paesaggio.regole.pila import annuncia, finestra_risposte
    s = umani(1)
    r = fino_ad_azione(s)
    g = r["domanda"]["g"]
    s.p.giocatori[1 - g].conoscenza = 1
    s.p.giocatori[1 - g].mana = {"Sangue": 3}
    s.p.giocatori[1 - g].mano = [s.carte["Emorragia"]]
    s.p.metti_creatura(g, 0, s.carte["Maiale"])
    s.p.giocatori[g].mano, s.p.giocatori[g].mana = [s.carte["Cubo d'erba"]], {"Botanico": 9}
    s._istantanea()
    s.domanda = None
    d = s.avanza()["domanda"]
    s.rispondi(d["n"], {"azione": next(a["i"] for a in d["azioni"] if a["carta"] == "Cubo d'erba")})
    d = s.avanza()["domanda"]
    assert d["tipo"] == "risposta" and {a["tipo"] for a in d["azioni"]} == {"gioca", "conoscenza"}
    s.rispondi(d["n"], {"azione": next(a["i"] for a in d["azioni"] if a["tipo"] == "conoscenza")})
    d = s.avanza()["domanda"]
    assert d["tipo"] == "risposta" and d["g"] == 1 - g and {a["tipo"] for a in d["azioni"]} == {"gioca"}


def test_una_risposta_non_valida_non_rompe_la_partita():
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": MAZZI[0]}, {"tipo": "ia", "mazzo": MAZZI[1], "livello": "facile"}], "seme": 5})
    d = fino_ad_azione(s)["domanda"]
    prima = json.dumps(s.vista(0))
    s.rispondi(d["n"], {"azione": 9999})
    r = s.avanza()
    assert r["errore"] and r["domanda"]["tipo"] == d["tipo"] and json.dumps(s.vista(0)) == prima
    s.rispondi(d["n"] + 77, {"passa": True})                              # risposta a una domanda vecchia: ignorata
    assert s.avanza()["domanda"]["tipo"] == d["tipo"]


def test_con_un_mazzo_non_valido_la_partita_non_comincia():
    """1.4: prima la domanda della Radura tornava all'infinito, perché il controllo arrivava solo dopo la risposta."""
    m = MAZZI_PRONTI[0]
    doppio = [*m["carte"][:-1], next(n for n in m["carte"] if s_carte()[n].tipo == "Terreno" and n != m["terreno"])]
    for tipi in (("umano", "ia"), ("ia", "umano")):
        with pytest.raises(AzioneIllegale, match="1.4: 2 copie"):
            Sessione({"giocatori": [{"tipo": tipi[0], "mazzo": {"carte": doppio, "terreno": m["terreno"]}},
                                    {"tipo": tipi[1], "mazzo": MAZZI[1]}], "seme": 5})


def test_mazzi_e_catalogo():
    c = catalogo()
    nomi = {x["nome"] for x in c["carte"]}
    assert len(nomi) > 200 and {"Maiale", "Praterie"} <= nomi
    for m in MAZZI_PRONTI:
        assert valida(m["carte"], m["terreno"])["ok"], m
        assert not valida(m["carte"], next(n for n in m["carte"] if s_carte()[n].tipo == "Terreno" and n != m["terreno"]))["ok"]
    assert not valida(["Maiale"] * 30, "Praterie")["ok"]
    assert all(x["edizione"] == s_carte()[x["nome"]].edizione for x in c["carte"])      # regola 1.14
    json.dumps(c)


def test_arrendersi():
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": MAZZI[0]}, {"tipo": "ia", "mazzo": MAZZI[1], "livello": "facile"}], "seme": 5})
    s.avanza()
    s.arrendi(0)
    assert s.avanza()["fine"]["vincitore"] == 1


PUBBLICI = {"mossa", "risposta", "carta_scartata", "macinato", "carta_rivelata", "magia_giocata", "voce_annullata",
            "creatura_al_cimitero", "creatura_esiliata", "creatura_in_mano", "creatura_nel_mazzo", "creatura_uscita", "struttura_caduta", "terreno_sostituito",
            "terreno_rimosso", "reliquia_distrutta", "trappola_rivelata", "trappola_distrutta", "oggetto_entrato"}


@pytest.mark.parametrize("seme", range(4))
def test_nessun_pacchetto_svela_le_carte_dell_altro(seme):
    """Ciò che arriva al giocatore g (passi, domanda, vista) non nomina mai una carta dell'altro ancora segreta."""
    rng = random.Random(seme)
    a, b = [("mente", "sangue"), ("sangue", "luce"), ("botanico", "mente"), ("omini", "meccanico")][seme]
    C, pronti = s_carte(), {m["id"]: list(m["carte"]) for m in MAZZI_PRONTI}
    carte, usate = {}, set(pronti[a]) | set(pronti[b])
    for k in (a, b):                                        # nel mazzo di ciascuno anche otto trappole tutte sue, che può pagare
        nomi, produce = pronti[k], {e for n in pronti[k] for e in C[n].produzione}
        sue = [n for n, c in C.items() if c.tipo == "Magia trappola" and not c.fuori_mazzo and n not in usate
               and {e for e in c.costo if e != "Generico"} <= produce][:4]
        usate |= set(sue)
        togli = [n for n in nomi if C[n].tipo not in ("Terreno", "Struttura")][:8]
        for i, n in enumerate(togli[:4 * len(sue)]):
            nomi[nomi.index(n)] = sue[i % len(sue)]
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
    r = fino_ad_azione(s)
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


def pubblico(v):
    """Ciò che i due giocatori devono vedere uguale: turno, fase, vita, cimiteri, e tutto il campo (4.21: tranne chi è coperto)."""
    return [v["turno"], v["fase"], v["di_turno"]] + [
        [x["vita"], x["cimitero"], x["conoscenza"], x["carte_in_mano"], x["mazzo"], [
            [ln["terreno"] and ln["terreno"]["nome"], sorted(t["uid"] for t in ln["trappole"]), sorted(i["uid"] for i in ln["incantesimi"]),
             sorted((s["uid"], s["colpi"]) for s in ln["strutture"]), sorted((c["uid"], sorted(c["stati"] or [])) for c in ln["creature"] if c["coperta_da"] is None)]
            for ln in x["lane"]]] for x in v["giocatori"]]


@pytest.mark.parametrize("seme", range(12))
def test_a_ogni_domanda_chi_guarda_vede_lo_stesso_tavolo_di_chi_risponde(seme):
    """Una trappola scattata è al cimitero (6.16) per tutti e due: chi non ha la domanda non la rivede in campo."""
    rng = random.Random(seme)
    s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": "mente"}, {"tipo": "umano", "mazzo": rng.choice(MAZZI)}], "seme": seme})
    scattate, viste = set(), 0
    for _ in range(3000):
        r = s.avanza()
        scattate |= {x["dati"][0]["trappola"]["uid"] for x in r["passi"] if x["tipo"] == "trappola_rivelata"}
        for g in (0, 1):
            v = s.pacchetto(r, g)["vista"]
            assert not scattate & {t["uid"] for x in v["giocatori"] for ln in x["lane"] for t in ln["trappole"]}
        if r["fine"]:
            break
        d = r["domanda"]
        if s.p.turno:                                                   # nella preparazione le prime lane sono segrete
            assert pubblico(s.pacchetto(r, 1 - d["g"])["vista"]) == pubblico(d["vista"]), d["tipo"]
            viste += 1
        s.rispondi(d["n"], risposta_a_caso(d, rng))
    assert viste > 20


def test_un_dado_lo_vedono_tutti_e_due_con_lo_stesso_numero():
    """Il numero che il gioco fa rotolare è quello del motore, e quale carta in campo ha tirato non è un segreto."""
    visti = 0
    for seme in (0, 2):
        rng = random.Random(seme)
        s = Sessione({"giocatori": [{"tipo": "umano", "mazzo": "omini"}, {"tipo": "umano", "mazzo": "omini"}], "seme": seme})
        for _ in range(3000):
            r = s.avanza()
            miei, suoi = ([x["dati"] for x in s.pacchetto(r, g)["passi"] if x["tipo"] == "dado_tirato"] for g in (0, 1))
            assert miei == suoi
            for d in miei:
                visti += 1
                assert 1 <= d["numero"] <= 6 and d["conta"] == "parità" and d["per"] is None and d["oggetto"]["carta"]
            if r["fine"]:
                break
            s.rispondi(r["domanda"]["n"], risposta_a_caso(r["domanda"], rng))
    assert visti
