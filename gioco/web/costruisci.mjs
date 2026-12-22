// Costruisce il sito statico in dist/: `node costruisci.mjs`, con --servi lo serve anche su http://localhost:8080
import { build } from 'esbuild';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const QUI = path.dirname(fileURLToPath(import.meta.url));
const RADICE = path.resolve(QUI, '../..');
const DIST = path.join(QUI, 'dist');

function copia(da, a, filtro = () => true) {
  fs.mkdirSync(a, { recursive: true });
  for (const f of fs.readdirSync(da, { withFileTypes: true })) {
    const x = path.join(da, f.name);
    if (f.isDirectory()) copia(x, path.join(a, f.name), filtro);
    else if (filtro(x)) fs.copyFileSync(x, path.join(a, f.name));
  }
}

function motore() {
  const out = {};
  const giro = (dir, dest) => {
    for (const f of fs.readdirSync(dir, { withFileTypes: true })) {
      if (f.name === '__pycache__') continue;
      const x = path.join(dir, f.name);
      if (f.isDirectory()) giro(x, dest + f.name + '/');
      else if (/\.(py|json)$/.test(f.name)) out[dest + f.name] = fs.readFileSync(x, 'utf8');
    }
  };
  giro(path.join(RADICE, 'simulatore2/paesaggio'), 'simulatore2/paesaggio/');
  out['carte-testi.json'] = fs.readFileSync(path.join(RADICE, 'carte-testi.json'), 'utf8');
  out['sessione.py'] = fs.readFileSync(path.join(RADICE, 'gioco/motore/sessione.py'), 'utf8');
  fs.writeFileSync(path.join(DIST, 'motore.json'), JSON.stringify(out));
}

fs.rmSync(DIST, { recursive: true, force: true });
fs.mkdirSync(DIST, { recursive: true });
motore();
copia(path.join(QUI, 'node_modules/pyodide'), path.join(DIST, 'pyodide'),
  (x) => /(pyodide\.asm\.(mjs|wasm)|pyodide-lock\.json|python_stdlib\.zip)$/.test(x));
copia(path.join(QUI, 'arte'), path.join(DIST, 'arte'));
copia(path.join(QUI, 'suoni'), path.join(DIST, 'suoni'));
// le pagine di prova (galleria, tavolo, carte, prova) servono solo in sviluppo
const PROVE = process.argv.includes('--servi') || process.argv.includes('--prove');
copia(path.join(QUI, 'pubblico'), DIST, (x) => PROVE || path.basename(x) === 'index.html');
const comuni = { bundle: true, format: 'esm', target: 'es2022', minify: !process.argv.includes('--servi'), outdir: DIST,
  loader: { '.woff2': 'file', '.woff': 'empty', '.glsl': 'text' }, logLevel: 'warning' };
await build({ ...comuni, entryPoints: { 'motore.worker': path.join(QUI, 'src/motore.worker.js') },
  external: ['node:*', 'fs', 'path', 'url', 'crypto', 'child_process', 'vm', 'ws'] });
await build({ ...comuni, entryPoints: { 'forgia.worker': path.join(QUI, 'src/tre/forgia.worker.js') } });
const ingressi = fs.readdirSync(path.join(QUI, 'src')).filter((f) => /^pagina-.*\.js$/.test(f) && (PROVE || f === 'pagina-gioco.js'));
await build({ ...comuni, entryPoints: Object.fromEntries(ingressi.map((f) => [f.replace(/^pagina-|\.js$/g, ''), path.join(QUI, 'src', f)])) });
console.log('costruito in', DIST);

if (process.argv.includes('--servi')) {
  const TIPI = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
    '.wasm': 'application/wasm', '.webp': 'image/webp', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.png': 'image/png', '.ogg': 'audio/ogg', '.wav': 'audio/wav' };
  const porta = Number(process.env.PORT || 8080);
  http.createServer((q, r) => {
    const f = path.join(DIST, decodeURIComponent(new URL(q.url, 'http://x').pathname).replace(/\/$/, '/index.html'));
    if (!f.startsWith(DIST) || !fs.existsSync(f)) return r.writeHead(404).end();
    r.writeHead(200, { 'content-type': TIPI[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' });
    fs.createReadStream(f).pipe(r);
  }).listen(porta, () => console.log(`http://localhost:${porta}`));
}
