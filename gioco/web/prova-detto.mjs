// Le parole sopra la carta quando muove l'avversario: che cosa fa e su chi.
import test from 'node:test';
import assert from 'node:assert/strict';
import { detto, quantoResta } from './src/gioco/detto.js';
const nomi = { 7: 'Drugo', 8: 'Villa Morte' }, x = { io: 0, nome: (u) => nomi[u] };
const d = (azione, altro = {}) => detto({ g: 1, azione, bersagli: [], ...altro }, x);

test('dove finisce una carta', () => {
  assert.equal(d('gioca', { lane: 0 }), 'Gioca a sinistra'); assert.equal(d('terreno', { lane: 1 }), 'Terreno al centro'); assert.equal(d('trappola', { lane: 2 }), 'Trappola coperta a destra');
});
test('su chi va', () => {
  assert.equal(d('gioca', { bersagli: [{ uid: 7 }] }), 'Gioca su Drugo'); assert.equal(d('attivata', { bersagli: [{ uid: 7 }, { giocatore: 0 }] }), 'Usa l’abilità su Drugo e te');
  assert.equal(d('gioca', { bersagli: [{ giocatore: 1 }] }), 'Gioca su di sé'); assert.equal(d('risposta', { bersagli: [{ pila: 0, nome: 'Multa mentale' }] }), 'Risponde su Multa mentale'); assert.equal(d('gioca', { bersagli: [{ nome: 'Maiale', cimitero: 0 }] }), 'Gioca su Maiale (cimitero)');
});
test('una carta coperta non si nomina, anche se il messaggio ne porta il nome', () => assert.equal(d('gioca', { bersagli: [{ uid: 99, nome: 'Confinamento' }] }), 'Gioca su una carta coperta'));
test('entrare e uscire da una Struttura', () => { assert.equal(d('copri', { bersagli: [{ uid: 8 }] }), 'Entra in Villa Morte'); assert.equal(d('scopri'), 'Esce allo scoperto'); });
test('senza bersaglio e senza lane resta il gesto', () => { assert.equal(d('gioca'), 'Gioca'); assert.equal(d('ciclo'), 'Scarta per un Cristallo di mana'); });
test('la prima volta che si vede una carta resta di più, poi no; un Terreno mai', () => {
  const viste = new Set(), c = { nome: 'Bomba mentale', tipo: 'Magia', testo: 'x' };
  assert.equal(quantoResta(c, viste), 1700); assert.equal(quantoResta(c, viste), 1000);
  assert.equal(quantoResta({ nome: 'Pratorie', tipo: 'Terreno', testo: 'x' }, viste), 1000); assert.equal(quantoResta(null, viste), 1000);
});
test('una trappola scattata: si dice in che lane, e lascia subito il campo; una permanente resta', async () => {
  const { doveTrappola, scatta, inCampo } = await import('./src/gioco/detto.js');
  const T = (...u) => u.map((uid) => ({ uid })), v = { giocatori: [{ lane: [{ trappole: T(5) }, { trappole: [] }, { trappole: T(7, 8) }] }, { lane: [{ trappole: [] }, { trappole: T(9) }, { trappole: [] }] }] };
  assert.deepEqual([5, 7, 9].map((u) => doveTrappola(v, u)), [{ g: 0, i: 0 }, { g: 0, i: 2 }, { g: 1, i: 1 }]); assert.equal(doveTrappola(v, 99), null);
  assert.equal(scatta({ g: 0, i: 2 }), 'Trappola a destra!'); assert.equal(scatta(null), 'Trappola!');
  const via = new Set([7, 40]); assert.deepEqual(inCampo(v, 0, 2, via), [{ uid: 8 }]); assert.deepEqual(inCampo(v, 0, 0, via), [{ uid: 5 }]);
});
