"""I testi delle carte e il glossario dicono quello che dice il regolamento v2 ("Testi delle carte da aggiornare")."""
import json
import os

import pytest
from aiuti import CARTE, partita_vuota
from paesaggio.carte import tutte  # noqa: F401
from paesaggio.errori import AzioneIllegale
from paesaggio.regole import abilita, campo
from paesaggio.regole.combattimento import DichiarazioneAttacco, svolgi_combattimento
from paesaggio.regole.pila import risolvi_cima

QUI = os.path.dirname(os.path.abspath(__file__))
DATI = json.load(open(os.path.join(QUI, "..", "..", "carte-testi.json"), encoding="utf-8"))

ATTESI = [
    ("Obliterare", "Rapida — Annulla una creatura"), ("Necronegoziare", "Rapida — Annulla una Magia"),
    ("Manipolazione", "Rapida — Annulla una Magia"), ("Becchino Benson", "dal tuo cimitero un'altra creatura con costo totale 3 o inferiore"),
    ("Miracolo", "con costo totale 3 o inferiore"), ("Banca di mana", "Alla fine del turno avversario, conserva"),
    ("Banca della memoria", "Alla fine del turno avversario, conserva"),
    ("Omino obeso", "Alla fine del turno avversario, se questa creatura è scoperta"),
    ("Giocattolo eterno", "• 3: crea un token Miracolo."),
    ("Giocattolo eterno", "la lane di un Terreno bersaglio che controlli non può essere attaccata nel prossimo turno avversario"),
    ("Landa Laida", "Le Strutture in questa lane cadono con 1 colpo in meno, minimo 1."),
]


@pytest.mark.parametrize("nome, frase", ATTESI)
def test_testo_aggiornato(nome, frase):
    assert frase in CARTE[nome].testo


def test_re_omino_nomina_comitato_senza_spiegarlo():
    """Comitato è una keyword (7.2): la carta la nomina, la spiegazione sta nel regolamento e nel riquadro delle parole chiave."""
    c = CARTE["Re omino"]
    assert c.testo == ("Comitato 3. Può essere giocato solo se non controlli Omino del male. "
                       "Continuo — Ogni Omino del male che controlli va al cimitero.")
    assert c.keyword_stampate == {"Comitato"}


# 6.11: una Magia oggetto va al cimitero dopo l'effetto. Restano in campo solo quelle che lo dicono nel proprio testo.
RESTANO_IN_CAMPO = {"Cubo convertitore verde"}


def test_6_11_nessuna_magia_oggetto_resta_nel_reliquiario():
    oggetti = {n for n, c in CARTE.items() if c.nome == n and c.tipo == "Magia oggetto" and not c.fuori_mazzo}
    assert {n for n in oggetti if "Resta in campo" in CARTE[n].testo} == RESTANO_IN_CAMPO
    assert [n for n in oggetti if "Reliquiario" in CARTE[n].testo] == []
    for n in oggetti - RESTANO_IN_CAMPO:
        p = partita_vuota()
        g = p.giocatori[0]
        p.turno, p.giocatore_di_turno, p.fase = 3, 0, "principale"
        p.metti_terreno(0, 0, CARTE["Viadotto qualunque"])
        g.mazzo = [CARTE["Maiale"]] * 5
        g.mano = [CARTE["Maiale"]] * 2 + [CARTE[n]]
        g.mana = {"Mente": 5, "Meccanico": 5, "Botanico": 5, "Generico": 5, "Sangue": 5, "Luce": 5, "Omino": 5}
        tua = campo.entra_creatura(p, 0, CARTE["Maiale"], 0)
        abilita.gioca_magia(p, 0, CARTE[n], extra=[CARTE["Maiale"]] * 2 if "scarta due carte" in CARTE[n].testo else None,
                            bersagli=[tua] if "Scegli una tua creatura" in CARTE[n].testo else ())
        risolvi_cima(p)
        assert not g.reliquiario and CARTE[n] in g.cimitero, n


# Frasi che una regola dice già per tutte le carte: 6.3, 6.14, 6.16, 7.19, 6.9, 3.14, 3.5, 4.10.
INUTILI = ["(in qualunque momento)", "più volte)", "Poi questa carta va al cimitero", "se non paghi", "Mantenimento normale",
           "non si risolve", "Non occupa slot", "non scende sotto 0", "in quel Terreno", "Se lo fai", "coperta da questa Struttura",
           "Piazzala su una lane", "per sempre", "in modo permanente", "finché resta in campo", "scoperta bersaglio", "Rapida, Annulla",
           ". Nessuna abilità"]


@pytest.mark.parametrize("frase", INUTILI)
def test_nessuna_carta_ripete_una_regola_generale(frase):
    assert [n for n, c in CARTE.items() if frase in c.testo] == []


def test_gli_elenchi_sono_puntati_e_ogni_punto_e_una_frase():
    """Un elenco: una riga che finisce con i due punti, poi almeno due punti su righe proprie. Una riga senza punto lo chiude."""
    for n, c in CARTE.items():
        if not c.testo:                 # una creatura senza abilità
            assert c.tipo == "Creatura", n
            continue
        righe = c.testo.split("\n")
        assert all(r == r.strip() and r for r in righe) and "•" not in righe[0] and "  " not in c.testo, n
        assert all("•" not in r[1:] for r in righe), n
        punti = [i for i, r in enumerate(righe) if r.startswith("• ")]
        if not punti:
            assert len(righe) == 1, n
            assert not any(x in c.testo for x in ("scegli uno", "Scegli uno", "scegli:", "; oppure", "(1)")), n
            continue
        assert punti == list(range(punti[0], punti[-1] + 1)) and len(punti) > 1 and righe[punti[0] - 1].endswith(":"), n
        assert all(righe[i].endswith(".") for i in punti), n


@pytest.mark.parametrize("vecchia", ["Counter —", "costo convertito", "a destra"])
def test_le_parole_vecchie_non_ci_sono_piu(vecchia):
    assert [c["name"] for c in DATI["carte"] if vecchia in c["testo"]] == []


@pytest.mark.parametrize("voce, frase, vietata", [
    ("Germoglia", "colpi in più prima di cadere", "punti difesa"),
    ("Trascendenza", "Una creatura con Trascendenza può difendere contro qualunque attaccante", "attaccata"),
    ("Indistruttibile", "né per effetti che dicono «distruggi»", None),
    ("Comitato 3", "anche se poi cambiano lane o entrano in una Struttura", None),
    ("Counter", "Segnalino posato su una carta", "Annullare una carta mentre"),
    ("Annulla", "va al cimitero", None),
    ("Rianimare", "Magia normale", "Regolamento"),
    ("Reliquiario", "Le Magie oggetto non ci restano", "restano reliquie, oggetti"),
    ("Magia oggetto", "va al cimitero, come una Magia normale", None),
    ("Fede", "La Fede non ha effetti propri: la usano le carte che la nominano.", "carte future"),
    ("Fede", "Un Terreno senza Fede non è Agnostico", None),
    ("Mantenimento", "Se in quel momento non chiede niente, non si paga e la carta resta.", None),
    ("Frammento", "Token reliquia", None),
    ("Pesce titanio", "Token creatura Pesce titanio 3/2", None),
    ("Umano Guerriero", "Token creatura Umano Guerriero 1/1", None),
    ("Miracolo", "Rendere luce", "costo convertito"),
    ("Viaggiare", "Regolamento 7.39", "Usata da"),
])
def test_glossario_come_il_regolamento(voce, frase, vietata):
    testo = DATI["glossario"][voce]
    assert frase in testo and (vietata is None or vietata not in testo)


def test_giocattolo_protegge_la_lane_anche_se_il_terreno_viene_sostituito():
    """La 4.4 permette di sostituire il Terreno: la protezione è della lane, come dice il testo nuovo."""
    p = partita_vuota()
    for g in (0, 1):
        for i in range(3):
            p.metti_terreno(g, i, CARTE["Cava di cristalli"]).dati["entrato_turno"] = 0
    p.turno, p.fase, p.giocatore_di_turno = 3, "principale", 0
    o = abilita.crea_token_oggetto(p, 0, CARTE["Giocattolo eterno"])
    p.giocatori[0].mana = {"Luce": 4}
    abilita.usa_attivata(p, 0, o, "modo", scelte=(4, p.giocatori[0].lane[1].terreno))
    risolvi_cima(p)
    p.giocatori[0].mano.append(CARTE["Praterie"])
    campo.sostituisci_terreno(p, 0, CARTE["Praterie"], 1)
    a = p.metti_creatura(1, 1, CARTE["Maiale"])
    a.mal_evocazione = False
    p.giocatore_di_turno, p.fase, p.turno = 1, "combattimento", 4
    with pytest.raises(AzioneIllegale):
        svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 1)], {})
    p.turno = 6                                                          # vale solo per il prossimo turno avversario
    svolgi_combattimento(p, [DichiarazioneAttacco(a.uid, 1)], {})
