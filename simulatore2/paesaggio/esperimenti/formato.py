"""Task 20: confronto di formati di partita (vita, carte del mazzo, mano, pesca del primo giocatore)."""
from collections import Counter

from ..config import FormatoPartita
from ..errori import AzioneIllegale
from .mazzi import matrice_starter

# (vita, carte del mazzo, carte in mano), come nel piano
FORMATI_BASE = ((22, 30, 5), (20, 40, 5), (25, 30, 6), (20, 30, 5), (22, 40, 6))


def formati_di_partenza():
    """I cinque formati del piano, ciascuno con e senza pesca del primo giocatore al primo turno."""
    return [FormatoPartita(vita=v, carte_mazzo=n, mano=m, primo_pesca=pesca)
            for (v, n, m) in FORMATI_BASE for pesca in (True, False)]


def _massimo_copie(carta):
    if carta.leggendaria or carta.tipo in ("Terreno", "Struttura"):
        return 1
    return 4


def adatta_mazzo(nomi, n, carte):
    """Porta la lista di nomi a n carte aggiungendo copie delle carte non Terreno già presenti, una alla volta
    dalla più numerosa, nel rispetto del massimo di copie (1.4). Se tutte sono già al massimo, entra un'altra
    carta degli elementi del mazzo, la meno costosa. Se ne servono meno, toglie dalle più numerose."""
    nomi = list(nomi)
    conta = Counter(nomi)
    while len(nomi) < n:
        candidati = sorted((c for c in conta if carte[c].tipo != "Terreno" and conta[c] < _massimo_copie(carte[c])),
                           key=lambda c: (-conta[c], c))
        if not candidati:
            colori = {e for c in nomi for e in carte[c].identita}
            candidati = sorted((c.nome for c in carte.values() if c.nome not in conta and c.tipo != "Terreno" and not c.fuori_mazzo
                                and c.identita and c.identita <= colori), key=lambda c: (carte[c].costo_totale, c))
        if not candidati:
            raise AzioneIllegale(f"1.4: il mazzo non si può portare a {n} carte senza superare le copie massime")
        conta[candidati[0]] += 1
        nomi.append(candidati[0])
    while len(nomi) > n:
        candidati = sorted((c for c in conta if carte[c].tipo != "Terreno"), key=lambda c: (-conta[c], c))
        conta[candidati[0]] -= 1
        nomi.remove(candidati[0])
    return nomi


def confronta_formati(formati, ia, partite_per_coppia=1000, semi=None, processi=4, elementi=None):
    """La stessa matrice per ogni formato: {formato: Risultato} (le misure aggregate stanno in Risultato.misure)."""
    return {f: matrice_starter(f, ia, partite_per_coppia, semi, processi, elementi) for f in formati}
