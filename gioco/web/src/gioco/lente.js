// L'anteprima: la carta in grande a sinistra e, accanto, le carte che ne nascono e le parole chiave spiegate.
import { carta } from '../carta.js';
import { haIcona, icona } from '../disegni.js';
import { el } from './pezzi.js';
import { parole } from './parole.js';

/* le parole chiave da spiegare, in un elenco già scritto; null se non ce ne sono. Quelle delle carte nate si spiegano con quelle della madre, senza ripetere a parole una carta che già si vede */
export function spiegate(c, stat = null, nate = []) {
  const mostrate = new Set(nate.map((x) => x.carta.nome)), p = parole(c, stat).filter((x) => !mostrate.has(x.nome));
  for (const n of nate) for (const x of parole(n.carta)) if (!mostrate.has(x.nome) && !p.some((y) => y.nome === x.nome)) p.push(x);
  if (!p.length) return null; const lettere = p.reduce((s, x) => s + x.nome.length + x.testo.length + 26, 0);
  const l = el(`<ul class="${lettere > 900 ? 'fitta' : lettere > 560 ? 'piena' : ''}">${p.map((x) => `<li class="${x.nuova ? 'nuova' : ''}"><b>${haIcona(x.nome) ? icona(x.nome) : ''}${x.nome}</b>${x.testo}</li>`).join('')}</ul>`); l._lettere = lettere; return l;
}
/* nate: [{ come, carta }] da derivate.js */
/* stat.token: è una copia token di una carta vera (Duplodiota), e si vede dalla cornice */
export function riempiLente(e, c, stat = null, nate = []) {
  const l = spiegate(c, stat, nate), fianco = el(`<div class="fianco${nate.length ? ` nate-${nate.length}${l?._lettere > 380 ? ' affianca' : ''}` : ''}"></div>`);
  e.innerHTML = ''; e.append(carta(stat?.token ? { ...c, token: true } : c, { stat: stat && stat.attacco != null ? stat : null }));
  if (nate.length) { const f = el('<div class="nate"></div>'); for (const n of nate) { const g = el(`<figure><figcaption>${n.come}</figcaption></figure>`); g.append(carta(n.carta)); f.append(g); } fianco.append(f); }
  if (l) fianco.append(l);
  if (fianco.childNodes.length) e.append(fianco);
}
