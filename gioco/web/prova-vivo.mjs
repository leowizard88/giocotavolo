// node --test prova-vivo.mjs      il tasto Account compare anche se il server risponde solo più tardi
import assert from 'node:assert/strict';
import test from 'node:test';
import { quandoVivo } from './src/gioco/server.js';
const finto = (risposte) => { let n = 0; globalThis.fetch = async () => { const r = risposte[Math.min(n++, risposte.length - 1)]; if (r === 'giù') throw new Error('giù'); return { json: async () => ({ paesaggio: r }) }; }; return () => n; };
// per primo: una volta che il server ha risposto non si chiede più
test('se il menu non c’è più si smette di chiedere', async () => { let giri = 0; finto(['giù']); assert.equal(await quandoVivo(() => ++giri < 3, 5), false); assert.equal(giri, 3); });
test('se il server non risponde subito si richiede finché risponde', async () => { const quante = finto(['giù', 'giù', 1]); assert.equal(await quandoVivo(() => true, 5), true); assert.equal(quante(), 3); });
