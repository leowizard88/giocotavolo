// Le regole di rubini e bustine, senza rete e senza schermo: le usano il server (che comanda) e il gioco (che le spiega).
export const PREZZO = 10000, VITTORIA = 2000, SCONFITTA = 1120;       // 5 vittorie, oppure 9 sconfitte giocate davvero
/* Contro chi perde apposta. Misurato su 1.500 partite simulate: così chi perde sul serio prende in media 1.114 rubini su 1.120, chi passa
   sempre il turno 0, e chi gioca il minimo guadagna per turno la metà di chi prova a vincere. */
export const TURNI = 8, MINUTI = 5, CARTE = 0.5;                      // partita intera; carte giocate per ogni turno proprio
export const AL_GIORNO = 10, STESSO = 5, GIORNO = 86400_000;          // partite pagate in 24 ore: in tutto, e contro lo stesso avversario
/* La bustina: calcolata su collezioni simulate e su 1.814 mazzi competitivi (bustine.py). */
export const BUSTINA = { Comune: 7, 'Non comune': 3, Rara: 1 }, JOLLY = 1 / 3, LEGGENDARIA = 1 / 6, GARANZIA = 12, VARIANTE = 1 / 10;
export const RESO = { Comune: 100, 'Non comune': 300, Rara: 500, Leggendaria: 1000 };   // una carta che si ha già torna in rubini
export const ORDINE = ['Comune', 'Non comune', 'Rara', 'Leggendaria'];

/* Quanti rubini vale una partita online per un giocatore, e se non vale perché. `carte`: quelle giocate da lui. */
export function premio({ vinta, resa = false, turni, minuti, carte, oggi = 0, conLui = 0, stessaRete = false }) {
  const niente = (perche) => ({ rubini: 0, perche }); if (stessaRete) return niente('Siete sulla stessa rete: queste partite non danno rubini.');
  if (resa) return niente('Chi si arrende o esce non riceve rubini.'); if (oggi >= AL_GIORNO) return niente(`Hai già fatto le ${AL_GIORNO} partite premiate di oggi.`); if (conLui >= STESSO) return niente(`Contro lo stesso avversario valgono ${STESSO} partite al giorno.`);
  if (!vinta && carte < CARTE * Math.ceil(turni / 2)) return niente('Hai giocato troppe poche carte.');
  const quota = Math.max(0, Math.min(1, turni / TURNI, minuti / MINUTI)), n = Math.floor((vinta ? VITTORIA : SCONFITTA) * quota / 10) * 10; return { rubini: n, perche: quota < 1 ? 'Partita breve: premio ridotto.' : '' };
}

const intero = (x) => (Number.isInteger(x) && x > 0 ? x : 0), conti = (x) => Object.fromEntries(Object.entries(x && typeof x === 'object' ? x : {}).filter(([, n]) => intero(n)));
export const borsaSana = (d) => ({ rubini: intero(d?.rubini), buste: intero(d?.buste), aperte: intero(d?.aperte), senza: intero(d?.senza), infiniti: d?.infiniti === true, carte: conti(d?.carte), varianti: conti(d?.varianti), caveau: [...new Set(Array.isArray(d?.caveau) ? d.caveau.filter((x) => typeof x === 'string' && x.length < 40) : [])].slice(0, 200), codici: [...new Set(Array.isArray(d?.codici) ? d.codici.filter((x) => typeof x === 'string' && x.length < 40) : [])].slice(0, 200) });
/* Il Caveau: un set di varianti che si compra intero, una volta sola, e non si trova nelle bustine */
export function compraSet(b, set) { if (!set || b.caveau.includes(set.id) || !(b.infiniti || b.rubini >= set.prezzo)) return null; return { ...b, rubini: b.infiniti ? b.rubini : b.rubini - set.prezzo, caveau: [...b.caveau, set.id] }; }
export const puoComprare = (b) => b.infiniti || b.rubini >= PREZZO;
export function compra(b) { if (!puoComprare(b)) return null; return { ...b, rubini: b.infiniti ? b.rubini : b.rubini - PREZZO, buste: b.buste + 1 }; }
/* Quante copie di una carta si possono mettere nel mazzo: la prima edizione è di tutti; una carta della seconda va trovata, e basta trovarla una volta. */
export const copie = (c, b) => (c.edizione !== 2 || c.token || b.carte[c.nome] ? c.copie : 0);
/* Apre una bustina. `carte`: {nome: [rarità, copie massime]}; `varianti`: i nomi con una seconda illustrazione. Dalle comuni in su. */
export function apri(borsa, carte, varianti, caso) {
  if (!borsa.buste) return null; const b = { ...borsa, carte: { ...borsa.carte }, varianti: { ...borsa.varianti }, buste: borsa.buste - 1, aperte: borsa.aperte + 1 }, prese = new Set(), fuori = [];
  const uno = (l) => l[Math.min(l.length - 1, Math.floor(caso() * l.length))], di = (r) => Object.keys(carte).filter((n) => carte[n][0] === r && !prese.has(n));
  const metti = (n, r, variante = false) => { prese.add(n); const massimo = carte[n]?.[1] || 0, ho = b.carte[n] || 0, x = { nome: n, rarita: r, nuova: variante ? !b.varianti[n] : !ho }; if (massimo && !ho) b.carte[n] = massimo; else if (massimo && !variante) { x.reso = RESO[r]; b.rubini += x.reso; } if (variante) { x.variante = true; b.varianti[n] = (b.varianti[n] || 0) + 1; } fuori.push(x); };
  /* finché di una rarità manca qualche carta, escono solo quelle che mancano */
  const pesca = (r) => { const l = di(r), utili = l.filter((n) => !b.carte[n]); if (l.length) metti(uno(utili.length ? utili : l), r); };
  const speciale = varianti.length && caso() < VARIANTE, jolly = caso() < JOLLY ? 'Rara' : 'Non comune', legg = caso() < LEGGENDARIA || b.senza + 1 >= GARANZIA;
  const posti = [...Array(BUSTINA.Comune).fill('Comune'), ...Array(BUSTINA['Non comune']).fill('Non comune'), jolly, legg ? 'Leggendaria' : 'Rara'];
  /* la variante esce al posto di una carta della sua rarità; i token, che non ne hanno, al posto di una comune */
  let v = null, qui = -1; if (speciale) { const m = varianti.filter((n) => !b.varianti[n]); v = uno(m.length ? m : varianti); prese.add(v); const r = carte[v]?.[0] || 'Comune', p = posti.indexOf('Rara'); qui = r === 'Leggendaria' ? posti.length - 1 : r === 'Rara' ? (p < 0 ? posti.length - 2 : p) : posti.lastIndexOf(r, posti.length - 3); }
  posti.forEach((r, i) => (i === qui ? metti(v, carte[v]?.[0] || 'Token', true) : pesca(r))); b.senza = fuori.some((x) => x.rarita === 'Leggendaria') ? 0 : b.senza + 1;
  return { borsa: b, trovate: fuori };
}
/* I codici da riscattare. Quali sono lo sa chi li controlla, non questo file */
export const EFFETTI = { infiniti: (b) => ({ ...b, infiniti: true }), zero: (b) => ({ ...b, infiniti: false, rubini: 0 }), bustina: (b) => ({ ...b, buste: b.buste + 1 }) };
const UNA_VOLTA = new Set(['bustina']);       // i regali: ogni account usa quel codice una volta sola
export function riscatta(b, codice, effetto) { if (!UNA_VOLTA.has(effetto)) return EFFETTI[effetto](b); return b.codici.includes(codice) ? null : { ...EFFETTI[effetto](b), codici: [...b.codici, codice] }; }
