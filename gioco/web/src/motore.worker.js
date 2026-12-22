// Il motore delle regole: Python (Pyodide) in un worker, così l'interfaccia non si blocca mai.
import { loadPyodide } from '../node_modules/pyodide/pyodide.mjs';

let py, api;

async function avvia(base) {
  const [p, file] = await Promise.all([
    loadPyodide({ indexURL: base + 'pyodide/' }),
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
