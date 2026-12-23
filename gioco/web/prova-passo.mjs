// node --test prova-passo.mjs      quando lo sfondo dei menu si disegna di rado
import assert from 'node:assert/strict';
import test from 'node:test';
import { Passo } from './src/tre/passo.js';
/* ogni quadro disegnato fa arrivare il prossimo dopo `costo` ms, uno saltato dopo 16 */
function gira(costo, occupato, durata = 4000) { let lavora = true; const p = new Passo(() => lavora && occupato), fatti = []; let t = 0; for (; t < durata;) { if (p.disegna(t)) { fatti.push(t); t += costo; } else t += 16; } return { p, fatti, smetti: () => { lavora = false; }, t }; }
test('una macchina svelta disegna sempre, anche mentre il motore lavora', () => assert.equal(gira(16, true).fatti.length, 250));
test('una macchina lenta disegna sempre se il motore è fermo', () => assert.equal(gira(60, false).fatti.length, 67));
test('una macchina lenta con il motore al lavoro disegna di rado, ma non si ferma', () => { const { fatti } = gira(60, true, 10000), dopo = fatti.filter((t) => t > 2000); assert.ok(dopo.length >= 15 && dopo.length <= 21, String(dopo.length)); });
test('quando il motore ha finito torna a disegnare sempre', () => { const g = gira(60, true); g.smetti(); assert.ok(g.p.disegna(g.t)); assert.ok(g.p.disegna(g.t + 60)); assert.ok(g.p.disegna(g.t + 120)); });
test('qualche quadro lento all’inizio non basta', () => { const p = new Passo(() => true); let t = 0; for (let i = 0; i < 6; i++) { assert.ok(p.disegna(t)); t += 200; } for (let i = 0; i < 200; i++) { assert.ok(p.disegna(t)); t += 16; } });
