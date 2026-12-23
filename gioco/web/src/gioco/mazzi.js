// I mazzi: quelli pronti e quelli creati qui, conservati nel browser. Un mazzo: {id, nome, carte: [nomi], terreno, volto}
import { elementiDi } from '../carta.js';
import { ORDINE } from '../disegni.js';
const CHIAVE = 'paesaggio.mazzi';
const VOLTI = { botanico: 'Mecenate erbivoro', sangue: 'Zorakren', luce: 'Akranos sovrano dei cieli', mente: 'Drago volante dei novi pensieri', meccanico: 'Areoplanino di carta di lame', omini: 'Re omino' };
export const miei = () => { try { return JSON.parse(localStorage.getItem(CHIAVE)) || []; } catch { return []; } };
/* `mod` è quando il mazzo è cambiato, `tolti` quando è stato eliminato: servono a unire i mazzi di due computer (conto.js) */
const TOLTI = 'paesaggio.tolti', tolti = () => { try { return JSON.parse(localStorage.getItem(TOLTI)) || {}; } catch { return {}; } };
const scrivi = (l, t) => { localStorage.setItem(CHIAVE, JSON.stringify(l)); localStorage.setItem(TOLTI, JSON.stringify(t)); };
let avvisa = () => {}; export const quandoCambia = (f) => { avvisa = f; };
export const stato = () => ({ mazzi: miei(), tolti: tolti() });
export const rimetti = (x) => scrivi(x.mazzi, x.tolti);
export function salva(m) { const t = tolti(); delete t[m.id]; scrivi([{ ...m, mod: Date.now() }, ...miei().filter((x) => x.id !== m.id)], t); avvisa(); }
export function elimina(id) { scrivi(miei().filter((x) => x.id !== id), { ...tolti(), [id]: Date.now() }); avvisa(); }
export const nuovoId = () => 'm' + Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36);
/* Ogni mazzo comincia dalla Radura: è una sola, uguale per tutti, e dà mana di un elemento a scelta. */
export const RADURA = 'Radura';
/* Quante carte ha un mazzo (regolamento 1.4). I mazzi salvati quando erano 30 si tengono e si completano. */
export const TAGLIA = 40;
const VECCHIE = new Set(['Radura di sangue', 'Radura di luce', 'Radura meccanica', 'Radura della mente', 'Radura botanica', 'Radura generica']);
/* carte che hanno cambiato nome: i mazzi salvati e i codici già scambiati continuano a valere */
const RINOMINATE = { 'Luria (Citta)': 'Luria', 'Citta del risentimento': 'Città del risentimento', 'Lilla oscuro': 'Lillà oscuro' };
const nomeDiOggi = (n) => (VECCHIE.has(n) ? RADURA : RINOMINATE[n] || n);
/* i mazzi del giocatore rimasti corti (per esempio quelli da 30): si dice quanti sono, invece di farli sparire dalla scelta */
export const daCompletare = (l) => l.filter((m) => !m.pronto && m.carte.length < TAGLIA);
const conUnaRadura = (m) => ({ ...m, carte: [RADURA, ...m.carte.filter((n) => n !== RADURA)], terreno: RADURA });
/* I mazzi salvati quando le Radure erano sei, o prima che ci fossero: allora il vecchio Terreno iniziale le lascia il posto. */
export function conRadura(m) {
  const carte = m.carte.map(nomeDiOggi), terreno = nomeDiOggi(m.terreno), quante = carte.filter((n) => n === RADURA).length;
  if (!quante && carte.includes(terreno)) carte.splice(carte.indexOf(terreno), 1); const volto = m.volto && nomeDiOggi(m.volto), n = volto ? { ...m, carte, volto } : { ...m, carte }; return quante === 1 && terreno === RADURA ? { ...n, terreno } : conUnaRadura(n);
}
export function tutti(cat) { return [...miei().map(conRadura), ...cat.mazzi.map((m) => ({ ...m, volto: VOLTI[m.id], pronto: true }))]; }
export function conta(carte) { const m = new Map(); for (const n of carte) m.set(n, (m.get(n) || 0) + 1); return m; }
/* gli elementi del mazzo, dal più presente: contano le carte da pagare, i Terreni solo se non c'è altro */
export function elementi(carte, cat) { const k = {}, paga = carte.filter((n) => cat[n]?.tipo !== 'Terreno' && cat[n]?.identita?.length); for (const n of paga.length ? paga : carte) for (const e of cat[n]?.identita || []) k[e] = (k[e] || 0) + 1; const l = ORDINE.filter((e) => k[e]).sort((a, b) => k[b] - k[a]); return l.length ? l : ['Generico']; }
export function volto(m, cat) { if (m.volto) return m.volto; const l = [...new Set(m.carte)].map((n) => cat[n]).filter((c) => c?.tipo === 'Creatura'); l.sort((a, b) => b.costo_totale - a.costo_totale || a.nome.localeCompare(b.nome)); return l[0]?.nome || m.carte[0] || 'Maiale'; }
/* codice da scambiare: nomi e quantità in base64 */
export function codice(m) { const d = [m.nome, m.terreno, [...conta(m.carte)]]; return 'PAE1.' + btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify(d)))); }
export function daCodice(t) { const m = /PAE1\.([A-Za-z0-9+/=]+)/.exec(t.trim()); if (!m) throw new Error('Codice non valido'); const [nome, terreno, l] = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(m[1]), (c) => c.charCodeAt(0)))); return conRadura({ id: nuovoId(), nome, terreno, carte: l.flatMap(([n, k]) => Array(k).fill(n)) }); }
/* Quanti Terreni in 40 carte, Radura compresa. Misurato: i sei mazzi pronti con 4, 6, 7, 8, 9, 10, 12, 14 e 16 Terreni contro gli altri cinque,
   10.200 partite. Fra 7 e 10 vincono uguale (47%-49%), con 6 poco meno, con 12 il 41%, da 14 in su il 38%. */
export const TERRE = [7, 10];
export function consiglioTerre(n, carte = TAGLIA) { const [a, b] = TERRE, base = `Consigliati da ${a} a ${b}`; if (n > b) return { va: false, testo: `${base}: ${n - b} in meno` }; if (n >= a) return { va: true, testo: base }; return carte < TAGLIA ? { va: null, testo: base } : { va: false, testo: `${base}: ${a - n} in più` }; }
/* Completa un mazzo: Terreni fino a 9 con la Radura, poi creature e magie giocabili con gli elementi voluti (al massimo tre), seguendo una curva di costi. */
export function completa(mazzo, cat, voluti = [], totale = TAGLIA) {
  const altre = mazzo.carte.filter((n) => n !== RADURA); let el = (voluti.length ? voluti : elementi(altre.length ? altre : mazzo.carte, cat)).filter((e) => e !== 'Generico').slice(0, voluti.length ? 3 : 2); if (!el.length) el = [ORDINE[Math.floor(Math.random() * 5)]];
  const m = conRadura(mazzo); const carte = [...m.carte]; const lista = Object.values(cat).filter((c) => !c.token && !c.iniziale); const quante = conta(carte);
  const va = (c) => c.identita.every((e) => el.includes(e)) && (quante.get(c.nome) || 0) < c.copie; const caso = (l) => l.sort(() => Math.random() - 0.5); const metti = (c, n = 1) => { for (let i = 0; i < n && carte.length < totale && (quante.get(c.nome) || 0) < c.copie; i++) { carte.push(c.nome); quante.set(c.nome, (quante.get(c.nome) || 0) + 1); } }; const nT = () => carte.filter((n) => cat[n].tipo === 'Terreno').length;
  const resa = (c) => el.reduce((s, e) => s + (c.produzione[e] || 0), 0) * 1.2 + (c.produzione.Generico || 0) * (c.a_scelta ? 1.2 : 0.7); for (const c of caso(lista.filter((x) => x.tipo === 'Terreno' && va(x))).sort((a, b) => resa(b) - resa(a))) { if (nT() >= 9) break; metti(c); }
  const CURVA = { 1: 5, 2: 7, 3: 5, 4: 3, 5: 2, 6: 1 }; const cre = caso(lista.filter((c) => c.tipo === 'Creatura' && va(c) && c.attacco + c.vita > 1)); for (const [k, q] of Object.entries(CURVA)) { let ho = carte.filter((n) => cat[n].tipo === 'Creatura' && Math.max(1, Math.min(6, cat[n].costo_totale)) === Number(k)).length; for (const c of cre.filter((x) => Math.max(1, Math.min(6, x.costo_totale)) === Number(k))) { if (ho >= q) break; const prima = carte.length; metti(c, Math.min(3, q - ho)); ho += carte.length - prima; } }
  for (const c of caso(lista.filter((x) => !['Creatura', 'Terreno'].includes(x.tipo) && va(x) && x.costo_totale <= 5))) { if (carte.length >= totale) break; metti(c, c.tipo === 'Struttura' ? 1 : 2); } for (const c of cre) { if (carte.length >= totale) break; metti(c, 2); }
  return { ...m, carte };
}
export { elementiDi };
