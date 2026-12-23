"""Task 20: misure per partita, matrice degli starter, formati, confronto A/B e statistiche delle carte."""
import dataclasses

import pytest

from aiuti import CARTE
from paesaggio.config import FormatoPartita
from paesaggio.esperimenti.ab import Variante, confronto_ab
from paesaggio.esperimenti.formato import adatta_mazzo, confronta_formati, formati_di_partenza
from paesaggio.carte.registro import verifica_mazzo
from paesaggio.esperimenti.mazzi import STARTER_DECKS, matrice_starter, mazzo_starter
from paesaggio.esperimenti.misure import aggrega, margine95, misure_partita, statistiche_carte
from paesaggio.esperimenti.partita import EsitoPartita
from paesaggio.ia.rapida import IARapida
from paesaggio.regole.preparazione import valida_mazzo


def turno(n, g, vita, terreni=1, vuoto=False, difese=0, carte=()):
    voci = [{"tipo": "difesa", "regola": "5.8", "fase": "combattimento", "giocatore": 1 - g}] * difese
    voci += [{"tipo": "gioca", "regola": "6.2", "fase": "principale", "giocatore": g, "carta": c} for c in carte]
    return {"turno": n, "giocatore": g, "fasi": ["pesca", "principale"], "voci": voci, "vita": list(vita),
            "terreni": terreni, "vuoto": vuoto}


def partita_nota():
    """10 turni, inizia il giocatore 0; a metà partita (dopo il turno 6) il giocatore 0 è sotto di 8 e poi vince."""
    reg = []
    vite = [(22, 22), (22, 22), (22, 21), (20, 21), (18, 21), (15, 21), (12, 20), (12, 15), (12, 10), (11, 4), (11, 0)]
    for i in range(10):
        g = i % 2
        reg.append(turno(i + 1, g, vite[i + 1], terreni=1 if i in (6, 7) else 3, vuoto=i in (2, 3), difese=1 if i % 3 == 0 else 0))
    return EsitoPartita(vincitore=0, motivo="1.10: il giocatore 1 è a 0 vita", turni=10, registro=reg, primo=0)


def test_misure_su_partita_nota():
    m = misure_partita(partita_nota())
    assert m["durata"] == (5, 5)
    assert m["primo_vince"] is True
    assert m["turni_a_vuoto"] == (2, 10)                # 2 turni a vuoto su 10
    assert m["rovinata_dal_mana"] == (True, True)       # al quarto turno di ciascuno: terreni 1 (turni 7 e 8)
    assert m["rimonta"] is True                         # il giocatore 0, sotto di almeno 8 a metà partita, ha vinto
    assert m["interazione"] == 4                        # turni 1, 4, 7, 10 con almeno una difesa
    assert m["fine"] == "vita"


def test_misure_senza_rimonta_ne_mana_rovinato():
    e = partita_nota()
    for t in e.registro:
        t["terreni"] = 4
        t["vita"] = [22, 22]
    e.vincitore = 1
    m = misure_partita(e)
    assert m["rovinata_dal_mana"] == (False, False)
    assert m["rimonta"] is None                         # nessuno era sotto di 8: la partita non conta per le rimonte
    assert m["primo_vince"] is False


def test_fine_partita_per_causa():
    base = partita_nota()
    for motivo, atteso in (("1.11: il giocatore 0 deve pescare con il mazzo vuoto", "mazzo"),
                           ("1.2: Angelus Novus, la vita di chi lo controlla", "testo"),
                           ("limite di 200 turni", "turni"), ("ciclo infinito: x", "ciclo"),
                           ("1.12: entrambi a 0 vita nello stesso momento", "pareggio")):
        base.motivo = motivo
        assert misure_partita(base)["fine"] == atteso


def test_margine_errore():
    assert 3.0 < margine95(500, 1000) < 3.2


def test_aggrega_mediane_e_percentuali():
    a = aggrega([misure_partita(partita_nota()) for _ in range(4)])
    assert a["durata_mediana"] == 5
    assert a["primo_vince_pct"] == 100.0
    assert a["turni_a_vuoto_pct"] == 20.0
    assert a["rimonte_pct"] == 100.0
    assert a["interazione_media"] == 4
    assert a["fine"]["vita"] == 100.0


def test_matrice_starter_piccola():
    r = matrice_starter(FormatoPartita(), IARapida, partite_per_coppia=2, semi=range(100, 102), processi=1,
                        elementi=("Mente", "Sangue"))
    assert set(r.coppie) == {("Mente", "Mente"), ("Mente", "Sangue"), ("Sangue", "Sangue")}
    for c in r.coppie.values():
        assert c.partite == 2 and c.vittorie_a + c.vittorie_b + c.pareggi == 2
        assert 0 <= c.margine_a <= 100
    assert r.misure["partite"] == 6


def test_ab_stessi_semi():
    mazzo = mazzo_starter("Mente")
    avv = [mazzo_starter("Sangue")]
    uguale = Variante("A", mazzo=mazzo), Variante("B", mazzo=mazzo)
    r = confronto_ab(*uguale, avversari=avv, partite=4, ia=IARapida, semi=range(7, 11), processi=1)
    assert r.vittorie_a == r.vittorie_b and r.differenza == 0           # stessi semi, stesso mondo: identici
    forte = {n: (dataclasses.replace(c, attacco=9, vita=9) if c.tipo == "Creatura" else c) for n, c in CARTE.items()}
    r2 = confronto_ab(Variante("A", mazzo=mazzo), Variante("B", mazzo=mazzo, carte=forte), avversari=avv, partite=16,
                      ia=IARapida, semi=range(7, 23), processi=1)
    assert r2.partite == 16 and r2.margine >= 0 and r2.discordanti > 0     # il numero cambiato sposta gli esiti


def test_adatta_mazzo_a_40_carte_valido():
    nomi, terreno = mazzo_starter("Sangue")
    nuovi = adatta_mazzo(nomi, 40, CARTE)
    assert len(nuovi) == 40
    valida_mazzo(nuovi, CARTE, FormatoPartita(carte_mazzo=40))
    assert terreno in nuovi


def test_formati_di_partenza_sono_dieci():
    fs = formati_di_partenza()
    assert len(fs) == 10
    assert {(f.vita, f.carte_mazzo, f.mano) for f in fs} == {(22, 30, 5), (20, 40, 5), (25, 30, 6), (20, 30, 5), (22, 40, 6)}
    assert {f.primo_pesca for f in fs} == {True, False}


@pytest.mark.parametrize("nome", STARTER_DECKS)
def test_ogni_mazzo_pronto_arriva_a_50_carte_anche_se_ha_gia_tutte_le_copie(nome):
    """Difetto trovato il 22 dicembre: con molte carte già in 4 copie (1.4) il confronto fra formati si fermava."""
    nomi, terreno = mazzo_starter(nome)
    nuovi = adatta_mazzo(nomi, 50, CARTE)
    valida_mazzo(nuovi, CARTE, FormatoPartita(carte_mazzo=50))
    verifica_mazzo(nuovi, CARTE)
    assert nuovi[:40] == list(nomi) and nuovi.count(terreno) == 1
    colori = {e for n in nomi for e in CARTE[n].identita}
    assert all(CARTE[n].identita <= colori and CARTE[n].tipo != "Terreno" for n in nuovi[40:])


def test_confronta_formati_piccolo():
    fs = [FormatoPartita(), FormatoPartita(vita=20, carte_mazzo=40, mano=5)]
    r = confronta_formati(fs, IARapida, partite_per_coppia=1, semi=range(5, 6), processi=1,
                          elementi=("Mente", "Sangue"))
    assert len(r) == 2 and all(x.misure["partite"] == 3 for x in r.values())


def test_statistiche_carte_conta_mani_e_giocate():
    e1 = partita_nota()
    e1.dati_carte = {"mani": [["Maiale", "Mercato"], ["Maiale"]], "giocate": [["Maiale"], []], "scatti": {}}
    e2 = partita_nota()
    e2.dati_carte = {"mani": [["Maiale"], ["Mercato"]], "giocate": [[], ["Mercato"]], "scatti": {("Maiale", "Furtivo"): 3}}
    s = statistiche_carte([e1, e2])
    assert s["Maiale"].partite_in_mano == 3 and s["Maiale"].partite_giocata == 1
    assert s["Maiale"].scatti_per_keyword == {"Furtivo": 3}
    assert s["Mercato"].partite_in_mano == 2 and s["Mercato"].partite_giocata == 1


# ---- Task 21: diagnosi e rapporto ---------------------------------------------------------------------------

def _carta_finta(nome, att, vita, costo):
    base = CARTE["Maiale"]
    return dataclasses.replace(base, nome=nome, attacco=att, vita=vita, costo=costo, testo="", alias=())


def _mazzo_con(carta, copie=4, base="Mente"):
    nomi, terreno = mazzo_starter(base)
    sostituiti = 0
    for i, n in enumerate(nomi):
        if CARTE[n].tipo == "Creatura" and sostituiti < copie:
            nomi[i] = carta
            sostituiti += 1
    return nomi, terreno


def test_diagnosi_carta_rotta():
    from paesaggio.esperimenti.diagnosi import DatiDiagnosi, ab_carta, diagnosi
    carte = dict(CARTE)
    carte["Gigante finto"] = _carta_finta("Gigante finto", 10, 10, {"Generico": 1})
    mazzo = _mazzo_con("Gigante finto")
    ab = ab_carta("Gigante finto", mazzo, [mazzo_starter("Sangue")], carte, 160, IARapida, processi=1)
    seg = diagnosi(DatiDiagnosi(esiti=[], ab_carte={"Gigante finto": [ab]}))
    rotte = [s for s in seg if s.tipo == "rotta" and s.oggetto == "Gigante finto"]
    assert rotte and rotte[0].numeri["differenza"] >= 10


def test_diagnosi_carta_inefficace():
    from paesaggio.esperimenti.diagnosi import AbCarta, DatiDiagnosi, diagnosi
    ab = AbCarta(mazzo="Mente", perc_con=51.0, perc_neutra=50.0, differenza=1.0, margine=3.0, partite=1000)
    seg = diagnosi(DatiDiagnosi(esiti=[], ab_carte={"Carta pari": [ab]}))
    assert [s.tipo for s in seg if s.oggetto == "Carta pari"] == ["inefficace"]


def test_diagnosi_carta_inutile():
    from paesaggio.esperimenti.diagnosi import DatiDiagnosi, diagnosi
    carte = dict(CARTE)
    carte["Carta impossibile"] = _carta_finta("Carta impossibile", 1, 1, {"Generico": 50})
    mazzo = _mazzo_con("Carta impossibile", copie=4)
    from paesaggio.esperimenti.esegui import Compito, esegui
    compiti = [Compito(FormatoPartita(), (mazzo, mazzo_starter("Sangue")), s, IARapida, carte=carte) for s in range(8)]
    seg = diagnosi(DatiDiagnosi(esiti=esegui(compiti, 1), min_in_mano=5, carte=carte))
    inutili = [s for s in seg if s.tipo == "inutile" and s.oggetto == "Carta impossibile"]
    assert inutili and inutili[0].seme_esempio is not None


def test_diagnosi_conflitto(monkeypatch):
    from paesaggio.errori import ConflittoRegole
    from paesaggio.esperimenti.diagnosi import DatiDiagnosi, diagnosi
    from paesaggio.esperimenti.esegui import Compito, esegui
    import paesaggio.regole.turno as turno

    def rotto(p, g):
        raise ConflittoRegole(("3.1", "4.3"), "due regole impongono esiti incompatibili", seme=p.seme)
    monkeypatch.setattr(turno, "produci", rotto)
    esiti = esegui([Compito(FormatoPartita(), (mazzo_starter("Mente"), mazzo_starter("Sangue")), 9, IARapida)], 1)
    seg = [s for s in diagnosi(DatiDiagnosi(esiti=esiti)) if s.tipo == "contraddittoria"]
    assert seg and seg[0].regole == ("3.1", "4.3") and seg[0].seme_esempio == 9


def test_diagnosi_lenta():
    from paesaggio.esperimenti.diagnosi import DatiDiagnosi, diagnosi
    lenta = {"partite": 10, "durata_mediana": 20, "stallo_pct": 0.0}
    seg = diagnosi(DatiDiagnosi(esiti=[], configurazioni={"formato lungo": lenta}))
    assert any(s.tipo == "lenta" and s.oggetto == "formato lungo" for s in seg)


def test_rapporto_json_e_html(tmp_path):
    import json
    from paesaggio.esperimenti.diagnosi import Segnalazione
    from paesaggio.esperimenti.rapporto import scrivi_rapporto
    segn = [Segnalazione("inefficace", "Carta pari", {"differenza": 1.0}, 3, ()),
            Segnalazione("contraddittoria", "3.1 e 4.3", {}, 9, ("3.1", "4.3"))]
    scrivi_rapporto({"misure": {"partite": 2}}, segn, str(tmp_path))
    dati = json.loads((tmp_path / "rapporto.json").read_text(encoding="utf-8"))
    assert [s["tipo"] for s in dati["segnalazioni"]] == ["contraddittoria", "inefficace"]     # per gravità
    html = (tmp_path / "rapporto.html").read_text(encoding="utf-8")
    assert "Carta pari" in html and "3.1" in html and "seme 9" in html


def test_partita_singola_da_riga_di_comando(capsys):
    from paesaggio.__main__ import main
    assert main(["partita", "--seme", "3"]) == 0
    fuori = capsys.readouterr().out
    assert "Turno 1" in fuori and "regola" in fuori
    assert "Vincitore" in fuori or "Pareggio" in fuori


def test_variante_comitato_prima_prende_creature_avversarie():
    from aiuti import partita_vuota
    from paesaggio.carte.registro import effetti_di
    from paesaggio.carte.varianti_regole import comitato_prima
    import paesaggio.carte.tutte  # noqa: F401

    def scena():
        p = partita_vuota(seme=1)
        for g in (0, 1):
            p.metti_terreno(g, 0, CARTE["Città del risentimento"] if g == 0 else CARTE["Praterie"])
        for _ in range(3):
            p.metti_creatura(1, 0, CARTE["Omino di omini"])
        re = p.metti_creatura(0, 0, CARTE["Re omino"])
        return p, re
    p, re = scena()
    effetti_di("Re omino").entra(p, re)
    assert re.dati.get("comitato") is None                      # oggi: solo creature proprie, e non ce ne sono tre
    p, re = scena()
    with comitato_prima():
        effetti_di("Re omino").entra(p, re)
    assert len(re.dati.get("comitato", ())) == 3 and all(c.controllore == 0 for c in p.creature(0) if c is not re)
    p, re = scena()
    effetti_di("Re omino").entra(p, re)                         # fuori dal contesto torna com'era
    assert re.dati.get("comitato") is None


def test_registro_conta_il_comitato_tra_le_keyword():
    from aiuti import partita_vuota
    from paesaggio.registro_partita import Registro
    p = partita_vuota(seme=1)
    p.metti_terreno(0, 0, CARTE["Praterie"])
    re = p.metti_creatura(0, 0, CARTE["Re omino"])
    re.dati["comitato"] = [1, 2, 3]
    r = Registro()
    r._scatti(re)
    assert r.scatti.get(("Re omino", "Comitato")) == 1
