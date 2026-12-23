// Prova le sculture senza browser: ogni creatura e ogni Struttura si deve cuocere, coi triangoli e le ossa nei limiti.
//   node prova-creta.mjs [nome|nome…]
import { BESTIARIO } from './src/tre/creta/bestiario.js';
import { LUOGHI } from './src/tre/scene/luoghi.js';
import { STRUTTURE } from './src/tre/creta/strutture.js';
import { Creta } from './src/tre/creta/creta.js';
import { execFileSync } from 'node:child_process';

console.error = () => {}; // three.js stampa l'intera geometria quando trova un NaN: qui basta la riga del rapporto
const chi = process.argv[2]?.split('|'); let rotte = 0, tot = 0, n = 0; const righe = [];
for (const [nome, r] of Object.entries({ ...BESTIARIO, ...STRUTTURE })) {
  if (chi && !chi.includes(nome)) continue; const t = performance.now();
  try {
    let h = 7; for (const x of nome) h = (h * 31 + x.charCodeAt(0)) >>> 0; const m = new Creta(h % 97 + 1); r.fa(m); const f = m.cuoci(r.fine || 40), ms = performance.now() - t, p = f.g.attributes.position.array; tot += ms; n++;
    const mali = []; if (p.some((x) => !Number.isFinite(x))) mali.push('NaN'); if (f.triangoli > (nome in STRUTTURE ? 26000 : 18500)) mali.push('troppi triangoli'); if (f.basso < -0.12) mali.push('sotto terra ' + f.basso.toFixed(2)); if (f.larga * (r.taglia || 1) > 1.15) mali.push('largo ' + f.larga.toFixed(2)); if (f.alta * (r.taglia || 1) > 2.3) mali.push('alto ' + f.alta.toFixed(2)); righe.push([nome, f.triangoli, f.ossa.length, f.alta.toFixed(2), f.larga.toFixed(2), ms.toFixed(0), mali.join(', ')]); if (mali.length) rotte++;
  } catch (e) { rotte++; righe.push([nome, 'ROTTA', e.stack.split('\n').slice(0, 4).join(' ')]); }
}
if (!chi) { // nessuna Creatura, Struttura o Terreno del gioco può restare senza la sua scena
  const carte = JSON.parse(execFileSync('python3', ['-c', 'import json, sessione; print(json.dumps(sessione.catalogo()["carte"]))'], { cwd: new URL('../motore', import.meta.url), env: { ...process.env, PYTHONPATH: new URL('../../simulatore2', import.meta.url).pathname, PYTHONDONTWRITEBYTECODE: '1' } }));
  for (const c of carte) { const t = JSON.stringify(c.tipo ?? c.tipi); if ((/creatura/i.test(t) && !(c.nome in BESTIARIO)) || (/struttura/i.test(t) && !(c.nome in STRUTTURE))) { rotte++; righe.push([c.nome, 'MANCA', '', '', '', '', 'senza scultura']); } if (/terreno/i.test(t) && !(c.nome in LUOGHI)) { rotte++; righe.push([c.nome, 'MANCA', '', '', '', '', 'senza diorama']); } }
}
for (const r of righe) if (chi || r[6] || r[1] === 'ROTTA') console.log(r.join('  ')); console.log(`${n} sculture, ${(tot / Math.max(1, n)).toFixed(0)} ms l'una, ${rotte} da rivedere`); process.exit(rotte ? 1 : 0);
