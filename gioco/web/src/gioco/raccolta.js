// La raccolta del giocatore: rubini, bustine da aprire, carte e varianti. Con un account tiene i conti il server e qui resta solo una copia da mostrare;
// senza server si fa tutto qui, con le stesse regole di rubini.js.
import BUSTINE from '../dati/bustine.json';
import VARIANTI from '../dati/varianti.json';
import CAVEAU from '../dati/caveau.json';
import * as R from './rubini.js';
export { PREZZO, puoComprare } from './rubini.js';
const DOVE = 'paesaggio.raccolta'; let server = null; export const collega = (s) => { server = s; };
export const dado = () => crypto.getRandomValues(new Uint32Array(1))[0] / 2 ** 32;
export function stato() { let d; try { d = JSON.parse(localStorage.getItem(DOVE)); } catch { d = null; } return R.borsaSana(d); }
const scrivi = (b) => { localStorage.setItem(DOVE, JSON.stringify(R.borsaSana(b))); return b; };
export const dimentica = () => localStorage.removeItem(DOVE);
export async function aggiorna() { if (server) scrivi((await server.borsa()).borsa); return stato(); }
/* la bustina pagata resta da aprire anche se il gioco si chiude a metà */
export async function compra() { if (server) { scrivi((await server.compra()).borsa); return true; } const b = R.compra(stato()); if (!b) return false; scrivi(b); return true; }
export async function apri(caso = dado) { const r = server ? await server.apri() : R.apri(stato(), BUSTINE, VARIANTI, caso); if (!r) return null; scrivi(r.borsa); return r.trovate; }
/* i codici li conosce solo il server */
export async function riscatta(codice) { if (!server) throw new Error('Questo codice non esiste.'); const r = await server.riscatta(String(codice).trim().toUpperCase()); scrivi(r.borsa); return r.effetto; }
export const quante = () => { const s = stato(), t = Object.keys(BUSTINE); return [t.filter((n) => s.carte[n]).length, t.length]; };
/* quante copie si possono mettere nel mazzo: la prima edizione è di tutti, la seconda va trovata */
export const copie = (c, s = stato()) => (c.edizione === 2 && !c.token ? Math.min(c.copie, s.carte[c.nome] || 0) : c.copie);
/* le vesti che il giocatore ha per una carta: ★ è la variante delle bustine, ◆nome quella di un set del Caveau */
export const vesti = (n, s = stato()) => [...(VARIANTI.includes(n) && s.varianti[n] ? ['★'] : []), ...CAVEAU.filter((x) => s.caveau.includes(x.id) && x.carte.includes(n)).map((x) => '◆' + x.id)];
export const nomeVeste = (v) => (!v ? 'Originale' : v === '★' ? 'Variante' : CAVEAU.find((x) => '◆' + x.id === v)?.nome || 'Variante');
export { CAVEAU };
export async function compraSet(id) { if (server) { scrivi((await server.compraSet(id)).borsa); return true; } const b = R.compraSet(stato(), CAVEAU.find((x) => x.id === id)); if (!b) return false; scrivi(b); return true; }
/* nel mazzo le vesti scelte sono scritte «nome veste», per esempio «Vino ★» */
export const leggiVesti = (l) => new Map((Array.isArray(l) ? l : []).filter((x) => typeof x === 'string' && / [★◆][^ ]*$/.test(x)).map((x) => { const i = x.lastIndexOf(' '); return [x.slice(0, i), x.slice(i + 1)]; }));
export const scriviVesti = (m) => [...m].map(([n, v]) => `${n} ${v}`);
