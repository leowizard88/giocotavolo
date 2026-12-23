"""I sei mazzi pronti sono fermi (decisione dell'autore, 23 dicembre 2026). Rifatti la sera del 23, su sua richiesta, per passare da 30 a 40
carte: da qui non si ritoccano più, nemmeno quando cambiano le carte, se non lo chiede lui. Se questo test fallisce si rimette la lista di prima, non si aggiorna l'impronta."""
import hashlib
import json
import os

STARTER = os.path.join(os.path.dirname(__file__), "..", "paesaggio", "esperimenti", "starter.json")


def test_le_liste_dei_mazzi_pronti_non_cambiano_piu():
    with open(STARTER, encoding="utf-8") as f:
        liste = json.dumps(json.load(f), ensure_ascii=False, sort_keys=True)
    assert hashlib.sha256(liste.encode()).hexdigest()[:16] == "b99753c54f4ef736"
