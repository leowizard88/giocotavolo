// Costruisce il sito statico in dist/: `node costruisci.mjs`, con --servi lo serve anche su http://localhost:8080
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const QUI = path.dirname(fileURLToPath(import.meta.url));
const RADICE = path.resolve(QUI, '../..');
const PACCHI = process.argv.includes('--pacchi') ? 6 : 0;      // anteprima con pochi file: illustrazioni raggruppate
const DIST = path.join(QUI, PACCHI ? 'dist-pacchi' : 'dist');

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
  for (const f of ['sessione.py', 'ia_forte.py']) out[f] = fs.readFileSync(path.join(RADICE, 'gioco/motore', f), 'utf8');
  return JSON.stringify(out);
}

// --stampa-motore: scrive solo il pacchetto del motore (lo usa gioco/motore/test_uguali.py)
if (process.argv.includes('--stampa-motore')) { await new Promise((r) => process.stdout.write(motore(), r)); process.exit(0); }
// esbuild solo da qui: la riga sopra deve funzionare anche prima di npm ci (le prove su GitHub girano prima)
const { build } = await import('esbuild');

fs.rmSync(DIST, { recursive: true, force: true });
fs.mkdirSync(DIST, { recursive: true });
fs.writeFileSync(path.join(DIST, 'motore.json'), motore());
copia(path.join(QUI, 'node_modules/pyodide'), path.join(DIST, 'pyodide'),
  (x) => /(pyodide\.asm\.(mjs|wasm)|pyodide-lock\.json|python_stdlib\.zip)$/.test(x) && !(PACCHI && x.endsWith('.zip')));
if (PACCHI) execFileSync('python3', ['-c', `import sys, json, zipfile
z = zipfile.ZipFile(sys.argv[1])
json.dump({i.filename: z.read(i).decode('utf8') for i in z.infolist() if not i.is_dir()}, open(sys.argv[2], 'w'), ensure_ascii=False)`,
  path.join(QUI, 'node_modules/pyodide/python_stdlib.zip'), path.join(DIST, 'pyodide/libreria.json')]);
if (!PACCHI) copia(path.join(QUI, 'arte'), path.join(DIST, 'arte'));
else {
  fs.mkdirSync(path.join(DIST, 'arte')); const file = fs.readdirSync(path.join(QUI, 'arte')).sort();
  const pacco = (nome, k, l) => fs.writeFileSync(path.join(DIST, 'arte', nome + '.json'), JSON.stringify(Object.fromEntries(l.map((f) => [f.replace(`.${k}.webp`, ''), fs.readFileSync(path.join(QUI, 'arte', f)).toString('base64')]))));
  pacco('piccole', 'p', file.filter((f) => f.endsWith('.p.webp'))); pacco('rilievi', 'r', file.filter((f) => f.endsWith('.r.webp'))); const primi = /^(grande_tundra_piangente|praterie|luria_citta|monti_dei_miracoli|boschi_di_sempricerna)\./; const g = file.filter((f) => f.endsWith('.g.webp') && !primi.test(f)), menu = file.filter((f) => f.endsWith('.g.webp') && primi.test(f)); if (menu.length !== 5) throw new Error('mancano i quadri del menu');
  for (let i = 0; i < PACCHI; i++) pacco(`grandi-${i}`, 'g', [...(i ? [] : menu), ...g.filter((_, n) => n % PACCHI === i)]);
}
if (!PACCHI) copia(path.join(QUI, 'suoni'), path.join(DIST, 'suoni'));
else fs.writeFileSync(path.join(DIST, 'suoni.json'), JSON.stringify(Object.fromEntries(fs.readdirSync(path.join(QUI, 'suoni')).filter((f) => f.endsWith('.mp3')).sort().map((f) => [f.slice(0, -4), fs.readFileSync(path.join(QUI, 'suoni', f)).toString('base64')]))));
// le pagine di prova (galleria, tavolo, carte, prova) servono solo in sviluppo
const PROVE = process.argv.includes('--servi') || process.argv.includes('--prove');
copia(path.join(QUI, 'pubblico'), DIST, (x) => PROVE || path.basename(x) === 'index.html');
if (PACCHI) { const f = path.join(DIST, 'index.html'); fs.writeFileSync(f, fs.readFileSync(f, 'utf8').replace('</title>', `</title>
<meta name="claude:search" content="Paesaggio, gioco di carte in italiano per una persona contro il computer. Ogni terreno è un dipinto che diventa palcoscenico: si schierano creature, strutture e magie, si attacca in tre lane e si costruiscono i mazzi. Menu con partita contro l'AI e creazione del mazzo. Somiglia a Hearthstone, Magic Arena e Card Wars.">`)); }
const comuni = { bundle: true, define: { __PACCHI__: String(PACCHI) }, format: 'esm', target: 'es2022', minify: !process.argv.includes('--servi'), outdir: DIST,
  loader: { '.woff2': 'file', '.webp': 'file', '.png': 'file', '.woff': 'empty', '.glsl': 'text' }, logLevel: 'warning' };
await build({ ...comuni, entryPoints: { 'motore.worker': path.join(QUI, 'src/motore.worker.js') },
  external: ['node:*', 'fs', 'path', 'url', 'crypto', 'child_process', 'vm', 'ws'] });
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
