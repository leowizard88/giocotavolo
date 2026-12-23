// Che cosa fa l'avversario, in poche parole da mettere sopra la carta che gioca, e per quanto la si vede.
const DOVE = ['a sinistra', 'al centro', 'a destra'];
const FA = { gioca: 'Gioca', terreno: 'Terreno', trappola: 'Trappola coperta', incantesimo: 'Incanta', attivata: 'Usa l’abilità', risposta: 'Risponde', solace: 'Usa dal cimitero', esilio: 'Gioca dall’esilio', ciclo: 'Scarta per un Cristallo di mana', copri: 'Entra', scopri: 'Esce allo scoperto' };
/* x: { io, nome(uid) }. Il nome di un oggetto in campo viene da ciò che si vede sul tavolo, mai dal messaggio: potrebbe essere coperto */
const chi = (b, g, x) => (b.uid != null ? x.nome(b.uid) || 'una carta coperta' : b.giocatore != null ? (b.giocatore === x.io ? 'te' : b.giocatore === g ? 'di sé' : 'l’avversario') : b.nome + (b.cimitero != null ? ' (cimitero)' : ''));
export function detto(d, x) {
  const fa = FA[d.azione] || 'Gioca', su = (d.bersagli || []).map((b) => chi(b, d.g, x)).join(' e ');
  if (su) return d.azione === 'incantesimo' ? `${fa} ${su}` : `${fa} ${d.azione === 'copri' ? 'in' : 'su'} ${su}`;
  return d.lane != null && DOVE[d.lane] ? `${fa} ${DOVE[d.lane]}` : fa;
}
/* una carta mai vista in questa partita si legge: resta di più, ma una volta sola */
export function quantoResta(c, viste) { if (!c || c.tipo === 'Terreno' || !c.testo || viste.has(c.nome)) return 1000; viste.add(c.nome); return 1700; }
/* le trappole: dove sta quella che scatta, che cosa si legge sulla sua carta, e quali restano in campo tolte quelle già scattate (6.16) */
export const doveTrappola = (v, uid) => { for (const [g, x] of v.giocatori.entries()) for (const [i, l] of x.lane.entries()) if (l.trappole.some((t) => t.uid === uid)) return { g, i }; return null; };
export const scatta = (dove) => `Trappola${dove ? ' ' + DOVE[dove.i] : ''}!`;
export const inCampo = (v, g, i, scattate) => v.giocatori[g].lane[i].trappole.filter((t) => !scattate.has(t.uid));
