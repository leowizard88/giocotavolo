// node --test prova-suoni.mjs      ogni momento del gioco ha il suo suono: nessun nome senza file, nessun file che non si sente mai,
// e il lettore dei suoni non ripete due volte di fila la stessa variante. L'audio qui è finto: conta solo che cosa viene suonato.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { test } from 'node:test';
import { build } from 'esbuild';

const QUI = path.dirname(new URL(import.meta.url).pathname), leggi = (f) => fs.readFileSync(path.join(QUI, f), 'utf8');
const ELENCO = JSON.parse(leggi('src/dati/suoni.json')), ELEMENTI = ['sangue', 'mente', 'luce', 'meccanico', 'botanico', 'generico'];
const nomiFile = (n) => (ELENCO[n] > 1 ? Array.from({ length: ELENCO[n] }, (_, i) => `${n}-${i + 1}.mp3`) : [`${n}.mp3`]);

test('i file sono esattamente quelli dell’elenco, in mp3 e leggeri', () => {
  const attesi = Object.keys(ELENCO).flatMap(nomiFile).sort(), veri = fs.readdirSync(path.join(QUI, 'suoni')).filter((f) => f !== 'FONTI.md').sort(); assert.deepEqual(veri, attesi);
  let peso = 0; for (const f of veri) { const b = fs.readFileSync(path.join(QUI, 'suoni', f)); peso += b.length; assert.ok((b[0] === 0xff && (b[1] & 0xe0) === 0xe0) || b.subarray(0, 3).toString() === 'ID3', f); } assert.ok(peso < 6e6, `${peso} byte`);
});

test('ogni suono chiamato nel codice esiste, e ogni suono dell’elenco è chiamato da qualche parte', () => {
  const usati = new Set(), file = (d) => fs.readdirSync(path.join(QUI, d), { withFileTypes: true }).flatMap((x) => (x.isDirectory() ? file(`${d}/${x.name}`) : x.name.endsWith('.js') ? [`${d}/${x.name}`] : []));
  for (const f of file('src')) {
    const t = leggi(f);
    for (const m of t.matchAll(/(?:suona|suono\?\.)\(([^;]*?)\)/g)) for (const n of m[1].split('{')[0].replace(/=== '[^']*'/g, '').matchAll(/'([a-z-]+)'/g)) usati.add(n[1]);
    for (const m of t.matchAll(/perElemento\('([a-z]+)'/g)) { usati.delete(m[1]); ELEMENTI.forEach((e) => usati.add(`${m[1]}-${e}`)); }
    if (/'entra-' \+ taglia\(/.test(t)) { usati.delete('entra-'); ['piccola', 'media', 'grande'].forEach((x) => usati.add(`entra-${x}`)); }
  }
  assert.deepEqual([...usati].filter((n) => !ELENCO[n]), [], 'chiamati ma senza file'); assert.deepEqual(Object.keys(ELENCO).filter((n) => !usati.has(n)), [], 'mai suonati');
});

// ---- il lettore, con un audio finto ----
const suonati = []; let adesso = 0;
const nodo = (x = {}) => ({ connect: (y) => y, gain: { value: 1 }, pan: { value: 0 }, ...x });
globalThis.localStorage = { d: {}, getItem(k) { return this.d[k] ?? null; }, setItem(k, v) { this.d[k] = String(v); } };
globalThis.AudioContext = class { state = 'running'; destination = nodo(); get currentTime() { return adesso; } createGain() { return nodo(); } createStereoPanner() { return nodo(); }
  createDynamicsCompressor() { return nodo(Object.fromEntries(['threshold', 'knee', 'ratio', 'attack', 'release'].map((k) => [k, { value: 0 }]))); }
  createBufferSource() { return nodo({ start(_, da) { suonati.push({ file: this.buffer.file, da }); } }); }
  async decodeAudioData(b) { const c = new Float32Array(4410); c.fill(0.5, 1102); return { file: b.file, sampleRate: 44100, length: 4410, numberOfChannels: 1, getChannelData: () => c }; } };
globalThis.fetch = async (f) => ({ ok: true, arrayBuffer: async () => ({ file: path.basename(f) }) });
const b = await build({ entryPoints: [path.join(QUI, 'src/suoni.js')], bundle: true, write: false, format: 'esm' });
const { accendi, perElemento, pulsante, suona, taglia, volume } = await import('data:text/javascript;base64,' + Buffer.from(b.outputFiles[0].text).toString('base64'));
const respiro = () => new Promise((si) => setTimeout(si, 5));

test('prima del primo tocco non suona niente; poi sì, saltando il silenzio iniziale del file', async () => {
  suona('colpo'); await respiro(); assert.equal(suonati.length, 0); accendi(); suona('colpo'); await respiro(); assert.equal(suonati.length, 1); assert.match(suonati[0].file, /^colpo-\d\.mp3$/); assert.ok(suonati[0].da > 0.02 && suonati[0].da < 0.025, String(suonati[0].da));
});
test('la stessa variante non capita mai due volte di fila', async () => {
  suonati.length = 0; for (let i = 0; i < 60; i++) { adesso += 1; suona('pesca'); await respiro(); } assert.equal(suonati.length, 60); assert.ok(new Set(suonati.map((x) => x.file)).size === ELENCO.pesca); for (let i = 1; i < 60; i++) assert.notEqual(suonati[i].file, suonati[i - 1].file);
});
test('due richieste uguali nello stesso istante fanno un suono solo, due diverse ne fanno due', async () => { suonati.length = 0; adesso += 1; suona('danno'); suona('danno'); suona('morte'); await respiro(); assert.equal(suonati.length, 2); });
test('le gemme chiedono la loro nota, e le note si sommano', async () => { suonati.length = 0; adesso += 1; suona('mana', { quale: 0 }); suona('mana', { quale: 6 }); await respiro(); assert.deepEqual(suonati.map((x) => x.file), ['mana-1.mp3', 'mana-2.mp3']); });
test('a volume zero non suona niente', async () => { suonati.length = 0; adesso += 1; volume(0); suona('colpo'); await respiro(); assert.equal(suonati.length, 0); volume(0.7); });
test('la voce segue l’elemento della carta, il passo la sua stazza', () => {
  assert.equal(perElemento('magia', { identita: ['Mente', 'Luce'] }), 'magia-mente'); assert.equal(perElemento('voce', { identita: [] }), 'voce-generico'); assert.equal(perElemento('voce', undefined), 'voce-generico');
  assert.deepEqual([[1, 1], [2, 1], [2, 3], [4, 4], [5, 5], [9, 9]].map(([attacco, vita]) => taglia({ attacco, vita })), ['piccola', 'piccola', 'media', 'media', 'grande', 'grande']);
});
test('nella versione a pacchi i suoni arrivano da un file solo, chiesto una volta', async () => {
  const p = await build({ entryPoints: [path.join(QUI, 'src/suoni.js')], bundle: true, write: false, format: 'esm', define: { __PACCHI__: '6' } }); const m = await import('data:text/javascript;base64,' + Buffer.from(p.outputFiles[0].text).toString('base64'));
  const vecchia = globalThis.fetch, dec = AudioContext.prototype.decodeAudioData, chiesti = []; const pacco = Object.fromEntries(Object.entries(ELENCO).flatMap(([n, k]) => Array.from({ length: k }, (_, i) => (k > 1 ? `${n}-${i + 1}` : n))).map((f) => [f, btoa(f)]));
  globalThis.fetch = async (f) => { chiesti.push(f); return { ok: true, json: async () => pacco }; }; AudioContext.prototype.decodeAudioData = async function (x) { return dec.call(this, { file: Buffer.from(x).toString() }); };
  try { suonati.length = 0; adesso += 1; m.accendi(); m.suona('vittoria'); m.suona('mana', { quale: 2 }); await respiro(); await respiro(); assert.deepEqual(chiesti, ['suoni.json']); assert.deepEqual(suonati.map((x) => x.file).sort(), ['mana-3', 'vittoria']); } finally { globalThis.fetch = vecchia; AudioContext.prototype.decodeAudioData = dec; }
});
test('i suoni della mano si scaricano all’apertura, così risponde già il primo clic', async () => {
  const m = await import('data:text/javascript;base64,' + Buffer.from(b.outputFiles[0].text + '\n// un’altra copia').toString('base64')); const vecchia = globalThis.fetch, chiesti = [];
  globalThis.fetch = async (f) => { chiesti.push(f); return vecchia(f); };
  try { suonati.length = 0; adesso += 1; m.anticipa(); await respiro(); assert.ok(chiesti.includes('suoni/tocco-1.mp3') && chiesti.includes('suoni/pesca-5.mp3')); assert.equal(suonati.length, 0); const n = chiesti.length; m.accendi(); m.suona('tocco'); await respiro(); assert.equal(suonati.length, 1); assert.equal(new Set(chiesti).size, chiesti.length); assert.ok(chiesti.length > n); } finally { globalThis.fetch = vecchia; }
});
test('un pulsante senza un suono suo fa «tocco», uno che ne ha già fatto partire uno no', async () => {
  await new Promise((si) => setTimeout(si, 60)); suonati.length = 0; adesso += 1; pulsante(); await respiro(); assert.match(suonati[0]?.file, /^tocco-/); assert.equal(suonati.length, 1);
  await new Promise((si) => setTimeout(si, 60)); adesso += 1; suona('scarta'); pulsante(); await respiro(); assert.equal(suonati.length, 2); assert.match(suonati[1].file, /^scarta-/);
});
