// Prova il programma vero, costruito o installato, dall'apertura a un aggiornamento:
//   node prove/programma.mjs [eseguibile] [cartella delle foto]      senza eseguibile usa Electron sui file di questa cartella
//   ANDROID=app.apk node prove/programma.mjs - [foto]                 l'app per Android, su un telefono (vero o emulato) collegato ad adb
// Un sito finto offre prima una versione buona, poi una rotta. Niente qui tocca il sito vero né i dati di chi gioca.
import { graficaFinta } from './grafica-finta.mjs';
import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import { createRequire } from 'node:module';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { _android, chromium } from 'playwright-core';
const QUI = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), richiedi = createRequire(import.meta.url), { impacchetta } = richiedi('../pacco.cjs');
const APK = process.env.ANDROID, ATTESA = APK ? 240000 : 60000, programma = APK ? null : process.argv[2] ? path.resolve(process.argv[2]) : richiedi('electron'), foto = process.argv[3] ? path.resolve(process.argv[3]) : null; if (foto) fs.mkdirSync(foto, { recursive: true });
const lavoro = fs.mkdtempSync(path.join(os.tmpdir(), 'paesaggio-prova-')), base = JSON.parse(fs.readFileSync(path.join(QUI, 'costruito/gioco.json'), 'utf8')), V = base.versione.split('.').map(Number), dopo = (n) => `${V[0]}.${V[1]}.${V[2] + n}`;

// ---- il sito finto ----
const rete = {}; let presi = 0;
const server = http.createServer((q, r) => { const x = rete[q.url]; if (!x) return r.writeHead(404).end(); const m = /^bytes=(\d+)-(\d+)$/.exec(q.headers.range || ''); const b = m ? x.subarray(+m[1], +m[2] + 1) : x; if (q.url.endsWith('.bin')) presi += b.length; r.writeHead(m ? 206 : 200, { 'content-length': b.length }).end(b); });
await new Promise((s) => server.listen(0, '127.0.0.1', s));
function esce(versione, cambia) {
  const d = path.join(lavoro, 'v' + versione); fs.cpSync(path.join(QUI, 'costruito/gioco'), d, { recursive: true }); const f = path.join(d, 'gioco.js'); fs.writeFileSync(f, cambia(fs.readFileSync(f, 'utf8')));
  const p = impacchetta(d, { versione, guscio: base.guscio, pacco: versione + '.bin', novita: [{ versione, data: '2026-12-24', voci: ['Una carta di prova.', 'Un’altra novità di prova.'] }, ...base.novita] }); rete['/aggiornamento.json'] = Buffer.from(JSON.stringify(p.manifesto)); rete[`/${versione}.bin`] = p.pacco; fs.rmSync(d, { recursive: true });
}
const conVersione = (v) => (t) => { const n = t.split(`versione:"${base.versione}",data:`); assert.equal(n.length, 2, 'non trovo la versione dentro gioco.js'); return n.join(`versione:"${v}",data:`); };

// ---- aprire e chiudere ----
/* il server del gioco può essere spento: allora il gioco nasconde gli account e va avanti. È l'unica richiesta che può non riuscire */
const SERVER = /'(https:\/\/[^']+)'/.exec(fs.readFileSync(path.join(QUI, '../web/src/gioco/server.js'), 'utf8'))[1];
const errori = []; let figlio, browser, p;
/* SENZA_3D=1: per le macchine senza scheda grafica (i Mac Intel di GitHub). WebGL risponde a tutto e non disegna niente: si prova
   tutto il resto, cioè installazione, motore, partita, aggiornamenti e salvataggi. */
const senza3D = !!process.env.SENZA_3D;
/* sul telefono: stessa pagina e stesse prove, ma si apre, si chiude e si torna indietro come farebbe una persona */
const APP = 'it.paesaggio.gioco', adb = (...a) => execFileSync('adb', a, { encoding: 'utf8', timeout: 120000 }), tasto = (k) => adb('shell', 'input', 'keyevent', k), dorme = (ms) => new Promise((r) => setTimeout(r, ms)); let telefono;
const davanti = () => /ResumedActivity.*it\.paesaggio\.gioco/.test(adb('shell', 'dumpsys', 'activity', 'activities'));
async function apriTelefono() {
  if (!telefono) { await collega(); adb('install', '-r', APK); adb('reverse', `tcp:${server.address().port}`, `tcp:${server.address().port}`); }
  adb('shell', 'am', 'start', '-W', '-n', APP + '/.Schermo', '--es', 'aggiornamenti', `http://localhost:${server.address().port}/aggiornamento.json`, '--ei', 'guardia', '60000'); p = await (await telefono.webView({ pkg: APP })).page(); p.setDefaultTimeout(ATTESA);
  figlio = { detto: () => adb('logcat', '-d', '-t', '400', 'Paesaggio:V', 'chromium:V', 'AndroidRuntime:E', 'cr_*:W', '*:S'), kill() {} };
}
/* dal menu: Indietro due volte esce. La memoria della pagina si scrive poco dopo, quindi si aspetta prima di chiudere il processo */
async function chiudiTelefono() { if (await p.evaluate(() => !!document.querySelector('.schermo .dietro'))) { tasto('KEYCODE_BACK'); await p.waitForSelector('.menu .agg', { timeout: 20000 }); } tasto('KEYCODE_BACK'); await dorme(4000); assert.ok(davanti(), 'un solo Indietro non deve chiudere il gioco'); /* le due pressioni in un comando solo: fra due comandi un emulatore carico può metterci più dei 2,5 secondi concessi */ adb('shell', 'input keyevent KEYCODE_BACK; sleep 0.4; input keyevent KEYCODE_BACK'); await dorme(8000); assert.ok(!davanti(), 'due Indietro devono chiudere il gioco'); adb('shell', 'am', 'force-stop', APP); await collega(); }
/* un collegamento nuovo: quello vecchio ricorda le pagine che non ci sono più */
async function collega() { await telefono?.close(); telefono = (await _android.devices())[0]; assert.ok(telefono, 'nessun telefono collegato'); telefono.setDefaultTimeout(ATTESA); }
async function apri() {
  if (APK) await apriTelefono(); else await apriComputer();
  if (senza3D) { await p.context().addInitScript(graficaFinta); await p.reload(); }
  ascolta();
}
function ascolta() {
  p.on('pageerror', (e) => errori.push(e.message)); p.on('console', (m) => { if (m.type() === 'error' && !m.location().url.startsWith(SERVER + '/vivo')) errori.push(m.text()); });
}
/* tornando alla versione buona l'app chiude la pagina bloccata e ne apre una nuova: la prova si ricollega a quella */
async function segui() {
  if (!p.isClosed()) await p.waitForEvent('close', { timeout: 200000 }); await collega();
  p = await (await telefono.webView({ pkg: APP })).page(); p.setDefaultTimeout(ATTESA); if (senza3D) { await p.context().addInitScript(graficaFinta); await p.reload(); } ascolta();
}
/* che cosa sa fare la grafica di questo telefono, quanti quadri disegna e se il server del gioco si raggiunge */
const misura = () => p.evaluate(async (server) => {
  const g = document.createElement('canvas').getContext('webgl2'), x = g?.getExtension('WEBGL_debug_renderer_info'), mezzo = !!g?.getExtension('EXT_color_buffer_float'), prova = (n) => { const r = g.createRenderbuffer(); g.bindRenderbuffer(g.RENDERBUFFER, r); g.renderbufferStorageMultisample(g.RENDERBUFFER, n, g.RGBA16F, 64, 64); const b = g.createFramebuffer(); g.bindFramebuffer(g.FRAMEBUFFER, b); g.framebufferRenderbuffer(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.RENDERBUFFER, r); return g.checkFramebufferStatus(g.FRAMEBUFFER) === g.FRAMEBUFFER_COMPLETE; };
  /* rilegge nove punti di quello che il gioco ha appena disegnato */
  const punti = () => { const v = window.PAESAGGIO.vetrina, t = v?.r.getContext(); if (!t) return null; v.r.render(v.s, v.cam); const o = [], q = new Uint8Array(4); for (const y of [0.2, 0.5, 0.8]) for (const x of [0.2, 0.5, 0.8]) { t.readPixels(t.drawingBufferWidth * x, t.drawingBufferHeight * y, 1, 1, t.RGBA, t.UNSIGNED_BYTE, q); o.push([...q].slice(0, 3).join('.')); } return [v.nome, v.o.visible, v.u.k.value, t.getError(), ...o]; };
  let quadri = 0, va = true; const giro = () => { quadri++; if (va) requestAnimationFrame(giro); }; requestAnimationFrame(giro); await new Promise((r) => setTimeout(r, 5000)); va = false; const t = performance.now(), rete = await fetch(server + '/vivo').then((r) => r.status, (e) => e.message), c = document.querySelector('canvas');
  return { grafica: x && g.getParameter(x.UNMASKED_RENDERER_WEBGL), mezzo, piano: g && prova(0), liscio: g && prova(4), lato: g?.getParameter(g.MAX_TEXTURE_SIZE), quadri: quadri / 5, disegnato: punti(), tela: c && [c.className, c.width, c.height], persa: c?.getContext('webgl2')?.isContextLost(), schermo: [innerWidth, innerHeight, devicePixelRatio], server: rete, ms: Math.round(performance.now() - t), account: !document.querySelector('.menu .conto')?.hidden };
}, SERVER);
async function apriComputer() {
  const porta = 9300 + Math.floor(Math.random() * 500); figlio = spawn(programma, [...(process.argv[2] ? [] : [QUI]), `--remote-debugging-port=${porta}`, `--user-data-dir=${path.join(lavoro, 'dati')}`, ...(process.platform === 'linux' ? ['--no-sandbox'] : [])], { env: { ...process.env, PAESAGGIO_AGGIORNAMENTI: `http://127.0.0.1:${server.address().port}/aggiornamento.json`, PAESAGGIO_GUARDIA: process.env.PAESAGGIO_GUARDIA || '40000' }, stdio: ['ignore', 'pipe', 'pipe'] });
  let detto = ''; figlio.stdout.on('data', (d) => { detto += d; }); figlio.stderr.on('data', (d) => { detto += d; }); figlio.detto = () => detto;
  const fine = Date.now() + 60000; for (;;) { try { browser = await chromium.connectOverCDP(`http://127.0.0.1:${porta}`); break; } catch (e) { if (Date.now() > fine || figlio.exitCode !== null) throw new Error('Il programma non si è aperto.\n' + detto.slice(-3000)); await new Promise((r) => setTimeout(r, 300)); } }
  for (;;) { p = browser.contexts()[0]?.pages().find((x) => x.url().startsWith('gioco://')); if (p) break; if (Date.now() > fine) throw new Error('La finestra non ha aperto il gioco.\n' + detto.slice(-3000)); await new Promise((r) => setTimeout(r, 200)); }
}
async function chiudi() { if (APK) return chiudiTelefono(); const f = figlio; await p.evaluate(() => { setTimeout(() => window.close(), 50); }); const uscito = await Promise.race([new Promise((r) => (f.exitCode !== null ? r(true) : f.once('exit', () => r(true)))), new Promise((r) => setTimeout(() => r(false), 15000))]); await browser.close().catch(() => {}); if (!uscito) { f.kill(); throw new Error('Il programma non si chiude.'); } }
const pronto = () => p.waitForFunction(() => window.PAESAGGIO?.pronto && document.querySelector('.menu .agg'), null, { timeout: ATTESA }).then(() => p.evaluate(() => window.PAESAGGIO.pronto.then((c) => c.carte.length)));
/* sul telefono si fotografa lo schermo vero; a rimpicciolire la foto ci pensa la pagina */
const schermo = async (n) => { const png = execFileSync('adb', ['exec-out', 'screencap', '-p'], { maxBuffer: 1e8 }).toString('base64'); const u = await p.evaluate(async (b) => { const i = await createImageBitmap(await (await fetch('data:image/png;base64,' + b)).blob()), c = document.createElement('canvas'), k = 0.6; c.width = i.width * k; c.height = i.height * k; c.getContext('2d').drawImage(i, 0, 0, c.width, c.height); return c.toDataURL('image/jpeg', 0.7); }, png); fs.writeFileSync(path.join(foto, n + '.jpg'), Buffer.from(u.split(',')[1], 'base64')); };
const scatta = async (n) => { if (foto && APK) await schermo(n).catch((e) => console.log('   foto non riuscita:', n, e.message.split('\n')[0])); else if (foto) await p.screenshot({ path: path.join(foto, n + '.jpg'), type: 'jpeg', quality: 60, timeout: 60000 }).catch((e) => console.log('   foto non riuscita:', n, e.message.split('\n')[0])); };
const quadro = (re) => p.waitForFunction((s) => new RegExp(s).test(document.querySelector('.quadro-v')?.innerText || ''), re.source, { timeout: ATTESA });
const versione = () => p.evaluate(() => window.PROGRAMMA.versione); const T0 = Date.now(), passo = (t) => console.log('ok ', `${((Date.now() - T0) / 1000).toFixed(0)} s`.padStart(6), t); const premi = (s) => p.evaluate((x) => document.querySelector(x).click(), s);

try {
  esce(dopo(1), conVersione(dopo(1)));
  await apri(); const carte = await pronto(); assert.ok(carte > 290); assert.equal(await versione(), base.versione); passo(`si apre: versione ${base.versione}, motore delle regole avviato, ${carte} carte`);
  assert.equal(await p.evaluate(() => typeof window.require + typeof window.process), 'undefinedundefined'); passo('la pagina non tocca il computer: solo il ponte');
  await p.evaluate(() => localStorage.setItem('paesaggio.mazzi', JSON.stringify([{ id: 'prova', nome: 'Il mio mazzo', carte: ['Radura'], terreno: 'Radura' }])));
  await p.waitForSelector('.menu .agg.nuovo', { timeout: 20000 }); await scatta('1-menu'); passo('sul menu compare il segnale della versione nuova');
  if (APK) { console.log('    ', JSON.stringify(await misura())); await dorme(15000); await scatta('1-menu-dopo'); }
  await premi('.menu .agg'); await quadro(/È uscita la/); await scatta('2-aggiornamenti'); await premi('[data-f=scarica]'); await quadro(/è pronta/); passo(`scaricata la ${dopo(1)}: ${(presi / 1e6).toFixed(2)} MB invece di ${(rete[`/${dopo(1)}.bin`].length / 1e6).toFixed(0)}`); assert.ok(presi < 3e6);
  await premi('[data-f=applica]'); await p.waitForFunction((v) => window.PROGRAMMA?.versione === v, dopo(1), { timeout: ATTESA }); passo('la versione nuova si sta aprendo'); await pronto(); await p.waitForFunction(() => /Novità della/.test(document.querySelector('.foglio')?.innerText || ''), null, { timeout: ATTESA }); await scatta('3-dopo'); passo('riaperto con la versione nuova, e racconta le novità');
  assert.equal(await p.evaluate(() => JSON.parse(localStorage.getItem('paesaggio.mazzi'))[0].nome), 'Il mio mazzo'); passo('il mazzo salvato è rimasto');
  await premi('.foglio .opz'); await premi('.menu .agg'); await quadro(/Hai l’ultima versione/); passo('ora dice che è l’ultima');

  esce(dopo(2), () => 'throw new Error("versione rotta apposta");'); await premi('[data-f=cerca]'); await quadro(/È uscita la/); await premi('[data-f=scarica]'); await quadro(/è pronta/); errori.length = 0; await premi('[data-f=applica]');
  await p.waitForFunction((v) => window.PROGRAMMA?.versione === v, dopo(2), { timeout: ATTESA / 2 }); if (APK) await segui(); await p.waitForFunction((v) => window.PROGRAMMA?.versione === v && window.PAESAGGIO, dopo(1), { timeout: 240000 }); await pronto(); assert.ok(errori.every((e) => /rotta apposta/.test(e)), errori.join('\n')); errori.length = 0; passo('una versione che non parte lascia da sola il posto a quella di prima');
  await premi('.menu .agg'); await quadro(/non era partita/); passo('e la scheda lo spiega');

  await chiudi(); await apri(); await pronto(); assert.equal(await versione(), dopo(1)); assert.equal(await p.evaluate(() => JSON.parse(localStorage.getItem('paesaggio.mazzi'))[0].nome), 'Il mio mazzo'); passo('chiuso e riaperto: versione e mazzo ci sono ancora');
  if (!APK) {
    await chiudi(); esce(dopo(1), conVersione(dopo(1))); const pezzi = path.join(lavoro, 'dati/gioco/pezzi'); fs.rmSync(path.join(pezzi, fs.readdirSync(pezzi)[0]));
    await apri(); await pronto(); assert.equal(await versione(), base.versione); await premi('.menu .agg'); await quadro(/non è rimasta/); await quadro(/Mancava un file/); assert.ok(await p.$('[data-f=installatore]')); passo('se sparisce un file scaricato riparte la versione del programma, e la scheda dice perché e offre l’installatore');
    await premi('[data-f=scarica]'); await quadro(/è pronta/); await premi('[data-f=applica]'); await p.waitForFunction((v) => window.PROGRAMMA?.versione === v, dopo(1), { timeout: ATTESA }); await pronto(); await premi('.foglio .opz'); await premi('.menu .agg'); await quadro(/Hai l’ultima versione/); await premi('.dietro'); passo('riscaricato il file, la versione nuova torna');
  }

  const suoni = await p.evaluate(async () => { const c = new OfflineAudioContext(2, 1, 44100), out = []; for (const f of ['tocco-1', 'colpo-forte-1', 'terreno-luce', 'vittoria']) { const r = await fetch(`suoni/${f}.mp3`); out.push(r.ok && (await c.decodeAudioData(await r.arrayBuffer())).duration > 0); } return out; });
  assert.deepEqual(suoni, [true, true, true, true]); passo('i suoni si aprono');
  const tre = await p.evaluate(() => { const g = document.createElement('canvas').getContext('webgl2'); const x = g?.getExtension('WEBGL_debug_renderer_info'); return g ? g.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : g.RENDERER) : null; }); console.log('    grafica:', tre); assert.ok(tre, 'manca WebGL 2'); assert.equal(tre === 'finto', senza3D);
  await premi('.menu [data-v=ia]'); await p.waitForSelector('.scelta-ia .via', { timeout: ATTESA }); await premi('.scelta-ia .via'); await p.waitForFunction(() => window.PAESAGGIO.partita?.domanda && document.querySelector('.partita canvas.tela'), null, { timeout: 150000, polling: 500 }); await p.waitForTimeout(3000); await scatta('4-partita'); passo('comincia una partita contro l’AI');
  /* si va avanti finché c'è una carta da giocare, poi il sistema si prende il gesto a metà: la carta torna in mano */
  await p.waitForFunction(() => { const P = window.PAESAGGIO.partita; if (!P?.domanda || P.occupato) return false; if (P.dlg) { P.dlg.querySelector('.opz,.opz-carta,button')?.click(); return false; } if (P.domanda.tipo === 'azione' && P.mano.some((k) => k.e.classList.contains('giocabile'))) return true; const m = [...P.mira.values()]; if (P.domanda.tipo === 'scelta' && m.length) m[0](); else if (P.secondario.style.display !== 'none') P.fb?.(); else P.fa?.(); return false; }, null, { timeout: 240000, polling: 700 });
  const presa = await p.evaluate(() => { const P = window.PAESAGGIO.partita, e = P.mano.find((k) => k.e.classList.contains('giocabile')).e, r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = Math.min(innerHeight - 10, r.top + 30), ev = (t, dy, o) => e.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, clientX: x, clientY: y - dy, pointerId: 7, pointerType: 'touch', isPrimary: true, ...o })), st = () => [!!P.trascina, document.querySelectorAll('.in-mano.presa').length], n = P.mano.length; ev('pointerdown', 0); ev('pointermove', 60); ev('pointermove', 150); const su = st(); ev('pointerup', 300, { pointerId: 8, isPrimary: false }); const due = st(); ev('pointercancel', 150); return [su, due, st(), P.mano.length === n]; });
  assert.deepEqual(presa, [[true, 1], [true, 1], [false, 0], true]); passo('un secondo dito o un gesto interrotto non giocano la carta');
  const testi = await p.evaluate(() => { const e = document.createElement('i'); e.style.fontSize = '2px'; document.body.append(e); const minimo = getComputedStyle(e).fontSize; e.remove(); return [minimo, [...document.querySelectorAll('.partita *')].filter((x) => [...x.childNodes].some((n) => n.nodeType === 3 && n.data.trim()) && getComputedStyle(x).userSelect !== 'none').map((x) => x.className || x.tagName)]; });
  assert.deepEqual(testi, ['2px', []]); passo('i testi delle carte piccole non vengono ingranditi, e in partita niente si seleziona');
  if (APK) {
    /* un dito vero, partendo quasi dal bordo basso, dove Android ha i suoi gesti */
    const da = await p.evaluate(() => { const P = window.PAESAGGIO.partita, k = P.mano.find((x) => x.e.classList.contains('giocabile')), r = k.e.getBoundingClientRect(); window.GESTI = []; for (const t of ['pointerdown', 'pointerup', 'pointercancel']) addEventListener(t, (e) => window.GESTI.push(t.slice(7) + ' ' + Math.round(innerHeight - e.clientY)), true); return [r.left + r.width / 2, innerHeight, innerHeight * 0.95, devicePixelRatio, screen.height - innerHeight, k.nome]; }), [x, alto, , dpr, sopra] = da;
    for (const su of [12, 45]) { adb('shell', 'input', 'touchscreen', 'swipe', Math.round(x * dpr), Math.round((sopra + alto - su) * dpr), Math.round(x * dpr), Math.round((sopra + alto - su - 60) * dpr), '1500'); await dorme(2500); const g = await p.evaluate(() => { const P = window.PAESAGGIO.partita, r = [window.GESTI.splice(0), !!P.trascina, document.querySelectorAll('.in-mano.presa').length]; return r; }); console.log(`     dito da ${su} punti dal bordo:`, JSON.stringify(g)); assert.ok(davanti(), 'il gesto ha chiuso il gioco'); assert.deepEqual(g.slice(1), [false, 0]); if (su === 45) assert.ok(g[0].length === 2 && /^up/.test(g[0][1]), 'il gioco non ha sentito il dito'); }
    const mano = await p.evaluate(() => window.PAESAGGIO.partita.mano.map((k) => { const r = k.e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right - innerWidth)]; })); assert.ok(mano.every(([a, b]) => a >= 0 && b <= 0), 'la mano esce dallo schermo: ' + JSON.stringify(mano));
    await scatta('5-mano'); passo('le carte si prendono col dito dal fondo dello schermo, senza uscire dal gioco');
  }
  assert.deepEqual(errori, []); passo('nessun errore nella pagina');
  /* Indietro chiude una cosa per volta: se il dito di prima ha lasciato una carta scelta, il primo la annulla e basta */
  if (APK && await p.evaluate(() => !!(window.PAESAGGIO.partita.sel || window.PAESAGGIO.partita.mnu))) { tasto('KEYCODE_BACK'); await p.waitForFunction(() => { const P = window.PAESAGGIO.partita; return P && !P.sel && !P.mnu; }, null, { timeout: 30000 }); assert.equal(await p.evaluate(() => !!document.querySelector('.velo.pausa')), false); passo('Indietro annulla la carta scelta, senza aprire la pausa'); }
  if (APK) { tasto('KEYCODE_BACK'); await p.waitForSelector('.velo.pausa', { timeout: 30000 }); tasto('KEYCODE_BACK'); await p.waitForFunction(() => !document.querySelector('.velo.pausa') && window.PAESAGGIO.partita, null, { timeout: 30000 }); assert.ok(davanti()); passo('Indietro apre e chiude la pausa, senza uscire dalla partita'); adb('shell', 'am', 'force-stop', APP); } else await chiudi(); passo('si chiude'); console.log('TUTTO BENE');
} catch (e) { console.error('\nNON VA:', e.message, '\nerrori della pagina:', errori.slice(0, 5), '\n', figlio?.detto?.().slice(-2000)); await scatta('errore').catch(() => {}); figlio?.kill(); process.exitCode = 1; } finally { server.close(); server.closeAllConnections(); setTimeout(() => { try { fs.rmSync(lavoro, { recursive: true, force: true, maxRetries: 5 }); } catch { /* cartella temporanea */ } process.exit(); }, 1000); }
