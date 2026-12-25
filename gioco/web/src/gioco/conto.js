// L'account: nome e password, e i mazzi che si ritrovano su ogni computer. Senza account si gioca come sempre.
// La password resta qui: parte solo una chiave ricavata da lei. I mazzi di due computer si uniscono, vince la modifica più recente.
import { SERVER } from './server.js';
import * as Mazzi from './mazzi.js';
import * as Raccolta from './raccolta.js';
const DOVE = 'paesaggio.conto', T = new TextEncoder(), LETTERE = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
export const chiSono = () => { try { return JSON.parse(localStorage.getItem(DOVE)); } catch { return null; } };
/* rubini e carte trovate sono dell'account: chi esce, o cambia account, non lascia i suoi al prossimo */
const ricorda = (x) => { if (x?.nome !== chiSono()?.nome) Raccolta.dimentica(); if (x) localStorage.setItem(DOVE, JSON.stringify(x)); else localStorage.removeItem(DOVE); };
const unico = (n) => String(n).normalize('NFKC').trim().toLowerCase();
export const nomeBuono = (n) => /^[\p{L}\p{N}_-]{3,16}$/u.test(String(n).normalize('NFKC').trim());
/* 600.000 giri: chi rubasse i dati del server dovrebbe rifarli per ogni password che prova */
export async function chiave(nome, segreto) { const k = await crypto.subtle.importKey('raw', T.encode(segreto.normalize('NFKC')), 'PBKDF2', false, ['deriveBits']); return btoa(String.fromCharCode(...new Uint8Array(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: T.encode('paesaggio:' + unico(nome)), iterations: 600000 }, k, 256)))); }
const codice = () => Array.from(crypto.getRandomValues(new Uint8Array(20)), (x, i) => (i && i % 5 === 0 ? '-' : '') + LETTERE[x % 32]).join('');
const pulito = (c) => c.toUpperCase().replace(/[^A-Z0-9]/g, '');

export class Rifiuto extends Error { constructor(motivo, stato, x) { super(motivo); this.stato = stato; Object.assign(this, x); } }
async function chiedi(metodo, via, corpo, io) {
  let r, x; try { r = await fetch(SERVER + via, { method: metodo, headers: { ...(corpo ? { 'Content-Type': 'application/json' } : {}), ...(io ? { Authorization: 'Bearer ' + io.gettone, 'X-Conto': encodeURIComponent(io.nome) } : {}) }, body: corpo && JSON.stringify(corpo), signal: AbortSignal.timeout(15000) }); x = await r.json(); } catch { throw new Rifiuto('Il server non risponde. Controlla la connessione.', 0); }
  if (!r.ok) { if (r.status === 401 && io) ricorda(null); throw new Rifiuto(x.motivo || 'Qualcosa non va.', r.status, x); } return x;
}
const apri = async (r) => { ricorda({ nome: r.nome, gettone: r.gettone }); if (!localStorage.getItem('paesaggio.nome')) localStorage.setItem('paesaggio.nome', r.nome); await Promise.all([sincronizza().catch(() => {}), Raccolta.aggiorna().catch(() => {})]); };      // si è dentro anche se il primo salvataggio non riesce: il codice di recupero va mostrato comunque
/* rende il codice di recupero: si vede una volta sola */
export async function registra(nome, password) { const c = codice(); await apri(await chiedi('POST', '/conto/nuovo', { nome, chiave: await chiave(nome, password), recupero: await chiave(nome, pulito(c)) })); return c; }
export async function entra(nome, password) { await apri(await chiedi('POST', '/conto/entra', { nome, chiave: await chiave(nome, password) })); }
export async function recupera(nome, vecchio, password) { const c = codice(); await apri(await chiedi('POST', '/conto/recupera', { nome, recupero: await chiave(nome, pulito(vecchio)), chiave: await chiave(nome, password), nuovo: await chiave(nome, pulito(c)) })); return c; }
/* uscendo i mazzi restano nell'account e spariscono da questo computer: per questo prima si salvano, e senza connessione non si esce */
export async function esci() { const io = chiSono(); if (!io) return; await sincronizza(); await chiedi('POST', '/conto/esci', {}, io); ricorda(null); Mazzi.rimetti({ mazzi: [], tolti: {} }); }
export async function elimina(password) { const io = chiSono(); await chiedi('DELETE', '/conto', { chiave: await chiave(io.nome, password) }, io); ricorda(null); }

/* unisce i mazzi di due computer: per ogni mazzo vale l'ultima cosa fatta, modifica o eliminazione */
export function unisci(a, b) {
  const tolti = { ...a.tolti }; for (const [k, t] of Object.entries(b.tolti)) tolti[k] = Math.max(t, tolti[k] || 0);
  const m = new Map(); for (const x of [...a.mazzi, ...b.mazzi]) { const y = m.get(x.id); if (!y || (x.mod || 0) > (y.mod || 0)) m.set(x.id, x); }
  for (const [k, t] of Object.entries(tolti)) if (m.has(k)) { if ((m.get(k).mod || 0) > t) delete tolti[k]; else m.delete(k); }
  return { mazzi: [...m.values()].sort((x, y) => (y.mod || 0) - (x.mod || 0) || (x.id < y.id ? -1 : 1)), tolti };
}
/* quello che arriva da fuori si controlla prima di usarlo */
export function sano(d) {
  const l = Array.isArray(d?.mazzi) ? d.mazzi : [], t = d?.tolti && typeof d.tolti === 'object' ? d.tolti : {}, id = (x) => typeof x === 'string' && /^[\w-]{1,40}$/.test(x), num = (x) => (Number.isFinite(x) ? x : 0);
  return { mazzi: l.filter((m) => m && id(m.id) && typeof m.nome === 'string' && Array.isArray(m.carte)).slice(0, 200).map((m) => ({ id: m.id, nome: m.nome.slice(0, 60), carte: m.carte.filter((n) => typeof n === 'string').slice(0, 80), terreno: typeof m.terreno === 'string' ? m.terreno : null, ...(typeof m.volto === 'string' ? { volto: m.volto } : {}), ...(Array.isArray(m.varianti) ? { varianti: m.varianti.filter((n) => typeof n === 'string').slice(0, 60) } : {}), mod: num(m.mod) })), tolti: Object.fromEntries(Object.entries(t).filter(([k, v]) => id(k) && Number.isFinite(v)).slice(-500)) };
}
let giro = null, ancora = false;
/* prende dal server, unisce, e rimanda se qui c'era qualcosa in più. Una alla volta */
export function sincronizza() {
  if (giro) { ancora = true; return giro; }
  giro = (async () => {
    do { ancora = false; const io = chiSono(); if (!io) return false; let r = await chiedi('GET', '/conto/dati', null, io);
      for (let i = 0; i < 4; i++) { const la = sano(r.dati), tutto = unisci(sano(Mazzi.stato()), la); Mazzi.rimetti(tutto); if (JSON.stringify(tutto) === JSON.stringify(la)) break; try { await chiedi('PUT', '/conto/dati', { base: r.rev, dati: tutto }, io); break; } catch (e) { if (e.stato !== 409 || i === 3) throw e; r = e; } }
    } while (ancora); return true;
  })().finally(() => { giro = null; }); return giro;
}
/* dopo una modifica: se non c'è connessione ci si riprova al prossimo ritorno al menu */
Mazzi.quandoCambia(() => { if (chiSono()) sincronizza().catch(() => {}); });

/* ---- la borsa: rubini, bustine e carte trovate stanno sul server ---- */
const conMe = (metodo, via, corpo, io = chiSono()) => { if (!io) throw new Rifiuto('Per rubini e bustine serve un account: creane uno dal menu.', 401); return chiedi(metodo, via, corpo, io); };
export const Borsa = { borsa: async () => conMe('GET', '/conto/borsa', null), compra: async () => conMe('POST', '/conto/compra', {}), apri: async () => conMe('POST', '/conto/apri', {}), compraSet: async (set) => conMe('POST', '/conto/caveau', { set }), riscatta: async (codice) => conMe('POST', '/conto/riscatta', { codice }) };
Raccolta.collega(Borsa);
/* la stanza come la chiama ponte.js */
const stanza = async (codice) => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', T.encode('stanza ' + codice))), (x) => x.toString(16).padStart(2, '0')).join('').slice(0, 32);
/* Una partita online premiata: si dice al server quando comincia e com'è finita. Senza account, o senza server, si gioca lo stesso */
export function partitaPremiata(codice, lato) {
  const io = chiSono();          // chi gioca si fissa all'inizio: se l'iscrizione tarda e intanto si cambia account, il risultato resta suo
  if (!io) return { iscritto: Promise.resolve(), fine: async () => ({ rubini: 0, perche: 'Con un account le partite online danno rubini.' }) }; const via = stanza(codice).then((s) => conMe('POST', '/conto/partita', { stanza: s, lato }, io).then(() => s));
  return { iscritto: via.catch(() => {}), fine: async (x) => { try { return await conMe('POST', '/conto/partita/fine', { stanza: await via, lato, ...x }, io); } catch (e) { return { rubini: 0, perche: e.message }; } } };
}
