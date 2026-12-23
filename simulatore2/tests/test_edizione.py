"""Regola 1.14: la prima edizione. Le carte che c'erano il 23 dicembre 2026 ne fanno parte; quelle aggiunte dopo no."""
import hashlib
import json

from paesaggio.dati import carica_carte, percorso_carte_predefinito

GREZZE = json.load(open(percorso_carte_predefinito(), encoding="utf-8"))["carte"]


def test_la_prima_edizione_sono_le_303_carte_del_23_dicembre():
    """L'elenco è chiuso: una carta nuova non entra nella prima edizione, una vecchia non ne esce.
    Se una di queste carte cambia nome, qui si aggiorna l'impronta."""
    nomi = sorted(c["name"] for c in GREZZE if c.get("edizione") == 1)
    assert len(nomi) == 303
    assert hashlib.sha256("\n".join(nomi).encode()).hexdigest()[:16] == "ef3b220d159dbc6d"


def test_il_motore_conosce_l_edizione_di_ogni_carta():
    carte = carica_carte(percorso_carte_predefinito())
    assert all(carte[c["name"]].edizione == c.get("edizione", 0) for c in GREZZE)
    assert carte["Radura di sangue"].edizione == 1


def test_una_carta_senza_edizione_non_ne_ha_una(tmp_path):
    nuova = {k: v for k, v in GREZZE[0].items() if k != "edizione"} | {"name": "Carta di domani", "alias": []}
    f = tmp_path / "carte.json"
    f.write_text(json.dumps({"carte": [nuova]}), encoding="utf-8")
    assert carica_carte(str(f))["Carta di domani"].edizione == 0
