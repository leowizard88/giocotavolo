// Il programma per Mac e Windows: una finestra che apre il gioco e sa scaricarne le versioni nuove.
// Qui dentro non c'è niente del gioco: tutto quello che si vede arriva dai contenuti (vedi archivio.cjs), così si aggiorna senza reinstallare.
const { app, BrowserWindow, Menu, ipcMain, net, protocol, screen, shell } = require('electron');
const fs = require('node:fs'), path = require('node:path');
const { Archivio, Avviso } = require('./archivio.cjs');
const { guscio } = require('./package.json');

const SITO = 'https://github.com/leowizard88/giocotavolo/releases/latest/download/';
const indirizzo = process.env.PAESAGGIO_AGGIORNAMENTI || SITO + 'aggiornamento.json';      // la variabile serve alle prove
const INSTALLATORE = SITO + (process.platform === 'darwin' ? 'Paesaggio-Mac.dmg' : 'Paesaggio-Windows.exe');
const CASA = 'gioco://paesaggio/';      // sempre lo stesso indirizzo: mazzi e preferenze sopravvivono agli aggiornamenti
const TIPI = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', mjs: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', json: 'application/json', wasm: 'application/wasm', webp: 'image/webp', png: 'image/png', svg: 'image/svg+xml', woff2: 'font/woff2', wav: 'audio/wav', ogg: 'audio/ogg', mp3: 'audio/mpeg', glb: 'model/gltf-binary' };
let finestra = null, archivio = null, guardia = null;

app.setName('Paesaggio'); app.setAppUserModelId('it.paesaggio.gioco');
app.commandLine.appendSwitch('ignore-gpu-blocklist'); app.commandLine.appendSwitch('enable-unsafe-swiftshader');      // senza scheda grafica adatta il 3D va piano, ma va
app.commandLine.appendSwitch('disable-component-update'); app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
protocol.registerSchemesAsPrivileged([{ scheme: 'gioco', privileges: { standard: true, secure: true, supportFetchAPI: true, corsEnabled: true, stream: true } }]);

if (!app.requestSingleInstanceLock()) app.quit();
else {
  app.on('second-instance', () => { if (finestra) { if (finestra.isMinimized()) finestra.restore(); finestra.focus(); } });
  app.on('window-all-closed', () => app.quit());
  app.whenReady().then(() => {
    const risorse = app.isPackaged ? process.resourcesPath : path.join(__dirname, 'costruito');
    archivio = new Archivio({ base: path.join(risorse, 'gioco'), manifestoBase: path.join(risorse, 'gioco.json'), dati: path.join(app.getPath('userData'), 'gioco'), guscio, indirizzo, prendi: (u, o) => net.fetch(u, o) });
    archivio.avvia(); menu(); servi(); apri(); app.on('activate', () => { if (!BrowserWindow.getAllWindows().length) apri(); });
  }).catch((e) => { require('electron').dialog.showErrorBox('Paesaggio non si apre', e.message); app.exit(1); });
}

function servi() {
  protocol.handle('gioco', async (q) => {
    const u = new URL(q.url), f = u.host === 'paesaggio' ? archivio.trova(decodeURIComponent(u.pathname).slice(1) || 'index.html') : null;
    if (!f) return new Response('Non trovato', { status: 404 }); const n = u.pathname.split('/').pop() || 'index.html';
    return new Response(await fs.promises.readFile(f), { headers: { 'content-type': TIPI[n.split('.').pop()] || 'application/octet-stream', 'cache-control': 'no-store' } });
  });
}

function apri() {
  const nota = path.join(app.getPath('userData'), 'finestra.json'); let s = {}; try { s = JSON.parse(fs.readFileSync(nota, 'utf8')) || {}; } catch { /* prima volta */ }
  const area = s.riquadro && screen.getDisplayMatching(s.riquadro).workArea, dentro = area && s.riquadro.x < area.x + area.width - 100 && s.riquadro.y < area.y + area.height - 100 && s.riquadro.x + s.riquadro.width > area.x + 100 && s.riquadro.y >= area.y - 10;
  const f = finestra = new BrowserWindow({ width: 1440, height: 900, ...(dentro ? s.riquadro : {}), minWidth: 900, minHeight: 560, title: 'Paesaggio', backgroundColor: '#0c0b0e', show: false, fullscreen: !!s.intero, webPreferences: { preload: path.join(__dirname, 'ponte.cjs'), contextIsolation: true, sandbox: true, nodeIntegration: false, spellcheck: false } });
  if (!s.intero && s.massima !== false) f.maximize();
  f.once('ready-to-show', () => f.show());
  f.on('close', () => { f.webContents.session.flushStorageData(); try { fs.writeFileSync(nota, JSON.stringify({ riquadro: f.getNormalBounds(), massima: f.isMaximized(), intero: f.isFullScreen() })); } catch { /* si riapre come la prima volta */ } });
  f.on('closed', () => { finestra = null; clearTimeout(guardia); });
  const c = f.webContents; c.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  c.on('will-navigate', (e, url) => { if (!url.startsWith(CASA)) e.preventDefault(); });
  c.session.setSpellCheckerEnabled(false); c.session.setPermissionRequestHandler((_, p, si) => si(['fullscreen', 'clipboard-sanitized-write'].includes(p)));
  c.on('before-input-event', (e, k) => { if (k.type === 'keyDown' && (k.key === 'F11' || (k.key === 'Enter' && k.alt))) { f.setFullScreen(!f.isFullScreen()); e.preventDefault(); } });
  c.on('render-process-gone', (_, x) => { if (x.reason !== 'clean-exit') caduta(); }); c.on('did-fail-load', (_, codice, __, url, principale) => { if (principale && codice !== -3) caduta(); });
  carica();
}
/* una versione appena arrivata deve dire "sono partita"; se cade o tace per un minuto e mezzo si torna a quella di prima */
function carica() { clearTimeout(guardia); if (!archivio.stato.confermata) guardia = setTimeout(caduta, Number(process.env.PAESAGGIO_GUARDIA) || 90000); finestra.loadURL(CASA).catch(() => { /* ci pensa did-fail-load */ }); }
let cadute = 0;
function caduta() { if (!finestra) return; if (!archivio.stato.confermata) { archivio.ripiega(); carica(); } else if (++cadute < 3) carica(); }

const chiesto = (nome, f) => ipcMain.handle(nome, async (e, ...a) => {
  if (!e.senderFrame?.url.startsWith(CASA)) throw new Error('Non permesso.');
  try { return { ok: await f(...a) }; } catch (x) { console.error(nome, x); return { errore: x instanceof Avviso ? x.message : x.code === 'ENOSPC' ? 'Sul disco non c’è più spazio.' : 'Non riesco a raggiungere il sito degli aggiornamenti. Controlla la connessione.' }; }
});
let inCorso = null;
ipcMain.on('programma:chi', (e) => { e.returnValue = { sistema: { darwin: 'mac', win32: 'windows' }[process.platform] || 'linux', guscio, versione: archivio.attuale.versione }; });
chiesto('programma:pronto', () => { clearTimeout(guardia); archivio.conferma(); });
chiesto('programma:controlla', () => archivio.controlla());
chiesto('programma:scarica', () => (inCorso ||= archivio.scarica((x) => finestra?.webContents.send('programma:passo', x)).finally(() => { inCorso = null; })));
chiesto('programma:applica', () => { const v = archivio.applica(); setTimeout(carica, 50); return v; });
chiesto('programma:installatore', () => shell.openExternal(INSTALLATORE));

function menu() {
  if (process.platform !== 'darwin') return Menu.setApplicationMenu(null);      // su Windows niente barra: F11 per lo schermo intero
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    { label: 'Paesaggio', submenu: [{ role: 'about', label: 'Informazioni su Paesaggio' }, { type: 'separator' }, { role: 'hide', label: 'Nascondi Paesaggio' }, { role: 'hideOthers', label: 'Nascondi altre' }, { role: 'unhide', label: 'Mostra tutte' }, { type: 'separator' }, { role: 'quit', label: 'Esci da Paesaggio' }] },
    { label: 'Modifica', submenu: [{ role: 'undo', label: 'Annulla' }, { role: 'redo', label: 'Ripeti' }, { type: 'separator' }, { role: 'cut', label: 'Taglia' }, { role: 'copy', label: 'Copia' }, { role: 'paste', label: 'Incolla' }, { role: 'selectAll', label: 'Seleziona tutto' }] },
    { label: 'Finestra', submenu: [{ role: 'togglefullscreen', label: 'Schermo intero' }, { role: 'minimize', label: 'Contrai' }, { role: 'close', label: 'Chiudi' }] },
  ]));
}
