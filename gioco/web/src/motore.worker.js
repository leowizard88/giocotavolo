// Il motore delle regole: Python (Pyodide) in un worker, così l'interfaccia non si blocca mai.
import { loadPyodide } from '../node_modules/pyodide/pyodide.mjs';

let py, api;

/* Versione a pacchi: la libreria di Python arriva come testo in un JSON e qui diventa lo zip non compresso che Pyodide si aspetta. */
function zip(file) {
  const tab = Array.from({ length: 256 }, (_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
  const crc = (b) => { let c = 0xffffffff; for (let i = 0; i < b.length; i++) c = tab[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  const testo = new TextEncoder(), pezzi = [], indice = []; let dove = 0, lungo = 0;
  for (const [nome, contenuto] of Object.entries(file)) {
    const n = testo.encode(nome), b = testo.encode(contenuto), v = crc(b);
    const testa = (centrale) => { const d = new DataView(new ArrayBuffer(centrale ? 46 : 30)); let i = 0; const due = (x) => { d.setUint16(i, x, true); i += 2; }, quattro = (x) => { d.setUint32(i, x, true); i += 4; };
      quattro(centrale ? 0x02014b50 : 0x04034b50); if (centrale) due(20); [20, 0x800, 0, 0, 0x5a21].forEach(due); [v, b.length, b.length].forEach(quattro); due(n.length); due(0); if (centrale) { [0, 0, 0].forEach(due); quattro(0); quattro(dove); } return new Uint8Array(d.buffer); };
    indice.push(testa(true), n); lungo += 46 + n.length; pezzi.push(testa(false), n, b); dove += 30 + n.length + b.length;
  }
  const f = new DataView(new ArrayBuffer(22)), q = Object.keys(file).length; f.setUint32(0, 0x06054b50, true); f.setUint16(8, q, true); f.setUint16(10, q, true); f.setUint32(12, lungo, true); f.setUint32(16, dove, true);
  return new Blob([...pezzi, ...indice, new Uint8Array(f.buffer)]);
}
async function opzioniPython(base) {
  const o = { indexURL: base + 'pyodide/', ...self.PYODIDE };      // PYODIDE: solo nel file unico, che porta tutto con sé
  if (typeof __PACCHI__ !== 'undefined' && __PACCHI__) o.stdLibURL = URL.createObjectURL(zip(await fetch(base + 'pyodide/libreria.json').then((r) => r.json())));
  return o;
}

async function avvia(base) {
  const [p, file] = await Promise.all([
    opzioniPython(base).then(loadPyodide),
    fetch(base + 'motore.json').then((r) => r.json()),
  ]);
  py = p;
  for (const [nome, testo] of Object.entries(file)) {
    const dir = nome.split('/').slice(0, -1).join('/');
    if (dir) py.FS.mkdirTree('/motore/' + dir);
    py.FS.writeFile('/motore/' + nome, testo);
  }
  api = py.runPython(`
import sys, json
sys.path[:0] = ['/motore/simulatore2', '/motore']
import sessione
class Api:
    s = None
    def catalogo(self): return sessione.catalogo()
    def valida(self, carte, terreno): return sessione.valida(carte, terreno)
    def nuova(self, config):
        self.s = sessione.Sessione(config)
        return self.avanza()
    def avanza(self):
        r = self.s.avanza()
        return {str(g): self.s.pacchetto(r, g) for g in self.s._spettatori()}
    def rispondi(self, n, risposta, da=None):
        if not self.s.rispondi(n, risposta, da):
            return {}
        return self.avanza()
    def arrendi(self, g):
        self.s.arrendi(g)
        return self.avanza()
_api = Api()
lambda metodo, args: json.dumps(getattr(_api, metodo)(*json.loads(args)))
`);
}

let coda = Promise.resolve();
self.onmessage = (e) => {
  const { id, metodo, args } = e.data;
  coda = coda.then(async () => {
    try {
      if (metodo === 'avvia') {
        await avvia(args[0]);
        self.postMessage({ id, ok: true });
      } else {
        self.postMessage({ id, ok: JSON.parse(api(metodo, JSON.stringify(args))) });
      }
    } catch (err) {
      self.postMessage({ id, errore: String((err && err.message) || err) });
    }
  });
};
