// Il pacco dei contenuti: tutti i file del gioco in fila in un file solo, più il foglio che dice dove comincia ognuno.
// Chi aggiorna legge il foglio e chiede al sito solo i pezzi che non ha già.
const crypto = require('node:crypto'), fs = require('node:fs'), path = require('node:path'), zlib = require('node:zlib');
const { sensato } = require('./archivio.cjs');

function elenco(dir, prima = '') {
  return fs.readdirSync(path.join(dir, prima), { withFileTypes: true }).flatMap((f) => (f.isDirectory() ? elenco(dir, prima + f.name + '/') : [prima + f.name])).sort();
}
function impacchetta(dir, { versione, guscio, novita, pacco }) {
  const file = {}, pezzi = [], visti = new Map(); let da = 0;
  for (const n of elenco(dir)) {
    const b = fs.readFileSync(path.join(dir, n)), sha = crypto.createHash('sha256').update(b).digest('hex');
    if (!visti.has(sha)) {
      const z = zlib.gzipSync(b, { level: 9 }), gz = z.length < b.length * 0.97, x = gz ? z : b;
      visti.set(sha, { sha, da, lungo: x.length, peso: b.length, ...(gz ? { gz: 1 } : {}) }); pezzi.push(x); da += x.length;
    }
    file[n] = visti.get(sha);
  }
  const manifesto = { formato: 1, versione, guscio, pacco, novita, file }; if (!sensato(manifesto)) throw new Error('Il pacco non passerebbe il controllo del programma: guarda versione, index.html e nomi dei file.');
  return { manifesto, pacco: Buffer.concat(pezzi) };
}
module.exports = { impacchetta };
