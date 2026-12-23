// node --test prova-ponte.mjs      la seconda strada del multiplayer: due giocatori che si parlano solo attraverso un inoltro.
// Qui l'inoltro è finto e dispettoso: perde messaggi, li raddoppia, cade a metà partita. E si controlla che non possa leggere niente.
import assert from 'node:assert/strict';
import { after, test } from 'node:test';
import { WebSocketServer } from 'ws';
import { apriPonte } from './src/gioco/ponte.js';
const aperti = []; after(() => aperti.forEach((x) => x.chiudi()));
async function inoltro({ perde = 0, raddoppia = 0 } = {}) {
  const s = new WebSocketServer({ port: 0, host: '127.0.0.1' }), chi = new Map(), letti = []; await new Promise((r) => s.on('listening', r)); let giro = 0;
  s.on('connection', (w) => w.on('message', (b) => { const t = b[0] >> 4; if (t === 1) w.send(Buffer.from([0x20, 2, 0, 0])); else if (t === 8) { let k = 1; while (b[k++] & 128); const n = b.readUInt16BE(k + 2); chi.set(w, b.subarray(k + 4, k + 4 + n).toString()); w.send(Buffer.from([0x90, 3, 0, 1, 0])); } else if (t === 3) { letti.push(b); giro++; if (perde && giro % perde === 0) return; let k = 1; while (b[k++] & 128); const a = b.subarray(k + 2, k + 2 + b.readUInt16BE(k)).toString(); for (const [x, y] of chi) if (y === a && x.readyState === 1) { x.send(b.subarray(0, 5)); x.send(b.subarray(5)); if (raddoppia) x.send(b); } } }));
  const o = { url: 'ws://127.0.0.1:' + s.address().port, letti, chi, tronca: () => s.clients.forEach((x) => x.terminate()), chiudi: () => { s.clients.forEach((x) => x.terminate()); s.close(); } }; aperti.push(o); return o;
}
const lato = (codice, ospita, url) => { const r = { avuti: [] }; r.aperta = new Promise((si) => { r.p = apriPonte(codice, ospita, { pronta: () => { r.pronta = true; }, aperta: (c) => { r.c = c; c.on('data', (d) => r.avuti.push(d)); c.on('close', () => { r.chiusa = true; }); si(r); } }, url); }); aperti.push(r.p); return r; };
const finche = async (f, ms = 15000) => { const t = Date.now(); while (!f()) { if (Date.now() - t > ms) throw new Error('mai: ' + f); await new Promise((r) => setTimeout(r, 20)); } };
const coppia = async (url, codice = 'ABCDE') => { const a = lato(codice, true, url), b = lato(codice, false, url); await Promise.all([a.aperta, b.aperta]); return [a, b]; };

test('i messaggi arrivano tutti, in ordine, nei due versi, anche quelli grandi', async () => {
  const s = await inoltro(), [a, b] = await coppia([s.url]); const grande = JSON.stringify(Array.from({ length: 30000 }, () => Math.random())); a.c.send('uno'); a.c.send(grande); a.c.send('tre'); b.c.send('è vero: “sì”');
  await finche(() => a.avuti.length === 1 && b.avuti.length === 3); assert.deepEqual(b.avuti, ['uno', grande, 'tre']); assert.deepEqual(a.avuti, ['è vero: “sì”']);
});
test('chi inoltra perde e raddoppia messaggi: ai giocatori arrivano una volta sola e in ordine', async () => {
  const s = await inoltro({ perde: 3, raddoppia: 1 }), [a, b] = await coppia([s.url]); const n = Array.from({ length: 25 }, (_, i) => 'm' + i); n.forEach((x) => a.c.send(x)); await finche(() => b.avuti.length >= 25); await new Promise((r) => setTimeout(r, 300)); assert.deepEqual(b.avuti, n);
});
test('un servizio spento non ferma niente; se cade l’altro a metà partita, si riprende', async () => {
  const s = await inoltro(), [a, b] = await coppia(['ws://127.0.0.1:9', s.url]); a.c.send('prima'); await finche(() => b.avuti.length === 1); s.tronca(); a.c.send('durante'); b.c.send('anch’io'); await finche(() => b.avuti.length === 2 && a.avuti.length === 1); assert.deepEqual(b.avuti, ['prima', 'durante']);
});
test('con due servizi vivi nessun messaggio arriva doppio', async () => { const s = await inoltro(), z = await inoltro(), [a, b] = await coppia([s.url, z.url]); a.c.send('x'); a.c.send('y'); await finche(() => b.avuti.length >= 2); await new Promise((r) => setTimeout(r, 300)); assert.deepEqual(b.avuti, ['x', 'y']); });
test('chi inoltra non legge né il codice né le mosse', async () => {
  const s = await inoltro(), [a, b] = await coppia([s.url], 'QWERT'); a.c.send('{"tipo":"pacchetto","mano":["Bomba mentale"]}'); await finche(() => b.avuti.length === 1); const t = Buffer.concat(s.letti).toString('latin1') + [...s.chi.values()].join(); for (const x of ['QWERT', 'pacchetto', 'Bomba', 'mano']) assert.ok(!t.includes(x), x);
});
test('un terzo con lo stesso codice non entra e non disturba; con un codice sbagliato non succede niente', async () => {
  const s = await inoltro(), [a, b] = await coppia([s.url]); const c = lato('ABCDE', false, [s.url]), d = lato('ZZZZZ', false, [s.url]); await new Promise((r) => setTimeout(r, 1900)); assert.ok(!c.c && !d.c); a.c.send('ancora qui'); await finche(() => b.avuti.length === 1);
});
test('la stanza aspetta: chi entra dopo trova chi ospita', async () => { const s = await inoltro(), a = lato('ABCDE', true, [s.url]); await finche(() => a.pronta); await new Promise((r) => setTimeout(r, 400)); const b = lato('ABCDE', false, [s.url]); await Promise.all([a.aperta, b.aperta]); });
test('chi chiude manda prima quello che aveva da dire', async () => { const s = await inoltro(), [a, b] = await coppia([s.url]); a.c.send('via'); a.c.close(); await finche(() => b.avuti.length === 1); assert.ok(a.chiusa); });
