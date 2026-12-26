// Numeri di versione: confronto, disaccordo fra due giocatori, peso di uno scarico.
export const confronta = (a, b) => { const x = a.split('.'), y = b.split('.'); for (let i = 0; i < 3; i++) if (+x[i] !== +y[i]) return x[i] - y[i]; return 0; };
/* Le carte cambiano da una versione all'altra: con due versioni diverse la partita direbbe cose diverse ai due giocatori. */
export function disaccordo(mia, sua) {
  if (mia === sua) return null; const nota = /^\d+\.\d+\.\d+$/.test(sua || '');
  return `Avete due versioni diverse del gioco: la tua è la ${mia}, l’altra ${nota ? 'è la ' + sua : 'è più vecchia'}. ${nota && confronta(mia, sua) < 0 ? 'Aggiorna il tuo gioco' : 'Chi gioca con te deve aggiornare il suo'} dalla scheda Aggiornamenti e riprovate.`;
}
export const peso = (n) => (n < 1e6 ? 'meno di 1 MB' : (n < 1e7 ? (n / 1e6).toFixed(1).replace('.', ',').replace(',0', '') : Math.round(n / 1e6)) + ' MB');
/* La versione da cui si è tornati indietro: `prima` è quella dell'ultima apertura, `ora` quella che gira, `ricordo` quella già persa. */
export function tornata(prima, ora, ricordo) {
  const persa = prima && confronta(ora, prima) < 0 ? prima : ricordo; return persa && confronta(ora, persa) < 0 ? persa : null;
}
