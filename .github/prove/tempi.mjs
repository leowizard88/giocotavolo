// Temporaneo: dove va il tempo all'avvio. node tempi.mjs [finta] [opzioni di Chromium]
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { createRequire } from 'node:module';
const D = path.resolve('.'), q = createRequire(path.join(D, 'x.cjs')), { chromium } = q('playwright-core'), finta = process.argv.includes('finta'), opz = process.argv.slice(2).filter((x) => x !== 'finta'), dati = fs.mkdtempSync(path.join(os.tmpdir(), 'tempi-')); const T = Date.now(), dico = (...a) => console.log('T', ((Date.now() - T) / 1000).toFixed(1), ...a);
const spia = (finta) => {
  const P = WebGL2RenderingContext.prototype, C = window.CONTO = {}, segna = (k, t) => { const c = C[k] ??= [0, 0, 0]; c[0]++; c[1] += t; c[2] = Math.max(c[2], t); };
  if (finta) HTMLCanvasElement.prototype.getContext = ((v) => function (t, ...a) { return /^webgl/.test(t) ? null : v.call(this, t, ...a); })(HTMLCanvasElement.prototype.getContext);
  for (const k of Object.getOwnPropertyNames(P)) { const d = Object.getOwnPropertyDescriptor(P, k); if (typeof d.value !== 'function') continue; P[k] = function (...a) { const t = performance.now(), r = d.value.apply(this, a); segna(k, performance.now() - t); return r; }; }
  const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (...a) { const t = performance.now(), r = g.apply(this, a); segna('getContext ' + a[0], performance.now() - t); return r; };
  const rf = requestAnimationFrame; window.requestAnimationFrame = (f) => rf((t) => { const s = performance.now(); f(t); const d = performance.now() - s; segna('quadro', d); if (d > 500) console.log('QUADRO', Math.round(s), Math.round(d)); });
  const w = Worker.prototype.postMessage; window.SEGNI = []; const osserva = () => { const S = window.PAESAGGIO; if (!S?.pronto) return setTimeout(osserva, 20); const m = (n) => window.SEGNI.push([n, Math.round(performance.now())]); m('codice'); S.motore?.pronto?.then(() => m('motore')); S.pronto.then(() => m('pronto')); }; osserva();
  new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.duration > 700) window.SEGNI.push(['blocco', Math.round(e.startTime), Math.round(e.duration)]); }).observe({ entryTypes: ['longtask'] });
};
const porta = 9400, f = spawn(q('electron'), [D, `--remote-debugging-port=${porta}`, `--user-data-dir=${dati}`, ...(process.platform === 'linux' ? ['--no-sandbox'] : []), ...opz], { env: { ...process.env, PAESAGGIO_AGGIORNAMENTI: 'http://127.0.0.1:9/x' }, stdio: 'ignore' }); let b, p;
setTimeout(() => { dico('FERMO'); f.kill(); process.exit(1); }, 280000);
while (!p) { await new Promise((r) => setTimeout(r, 200)); b ??= await chromium.connectOverCDP(`http://127.0.0.1:${porta}`).catch(() => undefined); p = b?.contexts()[0]?.pages().find((x) => x.url().startsWith('gioco://')); } dico('finestra');
const pronto = () => p.waitForFunction(() => window.PAESAGGIO?.pronto && document.querySelector('.menu, .foglio'), null, { timeout: 250000 }).then(() => p.evaluate(() => window.PAESAGGIO.pronto.then(() => 1)));
await pronto(); dico('primo avvio pronto');
for (const giro of [1, 2]) {
  await p.context().addInitScript(spia, finta); const c = await p.context().newCDPSession(p); await c.send('Profiler.enable'); await c.send('Profiler.setSamplingInterval', { interval: 2000 }); const t = Date.now(); await p.reload({ waitUntil: 'commit' }); await c.send('Profiler.start'); await pronto(); await p.waitForTimeout(3000); const { profile } = await c.send('Profiler.stop'); dico('GIRO', giro, 'in', Date.now() - t - 3000, 'ms');
  console.log('   segni', JSON.stringify(await p.evaluate(() => window.SEGNI))); console.log('   webgl', JSON.stringify(Object.entries(await p.evaluate(() => window.CONTO)).sort((a, b) => b[1][1] - a[1][1]).slice(0, 14).map(([k, v]) => [k, v[0], Math.round(v[1]), Math.round(v[2])])));
  const io = new Map(), per = new Map(profile.nodes.map((n) => [n.id, n])); profile.samples.forEach((s, i) => { const n = per.get(s).callFrame, k = `${n.functionName || '?'} ${n.url.split('/').pop()}:${n.lineNumber}:${n.columnNumber}`; io.set(k, (io.get(k) || 0) + profile.timeDeltas[i] / 1000); }); console.log('   cpu', JSON.stringify([...io].sort((a, b) => b[1] - a[1]).slice(0, 14).map(([k, v]) => [k, Math.round(v)]))); if (giro === 1) break;
}
f.kill(); process.exit(0);
