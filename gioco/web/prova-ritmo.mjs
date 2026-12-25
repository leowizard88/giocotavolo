// La risoluzione del 3D segue il dispositivo: node --test prova-ritmo.mjs
import assert from 'node:assert/strict';
import test from 'node:test';
import { Ritmo } from './src/tre/ritmo.js';

const corri = (r, n, ms) => { let cambi = 0; for (let i = 0; i < n; i++) if (r.quadro(ms(r.k)) !== null) cambi++; return cambi; };

test('chi è veloce resta alla risoluzione piena', () => { const r = new Ritmo(); assert.equal(corri(r, 2000, () => 16.7), 0); assert.equal(r.k, 1); });
test('chi è lento per la scheda grafica scende finché va bene', () => { const r = new Ritmo(); corri(r, 2000, (k) => 8 + 40 * k * k); assert.ok(r.k < 0.75 && r.k >= 0.5, `k ${r.k}`); assert.ok(8 + 40 * r.k ** 2 < 30); });
test('scende in fretta: la prima volta entro un secondo e mezzo', () => { const r = new Ritmo(); let t = 0; while (r.k === 1 && t < 9000) { r.quadro(48); t += 48; } assert.ok(t <= 1500, `${t} ms`); });
test('uno schermo fermo a 30 quadri non perde nitidezza: se scendere non serve si torna indietro', () => { const r = new Ritmo(); corri(r, 3000, () => 33.4); assert.equal(r.k, 1); });
test('un intoppo solo, o la finestra nascosta, non conta', () => { const r = new Ritmo(); for (let g = 0; g < 40; g++) { corri(r, 60, () => 16.7); assert.equal(r.quadro(700), null); r.quadro(90); } assert.equal(r.k, 1); });
test('la misura trovata vale anche per la prossima scena', () => { const r = new Ritmo(); corri(r, 2000, (k) => 8 + 40 * k * k); assert.equal(new Ritmo(r.k).k, r.k); });
