// Ogni carta del catalogo ha tutto quello che il gioco mostra: illustrazione nelle tre misure, colore, modello sul tavolo, rarità e parole spiegate.
import { build } from 'esbuild'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process'; import { test } from 'node:test'; import { fileURLToPath } from 'node:url';
const QUI = path.dirname(fileURLToPath(import.meta.url)), j = (f) => JSON.parse(fs.readFileSync(path.join(QUI, 'src/dati', f + '.json'))), c_e = (f) => fs.existsSync(path.join(QUI, f));
const { carte } = JSON.parse(execFileSync('python3', ['-c', 'import json, sessione; print(json.dumps(sessione.catalogo()))'], { cwd: path.join(QUI, '../motore'), env: { ...process.env, PYTHONPATH: path.join(QUI, '../../simulatore2'), PYTHONDONTWRITEBYTECODE: '1' }, maxBuffer: 1e8 }));
const ARTE = j('arte'), RILIEVI = j('rilievi'), COLORI = j('carte'), RARITA = j('rarita'), BUSTINE = j('bustine'), VARIANTI = j('varianti'), seconda = carte.filter((c) => c.edizione === 2);
const pacco = async (contents) => { const r = await build({ stdin: { contents, resolveDir: QUI }, bundle: true, format: 'esm', write: false, loader: { '.webp': 'empty', '.png': 'empty', '.woff2': 'empty' }, logLevel: 'error' }); return import('data:text/javascript;base64,' + Buffer.from(r.outputFiles[0].text).toString('base64')); };
const senza = (l, f) => l.filter((c) => !f(c)).map((c) => c.nome ?? c);

test('ogni carta e ogni variante ha l’illustrazione grande, la miniatura e il rilievo', () => {
  for (const n of [...carte.map((c) => c.nome), ...VARIANTI.map((n) => n + ' ★')]) { const a = ARTE[n]; assert.ok(a, 'senza illustrazione: ' + n); for (const k of 'gpr') assert.ok(c_e(`arte/${a.f}.${k}.webp`), `${n}: manca arte/${a.f}.${k}.webp`); assert.ok(RILIEVI[a.f], 'senza rilievo: ' + n); }
});
test('ogni carta ha il colore per il tavolo, e le Leggendarie lo sanno', () => { assert.deepEqual(senza(carte, (c) => COLORI[c.nome]), []); assert.deepEqual(senza(carte, (c) => !!COLORI[c.nome].l === c.leggendaria), []); });
test('ogni Creatura, Struttura e Terreno ha il suo modello', async () => {
  globalThis.window = globalThis; const { haCreatura, LUOGHI } = await pacco("export { haCreatura } from './src/tre/creatura.js'; export { LUOGHI } from './src/tre/scene/luoghi.js';");
  assert.deepEqual(senza(carte.filter((c) => ['Creatura', 'Struttura'].includes(c.tipo)), (c) => haCreatura(c.nome)), []); assert.deepEqual(senza(carte.filter((c) => c.tipo === 'Terreno'), (c) => c.nome in LUOGHI), []);
});
test('Guerra di Morath: rarità, bustine e varianti dicono la stessa cosa del catalogo', () => {
  const daMazzo = seconda.filter((c) => !c.token); assert.equal(daMazzo.length, 115); assert.deepEqual(Object.keys(BUSTINE).sort(), daMazzo.map((c) => c.nome).sort());
  for (const c of daMazzo) { assert.deepEqual(BUSTINE[c.nome], [RARITA[c.nome], c.copie], c.nome); assert.equal(c.leggendaria, RARITA[c.nome] === 'Leggendaria', c.nome); }
  assert.deepEqual(VARIANTI.filter((n) => !seconda.some((c) => c.nome === n)), []); assert.deepEqual(carte.filter((c) => c.edizione === 1 && RARITA[c.nome]).map((c) => c.nome), []);
});
test('ogni parola chiave stampata su una carta, o nominata nel testo, è spiegata', async () => {
  const { SPIEGA, parole } = await pacco("export * from './src/gioco/parole.js';"), dette = (c) => new Set(parole(c).map((p) => p.nome));
  for (const c of carte) for (const k of c.keyword) assert.ok(SPIEGA[k] && dette(c).has(k), `${c.nome}: ${k}`);
  const forme = { Macina: /\bmacina\b/i, Studia: /\bstudi(a|o|ato)\b/i, 'Arti oscure': /\barti oscure\b/i, Psicologia: /\bpsicologia\b/i, Reliquia: /\breliqui[ae]\b/i, Trappola: /\btrappol[ae]\b/i, Sospesa: /\bSospend/, Incorruttibile: /\bIncorruttibil/, 'Questa lane': /\bquesta lane\b/, Qui: /\bqui\b/ };
  for (const k of ['Liminale', 'Corrotta', 'Rinforzo', 'Stratega', 'Resiliente', 'Follia', 'Insonnia', 'Benedetta', 'Pesante', 'Presagio', 'Cieca', 'Temporalizza', 'Sopravvivenza', 'Sinfonia', 'Radiazioni', 'Nuclearizzazione']) { assert.ok(SPIEGA[k], k); forme[k] = new RegExp(`\\b${k}\\b`); }
  for (const c of carte) for (const [k, r] of Object.entries(forme)) if (c.nome !== k && r.test(c.testo)) assert.ok(dette(c).has(k), `${c.nome} nomina ${k} e non lo spiega`);
});
