// I mazzi: quelli pronti e quelli creati qui, conservati nel browser. Un mazzo: {id, nome, carte: [nomi], terreno, volto}
import { elementiDi } from '../carta.js';
import { ORDINE } from '../disegni.js';
const CHIAVE = 'paesaggio.mazzi';
const VOLTI = { botanico: 'Mecenate erbivoro', sangue: 'Omino vampiro', luce: 'Guerriero disonesto', mente: 'Anziano', meccanico: 'G.R. Perfect Machine', omini: 'Re omino' };
export const miei = () => { try { return JSON.parse(localStorage.getItem(CHIAVE)) || []; } catch { return []; } };
export function salva(m) { const l = miei().filter((x) => x.id !== m.id); l.unshift(m); localStorage.setItem(CHIAVE, JSON.stringify(l)); }
export function elimina(id) { localStorage.setItem(CHIAVE, JSON.stringify(miei().filter((x) => x.id !== id))); }
export const nuovoId = () => 'm' + Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36);
/* Ogni mazzo comincia da una Radura, una sola, dell'elemento che si vuole. */
export const RADURE = { Sangue: 'Radura di sangue', Luce: 'Radura di luce', Meccanico: 'Radura meccanica', Mente: 'Radura della mente', Botanico: 'Radura botanica', Generico: 'Radura generica' };
const eRadura = (n) => Object.values(RADURE).includes(n);
export const elementoRadura = (m) => Object.keys(RADURE).find((e) => m.carte.includes(RADURE[e])) || 'Generico';
export function cambiaRadura(m, el) { m.carte = [RADURE[el], ...m.carte.filter((n) => !eRadura(n))]; m.terreno = RADURE[el]; return m; }
/* I mazzi salvati prima della Radura: il vecchio Terreno iniziale le lascia il posto. */
export function conRadura(m, cat) {
  const r = m.carte.find(eRadura); if (r) return m.terreno === r && m.carte.filter(eRadura).length === 1 ? m : cambiaRadura({ ...m }, elementoRadura(m));
  const carte = [...m.carte]; const i = carte.indexOf(m.terreno); const el = i >= 0 ? Object.keys(cat[m.terreno]?.produzione || {}).filter((e) => e !== 'Generico')[0] : null; if (i >= 0) carte.splice(i, 1); return cambiaRadura({ ...m, carte }, el || elementi(carte, cat)[0]);
}
export function tutti(cat) { return [...miei().map((m) => conRadura(m, cat)), ...cat.mazzi.map((m) => ({ ...m, volto: VOLTI[m.id], pronto: true }))]; }
export function conta(carte) { const m = new Map(); for (const n of carte) m.set(n, (m.get(n) || 0) + 1); return m; }
/* gli elementi del mazzo, dal più presente */
export function elementi(carte, cat) { const k = {}; for (const n of carte) for (const e of cat[n]?.identita || []) k[e] = (k[e] || 0) + 1; const l = ORDINE.filter((e) => k[e]).sort((a, b) => k[b] - k[a]); return l.length ? l : ['Generico']; }
export function volto(m, cat) { if (m.volto) return m.volto; const l = [...new Set(m.carte)].map((n) => cat[n]).filter((c) => c?.tipo === 'Creatura'); l.sort((a, b) => b.costo_totale - a.costo_totale || a.nome.localeCompare(b.nome)); return l[0]?.nome || m.carte[0] || 'Maiale'; }
/* codice da scambiare: nomi e quantità in base64 */
export function codice(m) { const d = [m.nome, m.terreno, [...conta(m.carte)]]; return 'PAE1.' + btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify(d)))); }
export function daCodice(t) { const m = /PAE1\.([A-Za-z0-9+/=]+)/.exec(t.trim()); if (!m) throw new Error('Codice non valido'); const [nome, terreno, l] = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(m[1]), (c) => c.charCodeAt(0)))); return { id: nuovoId(), nome, terreno, carte: l.flatMap(([n, k]) => Array(k).fill(n)) }; }
/* Completa un mazzo: Terreni fino a 8 con la Radura, poi creature e magie giocabili con gli elementi voluti (al massimo tre), seguendo una curva di costi. */
export function completa(mazzo, cat, voluti = [], totale = 30) {
  const altre = mazzo.carte.filter((n) => !eRadura(n)); let el = (voluti.length ? voluti : elementi(altre.length ? altre : mazzo.carte, cat)).filter((e) => e !== 'Generico').slice(0, voluti.length ? 3 : 2); if (!el.length) el = [ORDINE[Math.floor(Math.random() * 5)]];
  const m = altre.length ? mazzo : cambiaRadura({ ...mazzo }, el[0]); const carte = [...m.carte]; const lista = Object.values(cat).filter((c) => !c.token && !c.iniziale); const quante = conta(carte);
  const va = (c) => c.identita.every((e) => el.includes(e)) && (quante.get(c.nome) || 0) < c.copie; const caso = (l) => l.sort(() => Math.random() - 0.5); const metti = (c, n = 1) => { for (let i = 0; i < n && carte.length < totale && (quante.get(c.nome) || 0) < c.copie; i++) { carte.push(c.nome); quante.set(c.nome, (quante.get(c.nome) || 0) + 1); } }; const nT = () => carte.filter((n) => cat[n].tipo === 'Terreno').length;
  const resa = (c) => el.reduce((s, e) => s + (c.produzione[e] || 0), 0) * 1.2 + (c.produzione.Generico || 0) * 0.7; for (const c of caso(lista.filter((x) => x.tipo === 'Terreno' && va(x))).sort((a, b) => resa(b) - resa(a))) { if (nT() >= 8) break; metti(c); }
  const CURVA = { 1: 5, 2: 7, 3: 5, 4: 3, 5: 2, 6: 1 }; const cre = caso(lista.filter((c) => c.tipo === 'Creatura' && va(c) && c.attacco + c.vita > 1)); for (const [k, q] of Object.entries(CURVA)) { let ho = carte.filter((n) => cat[n].tipo === 'Creatura' && Math.max(1, Math.min(6, cat[n].costo_totale)) === Number(k)).length; for (const c of cre.filter((x) => Math.max(1, Math.min(6, x.costo_totale)) === Number(k))) { if (ho >= q) break; const prima = carte.length; metti(c, Math.min(3, q - ho)); ho += carte.length - prima; } }
  for (const c of caso(lista.filter((x) => !['Creatura', 'Terreno'].includes(x.tipo) && va(x) && x.costo_totale <= 5))) { if (carte.length >= totale) break; metti(c, c.tipo === 'Struttura' ? 1 : 2); } for (const c of cre) { if (carte.length >= totale) break; metti(c, 2); }
  return { ...m, carte };
}
export { elementiDi };
