// Il server di Paesaggio: account con nome e password, salvataggio dei mazzi, inoltro delle partite in rete.
// La password non arriva mai qui: il gioco la trasforma in una chiave (PBKDF2) e il server ne tiene solo un'impronta con sale.
// Nessuna email: chi dimentica la password usa il codice di recupero ricevuto alla registrazione.
import { DurableObject } from 'cloudflare:workers';
import { PAGINA, TESTATE } from './pagina-elenco.js';

const PESO = 300_000, SESSIONI = 10, DURATA = 180 * 86400_000, MINUTO = 60_000;
const T = new TextEncoder(), esa = (b) => Array.from(new Uint8Array(b), (x) => x.toString(16).padStart(2, '0')).join('');
const impronta = async (s) => esa(await crypto.subtle.digest('SHA-256', T.encode(s))), caso = () => esa(crypto.getRandomValues(new Uint8Array(32)));
const uguali = (a, b) => { let d = a.length ^ b.length; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i % (b.length || 1)); return d === 0; };
const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'Authorization, Content-Type, X-Conto', 'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE', 'Access-Control-Max-Age': '86400' };
const dico = (x, status = 200) => Response.json(x, { status, headers: { ...CORS, 'Cache-Control': 'no-store' } });
const no = (motivo, status = 400) => dico({ motivo }, status);
/* il nome come lo si confronta: maiuscole e forme diverse della stessa lettera sono lo stesso nome */
export const nomeUnico = (n) => { const x = String(n ?? '').normalize('NFKC').trim(); return /^[\p{L}\p{N}_-]{3,16}$/u.test(x) ? x.toLowerCase() : null; };
const CHIAVE = /^[A-Za-z0-9+/=]{40,48}$/;

/* un account */
export class Conto extends DurableObject {
  async crea({ nome, chiave, recupero }) {
    if (await this.ctx.storage.get('conto')) return { motivo: 'Questo nome è già preso.', stato: 409 };
    const sale = caso(); await this.ctx.storage.put('conto', { nome, sale, impronta: await impronta(sale + chiave), recupero: await impronta(sale + recupero), nato: Date.now() }); return this.apri();
  }
  async apri() { const c = await this.ctx.storage.get('conto'), g = caso(), l = ((await this.ctx.storage.get('sessioni')) || []).filter((s) => Date.now() - s.nata < DURATA).slice(-(SESSIONI - 1)); l.push({ i: await impronta(g), nata: Date.now() }); await this.ctx.storage.put('sessioni', l); await this.segna(c); return { nome: c.nome, gettone: g }; }
  /* chi c'è nell'elenco: si riscrive a ogni ingresso, così un aggiornamento perso si ripara da solo, e non ferma mai chi entra */
  async segna(c, via = false) { try { const e = this.env.ELENCO.getByName('tutti'), n = nomeUnico(c.nome); await (via ? e.togli(n) : e.metti(n, c.nome, c.nato)); } catch (x) { console.error('elenco', x.message); } }
  /* dopo 8 errori di fila si aspetta un quarto d'ora */
  async controlla(campo, valore) {
    const c = await this.ctx.storage.get('conto'), e = (await this.ctx.storage.get('errori')) || { n: 0, fino: 0 }; if (e.fino > Date.now()) return { motivo: 'Troppi tentativi. Riprova fra un quarto d’ora.', stato: 429 };
    if (c && uguali(c[campo], await impronta(c.sale + valore))) { await this.ctx.storage.delete('errori'); return { c }; }
    if (c) { e.n++; if (e.n >= 8) { e.n = 0; e.fino = Date.now() + 15 * MINUTO; } await this.ctx.storage.put('errori', e); } return { motivo: campo === 'recupero' ? 'Nome o codice di recupero sbagliati.' : 'Nome o password sbagliati.', stato: 401 };
  }
  async entra({ chiave }) { const r = await this.controlla('impronta', chiave); return r.c ? this.apri() : r; }
  /* il codice vale una volta: insieme alla password nuova se ne riceve uno nuovo, e chi era dentro esce */
  async recupera({ recupero, chiave, nuovo }) { const r = await this.controlla('recupero', recupero); if (!r.c) return r; const sale = caso(); await this.ctx.storage.put('conto', { ...r.c, sale, impronta: await impronta(sale + chiave), recupero: await impronta(sale + nuovo) }); await this.ctx.storage.delete('sessioni'); return this.apri(); }
  async dentro(g) { const i = await impronta(String(g || '')); return ((await this.ctx.storage.get('sessioni')) || []).some((s) => uguali(s.i, i) && Date.now() - s.nata < DURATA); }
  async leggi(g) { if (!await this.dentro(g)) return { stato: 401, motivo: 'Sei uscito da questo account: entra di nuovo.' }; return { rev: (await this.ctx.storage.get('rev')) || 0, dati: JSON.parse((await this.ctx.storage.get('dati')) || 'null') }; }
  /* si scrive solo sopra quello che si è letto: due computer insieme non si cancellano i mazzi */
  async scrivi(g, base, dati) {
    const r = await this.leggi(g); if (r.stato) return r; if (base !== r.rev) return { ...r, stato: 409, motivo: 'Nel frattempo i dati sono cambiati.' };
    const t = JSON.stringify(dati); if (T.encode(t).length > PESO) return { stato: 413, motivo: 'Troppi dati da salvare.' }; await this.ctx.storage.put({ dati: t, rev: r.rev + 1 }); return { rev: r.rev + 1 };
  }
  async esci(g) { const i = await impronta(String(g || '')); await this.ctx.storage.put('sessioni', ((await this.ctx.storage.get('sessioni')) || []).filter((s) => !uguali(s.i, i))); return {}; }
  async elimina(g, chiave) { if (!await this.dentro(g)) return { stato: 401, motivo: 'Sei uscito da questo account: entra di nuovo.' }; const r = await this.controlla('impronta', chiave); if (!r.c) return { ...r, stato: r.stato === 401 ? 403 : r.stato, motivo: r.stato === 401 ? 'Password sbagliata.' : r.motivo }; await this.segna(r.c, true); await this.ctx.storage.deleteAll(); return {}; }
}

/* chi si è registrato: solo nome e giorno. Niente password, indirizzi o luoghi */
export class Elenco extends DurableObject {
  constructor(ctx, env) { super(ctx, env); ctx.storage.sql.exec('CREATE TABLE IF NOT EXISTS conti (chi TEXT PRIMARY KEY, nome TEXT NOT NULL, nato INTEGER NOT NULL)'); }
  metti(chi, nome, nato) { this.ctx.storage.sql.exec('INSERT OR REPLACE INTO conti VALUES (?, ?, ?)', chi, nome, nato); }
  togli(chi) { this.ctx.storage.sql.exec('DELETE FROM conti WHERE chi = ?', chi); }
  tutti() { const q = (x) => this.ctx.storage.sql.exec(x).toArray(); return { totale: q('SELECT COUNT(*) AS n FROM conti')[0].n, conti: q('SELECT nome, nato FROM conti ORDER BY nato DESC LIMIT 2000') }; }
}

/* quante volte un indirizzo può provare una cosa in un certo tempo; poi si cancella da solo */
export class Freno extends DurableObject {
  async passa(cosa, quante, ms) { const o = Date.now(), l = ((await this.ctx.storage.get(cosa)) || []).filter((t) => o - t < ms); if (l.length >= quante) return false; l.push(o); await this.ctx.storage.put(cosa, l); if (!await this.ctx.storage.getAlarm()) await this.ctx.storage.setAlarm(o + 60 * MINUTO); return true; }
  async alarm() { await this.ctx.storage.deleteAll(); }
}

/* una stanza: passa i messaggi, già cifrati, dall'altra parte. Non li legge e non li conserva */
export class Stanza extends DurableObject {
  constructor(ctx, env) { super(ctx, env); ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('p', 'p')); }
  fetch(r) {
    const lato = new URL(r.url).pathname.slice(-1); if (this.ctx.getWebSockets(lato).length >= 4) return no('Stanza piena.', 429);
    const { 0: fuori, 1: qui } = new WebSocketPair(); this.ctx.acceptWebSocket(qui, [lato]); qui.serializeAttachment(lato); return new Response(null, { status: 101, webSocket: fuori });
  }
  webSocketMessage(w, m) { if (typeof m === 'string' || m.byteLength > 65536) return; for (const x of this.ctx.getWebSockets(w.deserializeAttachment() === 'o' ? 'e' : 'o')) try { x.send(m); } catch { /* si sta chiudendo */ } }
  webSocketClose(w) { try { w.close(); } catch { /* già chiuso */ } }
}

export default {
  async fetch(r, env) {
    const u = new URL(r.url), via = `${r.method} ${u.pathname}`; if (r.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    if (via === 'GET /vivo') return dico({ paesaggio: 1 });
    const st = /^\/stanza\/([0-9a-f]{32})\/[oe]$/.exec(u.pathname); const freno = env.FRENI.getByName(r.headers.get('CF-Connecting-IP') || 'locale'), basta = () => no('Troppe richieste da qui. Riprova più tardi.', 429);
    if (st) { if (r.headers.get('Upgrade') !== 'websocket') return no('Qui si parla solo con WebSocket.', 426); return env.STANZE.getByName(st[1]).fetch(r); }
    /* l'elenco esiste solo se chi gestisce il server ha messo la sua chiave (un «Secret» di Cloudflare, mai nel codice) */
    if (u.pathname === '/elenco' && env.CHIAVE_ELENCO) {
      if (r.method === 'GET') return new Response(PAGINA, { headers: TESTATE }); if (r.method !== 'POST') return no('Qui non c’è niente.', 404); if (!await freno.passa('elenco', 10, 15 * MINUTO)) return basta();
      let k; try { k = JSON.parse((await r.text()).slice(0, 1000)).chiave; } catch { return no('Richiesta non valida.'); } if (typeof k !== 'string' || !uguali(await impronta(k), await impronta(env.CHIAVE_ELENCO))) return no('Chiave sbagliata.', 401); return Response.json(await env.ELENCO.getByName('tutti').tutti(), { headers: { 'Cache-Control': 'no-store' } });
    }
    if (!u.pathname.startsWith('/conto')) return no('Qui non c’è niente.', 404);
    if (Number(r.headers.get('Content-Length') || 0) > PESO + 2000) return no('Troppi dati.', 413);
    let b = {}; if (r.method !== 'GET') { try { b = JSON.parse(await r.text()) || {}; } catch { return no('Richiesta non valida.'); } }
    const esito = ({ stato, ...x }) => dico(x, stato || 200), g = (r.headers.get('Authorization') || '').replace(/^Bearer /, '');
    let scritto = b.nome; if (scritto === undefined) { try { scritto = decodeURIComponent(r.headers.get('X-Conto') || ''); } catch { scritto = ''; } } const n = nomeUnico(scritto);
    if (!n) return no('Il nome deve avere da 3 a 16 lettere o numeri, senza spazi.'); const conto = env.CONTI.getByName(n), buona = (...c) => c.every((x) => typeof x === 'string' && CHIAVE.test(x));
    switch (via) {
      case 'POST /conto/nuovo': if (!buona(b.chiave, b.recupero)) return no('Richiesta non valida.'); if (!await freno.passa('nuovo', 6, 60 * MINUTO)) return basta(); return esito(await conto.crea({ nome: String(b.nome).normalize('NFKC').trim(), chiave: b.chiave, recupero: b.recupero }));
      case 'POST /conto/entra': if (!buona(b.chiave)) return no('Richiesta non valida.'); if (!await freno.passa('entra', 40, 15 * MINUTO)) return basta(); return esito(await conto.entra({ chiave: b.chiave }));
      case 'POST /conto/recupera': if (!buona(b.chiave, b.recupero, b.nuovo)) return no('Richiesta non valida.'); if (!await freno.passa('entra', 40, 15 * MINUTO)) return basta(); return esito(await conto.recupera(b));
      case 'POST /conto/esci': return esito(await conto.esci(g));
      case 'GET /conto/dati': return esito(await conto.leggi(g));
      case 'PUT /conto/dati': if (!b.dati || typeof b.dati !== 'object') return no('Richiesta non valida.'); return esito(await conto.scrivi(g, b.base, b.dati));
      case 'DELETE /conto': if (!buona(b.chiave)) return no('Richiesta non valida.'); return esito(await conto.elimina(g, b.chiave));
      default: return no('Qui non c’è niente.', 404);
    }
  },
};
