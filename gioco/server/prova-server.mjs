// npm run prova      il server vero (stesso motore di Cloudflare, workerd) con il codice vero del gioco dall'altra parte.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { after, before, beforeEach, test } from 'node:test';
import { spawn } from 'node:child_process';
import { build } from 'esbuild';
import os from 'node:os';
import path from 'node:path';
const porta = 20000 + Math.floor(Math.random() * 20000), casa = fs.mkdtempSync(path.join(os.tmpdir(), 'paesaggio-server-')), qui = new URL('.', import.meta.url).pathname;
const mf = spawn(process.execPath, [qui + 'node_modules/wrangler/bin/wrangler.js', 'dev', '--local', '--ip', '127.0.0.1', '--port', String(porta), '--inspector-port', '0', '--persist-to', casa, '--show-interactive-dev-session=false', '--var', 'CHIAVE_ELENCO:chiave-di-prova-lunga'], { cwd: qui, detached: true, env: { ...process.env, WRANGLER_SEND_METRICS: 'false', WRANGLER_HIDE_BANNER: 'true' } }); let detto = ''; for (const x of [mf.stdout, mf.stderr]) x.on('data', (d) => { detto += d; });
const pronto = async () => { const u = `http://127.0.0.1:${porta}`; for (let i = 0; i < 150; i++) { if (await fetch(u + '/vivo').then((r) => r.ok, () => false)) return u; await new Promise((r) => setTimeout(r, 200)); } throw new Error('il server non parte: ' + detto); };
/* il codice del gioco, impacchettato come nel gioco vero */
const gioco = async () => { const web = path.join(qui, '../web/src/gioco/'), r = await build({ stdin: { contents: "export * as C from './conto.js'; export * as M from './mazzi.js'; export * as P from './ponte.js';", resolveDir: web }, bundle: true, write: false, format: 'esm', loader: { '.webp': 'dataurl' } }); return import('data:text/javascript;base64,' + Buffer.from(r.outputFiles[0].text).toString('base64')); };
let url, C, M, P, memoria = new Map(), ip = 0; globalThis.localStorage = { getItem: (k) => memoria.get(k) ?? null, setItem: (k, v) => memoria.set(k, String(v)), removeItem: (k) => memoria.delete(k) };
/* ogni prova viene da un indirizzo suo, se no il freno le ferma */
const vero = globalThis.fetch; globalThis.fetch = (u, o = {}) => vero(u, { ...o, headers: { ...o.headers, 'CF-Connecting-IP': '10.0.0.' + ip } });
before(async () => { url = await pronto(); globalThis.location = { search: '?server=' + encodeURIComponent(url) }; ({ C, M, P } = await gioco()); }); after(() => { try { process.kill(-mf.pid); } catch { /* già fermo */ } fs.rmSync(casa, { recursive: true, force: true }); }); beforeEach(() => { ip++; memoria = new Map(); });
const mazzo = (id, nome = id) => ({ id, nome, carte: ['Radura', 'Maiale'], terreno: 'Radura' }), nomi = () => M.miei().map((m) => m.nome).sort(), su = (m) => { memoria = m; };
const rifiuta = (p, stato, che) => assert.rejects(p, (e) => { assert.equal(e.stato, stato, e.message); if (che) assert.match(e.message, che); return true; });
const manda = (metodo, via, corpo, h = {}) => fetch(url + via, { method: metodo, headers: h, body: corpo });

test('i mazzi di un computer si ritrovano sull’altro, e quelli che c’erano già si aggiungono', async () => {
  const uno = new Map(), due = new Map(); su(uno); M.salva(mazzo('a')); const cod = await C.registra('Zoe', 'segretissima'); assert.match(cod, /^([A-Z0-9]{5}-){3}[A-Z0-9]{5}$/); assert.equal(C.chiSono().nome, 'Zoe');
  su(due); M.salva(mazzo('b')); await C.entra('zoe', 'segretissima'); assert.deepEqual(nomi(), ['a', 'b']); su(uno); await C.sincronizza(); assert.deepEqual(nomi(), ['a', 'b']);
});
test('vale l’ultima cosa fatta: modifica o eliminazione', async () => {
  const uno = new Map(), due = new Map(), pausa = () => new Promise((r) => setTimeout(r, 5)); su(uno); M.salva(mazzo('a')); M.salva(mazzo('b')); await C.registra('Ugo', 'segretissima'); su(due); await C.entra('Ugo', 'segretissima'); await pausa(); M.salva(mazzo('a', 'a nuovo')); M.elimina('b'); await C.sincronizza(); su(uno); await C.sincronizza(); assert.deepEqual(nomi(), ['a nuovo']);
});
test('password sbagliata, nome preso, nome non valido', async () => {
  await C.registra('Ada', 'segretissima'); su(new Map()); await rifiuta(C.entra('Ada', 'altra'), 401, /sbagliati/); await rifiuta(C.entra('Nessuno', 'segretissima'), 401, /sbagliati/); await rifiuta(C.registra('ADA', 'boh boh boh'), 409, /già preso/); for (const n of ['ab', 'con spazio', 'x'.repeat(17), '<b>ciao']) await rifiuta(C.registra(n, 'segretissima'), 400); assert.equal(C.chiSono(), null);
});
test('il server non riceve la password e non ne conserva la chiave', async () => {
  const visti = [], f = globalThis.fetch; globalThis.fetch = (u, o) => { visti.push(String(o?.body)); return f(u, o); }; try { await C.registra('Bea', 'parolachiara'); } finally { globalThis.fetch = f; } assert.ok(visti.length && !visti.join().includes('parolachiara'));
});
test('dopo troppi errori l’account si ferma un po’, anche per chi sa la password', async () => { await C.registra('Leo', 'segretissima'); su(new Map()); for (let i = 0; i < 8; i++) await rifiuta(C.entra('Leo', 'no' + i), 401); await rifiuta(C.entra('Leo', 'segretissima'), 429, /tentativi/); });
test('dallo stesso indirizzo non si creano account a raffica', async () => { const k = await C.chiave('x', 'y'); let r; for (let i = 0; i < 7; i++) r = await manda('POST', '/conto/nuovo', JSON.stringify({ nome: 'serie' + i, chiave: k, recupero: k })); assert.equal(r.status, 429); });
test('il codice di recupero cambia la password, vale una volta e fa uscire gli altri', async () => {
  const uno = new Map(), due = new Map(); su(uno); M.salva(mazzo('a')); const cod = await C.registra('Ivo', 'dimenticata'); su(due); const nuovo = await C.recupera('Ivo', cod.toLowerCase().replaceAll('-', ' '), 'ricordata'); assert.deepEqual(nomi(), ['a']); assert.notEqual(nuovo, cod); su(new Map()); await rifiuta(C.recupera('Ivo', cod, 'altra ancora'), 401); await rifiuta(C.entra('Ivo', 'dimenticata'), 401); await C.entra('Ivo', 'ricordata'); su(uno); await rifiuta(C.sincronizza(), 401); assert.equal(C.chiSono(), null); assert.deepEqual(nomi(), ['a']);
});
test('uscendo i mazzi restano nell’account; eliminandolo restano sul computer', async () => { M.salva(mazzo('a')); await C.registra('Pia', 'segretissima'); await C.esci(); assert.deepEqual([C.chiSono(), nomi()], [null, []]); await C.entra('Pia', 'segretissima'); assert.deepEqual(nomi(), ['a']); await rifiuta(C.elimina('sbagliata'), 403, /Password/); assert.equal(C.chiSono().nome, 'Pia'); });
test('eliminare l’account cancella tutto', async () => { M.salva(mazzo('a')); await C.registra('Gio', 'segretissima'); await C.elimina('segretissima'); assert.deepEqual([C.chiSono(), nomi()], [null, ['a']]); await rifiuta(C.entra('Gio', 'segretissima'), 401); await C.registra('Gio', 'un’altra persona'); });
test('due computer che salvano insieme non si cancellano niente', async () => { await C.registra('Mia', 'segretissima'); const io = C.chiSono(), h = { Authorization: 'Bearer ' + io.gettone, 'X-Conto': 'Mia' }, m = (id) => JSON.stringify({ base: 0, dati: { mazzi: [mazzo(id)], tolti: {} } }), l = await Promise.all(['p', 'q'].map((x) => manda('PUT', '/conto/dati', m(x), h))); assert.deepEqual(l.map((r) => r.status).sort(), [200, 409]); });
test('senza il gettone giusto non si legge e non si scrive; troppi dati si rifiutano', async () => {
  await C.registra('Rio', 'segretissima'); const io = C.chiSono(); for (const h of [{}, { 'X-Conto': 'Rio' }, { 'X-Conto': 'Rio', Authorization: 'Bearer ' + 'a'.repeat(64) }]) assert.ok((await manda('GET', '/conto/dati', undefined, h)).status >= 400); const grande = JSON.stringify({ base: 0, dati: { x: 'a'.repeat(301000) } }); assert.equal((await manda('PUT', '/conto/dati', grande, { 'X-Conto': 'Rio', Authorization: 'Bearer ' + io.gettone })).status, 413); assert.equal((await manda('POST', '/conto/entra', '{rotto')).status, 400);
});
test('dati storti arrivati dal server non entrano nel gioco', () => { const s = C.sano({ mazzi: [null, { id: '"><img>', nome: 'x', carte: [] }, { id: 'ok', nome: 'y'.repeat(99), carte: ['Maiale', 3, null] }, { id: 'z' }], tolti: { a: 'x', b: 2 } }); assert.deepEqual(s.mazzi.map((m) => [m.id, m.nome.length, m.carte]), [['ok', 60, ['Maiale']]]); assert.deepEqual(s.tolti, { b: 2 }); assert.deepEqual(C.sano(null), { mazzi: [], tolti: {} }); });
test('una partita passa dal server del gioco, nei due versi', async () => {
  const lato = (o) => { const r = { avuti: [] }; r.aperta = new Promise((si) => { r.p = P.apriPonte('ABCDE', o, { aperta: (c) => { r.c = c; c.on('data', (d) => r.avuti.push(d)); si(); } }, [url.replace('http', 'ws') + '/stanza']); }); return r; }; const a = lato(true), b = lato(false); await Promise.all([a.aperta, b.aperta]); const lungo = JSON.stringify(Array.from({ length: 20000 }, Math.random)); a.c.send(lungo); b.c.send('ciao'); const t = Date.now(); while ((!a.avuti.length || !b.avuti.length) && Date.now() - t < 8000) await new Promise((r) => setTimeout(r, 20)); assert.equal(b.avuti[0], lungo); assert.deepEqual(a.avuti, ['ciao']); a.p.chiudi(); b.p.chiudi();
});
test('l’elenco dei registrati si aggiorna da solo, ha solo nome e data, e senza la chiave non si vede', async () => {
  const elenco = async (chiave) => { const r = await manda('POST', '/elenco', JSON.stringify({ chiave })); return { stato: r.status, ...await r.json() }; }, cerca = (e, n) => e.conti.filter((c) => c.nome === n); const buona = 'chiave-di-prova-lunga', prima = await elenco(buona); assert.equal(prima.stato, 200);
  await C.registra('Elena', 'segretissima'); const dopo = await elenco(buona), [lei] = cerca(dopo, 'Elena'); assert.equal(dopo.totale, prima.totale + 1); assert.deepEqual(Object.keys(lei).sort(), ['nato', 'nome']); assert.ok(Math.abs(Date.now() - lei.nato) < 60000);
  await C.esci(); await C.entra('elena', 'segretissima'); assert.equal(cerca(await elenco(buona), 'Elena').length, 1); await C.elimina('segretissima'); assert.equal(cerca(await elenco(buona), 'Elena').length, 0);
  for (const k of ['sbagliata', '', null, 7]) { const r = await elenco(k); assert.deepEqual([r.stato, r.conti], [401, undefined]); }
});
test('la chiave dell’elenco non si indovina a raffica; la pagina non contiene nomi', async () => {
  const p = await manda('GET', '/elenco'); assert.equal(p.status, 200); assert.match(p.headers.get('content-type'), /text\/html/); assert.match(p.headers.get('content-security-policy'), /default-src 'none'/); assert.ok(!(await p.text()).includes('Zoe')); let r; for (let i = 0; i < 11; i++) r = await manda('POST', '/elenco', '{"chiave":"no"}'); assert.equal(r.status, 429);
});
