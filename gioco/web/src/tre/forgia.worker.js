// Scolpisce i modelli lontano dall'interfaccia: riceve un nome, restituisce le geometrie già pronte per la scheda video.
import { modella } from './sdf.js';
import { CREATURE } from './creature.js';
import { STRUTTURE } from './strutture.js';
import { geometrieIsola } from './terreni.js';

function smonta(g) {
  if (!g) return null;
  const att = Object.fromEntries(Object.entries(g.attributes).map(([k, a]) => [k, { a: a.array, n: a.itemSize }]));
  return { att, idx: g.index.array };
}

self.onmessage = ({ data: { id, tipo, nome, passo } }) => {
  try {
    let pezzi;
    if (tipo === 'terreno') pezzi = geometrieIsola(nome);
    else {
      const f = (tipo === 'creatura' ? CREATURE : STRUTTURE)[nome];
      if (!f) throw new Error('modello mancante: ' + nome);
      pezzi = { corpo: modella(f(), { passo }) };
    }
    const out = Object.fromEntries(Object.entries(pezzi).map(([k, g]) => [k, smonta(g)]));
    const da = Object.values(out).filter(Boolean).flatMap((g) => [g.idx.buffer, ...Object.values(g.att).map((a) => a.a.buffer)]);
    self.postMessage({ id, ok: out }, da);
  } catch (e) { self.postMessage({ id, errore: String(e.message || e) }); }
};
