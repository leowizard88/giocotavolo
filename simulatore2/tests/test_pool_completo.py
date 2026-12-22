"""Task 16: ogni carta del pool ha un effetto registrato."""
import paesaggio.carte.tutte  # noqa: F401
from aiuti import CARTE
from paesaggio.carte.registro import carte_implementate


def test_carte_implementate_contiene_tutto_il_pool():
    mancanti = [n for n in CARTE if n not in carte_implementate(CARTE)]
    assert mancanti == []
    assert len(CARTE) == 306          # 296 carte e 10 alias


def test_il_pool_ha_275_carte_da_mazzo_e_i_token_fuori_mazzo():
    fuori = [c for c in CARTE.values() if "Token fuori dal mazzo" in c.testo or c.stato != "definitiva"]
    assert sum(1 for n, c in CARTE.items() if n == c.nome and not c.fuori_mazzo) == 275 and len(fuori) >= 21
