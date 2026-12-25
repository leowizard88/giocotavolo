// node --test prova-dado.mjs      il dado cade sul numero deciso dal motore, senza bucare il tavolo
import assert from 'node:assert/strict';
import test from 'node:test';
import * as THREE from 'three';
import { esito, FACCE, LATO, tiro, TOCCHI } from './src/tre/tiro.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), su = V(0, 1, 0);
const lanci = [[V(-6, 1.6, 2.9), V(-4.6, 0, 0.2)], [V(6, 1, -2), V(4, 0, 0.2)], [V(-7.9, 0.8, 6.6), V(-3, 0, 0.2)], [V(0, 2, 2.7), V(0, 0, 0.2)]];
const inCima = (q) => Object.entries(FACCE).map(([n, f]) => [Number(n), V(...f).applyQuaternion(q).y]).sort((a, b) => b[1] - a[1])[0];

test('le facce opposte fanno sette, come in un dado vero', () => { for (const n of [1, 2, 3]) assert.deepEqual(FACCE[7 - n], FACCE[n].map((x) => -x || 0)); });
test('da fermo mostra in alto il numero uscito, da qualunque parte arrivi', () => {
  for (const [da, a] of lanci) for (let n = 1; n <= 6; n++) { const p = tiro(n, da, a)(1); const [cima, y] = inCima(p.q); assert.equal(cima, n); assert.ok(y > 0.9999); assert.ok(p.p.distanceTo(V(a.x, LATO / 2, a.z)) < 1e-6); }
});
test('non entra mai nel tavolo, lo tocca a ogni rimbalzo e intanto gira', () => {
  for (const [da, a] of lanci) for (let n = 1; n <= 6; n++) {
    const f = tiro(n, da, a); const viste = new Set();
    for (let t = 0; t <= 1; t += 0.004) { const { p, q } = f(t); let basso = 9; for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) basso = Math.min(basso, V(x, y, z).multiplyScalar(LATO / 2).applyQuaternion(q).y); assert.ok(p.y + basso > -0.12, `${n} a ${t}: ${p.y + basso}`); viste.add(inCima(q)[0]); }
    assert.ok(viste.size >= 4, 'facce viste: ' + viste.size); for (const t of TOCCHI) assert.ok(f(t).alto < 1e-6, 'staccato a ' + t);
  }
});
test('parte dalla mano e non fa salti fra un fotogramma e l’altro', () => {
  const f = tiro(3, ...lanci[0]); assert.ok(f(0).p.distanceTo(lanci[0][0]) < 0.9); let prima = f(0); for (let t = 0.004; t <= 1; t += 0.004) { const ora = f(t); assert.ok(ora.p.distanceTo(prima.p) < 0.14, String(t)); assert.ok(ora.q.angleTo(prima.q) < 0.2, String(t)); prima = ora; }
});
test('la scritta dice numero e pari o dispari solo quando conta', () => {
  assert.equal(esito({ numero: 4, conta: 'parità' }), '4, pari'); assert.equal(esito({ numero: 1, conta: 'parità' }), '1, dispari'); assert.equal(esito({ numero: 5, conta: 'numero' }), '5'); assert.equal(esito({ numero: 6, conta: '5 o 6' }), '6');
});
