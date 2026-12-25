// node --test prova-indietro.mjs      il tasto Indietro del telefono: chiude una cosa alla volta e sul menu lascia uscire
import assert from 'node:assert/strict';
import test from 'node:test';
import { indietro } from './src/gioco/indietro.js';
/* una pagina finta: ogni cosa aperta è un elemento con le sue classi e i suoi tasti */
const premuti = [], pezzo = (classi, tasti = {}) => ({ classList: { contains: (c) => classi.split(' ').includes(c) }, querySelector: (s) => (tasti[s] ? { click: () => premuti.push(tasti[s]) } : null), querySelectorAll: () => Object.entries(tasti).filter(([k]) => k.startsWith('.opz')).map(([, v]) => ({ click: () => premuti.push(v) })) });
const pagina = (veli, schermo, lettura) => ({ querySelectorAll: () => veli, querySelector: (s) => (s === '.lettura' ? lettura || null : s === '.schermo .dietro' ? schermo?.querySelector('.dietro') || null : null) });
const prova = (veli, schermo, partita) => { premuti.length = 0; const r = indietro(pagina(veli, schermo), partita); return [r, ...premuti]; };
test('sul menu non c’è niente da chiudere: l’app può uscire', () => assert.deepEqual(prova([]), [false]));
test('una schermata torna indietro con il suo tasto', () => assert.deepEqual(prova([], pezzo('schermo', { '.dietro': 'dietro' })), [true, 'dietro']));
test('un avviso con un tasto solo si chiude', () => assert.deepEqual(prova([pezzo('velo', { '.opz': 'va bene' })], pezzo('schermo', { '.dietro': 'dietro' })), [true, 'va bene']));
test('davanti a una scelta sceglie Annulla, mai la prima voce', () => { assert.deepEqual(prova([pezzo('velo', { '.opz:1': 'elimina', '.opz:2': 'annulla', '.opz.grigio': 'annulla' })]), [true, 'annulla']); assert.deepEqual(prova([pezzo('velo', { '.opz:1': 'copia', '.opz:2': 'scritto' })]), [true]); });
test('mentre si aspetta non succede niente, e non si esce', () => assert.deepEqual(prova([pezzo('velo su attesa')]), [true]));
test('in partita decide la partita; alla fine si torna al menu', () => {
  const P = { dlg: null, indietro() { premuti.push('partita'); } }; assert.deepEqual(prova([], null, P), [true, 'partita']); const d = pezzo('velo', { '.opz': 'attacca' }); assert.deepEqual(prova([d], null, { ...P, dlg: d }), [true, 'partita']);
  assert.deepEqual(prova([pezzo('velo finale', { '.menu': 'menu', '.opz:1': 'rivincita', '.opz:2': 'menu' })], null, P), [true, 'menu']);
});
test('si chiude quello che sta davanti', () => assert.deepEqual(prova([pezzo('velo', { '.opz': 'sotto' }), pezzo('velo', { '.opz': 'sopra' })]), [true, 'sopra']));
test('la carta aperta in lettura si chiude per prima, senza toccare quello che c’è sotto', () => { premuti.length = 0; assert.equal(indietro(pagina([pezzo('velo', { '.opz': 'va bene' })], null, { click: () => premuti.push('lettura') }), { indietro: () => premuti.push('partita') }), true); assert.deepEqual(premuti, ['lettura']); });
