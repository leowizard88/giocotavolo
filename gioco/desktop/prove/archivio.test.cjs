// L'archivio delle versioni: che cosa si scarica, che cosa si controlla e quale versione parte.   node --test prove/*.test.cjs
const { test, beforeEach, afterEach } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs'), http = require('node:http'), os = require('node:os'), path = require('node:path');
const { Archivio, confronta } = require('../archivio.cjs');
const { impacchetta } = require('../pacco.cjs');

let dove, server, rete, chieste;
const V1 = { 'index.html': 'uno', 'gioco.js': 'codice uno', 'arte/prato.webp': 'P'.repeat(5000), 'suoni/a.wav': 'suono' };
const V2 = { ...V1, 'gioco.js': 'codice due', 'arte/lago.webp': 'L'.repeat(3000) };
const scrivi = (dir, file) => { for (const [n, t] of Object.entries(file)) { const f = path.join(dir, n); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, t); } return dir; };
const pacco = (nome, versione, file, guscio = 1) => impacchetta(scrivi(path.join(dove, 'dist-' + nome), file), { versione, guscio, novita: [{ versione, voci: ['novità di ' + versione] }], pacco: 'contenuti.bin' });

beforeEach(async () => {
  dove = fs.mkdtempSync(path.join(os.tmpdir(), 'paesaggio-')); rete = {}; chieste = [];
  server = http.createServer((q, r) => {
    chieste.push({ url: q.url, range: q.headers.range || null }); const x = rete[q.url];
    if (typeof x === 'function') return x(q, r);
    if (!x) return r.writeHead(404).end();
    const m = /^bytes=(\d+)-(\d+)$/.exec(q.headers.range || '');
    if (m && !rete.senzaRange) return r.writeHead(206, { 'content-range': `bytes ${m[1]}-${m[2]}/${x.length}` }).end(x.subarray(+m[1], +m[2] + 1));
    r.writeHead(200).end(x);
  });
  await new Promise((s) => server.listen(0, '127.0.0.1', s));
});
afterEach(() => { server.closeAllConnections(); server.close(); fs.rmSync(dove, { recursive: true, force: true }); });

function apri(o = {}) {
  if (!fs.existsSync(path.join(dove, 'base'))) { scrivi(path.join(dove, 'base'), V1); fs.writeFileSync(path.join(dove, 'base.json'), JSON.stringify(pacco('base', '1.0.0', V1).manifesto)); }
  return new Archivio({ base: path.join(dove, 'base'), manifestoBase: path.join(dove, 'base.json'), dati: path.join(dove, 'dati'), guscio: 1, indirizzo: `http://127.0.0.1:${server.address().port}/aggiornamento.json`, attesa: 400, ...o });
}
function esce(versione, file, guscio) { const p = pacco('v' + versione, versione, file, guscio); rete['/aggiornamento.json'] = Buffer.from(JSON.stringify(p.manifesto)); rete['/contenuti.bin'] = p.pacco; return p; }
const testo = (a, n) => fs.readFileSync(a.trova(n), 'utf8');
const aggiorna = async (a) => { await a.controlla(); await a.scarica(); a.applica(); };

test('le versioni si confrontano per numero, non per testo', () => {
  assert.ok(confronta('1.10.0', '1.9.9') > 0); assert.ok(confronta('1.0.0', '1.0.1') < 0); assert.equal(confronta('2.0.0', '2.0.0'), 0);
});

test('appena installato parte la versione che sta nel programma', () => {
  const a = apri(); assert.equal(a.avvia(), '1.0.0'); assert.equal(testo(a, 'gioco.js'), 'codice uno');
});

test('un percorso che non è nel gioco non si apre', () => {
  const a = apri(); a.avvia(); scrivi(dove, { 'segreto.txt': 'no' });
  assert.equal(a.trova('../segreto.txt'), null); assert.equal(a.trova('manca.js'), null); assert.equal(a.trova('__proto__'), null);
});

test('se la versione è già l’ultima non c’è niente da scaricare', async () => {
  const a = apri(); a.avvia(); esce('1.0.0', V1); const r = await a.controlla();
  assert.equal(r.nuova, false); assert.equal(r.versione, '1.0.0');
});

test('una versione più vecchia sul sito non viene proposta', async () => {
  const a = apri(); a.avvia(); esce('0.9.0', V2); assert.equal((await a.controlla()).nuova, false);
});

test('una versione nuova dice novità e peso dei soli file cambiati', async () => {
  const a = apri(); a.avvia(); const p = esce('1.1.0', V2); const r = await a.controlla();
  assert.equal(r.nuova, true); assert.equal(r.versione, '1.1.0'); assert.deepEqual(r.novita[0].voci, ['novità di 1.1.0']);
  assert.equal(r.peso, p.manifesto.file['gioco.js'].lungo + p.manifesto.file['arte/lago.webp'].lungo);
});

test('scarica solo i pezzi che mancano, e la versione nuova parte dopo applica', async () => {
  const a = apri(); a.avvia(); esce('1.1.0', V2); await a.controlla(); const passi = []; await a.scarica((x) => passi.push(x));
  assert.ok(chieste.filter((c) => c.url === '/contenuti.bin').every((c) => c.range)); assert.equal(testo(a, 'gioco.js'), 'codice uno');
  assert.equal(passi.at(-1), 1); assert.ok(passi.every((x, i) => x >= 0 && x <= 1 && (!i || x >= passi[i - 1])));
  assert.equal(a.applica(), '1.1.0'); assert.equal(testo(a, 'gioco.js'), 'codice due'); assert.equal(testo(a, 'arte/prato.webp'), V1['arte/prato.webp']);
  assert.equal(fs.readdirSync(path.join(dove, 'dati/pezzi')).length, 2);
});

test('funziona anche se il sito manda sempre il pacco intero', async () => {
  rete.senzaRange = true; const a = apri(); a.avvia(); esce('1.1.0', V2); await aggiorna(a); assert.equal(testo(a, 'arte/lago.webp'), V2['arte/lago.webp']);
});

test('dopo aver chiuso e riaperto resta la versione nuova', async () => {
  const a = apri(); a.avvia(); esce('1.1.0', V2); await aggiorna(a); a.conferma();
  const b = apri(); assert.equal(b.avvia(), '1.1.0'); assert.equal(testo(b, 'gioco.js'), 'codice due');
});

test('un file arrivato rovinato non entra e resta la versione di prima', async () => {
  const a = apri(); a.avvia(); const p = esce('1.1.0', V2); const k = p.manifesto.file['arte/lago.webp']; p.pacco.fill(7, k.da, k.da + k.lungo);
  await a.controlla(); await assert.rejects(a.scarica(), /rovinato/); assert.throws(() => a.applica()); assert.equal(testo(a, 'gioco.js'), 'codice uno'); assert.equal(apri().avvia(), '1.0.0');
});

test('uno scarico interrotto riprende dai pezzi già arrivati', async () => {
  const a = apri(); a.avvia(); const file = { ...V1, 'a.bin': 'a'.repeat(900), 'z.bin': 'z'.repeat(900) }; const p = esce('1.1.0', file); const intero = p.pacco, z = p.manifesto.file['z.bin'];
  rete['/contenuti.bin'] = (q, r) => { const m = /(\d+)-(\d+)/.exec(q.headers.range); r.writeHead(206, { 'content-length': m[2] - m[1] + 1 }); if (+m[2] >= z.da) { r.write(intero.subarray(+m[1], z.da)); setTimeout(() => r.destroy(), 30); } else r.end(intero.subarray(+m[1], +m[2] + 1)); };
  await a.controlla(); await assert.rejects(a.scarica()); assert.equal(testo(a, 'gioco.js'), 'codice uno');
  rete['/contenuti.bin'] = intero; assert.equal((await a.controlla()).peso, z.lungo); await a.scarica(); a.applica(); assert.equal(testo(a, 'z.bin'), file['z.bin']); assert.equal(testo(a, 'a.bin'), file['a.bin']);
});

test('se la rete tace lo scarico si ferma con un errore invece di restare appeso', async () => {
  const a = apri(); a.avvia(); esce('1.1.0', V2); await a.controlla(); rete['/contenuti.bin'] = (q, r) => { r.writeHead(206); r.write('x'); }; await assert.rejects(a.scarica());
});

test('senza rete il controllo dà un errore e il gioco resta com’è', async () => {
  const a = apri({ indirizzo: 'http://127.0.0.1:9/aggiornamento.json' }); a.avvia(); await assert.rejects(a.controlla()); assert.equal(testo(a, 'index.html'), 'uno');
});

test('se nessuna versione è ancora uscita lo dice', async () => { const a = apri(); a.avvia(); await assert.rejects(a.controlla(), /Nessun aggiornamento è stato pubblicato/); });

test('un foglio delle versioni senza senso viene rifiutato', async () => {
  const a = apri(); a.avvia();
  for (const t of ['<html>', '{}', '{"formato":1,"versione":"../x","guscio":1,"file":{}}', '{"formato":1,"versione":"9.0.0","guscio":1,"pacco":"contenuti.bin","file":{"../fuori":{"sha":"' + 'a'.repeat(64) + '","da":0,"lungo":1,"peso":1}}}']) { rete['/aggiornamento.json'] = Buffer.from(t); await assert.rejects(a.controlla(), /versioni/, t); }
});

test('il pacco si scarica solo dallo stesso sito del foglio delle versioni', async () => {
  const a = apri(); a.avvia(); const p = esce('1.1.0', V2); rete['/aggiornamento.json'] = Buffer.from(JSON.stringify({ ...p.manifesto, pacco: 'http://altrove.example/contenuti.bin' })); await assert.rejects(a.controlla(), /versioni/);
});

test('una versione che chiede un programma più nuovo si annuncia ma non si scarica', async () => {
  const a = apri(); a.avvia(); esce('2.0.0', V2, 2); const r = await a.controlla(); assert.equal(r.nuova, true); assert.equal(r.serveProgramma, true); await assert.rejects(a.scarica(), /installatore/);
});

test('se la versione nuova non parte si torna da soli a quella di prima', async () => {
  const a = apri(); a.avvia(); esce('1.1.0', V2); await aggiorna(a); a.conferma(); esce('1.2.0', { ...V2, 'gioco.js': 'rotto' }); await aggiorna(a);
  assert.equal(a.ripiega(), '1.1.0'); assert.equal(testo(a, 'gioco.js'), 'codice due'); assert.equal(apri().avvia(), '1.1.0');
  const r = await a.controlla(); assert.equal(r.versione, '1.2.0'); assert.equal(r.scartata, true);
});

test('chi chiude il gioco bianco e lo riapre ritrova presto la versione buona', async () => {
  const a = apri(); a.avvia(); esce('1.1.0', V2); await aggiorna(a); assert.equal(apri().avvia(), '1.1.0'); assert.equal(apri().avvia(), '1.0.0'); assert.equal(apri().avvia(), '1.0.0');
});

test('una versione scartata si può riprovare a mano', async () => {
  const a = apri(); a.avvia(); esce('1.1.0', V2); await aggiorna(a); a.ripiega(); await aggiorna(a); assert.equal(testo(a, 'gioco.js'), 'codice due'); a.conferma(); assert.equal((await a.controlla()).scartata, false);
});

test('un programma reinstallato più nuovo vince sui contenuti scaricati prima', async () => {
  const a = apri(); a.avvia(); esce('1.1.0', V2); await aggiorna(a); a.conferma();
  scrivi(path.join(dove, 'base'), { 'gioco.js': 'codice tre' }); fs.writeFileSync(path.join(dove, 'base.json'), JSON.stringify(pacco('tre', '1.2.0', { ...V1, 'gioco.js': 'codice tre' }).manifesto));
  const b = apri(); assert.equal(b.avvia(), '1.2.0'); assert.equal(testo(b, 'gioco.js'), 'codice tre');
});

test('se manca un pezzo scaricato o il quaderno è illeggibile parte la versione del programma', async () => {
  const a = apri(); a.avvia(); esce('1.1.0', V2); await aggiorna(a); a.conferma(); const pezzi = path.join(dove, 'dati/pezzi'); fs.rmSync(path.join(pezzi, fs.readdirSync(pezzi)[0])); assert.equal(apri().avvia(), '1.0.0');
  fs.writeFileSync(path.join(dove, 'dati/stato.json'), '{rotto'); assert.equal(apri().avvia(), '1.0.0');
});

test('confermata una versione, i pezzi che non servono più spariscono', async () => {
  const a = apri(); a.avvia(); for (const [v, t] of [['1.1.0', 'due'], ['1.2.0', 'tre'], ['1.3.0', 'quattro']]) { esce(v, { ...V1, 'gioco.js': t }); await aggiorna(a); a.conferma(); }
  assert.equal(fs.readdirSync(path.join(dove, 'dati/pezzi')).length, 2); assert.equal(testo(a, 'gioco.js'), 'quattro'); assert.equal(a.ripiega(), '1.2.0'); assert.equal(testo(a, 'gioco.js'), 'tre');
});

test('chi scarica e chiude senza applicare trova la versione nuova alla prossima apertura', async () => {
  const a = apri(); a.avvia(); a.conferma(); esce('1.1.0', V2); await a.controlla(); await a.scarica();
  const b = apri(); assert.equal(b.avvia(), '1.1.0'); assert.equal(testo(b, 'gioco.js'), 'codice due'); b.conferma(); assert.equal(apri().avvia(), '1.1.0');
});

test('i pezzi di uno scarico interrotto restano anche dopo aver chiuso il gioco', async () => {
  const a = apri(); a.avvia(); a.conferma(); const p = esce('1.1.0', V2), l = p.manifesto.file['arte/lago.webp'], g = p.manifesto.file['gioco.js']; const buono = Buffer.from(p.pacco); p.pacco.fill(7, Math.max(l.da, g.da), Math.max(l.da + l.lungo, g.da + g.lungo));
  await a.controlla(); await assert.rejects(a.scarica()); const b = apri(); b.avvia(); b.conferma(); rete['/contenuti.bin'] = buono;
  assert.equal((await b.controlla()).peso, l.da > g.da ? l.lungo : g.lungo); await aggiorna(b); assert.equal(testo(b, 'gioco.js'), 'codice due');
});
