// Le faccine: sei, tutte diverse, e dall'altro giocatore si accettano solo quelle.
import test from 'node:test';
import assert from 'node:assert/strict';
import { FACCINE, eFaccina, faccina } from './src/gioco/faccine.js';
test('sono sei e tutte diverse', () => { const k = Object.keys(FACCINE); assert.equal(k.length, 6); assert.equal(new Set(k.map((x) => FACCINE[x].svg)).size, 6); assert.equal(new Set(k.map((x) => FACCINE[x].nome)).size, 6); });
test('disegni completi, senza numeri rotti', () => { for (const k of Object.keys(FACCINE)) assert.ok(!/NaN|undefined/.test(faccina(k)), k); });
test('un nome che non esiste non passa', () => { for (const k of ['', 'boh', 'constructor', '__proto__', null, undefined, 3, {}]) assert.equal(eFaccina(k), false); assert.ok(eFaccina('grr')); });
