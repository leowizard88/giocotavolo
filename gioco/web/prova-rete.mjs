// node --test prova-rete.mjs      il servizio che collega i giocatori può non rispondere mai: chi gioca deve saperlo
// entro pochi secondi, non restare su "Apro la stanza…". Qui PeerJS è sostituito da uno che tace finché non glielo si dice.
import assert from 'node:assert/strict';
import { afterEach, beforeEach, mock, test } from 'node:test';
import { build } from 'esbuild';

globalThis.location = { search: '' }; globalThis.addEventListener ??= () => {}; globalThis.removeEventListener ??= () => {};
globalThis.ponte = globalThis.ultimo = null;
globalThis.PeerFinto = class { constructor() { this.su = {}; this.open = false; globalThis.ultimo = this; } on(t, f) { (this.su[t] ??= []).push(f); } di(t, x) { if (t === 'open') this.open = true; (this.su[t] || []).forEach((f) => f(x)); } connect() { return new globalThis.PeerFinto(); } destroy() { this.distrutto = true; } };
const finto = { name: 'peer finto', setup(b) { b.onResolve({ filter: /^peerjs$/ }, () => ({ path: 'peerjs', namespace: 'finto' })); b.onResolve({ filter: /ponte\.js$/ }, () => ({ path: 'ponte', namespace: 'finto' })); b.onLoad({ filter: /.*/, namespace: 'finto' }, (x) => x.path === 'ponte' ? { contents: 'export const apriPonte = (...a) => globalThis.pontefinto(...a);' } : ({ contents: 'export const Peer = globalThis.PeerFinto;' })); } };
globalThis.pontefinto = (codice, ospita, su) => (globalThis.ponte = { codice, ospita, su, chiudi() { this.chiuso = true; } });
const b = await build({ entryPoints: [new URL('./src/gioco/rete.js', import.meta.url).pathname], bundle: true, write: false, format: 'esm', plugins: [finto] });
const { creaStanza, entraInStanza, ATTESA, DIRETTO } = await import('data:text/javascript;base64,' + Buffer.from(b.outputFiles[0].text).toString('base64'));
const TACE = 'Il servizio che collega i giocatori non risponde. Controlla la connessione.', NESSUNA = 'Nessuna stanza con questo codice.';
const filo = () => ({ su: {}, open: true, detti: [], on(t, f) { (this.su[t] ??= []).push(f); }, di(t, x) { (this.su[t] || []).forEach((f) => f(x)); }, send(x) { this.detti.push(x); }, close() { this.chiuso = true; } });
const ascolta = (f) => { const v = []; for (const t of ['errore', 'pronta', 'arrivato', 'perso']) f.quando(t, (x) => v.push(x ? t + ': ' + x : t)); return v; };

beforeEach(() => { mock.timers.enable({ apis: ['setTimeout', 'setInterval', 'Date'] }); globalThis.ponte = globalThis.ultimo = null; }); afterEach(() => mock.timers.reset());
test('chi crea la stanza: se tacciono tutte e due le strade riceve un avviso solo, e tutto si chiude', () => {
  const f = creaStanza('ABCDE'), v = ascolta(f), peer = ultimo; mock.timers.tick(ATTESA - 1); assert.deepEqual(v, []); mock.timers.tick(1); assert.deepEqual(v, ['errore: ' + TACE]); mock.timers.tick(ATTESA * 3); assert.equal(v.length, 1); assert.ok(f.chiuso && peer.distrutto && ponte.chiuso);
});
test('chi crea la stanza: basta una strada, e può aspettare quanto serve', () => {
  for (const viva of ['diretta', 'inoltro']) { const f = creaStanza('ABCDE'), v = ascolta(f); mock.timers.tick(2000); if (viva === 'diretta') ultimo.di('open'); else { ultimo.di('error', { type: 'network' }); ponte.su.pronta(); } mock.timers.tick(ATTESA * 20); assert.deepEqual(v, ['pronta'], viva); assert.ok(!f.chiuso); f.chiudi(); }
});
test('chi entra: quando il diretto non riesce passa da solo all’inoltro, subito se c’è un errore', () => {
  const f = entraInStanza('abcde'), v = ascolta(f), peer = ultimo; mock.timers.tick(DIRETTO - 1); assert.equal(ponte, null); mock.timers.tick(1); assert.equal(ponte.codice, 'ABCDE'); assert.equal(ponte.ospita, false); mock.timers.tick(400); assert.ok(peer.distrutto);
  ponte.su.pronta(); ponte.su.aperta(Object.assign(filo(), { ponte: true })); assert.deepEqual(v, ['arrivato']); mock.timers.tick(ATTESA + 1); assert.deepEqual(v, ['arrivato']); f.chiudi();
  const g = entraInStanza('ABCDE'); globalThis.ponte = null; ultimo.di('error', { type: 'peer-unavailable' }); assert.ok(ponte); g.chiudi();
});
test('chi entra: se il diretto riesce l’inoltro non si apre', () => { const f = entraInStanza('ABCDE'), v = ascolta(f); let c; ultimo.connect = () => (c = filo()); ultimo.di('open'); c.di('open'); mock.timers.tick(DIRETTO + 10); assert.equal(ponte, null); assert.deepEqual(v, ['arrivato']); f.chiudi(); });
test('chi entra: codice sbagliato e servizi muti danno due avvisi diversi', () => { for (const [vivo, detto] of [[true, NESSUNA], [false, TACE]]) { const f = entraInStanza('ABCDE'), v = ascolta(f); mock.timers.tick(DIRETTO); if (vivo) ponte.su.pronta(); mock.timers.tick(ATTESA); assert.deepEqual(v, ['errore: ' + detto]); assert.ok(f.chiuso); } });
test('chi ospita accetta un solo giocatore, da qualunque strada arrivi', () => {
  const f = creaStanza('ABCDE'), v = ascolta(f), a = filo(), z = filo(); ponte.su.pronta(); ultimo.di('open'); ultimo.di('connection', a); a.di('open'); assert.ok(ponte.occupato); ponte.su.aperta(z); assert.ok(z.chiuso); assert.deepEqual(v, ['pronta', 'arrivato']); f.chiudi();
});
test('chi esce prima non riceve avvisi in ritardo', () => { for (const apri of [creaStanza, entraInStanza]) { const f = apri('ABCDE'), v = ascolta(f); f.chiudi(); mock.timers.tick(ATTESA * 3); assert.deepEqual(v, []); } });
test('se l’altro smette di farsi sentire lo si dice una volta', () => { const f = creaStanza('ABCDE'), v = ascolta(f), a = filo(); ultimo.di('connection', a); a.di('open'); mock.timers.tick(12000); a.di('data', '{"tipo":"polso"}'); mock.timers.tick(12000); assert.deepEqual(v, ['arrivato']); mock.timers.tick(20000); assert.deepEqual(v, ['arrivato', 'perso']); });
