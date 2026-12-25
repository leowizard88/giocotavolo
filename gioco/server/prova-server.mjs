// npm run prova      il server vero (stesso motore di Cloudflare, workerd) con il codice vero del gioco dall'altra parte.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { after, before, beforeEach, test } from 'node:test';
import { spawn } from 'node:child_process';
import { build } from 'esbuild';
import os from 'node:os';
import path from 'node:path';
const porta = 20000 + Math.floor(Math.random() * 20000), casa = fs.mkdtempSync(path.join(os.tmpdir(), 'paesaggio-server-')), qui = new URL('.', import.meta.url).pathname;
const mf = spawn(process.execPath, [qui + 'node_modules/wrangler/bin/wrangler.js', 'dev', '--local', '--ip', '127.0.0.1', '--port', String(porta), '--inspector-port', '0', '--persist-to', casa, '--show-interactive-dev-session=false', '--var', 'MINUTO_PARTITA:1', '--var', 'CAVEAU_PROVA:[{"id":"icona","prezzo":40000,"carte":[]}]', '--var', 'CODICI:{"PROVA":"infiniti","BASTA":"zero"}', '--var', 'CHIAVE_ELENCO:chiave-di-prova-lunga'], { cwd: qui, detached: true, env: { ...process.env, WRANGLER_SEND_METRICS: 'false', WRANGLER_HIDE_BANNER: 'true' } }); let detto = ''; for (const x of [mf.stdout, mf.stderr]) x.on('data', (d) => { detto += d; });
const pronto = async () => { const u = `http://127.0.0.1:${porta}`; for (let i = 0; i < 150; i++) { if (await fetch(u + '/vivo').then((r) => r.ok, () => false)) return u; await new Promise((r) => setTimeout(r, 200)); } throw new Error('il server non parte: ' + detto); };
/* il codice del gioco, impacchettato come nel gioco vero */
const gioco = async () => { const web = path.join(qui, '../web/src/gioco/'), r = await build({ stdin: { contents: "export * as C from './conto.js'; export * as M from './mazzi.js'; export * as P from './ponte.js'; export * as R from './rubini.js'; export * as Q from './raccolta.js';", resolveDir: web }, bundle: true, write: false, format: 'esm', loader: { '.webp': 'dataurl' } }); return import('data:text/javascript;base64,' + Buffer.from(r.outputFiles[0].text).toString('base64')); };
let url, C, M, P, R, Q, memoria = new Map(), ip = 0; globalThis.localStorage = { getItem: (k) => memoria.get(k) ?? null, setItem: (k, v) => memoria.set(k, String(v)), removeItem: (k) => memoria.delete(k) };
/* ogni prova viene da un indirizzo suo, se no il freno le ferma */
const vero = globalThis.fetch; globalThis.fetch = (u, o = {}) => vero(u, { ...o, headers: { ...o.headers, 'CF-Connecting-IP': '10.0.0.' + ip } });
before(async () => { url = await pronto(); globalThis.location = { search: '?server=' + encodeURIComponent(url) }; ({ C, M, P, R, Q } = await gioco()); }); after(() => { try { process.kill(-mf.pid); } catch { /* già fermo */ } fs.rmSync(casa, { recursive: true, force: true }); }); beforeEach(() => { ip++; memoria = new Map(); });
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

/* ---- rubini, bustine, partite premiate ---- */
const giocatore = async (nome, rete) => { const m = new Map(), g = { con: async (f) => { su(m); ip = rete; return f(); } }; await g.con(() => C.registra(nome, 'segretissima')); return g; };
const partita = async (cod, a, b, da = {}, db = da) => { const pa = await a.con(() => C.partitaPremiata(cod, 'o')); await pa.iscritto; const pb = await b.con(() => C.partitaPremiata(cod, 'e')); await pb.iscritto; await new Promise((r) => setTimeout(r, 200)); const base = { vince: 'o', resa: null, turni: 14, carte: { o: 9, e: 9 } }, fa = da && a.con(() => pa.fine({ ...base, ...da })); await new Promise((r) => setTimeout(r, 60)); const fb = db && b.con(() => pb.fine({ ...base, ...db })); return Promise.all([fa, fb]); };
const quanti = (g) => g.con(() => C.Borsa.borsa()).then((r) => r.borsa.rubini);
test('una partita online premia tutti e due, chi vince di più, una volta sola', async () => { const a = await giocatore('Vinci', 101), b = await giocatore('Perdi', 102), [x, y] = await partita('AAAA1', a, b); assert.deepEqual([x.rubini, y.rubini], [R.VITTORIA, R.SCONFITTA]); assert.deepEqual([await quanti(a), await quanti(b)], [R.VITTORIA, R.SCONFITTA]); });
test('chi si arrende, chi passa sempre e chi gioca dalla stessa rete non prende niente', async () => {
  const a = await giocatore('Reso1', 111), b = await giocatore('Reso2', 112), c = await giocatore('Reso3', 111); let [x, y] = await partita('AAAA2', a, b, { resa: 'e' }); assert.deepEqual([x.rubini, y.rubini], [R.VITTORIA, 0]); [x, y] = await partita('AAAA3', a, b, { carte: { o: 9, e: 1 } }); assert.equal(y.rubini, 0); [x, y] = await partita('AAAA4', a, c); assert.deepEqual([x.rubini, y.rubini], [0, 0]); assert.match(x.perche, /stessa rete/);
});
test('chi racconta di aver vinto quando ha perso non ci guadagna; se l’altro sparisce il premio arriva lo stesso', async () => { const a = await giocatore('Vero1', 121), b = await giocatore('Bugia', 122); let [x, y] = await partita('AAAA5', a, b, {}, { vince: 'e' }); assert.deepEqual([x.rubini, y.rubini], [R.SCONFITTA, R.SCONFITTA]); [x] = await partita('AAAA6', a, b, { resa: 'e' }, null); assert.equal(x.rubini, R.VITTORIA); });
test('se l’iscrizione tarda e intanto cambia l’account, il premio va a chi ha giocato', async () => {
  const a = await giocatore('Lento1', 141), b = await giocatore('Lento2', 142), prima = globalThis.fetch; let via; const attesa = new Promise((r) => { via = r; });
  globalThis.fetch = async (u, o) => { if (/conto.partita$/.test(String(u)) && JSON.parse(o.body).lato === 'o') await attesa; return prima(u, o); };
  try {
    const x = { vince: 'o', resa: null, turni: 14, carte: { o: 9, e: 9 } }, pa = await a.con(() => C.partitaPremiata('AAAA8', 'o')); await new Promise((r) => setTimeout(r, 100)); const pb = await b.con(() => C.partitaPremiata('AAAA8', 'e')); await pb.iscritto;
    const fa = pa.fine(x); ip = 141; via(); await pa.iscritto; const r = await Promise.all([fa, pb.fine(x)]); assert.ok(r[0].borsa && r[1].borsa, JSON.stringify(r)); assert.equal(await a.con(() => C.Borsa.borsa().then((y) => y.borsa.rubini)), r[0].rubini);
  } finally { globalThis.fetch = prima; via(); }
});
test('dopo cinque partite con lo stesso avversario, nella stessa stanza, basta', async () => { const a = await giocatore('Amico1', 131), b = await giocatore('Amico2', 132), l = []; for (let i = 0; i < 6; i++) l.push((await partita('AAAA7', a, b))[0].rubini); assert.deepEqual(l, [2000, 2000, 2000, 2000, 2000, 0]); assert.equal(await quanti(a), 10000);
  await a.con(async () => { const c = await C.Borsa.compra(); assert.deepEqual([c.borsa.rubini, c.borsa.buste], [0, 1]); await rifiuta(C.Borsa.compra(), 402, /abbastanza/); const r = await C.Borsa.apri(); assert.equal(r.trovate.length, 12); assert.equal(r.borsa.buste, 0); await rifiuta(C.Borsa.apri(), 409); assert.deepEqual((await C.Borsa.borsa()).borsa, r.borsa); }); });
test('i codici: li sa solo il server, e non si indovinano a raffica', async () => { const a = await giocatore('Codice', 141); await a.con(async () => { assert.equal((await C.Borsa.riscatta(' prova ')).borsa.infiniti, true); await C.Borsa.compra(); const z = await C.Borsa.riscatta('BASTA'); assert.deepEqual([z.borsa.infiniti, z.borsa.rubini, z.borsa.buste], [false, 0, 1]); await rifiuta(C.Borsa.riscatta('constructor'), 404); let e; for (let i = 0; i < 25; i++) e = await C.Borsa.riscatta('x' + i).catch((y) => y.stato); assert.equal(e, 429); }); });
test('senza account niente borsa, e dal salvataggio dei mazzi non ci si regala niente', async () => { su(new Map()); await rifiuta(C.Borsa.borsa(), 401); const a = await giocatore('Furbo', 151); await a.con(async () => { const io = C.chiSono(); await manda('PUT', '/conto/dati', JSON.stringify({ base: 0, dati: { mazzi: [], tolti: {}, borsa: { rubini: 999999 } } }), { Authorization: 'Bearer ' + io.gettone, 'X-Conto': 'Furbo' }); }); assert.equal(await quanti(a), 0); });
test('il Caveau: un set si paga intero, una volta sola, e solo se esiste', async () => { const a = await giocatore('Caveau1', 161); await a.con(async () => { await rifiuta(C.Borsa.compraSet('icona'), 402); await C.Borsa.riscatta('PROVA'); assert.deepEqual((await C.Borsa.compraSet('icona')).borsa.caveau, ['icona']); await rifiuta(C.Borsa.compraSet('icona'), 409); await rifiuta(C.Borsa.compraSet('boh'), 404); }); });
test('le carte trovate seguono l’account: ci sono appena entri da un altro computer, e uscendo spariscono da qui', async () => {
  const uno = new Map(), due = new Map(); su(uno); await C.registra('Segue', 'segretissima'); await C.Borsa.riscatta('PROVA'); await Q.compra(); await Q.apri(); const mie = Q.stato().carte; assert.ok(Object.keys(mie).length >= 11);
  su(due); assert.deepEqual(Q.stato().carte, {}); await C.entra('Segue', 'segretissima'); assert.deepEqual(Q.stato().carte, mie); await C.esci(); assert.deepEqual([Q.stato().carte, Q.stato().infiniti], [{}, false]);
  await C.registra('Altro', 'segretissima'); assert.deepEqual([Q.stato().carte, Q.stato().rubini], [{}, 0]);
});
