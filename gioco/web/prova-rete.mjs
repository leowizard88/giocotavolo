// node --test prova-rete.mjs      il servizio che collega i giocatori può non rispondere mai: chi gioca deve saperlo
// entro pochi secondi, non restare su "Apro la stanza…". Qui PeerJS è sostituito da uno che tace finché non glielo si dice.
import assert from 'node:assert/strict';
import { afterEach, beforeEach, mock, test } from 'node:test';
import { build } from 'esbuild';

globalThis.location = { search: '' }; globalThis.addEventListener ??= () => {}; globalThis.removeEventListener ??= () => {};
globalThis.PeerFinto = class { constructor() { this.su = {}; this.open = false; globalThis.ultimo = this; } on(t, f) { (this.su[t] ??= []).push(f); } di(t, x) { if (t === 'open') this.open = true; (this.su[t] || []).forEach((f) => f(x)); } connect() { return new globalThis.PeerFinto(); } destroy() { this.distrutto = true; } };
const finto = { name: 'peer finto', setup(b) { b.onResolve({ filter: /^peerjs$/ }, () => ({ path: 'peerjs', namespace: 'finto' })); b.onLoad({ filter: /.*/, namespace: 'finto' }, () => ({ contents: 'export const Peer = globalThis.PeerFinto;' })); } };
const b = await build({ entryPoints: [new URL('./src/gioco/rete.js', import.meta.url).pathname], bundle: true, write: false, format: 'esm', plugins: [finto] });
const { creaStanza, entraInStanza, ATTESA } = await import('data:text/javascript;base64,' + Buffer.from(b.outputFiles[0].text).toString('base64'));
const TACE = 'Il servizio che collega i giocatori non risponde. Controlla la connessione.';

beforeEach(() => mock.timers.enable({ apis: ['setTimeout'] })); afterEach(() => mock.timers.reset());
for (const [chi, apri] of [['chi crea la stanza', creaStanza], ['chi entra', entraInStanza]]) {
  test(`${chi}: se il servizio tace riceve un avviso solo, e il collegamento si chiude`, () => {
    const f = apri('ABCDE'), avvisi = [], peer = globalThis.ultimo; f.quando('errore', (t) => avvisi.push(t));
    mock.timers.tick(ATTESA - 1); assert.deepEqual(avvisi, []); mock.timers.tick(1); assert.deepEqual(avvisi, [TACE]);
    mock.timers.tick(ATTESA * 3); assert.equal(avvisi.length, 1); assert.ok(f.chiuso && peer.distrutto);
  });
}
test('se il servizio risponde, la stanza può aspettare l’altro giocatore quanto serve', () => {
  const f = creaStanza('ABCDE'), avvisi = []; f.quando('errore', (t) => avvisi.push(t)); mock.timers.tick(4000); globalThis.ultimo.di('open'); mock.timers.tick(ATTESA * 20); assert.deepEqual(avvisi, []); assert.ok(!f.chiuso);
});
test('chi esce prima non riceve avvisi in ritardo', () => { const f = creaStanza('ABCDE'), avvisi = []; f.quando('errore', (t) => avvisi.push(t)); f.chiudi(); mock.timers.tick(ATTESA * 3); assert.deepEqual(avvisi, []); });
