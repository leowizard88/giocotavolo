"""I sei mazzi pronti sono definitivi dalla versione 1.0.1 (decisione dell'autore, 23 dicembre 2026): non si ritoccano più,
nemmeno quando cambiano le carte. Se questo test fallisce si rimette la lista di prima, non si aggiorna l'impronta."""
import hashlib
import json
import os

STARTER = os.path.join(os.path.dirname(__file__), "..", "paesaggio", "esperimenti", "starter.json")


def test_le_liste_dei_mazzi_pronti_non_cambiano_piu():
    with open(STARTER, encoding="utf-8") as f:
        liste = json.dumps(json.load(f), ensure_ascii=False, sort_keys=True)
    assert hashlib.sha256(liste.encode()).hexdigest()[:16] == "9ac6e0a84eedb13d"
