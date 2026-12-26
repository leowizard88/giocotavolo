// Le carte vestite del Caveau: il dipinto è dell'autore, ma costo, tipo, valori e testo devono essere quelli della carta vera.
import { diChi } from './src/gioco/dichi.js';
import { nomeDi, pezzi, setDi, vestiDi } from './src/vestiario.js';
import assert from 'node:assert/strict'; import test from 'node:test'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { execFileSync } from 'node:child_process'; import { pathToFileURL } from 'node:url'; import { build } from 'esbuild';
const leggi = (f) => JSON.parse(fs.readFileSync(new URL(f, import.meta.url))), SET = leggi('./src/dati/caveau.json'), ARTE = leggi('./src/dati/arte.json');
globalThis.addEventListener = () => {}; globalThis.document = { createElement: () => ({ dataset: {}, className: '', innerHTML: '', classList: { add() {} }, style: {} }) };
const r = await build({ entryPoints: [new URL('./src/carta.js', import.meta.url).pathname], bundle: true, write: false, format: 'esm', loader: { '.webp': 'dataurl', '.svg': 'dataurl' } });
const casa = fs.mkdtempSync(path.join(os.tmpdir(), 'caveau-')), file = path.join(casa, 'carta.mjs'); fs.writeFileSync(file, r.outputFiles[0].contents); const { carta } = await import(pathToFileURL(file)); fs.rmSync(casa, { recursive: true });
const CAT = new Map(JSON.parse(execFileSync('python3', ['-B', '-c', 'import json, sessione; print(json.dumps(sessione.catalogo()))'], { cwd: new URL('../motore', import.meta.url).pathname, env: { ...process.env, PYTHONPATH: '../../simulatore2' }, maxBuffer: 1 << 26 })).carte.map((c) => [c.nome, c]));
const nudo = (h) => h.replace(/<svg.*?<\/svg>/gs, ' ').replace(/<[^>]+>/g, ' ').replace(/&lt;/g, '<').replace(/&amp;/g, '&').replace(/[\u00ad]/g, '').replace(/[\s\u00a0]+/g, ' '), lettere = (s) => s.replace(/[^\p{L}\p{N}+]/gu, '').toLowerCase();
const scritto = (h) => /<div class="c-testo"[^>]*>(.*?)<\/div><\/div>/s.exec(h)[1], unita = (h, k) => Number(new RegExp(`class="c-testo" style="[^"]*${k}:([\\d.]+)%`).exec(h)[1]) * 7;
const tutte = SET.flatMap((s) => pezzi(s).map(([n, v]) => [v.slice(1), n]));
test('quattro set con i prezzi decisi dall\'autore', () => assert.deepEqual(SET.map((s) => [s.id, s.prezzo, pezzi(s).length]), [['depressione', 200000, 9], ['citta', 100000, 5], ['suprematismo', 300000, 33], ['radure', 50000, 5]]));
test('ogni carta vestita dice il testo della carta vera, tutto e solo quello', () => {
  for (const [id, n] of tutte) { const c = CAT.get(n), k = carta(c, { variante: '◆' + id }); assert.ok(k.className.split(' ').includes('veste-' + id.split(':')[0]), n); const testo = lettere(nudo(scritto(k.innerHTML))), vero = lettere(c.testo.replace(/^(?:Leggendaria|Reliquia|Token)\.\s+/, '')), prima = id === 'depressione' && c.tipo === 'Terreno' ? lettere('Produce ' + Object.entries(c.produzione).map(([e, q]) => `${q} mana ${e}`).join(' e ')) : ''; assert.equal(testo, prima + vero, `${n} ◆${id}`); }
});
test('costo, tipo, attacco, vita, mana e spazi sono quelli della carta vera', () => {
  for (const [id, n] of tutte) {
    const c = CAT.get(n), h = carta(c, { variante: '◆' + id }).innerHTML, fuori = h.slice(0, h.lastIndexOf('<div class="c-costo">')), costi = /<div class="costo-v">(.*?)<\/div>/s.exec(fuori)?.[1] || '', dove = `${n} ◆${id}`; const numeri = [...costi.matchAll(/<text[^>]*>\+?(\d+)<\/text>/g)].map((m) => +m[1]), occhi = (costi.match(/disco occhio/g) || []).length, vero = Object.entries(c.tipo === 'Terreno' ? c.produzione : c.costo);
    if (id === 'depressione') { assert.equal(occhi, vero.filter(([e]) => e !== 'Generico').reduce((s, [, q]) => s + q, 0), dove); assert.deepEqual(numeri, vero.filter(([e]) => e === 'Generico').map(([, q]) => q), dove); }
    if (id === 'suprematismo' && c.tipo !== 'Terreno') assert.deepEqual([...numeri].sort(), vero.length ? vero.map(([, q]) => q).sort() : c.token ? [] : [0], dove);
    if (id !== 'citta') assert.ok(nudo(/<div class="c-tipo[^>]*>(.*?)<\/div>/s.exec(h)[1]).includes(c.tipo), dove); if (id !== 'citta') for (const s of c.sottotipi.filter((x) => !['Token', 'Leggendaria', 'reliquia'].includes(x))) assert.ok(nudo(h).includes(s), `${dove}: ${s}`);
    if (c.tipo === 'Creatura') { const v = [...h.slice(h.indexOf('class="c-valori"')).matchAll(/(?:<b class="[^"]*">|class="blocco [^>]*>.*?<text[^>]*>)(\d+)</gs)].map((m) => +m[1]); assert.deepEqual(v, [c.attacco, c.vita], dove); }
    if (c.tipo === 'Terreno' && id === 'suprematismo') { assert.deepEqual([...h.matchAll(/>\+(\d+)<\/text>/g)].map((m) => +m[1]), vero.map(([, q]) => q), dove); assert.equal((h.match(/class="slot"/g) || []).length, c.slot, dove); }
    if (id === 'citta') { assert.ok(nudo(h).includes(`${c.slot} slot Struttura`), dove); for (const [e, q] of vero) assert.ok(nudo(h).includes(`${q} mana ${e === 'Generico' ? 'generico' : e}`), dove); }
    if (id.startsWith('radure:')) { assert.ok(nudo(h).includes(`${c.slot} slot Struttura`), dove); assert.ok(c.a_scelta && nudo(h).includes(`${c.produzione.Generico} mana a scelta`), dove); assert.match(h, /<div class="c-nome[^>]*><span[^>]*>Radura</, dove); }
  }
});
test('le cinque Radure: cinque vesti della stessa carta, ognuna con il suo dipinto, il suo nome e il suo terreno in campo', async () => {
  const s = SET.find((x) => x.id === 'radure'), l = pezzi(s).map(([, v]) => v); assert.deepEqual(s.carte, ['Radura']); assert.equal(new Set(l).size, 5); assert.equal(new Set(l.map(nomeDi)).size, 5);
  assert.deepEqual(vestiDi(s, 'Radura'), l); assert.deepEqual(vestiDi(s, 'Luria'), []); for (const v of l) assert.deepEqual(setDi(v), s); assert.equal(setDi('◆radure'), undefined); assert.equal(setDi('◆radure:mai'), undefined); assert.equal(setDi('◆citta:mai'), undefined); assert.equal(setDi('★'), undefined);
  assert.equal(new Set(l.map((v) => ARTE['Radura ' + v].f)).size, 5);
  const e = await build({ stdin: { contents: "export { LUOGHI, luogo, postoDi } from './src/tre/scene/luoghi.js'; export { Banco } from './src/tre/scene/attrezzi.js';", resolveDir: new URL('.', import.meta.url).pathname }, bundle: true, write: false, format: 'esm' }), { LUOGHI, luogo, postoDi } = await import('data:text/javascript;base64,' + Buffer.from(e.outputFiles[0].contents).toString('base64'));
  const posti = l.map((v) => luogo(postoDi('Radura', v))); assert.equal(new Set([...posti, LUOGHI.Radura]).size, 6);
  assert.equal(postoDi('Radura', '◆radure:mai'), 'Radura'); assert.equal(postoDi('Radura'), 'Radura'); assert.equal(postoDi('Luria', '◆citta'), 'Luria');
});
test('attacco e vita cambiano con la partita', () => { const h = carta(CAT.get('Studioso generico'), { variante: '◆depressione', stat: { attacco: 4, vita: 7 } }).innerHTML; assert.match(h, /<b class="su">4<\/b>.*<b class="su">7<\/b>/s); });
test('il testo sta nel suo spazio e non è mai troppo piccolo', () => { for (const [id, n] of tutte) { const h = carta(CAT.get(n), { variante: '◆' + id }).innerHTML, su = unita(h, 'top'), corpo = Number(/class="c-testo" style="[^"]*font-size:([\d.]+)em/.exec(h)[1]) * 20; assert.ok(su >= (id === 'depressione' ? 380 : 500), `${n} ◆${id}: comincia a ${su}`); assert.ok(corpo >= 19, `${n} ◆${id}: corpo ${corpo}`); } });
test('le immagini pesano quanto serve: nessuna oltre 480 KB, tutte insieme sotto i 52 MB', () => { const D = new URL('./arte/', import.meta.url), l = fs.readdirSync(D).map((f) => [f, fs.statSync(new URL(f, D)).size]); assert.deepEqual(l.filter(([, p]) => p > 480e3), []); const mb = l.reduce((s, [, p]) => s + p, 0) / 1e6; assert.ok(mb < 52, `${mb.toFixed(1)} MB: vedi QUALITA in prepara-arte.py`); for (const x of tutte.map(([id, n]) => ARTE[`${n} ◆${id}`])) assert.ok(fs.existsSync(new URL(`./arte/${x.f}.g.webp`, import.meta.url)) && fs.existsSync(new URL(`./arte/${x.f}.p.webp`, import.meta.url)), x.f); });

test('la variante segue chi possiede la carta: anche l’avversario la vede, in campo, nelle zone e nelle scelte', () => {
  const lane = (x = {}) => ({ terreno: null, creature: [], strutture: [], trappole: [], incantesimi: [], ...x }), chi = (x = {}) => ({ reliquiario: [], cimitero: [], esilio: [], mano: [], lane: [lane(), lane(), lane()], ...x });
  const G = [chi({ mano: [{ nome: 'Periodo' }], lane: [lane({ creature: [{ uid: 1, di: 0 }, { uid: 2, di: 1 }] }), lane(), lane()] }), chi({ cimitero: ['Rimorso', 'Periodo'], reliquiario: [{ uid: 3 }], lane: [lane({ terreno: { uid: 4 }, incantesimi: [{ uid: 5 }], strutture: [{ uid: 6, di: 1 }] }), lane(), lane()] })];
  for (const [uid, g] of [[1, 0], [2, 1], [3, 1], [4, 1], [5, 1], [6, 1]]) for (const io of [0, 1]) assert.equal(diChi(G, io, { uid }), g, `figura ${uid} vista da ${io}`);
  assert.equal(diChi(G, 0, { carta: 'Rimorso' }), 1); assert.equal(diChi(G, 0, { carta: 'Periodo' }), 0); assert.equal(diChi(G, 1, { carta: 'Periodo' }), 1); assert.equal(diChi(G, 0, { carta: 'Periodo', cimitero: 1 }), 1); assert.equal(diChi(G, 1, { carta: 'mai vista' }), 1);
});
