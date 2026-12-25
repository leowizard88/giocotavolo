"""L'interfaccia sceglie un'azione restringendo i suoi campi uno alla volta (partita.js, `restringi`). Se due azioni diverse
hanno la stessa descrizione, una delle due è irraggiungibile per una persona: qui si prova con ogni carta e ogni abilità."""
import json
import os
import re
import sys

import pytest
from sessione import TEMI, Sessione

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "simulatore2", "tests"))
from test_abilita_raggiungibili import ABILITA, CARTE, _imprigiona, scena  # noqa: E402

from paesaggio.azioni import azioni_legali, sguardi_possibili  # noqa: E402
from paesaggio.regole.pila import annuncia  # noqa: E402
from paesaggio.stato import CartaInCampo  # noqa: E402

S = Sessione.__new__(Sessione)
S.carte = CARTE


def chiave_b(b):
    for k in ("uid", "giocatore", "pila"):
        if b.get(k) is not None:
            return f"{k}{b[k]}"
    return f"c{b['cimitero']}{b['nome']}"


def controlla(p, azioni):
    descritte = S._descrivi_azioni(p, 0, azioni)
    json.dumps(descritte)
    viste = {}
    for a, d in zip(azioni, descritte):
        chiave = json.dumps([d["uid"], d["carta"] if d["uid"] is None else None, d["tipo"], d["nome"], d["lane"],
                             [chiave_b(b) for b in d["bersagli"]], d["paga"], d["extra"], d.get("modo"), d.get("scelta")])
        assert chiave not in viste, f"uguali per chi gioca: {viste[chiave]} e {a}"
        viste[chiave] = a
        for x in (*(d["extra"] or ()), *d["bersagli"], *filter(None, (d.get("scelta"), d.get("modo")))):
            testo = x.get("nome") or x.get("testo") or ("x" if x.get("giocatore") is not None or x.get("pila") else "")
            assert testo and not re.search(r"[(){}\[\]]|None|True|uid", testo), (a, x)


@pytest.mark.parametrize("nome,abilita", ABILITA, ids=lambda x: x)
def test_le_abilita_si_distinguono(nome, abilita):
    for coperta in (False, True):
        p, o = scena(nome, coperta)
        if abilita == "libera":
            _imprigiona(p, o)
        controlla(p, [a for a in azioni_legali(p, 0) if a.uid == o.uid])


@pytest.mark.parametrize("nome", sorted(c.nome for c in CARTE.values() if not c.fuori_mazzo))
def test_le_carte_in_mano_si_distinguono(nome):
    p, _ = scena("Maiale", False)
    c = CARTE[nome]
    p.giocatori[0].mano = [c]
    if c.tipo == "Magia rapida":
        p.giocatore_di_turno = 1
        for altra in ("Maiale", "Emorragia"):
            p.giocatori[1].mano = [CARTE[altra]]
            annuncia(p, 1, CARTE[altra], lane=0 if altra == "Maiale" else None,
                     bersagli=[next(p.creature(0))] if altra == "Emorragia" else ())
            p.fase = "principale"
        controlla(p, azioni_legali(p, 0, risposta=True))
    else:
        controlla(p, [a for a in azioni_legali(p, 0) if a.carta == nome])


def test_3_13_i_modi_di_guardare_il_mazzo_si_distinguono():
    p, _ = scena("Maiale", False)
    controlla(p, sguardi_possibili(p, 0))


# ---- le scelte dentro gli effetti ------------------------------------------------------------------------------------

def _sorgenti():
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "simulatore2", "paesaggio")
    for cartella, _, file in os.walk(base):
        for f in file:
            if f.endswith(".py"):
                yield open(os.path.join(cartella, f), encoding="utf-8").read()


def test_ogni_scelta_ha_un_titolo_e_le_opzioni_scritte_nel_codice_hanno_un_testo():
    temi, opzioni = set(), []
    for t in _sorgenti():
        temi |= set(re.findall(r'scegli\([a-z]+, [a-z.]+, "([a-z_]+)"', t))
        temi |= set(re.findall(r'(?:tema=|colpisci, )"([a-z_]+)"', t))          # i temi passati a distribuisci
        opzioni += [(tema, eval(l)) for tema, l in re.findall(r'scegli\([a-z]+, [a-z.]+, "([a-z_]+)", (\[(?:"|1,)[^\]]*\])\)', t)]
    assert len(temi) > 30 and len(opzioni) >= 5
    assert sorted(temi - set(TEMI)) == []
    opzioni.append(("rovine", ["vita", "creatura", "struttura"]))
    assert [(t, o) for t, l in opzioni for o in l if o not in TEMI[t][1] and o not in CARTE] == []


def _domanda(tema, opzioni, p):
    return [S._opzione(p, tema, 0, o) for o in opzioni]


def test_6_15_una_trappola_avversaria_coperta_non_dice_che_cos_e_nemmeno_quando_la_si_sceglie():
    p, _ = scena("Maiale", False)
    mia, sua = (CartaInCampo(CARTE["Agorrare"], p.uid(), g, g, coperta=True) for g in (0, 1))
    p.giocatori[0].lane[0].trappole.append(mia)
    p.giocatori[1].lane[2].trappole.append(sua)
    for opzioni in ([(1, sua), (0, mia)], [sua, mia]):
        d = _domanda("trappola", opzioni, p)
        assert "Agorrare" not in json.dumps(d[0]) and d[0]["uid"] == sua.uid and d[0]["testo"] == "Trappola coperta"
        assert d[1]["testo"] == "Agorrare" and d[1]["uid"] == mia.uid


def test_una_scelta_fra_lane_si_fa_sulle_lane():
    p, _ = scena("Maiale", False)
    assert [(d["lane"], d["giocatore"]) for d in _domanda("terreno", [0, 2], p)] == [(0, 0), (2, 0)]
    t = p.giocatori[1].lane[1].terreno
    assert _domanda("terreno", [t], p)[0]["uid"] == t.uid


def test_microrivelazione_mostra_le_carte_prima_di_chiedere_il_modo():
    from paesaggio.azioni import applica
    p, _ = scena("Maiale", False)
    p.giocatori[0].mano = [CARTE["Microrivelazione"]]
    visto = []
    p.osservatore = lambda q, ev: visto.append(("carte", len(ev.dati["carte"]))) if ev.tipo == "mazzo_guardato" else None
    p.scegli = lambda q, g, tema, o: visto.append(tema) or o[0]
    applica(p, next(a for a in azioni_legali(p, 0) if a.carta == "Microrivelazione"), g=0)
    assert visto[:3] == [("carte", 4), "modo", "carta"]


def test_le_scelte_delle_carte_del_22_dicembre_si_leggono():
    p, _ = scena("Maiale", False)
    a, b = list(p.creature(1))[:2]
    d = _domanda("griglia_scegli", [[a, b], []], p)
    assert d[0]["uid_multipli"] == [a.uid, b.uid] and d[1]["testo"] == "Nessuna creatura"
    assert d[0]["carte"] == [a.carta.nome, b.carta.nome] and d[1]["carte"] == []         # l'interfaccia mostra i due gruppi
    assert _domanda("griglia_dividi", [None, a], p)[0]["testo"] == "Nessun'altra"
    assert _domanda("babbo_natale", [None, CARTE["Maiale"]], p)[0]["testo"] == "Non scartare"


def test_7_8_il_tavolo_dice_lo_stadio_della_fede_e_quali_lane_non_si_attaccano():
    from paesaggio.regole import keyword
    from sessione import _vista_giocatore

    def lane_viste(per):
        return _vista_giocatore(p, p.giocatori[0], per)["lane"]

    p, _ = scena("Maiale", False)
    i = next(cr.lane for cr in p.creature(0))
    altra = (i + 1) % 3
    assert lane_viste(0)[i]["fede"] is None
    keyword.dai_fede(p, 0, i)
    p.giocatori[0].lane[altra].protetta = p.turno + 1
    lane = lane_viste(1)
    assert lane[i]["fede"] == {"nome": "Agnostico", "stadio": 1} and lane[altra]["protetta"] and not lane[i]["protetta"]
    p.giocatori[0].lane[i].fede["stadio"] = 3
    p.turno += 2                                                                  # il turno protetto è passato
    lane = lane_viste(1)
    assert lane[i]["fede"] == {"nome": "Devoto", "stadio": 3} and not lane[altra]["protetta"]


def test_il_ritratto_di_ogni_mazzo_pronto_e_una_sua_carta():
    """Il menu mostra ogni mazzo pronto con il volto di una sua carta: rifatti i mazzi, il volto non deve restare indietro."""
    import re
    from pathlib import Path

    from paesaggio.esperimenti.mazzi import STARTER_DECKS
    testo = (Path(__file__).parents[1] / "web/src/gioco/mazzi.js").read_text(encoding="utf-8")
    volti = dict(re.findall(r"(\w+): '([^']+)'", re.search(r"const VOLTI = \{(.+?)\};", testo).group(1)))
    assert {k.lower() for k in STARTER_DECKS} == set(volti)
    for k, m in STARTER_DECKS.items():
        assert volti[k.lower()] in m["carte"], k
