// node --test prova-derivate.mjs      la carta madre mostra ciò che crea o diventa: ogni carta fuori mazzo si deve poter vedere nel costruttore
// (serve python3: il catalogo viene dal motore)
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { derivate } from './src/gioco/derivate.js';

const qui = fileURLToPath(new URL('../motore', import.meta.url));
const { carte } = JSON.parse(execFileSync('python3', ['-B', '-c', 'import json, sessione; print(json.dumps(sessione.catalogo()))'], { cwd: qui, env: { ...process.env, PYTHONPATH: '../../simulatore2' }, maxBuffer: 1 << 26 }));
const cat = Object.fromEntries(carte.map((c) => [c.nome, c])), di = (n) => derivate(cat[n], cat).map((x) => `${x.come}: ${x.carta.nome}`);

test('ogni carta che non si può mettere nel mazzo si vede da almeno una carta che ci si può mettere', () => {
  const viste = new Set(carte.filter((c) => !c.token).flatMap((c) => derivate(c, cat).map((x) => x.carta.nome)));
  assert.deepEqual(carte.filter((c) => c.token && !viste.has(c.nome)).map((c) => c.nome), []);
});
test('gli Upgrade si vedono fino in fondo, nell’ordine', () => {
  assert.deepEqual(di('G.R. Imperfect Machine'), ['Upgrade: G.R. Evolving Machine 0.1', 'Upgrade: G.R. Evolving Machine 0.2', 'Upgrade: G.R. Perfect Machine']); assert.deepEqual(di('Ingegnere'), ['Upgrade: Ingegnere Mk II']);
});
test('token, trasformazioni ed evocazioni speciali', () => {
  assert.deepEqual(di('Zombo'), ['Crea: Zombie']); assert.deepEqual(di('Florealizzazione'), ['Diventa: Fiore di pietra']); assert.deepEqual(di('Frassino dell\'impiccato'), ['Diventa: Aberrazione filiforme']);
  assert.deepEqual(di('Lago di ghiacciavite'), ['Diventa: Fossa Aberrante']); for (const c of ['rosso', 'verde', 'blu']) assert.deepEqual(di(`Omino ${c}`), ['Evoca: Ominidi', 'Crea: Cristallo di mana']);
});
test('anche una carta da mazzo, se è un effetto a metterla in campo', () => { assert.deepEqual(di('Bonosmaitropekia'), ['Crea: Piccolo uomo verdura']); assert.deepEqual(di('Casa di cura'), ['Diventa: Omino per bene']); });
test('Ciclo crea Cristalli di mana (6.19) anche se il testo non lo dice', () => { assert.deepEqual(di('Fauno performativo'), ['Crea: Cristallo di mana']); assert.deepEqual(di('Rendere luce').sort(), ['Crea: Cristallo di mana', 'Crea: Miracolo']); });
test('una carta soltanto nominata non è una derivata, e nessuna mostra sé stessa', () => {
  for (const n of ['Re omino', 'Omino del bene', 'Omino del male', 'Fonderia BioTech', 'W.B. Monaco d\'alluminio', 'Duplodiota', 'Radura']) assert.deepEqual(di(n), [], n);
  for (const c of carte) { const l = derivate(c, cat).map((x) => x.carta.nome); assert.ok(!l.includes(c.nome), c.nome); assert.equal(new Set(l).size, l.length, c.nome); assert.ok(l.length <= 3, `${c.nome}: ${l.length}, l'anteprima ne tiene tre`); }
});

test('Guerra di Morath: Upgrade col costo e Nuclearizzazione', () => { assert.deepEqual(di('Cannone'), ['Upgrade: Mortaio', 'Upgrade: Testata biologica', 'Diventa: Mostruosità']); assert.deepEqual(di('Testata nucleare'), ['Diventa: Mostruosità']); });
