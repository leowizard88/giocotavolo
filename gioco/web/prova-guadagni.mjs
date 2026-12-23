// node --test prova-guadagni.mjs      che cosa ha guadagnato una creatura fra due viste (il premio del Patto di sangue, 7.25)
import assert from 'node:assert/strict';
import test from 'node:test';
import { creaturaIn, guadagni } from './src/gioco/guadagni.js';
const c = (attacco, keyword = [], uid = 8) => ({ uid, attacco, vita: 1, keyword });
const vista = (...l) => ({ giocatori: [{ lane: [{ creature: [] }, { creature: l }] }, { lane: [{ creature: [] }] }] });
test('la keyword nuova e il +1 attacco si leggono insieme', () => assert.deepEqual(guadagni(c(2), c(3, ['Trascendenza'])), ['Trascendenza', '+1 attacco']));
test('chi aveva già la keyword guadagna solo l’attacco', () => assert.deepEqual(guadagni(c(2, ['Trascendenza']), c(3, ['Trascendenza'])), ['+1 attacco']));
test('un patto senza premio non promette niente', () => assert.deepEqual(guadagni(c(2), c(2)), []));
test('se la creatura non c’è più non si inventa niente', () => { assert.deepEqual(guadagni(c(2), null), []); assert.equal(creaturaIn(vista(c(2)), 9), null); });
test('la creatura si trova in qualunque lane', () => assert.equal(creaturaIn(vista(c(1, [], 3), c(2)), 8).attacco, 2));
