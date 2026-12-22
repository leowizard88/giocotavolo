// Ogni parola chiave del catalogo ha la sua spiegazione, e nessuna spiegazione resta senza una carta che la usi.
//   node prova-parole.mjs    (serve python3: il catalogo viene dal motore)
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { parole, SPIEGA } from './src/gioco/parole.js';

const qui = fileURLToPath(new URL('../motore', import.meta.url));
const { carte } = JSON.parse(execFileSync('python3', ['-c', 'import json, sessione; print(json.dumps(sessione.catalogo()))'], { cwd: qui, env: { ...process.env, PYTHONPATH: '../../simulatore2' }, maxBuffer: 1 << 26 }));
const viste = new Map(); let rotte = 0;
for (const c of carte) {
  const p = parole(c).map((x) => x.nome); p.forEach((n) => viste.set(n, (viste.get(n) || 0) + 1));
  for (const k of c.keyword) if (!SPIEGA[k] && k !== 'Solo difendere') { rotte++; console.log(`${c.nome}: "${k}" non è spiegata`); }
}
for (const stato of ['Sospesa', 'Imprigionata', 'Pacifizzata', 'Infetta', 'Depressa', 'Furiosa', 'Prione']) if (!parole({ nome: 'x', testo: '', keyword: [] }, { keyword: [], stati: [stato] }).some((x) => x.nome === stato && x.nuova)) { rotte++; console.log(`stato ${stato}: non è spiegato`); }
for (const k of Object.keys(SPIEGA)) if (!viste.has(k) && !['Furiosa', 'Infetta', 'Imprigionata', 'Sospesa', 'Depressa', 'Pacifizzata', 'Non può difendere'].includes(k)) { rotte++; console.log(`"${k}": nessuna carta la nomina`); }
const piene = carte.map((c) => [parole(c).length, c.nome]).sort((a, b) => b[0] - a[0]).slice(0, 4);
console.log(`${carte.length} carte, ${viste.size} parole usate, ${rotte} da sistemare. Le più piene: ${piene.map(([n, x]) => `${x} ${n}`).join(', ')}`); process.exit(rotte ? 1 : 0);
