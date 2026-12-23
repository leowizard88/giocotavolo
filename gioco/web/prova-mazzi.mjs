// node --test prova-mazzi.mjs      i mazzi salvati restano buoni quando cambiano i nomi delle carte o la misura del mazzo
import assert from 'node:assert/strict';
import test from 'node:test';
import { build } from 'esbuild';
globalThis.localStorage ??= { getItem: () => null, setItem() {} };
const { outputFiles: [f] } = await build({ entryPoints: ['src/gioco/mazzi.js'], bundle: true, write: false, format: 'esm', loader: { '.webp': 'empty', '.css': 'empty' }, logLevel: 'error' });
const M = await import('data:text/javascript;base64,' + Buffer.from(f.contents).toString('base64'));
test('un mazzo ha 40 carte', () => assert.equal(M.TAGLIA, 40));
test('le carte rinominate si ritrovano nei mazzi salvati, volto compreso', () => { const m = M.conRadura({ id: 'a', nome: 'x', terreno: 'Radura', volto: 'Lilla oscuro', carte: ['Radura', 'Luria (Citta)', 'Citta del risentimento', 'Lilla oscuro', 'Maiale'] }); assert.deepEqual(m.carte, ['Radura', 'Luria', 'Città del risentimento', 'Lillà oscuro', 'Maiale']); assert.equal(m.volto, 'Lillà oscuro'); });
test('un codice vecchio con un nome vecchio si legge ancora', () => { const c = M.codice({ nome: 'v', terreno: 'Radura', carte: ['Radura', 'Luria (Citta)'] }); assert.deepEqual(M.daCodice(c).carte, ['Radura', 'Luria']); });
test('i mazzi da 30 si contano fra quelli da completare, i pronti no', () => { const l = [{ carte: Array(30).fill('Maiale') }, { carte: Array(40).fill('Maiale') }, { pronto: true, carte: [] }]; assert.equal(M.daCompletare(l).length, 1); });
test('«Completa» porta un mazzo da 30 a 40 senza togliere niente', () => { const c = (nome, tipo, costo) => ({ nome, tipo, identita: tipo === 'Terreno' ? [] : ['Sangue'], produzione: { Generico: 1 }, costo_totale: costo, copie: 4, attacco: 2, vita: 2, testo: '' }); const cat = Object.fromEntries([['Radura', { ...c('Radura', 'Terreno', 0), iniziale: true }], ...Array.from({ length: 14 }, (_, i) => ['T' + i, c('T' + i, 'Terreno', 0)]), ...Array.from({ length: 24 }, (_, i) => ['C' + i, c('C' + i, 'Creatura', 1 + i % 6)])]); const prima = ['Radura', ...Array.from({ length: 7 }, (_, i) => 'T' + i), ...Array.from({ length: 22 }, (_, i) => 'C' + i)]; const r = M.completa({ carte: prima, terreno: 'Radura' }, cat); assert.equal(r.carte.length, 40); assert.deepEqual(r.carte.slice(0, 30), prima); assert.equal(r.carte.filter((n) => cat[n].tipo === 'Terreno').length, 11); });
