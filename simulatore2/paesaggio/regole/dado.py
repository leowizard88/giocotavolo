"""Il tiro di un dado a sei facce, uno solo per tutte le carte e le keyword che lo chiedono."""
from ..eventi import Evento


def tira_dado(p, oggetto, conta="parità", per=None):
    """Regole 7.46 e 7.51 e testi delle carte ("tira 1d6"). Rende il numero uscito e lo fa vedere a chi guarda la partita.
    `oggetto`: la cosa in campo che tira; `per`: la keyword, se il dado è suo; `conta`: che cosa si legge sul dado ("parità",
    "numero" oppure "5 o 6"). Non è un evento delle regole: nessun effetto può scattare perché è stato tirato un dado."""
    n = p.rng.randint(1, 6)
    if p.osservatore is not None:
        p.osservatore(p, Evento("dado_tirato", {"numero": n, "conta": conta, "per": per, "oggetto": oggetto}))
    return n
