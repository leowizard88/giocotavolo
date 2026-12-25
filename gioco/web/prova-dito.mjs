// node --test prova-dito.mjs      leggere una carta col dito: tenere fermo o allargare due dita. Un tocco e un trascinamento restano del gioco
import assert from 'node:assert/strict';
import test from 'node:test';
import { ALLARGA, Dito, FERMO } from './src/gioco/dito.js';
const CARTA = { c: { nome: 'prova' } };
function mano(trova = () => CARTA) {
  const m = { aperte: [], lasciati: 0, scatta: null }; m.d = new Dito({ trova, apri: (x) => m.aperte.push(x), lascia: () => m.lasciati++, timer: (f) => { m.scatta = f; return 1; }, ferma: () => { m.scatta = null; } }); return m;
}
test('un tocco breve resta del gioco', () => { const m = mano(); assert.equal(m.d.giu(1, 10, 10, {}, true), false); assert.equal(m.d.su(1), false); assert.equal(m.scatta, null); assert.equal(m.d.mangia, false); assert.deepEqual(m.aperte, []); });
test('tenere fermo apre, toglie il gesto al gioco e inghiotte il rilascio', () => { const m = mano(); m.d.giu(1, 10, 10, {}, true); m.d.muovi(1, 10 + FERMO - 2, 10); m.scatta(); assert.deepEqual(m.aperte, [CARTA]); assert.equal(m.lasciati, 1); assert.equal(m.d.muovi(1, 90, 90), true); assert.equal(m.d.su(1), true); assert.equal(m.d.mangia, true, 'anche il clic che segue'); m.d.giu(2, 5, 5, {}, true); assert.equal(m.d.mangia, false, 'il tocco dopo torna del gioco'); });
test('chi trascina una carta non apre niente', () => { const m = mano(); m.d.giu(1, 10, 10, {}, true); assert.equal(m.d.muovi(1, 10 + FERMO + 2, 10), false); assert.equal(m.scatta, null); assert.equal(m.d.giu(2, 50, 50, {}, false), false, 'un secondo dito per sbaglio non cambia nulla'); m.d.muovi(2, 400, 400); assert.deepEqual(m.aperte, []); assert.equal(m.lasciati, 0); });
test('allargare due dita su una carta la apre una volta sola', () => { const m = mano(); m.d.giu(1, 100, 100, {}, true); assert.equal(m.d.giu(2, 100, 150, {}, false), true); assert.equal(m.lasciati, 1); m.d.muovi(2, 100, 150 + ALLARGA - 1); assert.deepEqual(m.aperte, []); m.d.muovi(2, 100, 150 + ALLARGA + 1); m.d.muovi(1, 100, 20); assert.deepEqual(m.aperte, [CARTA]); assert.equal(m.d.su(1), true); assert.equal(m.d.su(2), true); });
test('la carta può stare sotto il secondo dito', () => { const m = mano((b) => b.carta || null); m.d.giu(1, 0, 0, {}, true); m.d.giu(2, 0, 60, { carta: CARTA }, false); m.d.muovi(1, 0, -40); assert.deepEqual(m.aperte, [CARTA]); });
test('se il telefono si prende il gesto a due dita, la carta si apre lo stesso', () => { const m = mano(); m.d.giu(1, 0, 0, {}, true); m.d.giu(2, 0, 60, {}, false); m.d.tolto(1); assert.deepEqual(m.aperte, [CARTA]); });
test('se il telefono si prende il gesto a un dito (scorrere), non si apre', () => { const m = mano(); m.d.giu(1, 0, 0, {}, true); m.d.tolto(1); assert.equal(m.scatta, null); assert.deepEqual(m.aperte, []); });
test('dove non c’è una carta non succede niente', () => { const m = mano(() => null); assert.equal(m.d.giu(1, 0, 0, {}, true), false); assert.equal(m.d.giu(2, 0, 60, {}, false), false); m.d.muovi(2, 0, 300); assert.deepEqual(m.aperte, []); assert.equal(m.scatta, null); });
test('un rilascio perso non lascia un dito fantasma', () => { const m = mano(); m.d.giu(1, 0, 0, {}, true); m.d.giu(7, 0, 0, {}, true); assert.equal(m.d.dita.size, 1); assert.equal(m.lasciati, 0); });
test('con i timer veri, chiamati come vuole il browser', async () => { const vero = globalThis.clearTimeout; globalThis.clearTimeout = function (t) { if (this !== undefined && this !== globalThis) throw new TypeError('Illegal invocation'); vero(t); }; try { let n = 0; const d = new Dito({ trova: () => CARTA, apri: () => n++, lascia: () => {} }); d.giu(1, 0, 0, {}, true); await new Promise((si) => setTimeout(si, 420)); assert.equal(n, 1); } finally { globalThis.clearTimeout = vero; } });
test('telefono lento: il movimento arriva in ritardo, dopo il tempo della pressione, e la carta si trascina invece di aprirsi', () => {
  const fatti = []; let scade, quadro; const d = new Dito({ trova: () => 'carta', apri: (c) => fatti.push(c), lascia: () => fatti.push('lascia'), timer: (f) => { scade = f; return 1; }, ferma: () => { scade = null; }, quadro: (f) => { quadro = f; } });
  d.giu(1, 50, 50, 'b', true); scade(); d.muovi(1, 50, 80); quadro(); assert.deepEqual(fatti, []);              // il fotogramma porta prima il movimento
  d.su(1); d.giu(2, 50, 50, 'b', true); scade(); d.su(2); quadro(); assert.deepEqual(fatti, []);              // alzato prima del fotogramma: era un tocco
  d.giu(3, 50, 50, 'b', true); scade(); const vecchio = quadro; d.giu(4, 60, 60, 'b', true); vecchio(); assert.deepEqual(fatti, []);      // il fotogramma di un gesto già finito non conta
  scade(); quadro(); assert.deepEqual(fatti, ['lascia', 'carta']);
});
