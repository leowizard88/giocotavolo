// Due copie del programma giocano fra loro, una crea la stanza e l'altra entra con il codice:
//   node prove/in-rete.mjs [eseguibile] [host:porta di un server PeerJS]      senza server usa quello vero, che serve internet
//   ANDROID=1 node prove/in-rete.mjs      l'app già installata sul telefono collegato ad adb contro un browser (Chrome) su questa macchina
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import { createRequire } from 'node:module';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { _android, chromium } from 'playwright-core';
import { graficaFinta } from './grafica-finta.mjs';
/* STRADA=inoltro: come fra due reti che non si vedono, si gioca solo attraverso i servizi di inoltro veri */
const SOLO = process.env.STRADA === 'inoltro';
const QUI = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), TELEFONO = !!process.env.ANDROID, programma = TELEFONO ? null : process.argv[2] ? path.resolve(process.argv[2]) : createRequire(import.meta.url)('electron'), peer = process.argv[3], lavoro = fs.mkdtempSync(path.join(os.tmpdir(), 'paesaggio-rete-')), figli = [];
const APP = 'it.paesaggio.gioco', CASA = 'https://paesaggio.invalid/', GIOCO = path.join(QUI, 'costruito/gioco'), TIPI = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', wasm: 'application/wasm', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2', mp3: 'audio/mpeg' };
/* si riparte dall'app com'è appena installata: le due copie devono avere la stessa versione */
async function telefono() { const adb = (...a) => execFileSync('adb', a, { encoding: 'utf8', timeout: 120000 }); adb('shell', 'am', 'force-stop', APP); adb('shell', 'pm', 'clear', APP); adb('shell', 'am', 'start', '-W', '-n', APP + '/.Schermo', '--es', 'aggiornamenti', 'http://localhost:9/x.json'); console.log('    telefono aperto'); const t = (await _android.devices())[0]; t.setDefaultTimeout(240000); figli.push({ kill: () => adb('shell', 'am', 'force-stop', APP) }); return (await t.webView({ pkg: APP })).page(); }
async function browser() { const b = await chromium.launch({ channel: 'chrome' }); figli.push({ kill: () => b.close() }); const p = await b.newPage(); await p.route(CASA + '**', (r) => { const f = path.join(GIOCO, decodeURIComponent(new URL(r.request().url()).pathname).slice(1) || 'index.html'); return fs.existsSync(f) ? r.fulfill({ body: fs.readFileSync(f), contentType: TIPI[f.split('.').pop()] || 'application/octet-stream' }) : r.fulfill({ status: 404 }); }); return p; }
async function apri(nome) {
  if (TELEFONO) return pronta(await (nome === 'uno' ? telefono() : browser()), CASA);
  const porta = 9300 + Math.floor(Math.random() * 500), f = spawn(programma, [...(process.argv[2] ? [] : [QUI]), `--remote-debugging-port=${porta}`, `--user-data-dir=${path.join(lavoro, nome)}`, ...(process.platform === 'linux' ? ['--no-sandbox'] : [])], { env: { ...process.env, PAESAGGIO_AGGIORNAMENTI: 'http://127.0.0.1:9/x.json' }, stdio: 'ignore' }); figli.push(f); const fine = Date.now() + 60000; let b, p;
  while (!p) { if (Date.now() > fine) throw new Error(nome + ' non si è aperto'); await new Promise((r) => setTimeout(r, 300)); b ??= await chromium.connectOverCDP(`http://127.0.0.1:${porta}`).catch(() => undefined); p = b?.contexts()[0]?.pages().find((x) => x.url().startsWith('gioco://')); }
  return pronta(p, 'gioco://paesaggio/');
}
async function pronta(p, casa) {
  /* qui si prova la rete: due tavoli 3D disegnati dal processore occupano tutta la macchina e fanno scadere ogni attesa */
  await p.context().addInitScript(graficaFinta); await p.goto(casa + '?' + (SOLO ? 'soloponte' : peer ? 'peer=' + peer : '')); await p.waitForFunction(() => window.PAESAGGIO?.pronto && document.querySelector('.menu'), null, { timeout: 240000 }); await p.evaluate(() => window.PAESAGGIO.pronto.then(() => document.querySelector('.menu [data-v=rete]').click())); await p.waitForSelector('.rete .crea', { timeout: 240000 }); return p;
}
const premi = (p, s) => p.evaluate((x) => document.querySelector(x).click(), s), gioca = (p) => p.waitForFunction(() => window.PAESAGGIO.partita && (window.PAESAGGIO.partita.domanda || window.PAESAGGIO.partita.vista), null, { timeout: 240000, polling: 500 });
/* tutto quello che chi gioca legge in quel momento, avvisi compresi; e, con il servizio vero, se risponde a una domanda diretta */
const scritte = (p) => p.evaluate(() => [...document.querySelectorAll('.stato, .velo, .foglio')].map((x) => x.innerText.replace(/\s+/g, ' ')).join(' | '));
const servizio = async () => { if (peer) return ''; const t = Date.now(); const r = await fetch('https://0.peerjs.com/peerjs/id', { signal: AbortSignal.timeout(20000) }).then((x) => 'risposta ' + x.status, (e) => 'nessuna risposta, ' + (e.cause?.code || e.name)); return ` (servizio interrogato direttamente: ${r} dopo ${Date.now() - t} ms; ${await strade()})`; };
/* quali collegamenti passano da questa macchina, fuori dal gioco: distingue una rete chiusa da un difetto nostro */
const strade = async () => (await Promise.all([['github', 'https://github.com'], ['emqx', 'wss://broker.emqx.io:8084/mqtt'], ['hivemq', 'wss://broker.hivemq.com:8884/mqtt']].map(async ([n, u]) => { const t = Date.now(), e = await (u.startsWith('wss') ? new Promise((si) => { const w = new WebSocket(u, 'mqtt'); w.onopen = () => { si('sì'); w.close(); }; w.onerror = () => si('no'); setTimeout(() => si('muto'), 12000); }) : fetch(u, { signal: AbortSignal.timeout(12000) }).then(() => 'sì', () => 'no')); return `${n} ${e} ${Date.now() - t} ms`; }))).join(', ');
let esito = 1, t0, punto = 'apertura';
/* una pagina bloccata non risponde e l'attesa non finirebbe mai: dopo 7 minuti si smette e si dice dov'era arrivata */
setTimeout(() => { console.error('NON VA: fermo da troppo tempo in questo punto:', punto); figli.forEach((f) => f.kill()); process.exit(1); }, 420000).unref();
try {
  const [a, b] = await Promise.all([apri('uno'), apri('due')]); punto = 'creazione della stanza'; await premi(a, '.crea'); await a.waitForFunction(() => /Aspetto/.test(document.querySelector('.stato')?.textContent || document.querySelector('.foglio')?.textContent || ''), null, { timeout: 40000 }).catch(async () => { throw new Error('la stanza non si apre: ' + await scritte(a) + await servizio()); });
  const codice = await a.evaluate(() => [...document.querySelectorAll('.grande-codice i')].map((x) => x.textContent).join('')); console.log('ok  stanza aperta', codice.length === 5); punto = 'ingresso con il codice';
  await b.evaluate((c) => { const i = document.querySelector('.cod'); i.value = c; i.dispatchEvent(new Event('input')); document.querySelector('.entra').click(); }, codice); t0 = Date.now(); punto = 'inizio della partita'; await Promise.all([gioca(a), gioca(b)]).catch(async () => { throw new Error('la partita non comincia: ' + await b.evaluate(() => document.querySelector('.foglio, .velo')?.innerText)); }); console.log(`ok  la partita è cominciata in tutte e due le copie${SOLO ? ', solo attraverso l’inoltro' : ''}, dopo`, Date.now() - t0, 'ms');
  punto = 'faccine'; for (const [x, y, k] of [[a, b, 'ciao'], [b, a, 'oh']]) { await x.evaluate((z) => { const P = window.PAESAGGIO.partita; P.lato(P.io, '.ritratto').click(); document.querySelector(`[data-faccina=${z}]`).click(); }, k); await y.waitForSelector('.fumetto.suo', { timeout: 15000 }); } console.log('ok  le faccine arrivano dall’altra parte'); esito = 0;
} catch (e) { console.error('NON VA:', e.message); } finally { figli.forEach((f) => { try { f.kill(); } catch (e) { console.error('   non si chiude:', e.message.split('\n')[0]); } }); setTimeout(() => { try { fs.rmSync(lavoro, { recursive: true, force: true }); } catch { /* temporanea */ } process.exit(esito); }, 1500); }
