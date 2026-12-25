// node --test prova-gruppi.mjs      scegliere una alla volta le carte di un costo che ne chiede due
import assert from 'node:assert/strict'; import test from 'node:test'; import { chi, daComporre, prossimi, trovato } from './src/gioco/gruppi.js';
const c = (nome) => ({ nome }), u = (uid) => ({ uid, nome: 'Omino' });
const mano = [[c('Maiale'), c('Maiale')], [c('Maiale'), c('Scudo')], [c('Maiale'), c('Vino')], [c('Scudo'), c('Vino')]];
test('la seconda carta la sceglie chi gioca, non il caso', () => { assert.ok(daComporre(mano)); assert.deepEqual(prossimi(mano, []).sort(), ['cMaiale', 'cScudo', 'cVino']); assert.deepEqual(prossimi(mano, ['cScudo']).sort(), ['cMaiale', 'cVino']); assert.equal(trovato(mano, ['cVino', 'cScudo']), 3); assert.equal(trovato(mano, ['cScudo', 'cMaiale']), 1); });
test('due copie della stessa carta si possono scartare insieme, una sola no', () => { assert.ok(prossimi(mano, ['cMaiale']).includes('cMaiale')); assert.equal(trovato(mano, ['cMaiale', 'cMaiale']), 0); assert.ok(!prossimi(mano, ['cVino']).includes('cVino')); assert.equal(trovato(mano, ['cVino']), -1); });
test('sul tavolo ogni creatura vale per sé', () => { const g = [[u(1), u(2)], [u(1), u(3)], [u(2), u(3)]]; assert.equal(chi(u(1)), 'u1'); assert.deepEqual(prossimi(g, ['u1']), ['u2', 'u3']); assert.equal(trovato(g, ['u3', 'u2']), 2); });
test('una scelta singola, o niente da pagare, segue la via di sempre', () => { assert.ok(!daComporre([[c('Maiale')], [c('Vino')]])); assert.ok(!daComporre([null, [{ testo: 'Paga anche il costo in più' }]])); });
