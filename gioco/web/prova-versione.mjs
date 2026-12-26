// Le novità sono scritte bene e due giocatori con versioni diverse lo scoprono prima di cominciare.   node --test prova-versione.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { test } from 'node:test';
import { confronta, disaccordo, peso, tornata } from './src/gioco/versione.js';

const novita = JSON.parse(fs.readFileSync(new URL('./src/dati/novita.json', import.meta.url), 'utf8'));
test('le novità vanno dalla versione più nuova alla più vecchia, ognuna con data e testo', () => {
  assert.ok(novita.length); novita.forEach((n, i) => { assert.match(n.versione, /^\d+\.\d+\.\d+$/); assert.match(n.data, /^\d{4}-\d\d-\d\d$/); assert.ok(n.voci.length && n.voci.every((v) => v.trim() && !/ [-–—] /.test(v))); if (i) assert.ok(confronta(novita[i - 1].versione, n.versione) > 0); });
});
test('le versioni si confrontano per numero', () => { assert.ok(confronta('1.10.0', '1.9.0') > 0); assert.equal(confronta('1.2.3', '1.2.3'), 0); });
test('stessa versione: si gioca', () => assert.equal(disaccordo('1.0.0', '1.0.0'), null));
test('versioni diverse: ognuno legge chi deve aggiornare', () => {
  assert.match(disaccordo('1.0.0', '1.1.0'), /la tua è la 1\.0\.0.*l’altra è la 1\.1\.0.*Aggiorna il tuo gioco/); assert.match(disaccordo('1.1.0', '1.0.0'), /Chi gioca con te deve aggiornare/);
  assert.match(disaccordo('1.0.0', undefined), /Chi gioca con te deve aggiornare/); assert.doesNotMatch(disaccordo('1.0.0', '<b>'), /</);
});
test('il peso si legge in italiano', () => { assert.equal(peso(300), 'meno di 1 MB'); assert.equal(peso(1.26e6), '1,3 MB'); assert.equal(peso(36e6), '36 MB'); });

test('il gioco si accorge di essere tornato a una versione di prima, e se ne ricorda finché non la recupera', () => {
  assert.equal(tornata('1.1.5', '1.1.4', null), '1.1.5');      // girava la 1.1.5, ora gira la 1.1.4
  assert.equal(tornata('1.1.4', '1.1.4', '1.1.5'), '1.1.5');      // riaperto ancora: se ne ricorda
  assert.equal(tornata('1.1.4', '1.1.5', '1.1.5'), null);      // recuperata
  assert.equal(tornata('1.1.4', '1.1.6', '1.1.5'), null);
  assert.equal(tornata(null, '1.1.4', null), null);      // prima volta
  assert.equal(tornata('1.1.3', '1.1.4', null), null);      // aggiornamento normale
});
