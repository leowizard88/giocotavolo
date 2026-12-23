// Le parole delle carte vanno a capo fra due sillabe italiane.   node --test prova-sillabe.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { divisibile, sillabe } from './src/sillabe.js';

const con = (s) => divisibile(s).replace(/\u00ad/g, '|');
test('si divide come in italiano', () => {
  for (const s of ['Strut|tura', 'sco|perta', 'per|ma|nente', 'ingra|naggi', 'ber|sa|glio', 'con|trol|lore', 'cam|pa|gna', 'acqua|rio', 'distrug|gere', 'orche|stra']) assert.equal(sillabe(s.replace(/\|/g, '')).join('|'), s);
});
test('non tocca i tag, le parole corte e i numeri', () => assert.equal(con('<b class="lunghissima">carta</b> 1.000 &amp; vita, resta'), '<b class="lunghissima">carta</b> 1.000 &amp; vita, resta'));
test("l'ultima parola non lascia una sillaba da sola", () => { assert.equal(con('una creatura coperta.'), 'una crea|tura coperta.'); assert.equal(con('è <i>permanente</i>.'), 'è <i>per|ma|nente</i>.'); });
test('togliendo i trattini il testo è quello di prima, su tutte le carte', () => {
  for (const c of JSON.parse(readFileSync(new URL('../../carte-testi.json', import.meta.url))).carte) assert.equal(divisibile(c.testo).replace(/\u00ad/g, ''), c.testo);
});
