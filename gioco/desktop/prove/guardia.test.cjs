// La guardia di una versione appena arrivata: chi parte piano non viene scartato, chi tace sì.   node --test prove/guardia.test.cjs
const assert = require('node:assert/strict'), { test, mock } = require('node:test'), { guardia } = require('../guardia.cjs');
const nuova = (t, o = {}) => { t.mock.timers.enable({ apis: ['setTimeout'] }); let cadute = 0; const g = guardia({ silenzio: 100, tetto: 1000, caduta: () => { cadute++; }, ...o }); return { g, passa: (ms) => t.mock.timers.tick(ms), cadute: () => cadute }; };

test('una versione che tace torna indietro', (t) => { const { g, passa, cadute } = nuova(t); g.parti(); passa(99); assert.equal(cadute(), 0); passa(1); assert.equal(cadute(), 1); passa(5000); assert.equal(cadute(), 1); });
test('un computer lento ha tutto il tempo, se il gioco dà segni di vita', (t) => { const { g, passa, cadute } = nuova(t); g.parti(); for (let i = 0; i < 9; i++) { passa(90); g.viva(); } g.ferma(); passa(5000); assert.equal(cadute(), 0); });
test('ma non per sempre: un motore bloccato ha un tetto', (t) => { const { g, passa, cadute } = nuova(t); g.parti(); for (let i = 0; i < 20; i++) { passa(60); g.viva(); } assert.equal(cadute(), 1); });
test('un segno di vita senza guardia non la accende', (t) => { const { g, passa, cadute } = nuova(t); g.viva(); passa(5000); assert.equal(cadute(), 0); g.parti(); g.ferma(); g.viva(); passa(5000); assert.equal(cadute(), 0); });
test('ripartire azzera tutto', (t) => { const { g, passa, cadute } = nuova(t); g.parti(); passa(80); g.parti(); passa(80); assert.equal(cadute(), 0); passa(20); assert.equal(cadute(), 1); });
