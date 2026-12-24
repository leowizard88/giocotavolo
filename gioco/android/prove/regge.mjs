// Quante partite di fila regge il telefono emulato: apre il gioco, comincia una partita contro l'AI, la lascia andare 25 secondi, chiude, da capo.
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
const { _android } = createRequire(new URL('../../desktop/', import.meta.url))('playwright-core');
const APP = 'it.paesaggio.gioco', adb = (...a) => execFileSync('adb', a, { encoding: 'utf8', timeout: 60000 }), QUANTE = Number(process.argv[2] || 5); let n = 0, punto = '';
setTimeout(() => { console.log(`FERMO dopo ${n} partite, a: ${punto}`); process.exit(1); }, 780000).unref();
try {
  for (; n < QUANTE; n++) {
    punto = 'apertura'; adb('shell', 'am', 'force-stop', APP); adb('shell', 'am', 'start', '-W', '-n', APP + '/.Schermo', '--es', 'aggiornamenti', 'http://localhost:9/x.json'); const t = (await _android.devices())[0]; t.setDefaultTimeout(180000); const p = await (await t.webView({ pkg: APP })).page(); p.setDefaultTimeout(180000);
    await p.waitForFunction(() => window.PAESAGGIO?.pronto && document.querySelector('.menu .agg')); await p.evaluate(() => window.PAESAGGIO.pronto); punto = 'partita'; await p.evaluate(() => document.querySelector('.menu [data-v=ia]').click()); await p.waitForSelector('.scelta-ia .via'); await p.evaluate(() => document.querySelector('.scelta-ia .via').click());
    await p.waitForFunction(() => window.PAESAGGIO.partita?.domanda && document.querySelector('.partita canvas.tela'), null, { polling: 500 }); await p.waitForTimeout(25000); await p.evaluate(() => 1); punto = 'chiusura'; await t.close(); console.log('ok  partita', n + 1);
  }
  console.log('TUTTO BENE'); process.exit(0);
} catch (e) { console.log(`CADUTO dopo ${n} partite, a: ${punto}:`, e.message.split('\n')[0]); process.exit(1); }
