// L'anteprima: la carta in grande a sinistra e, accanto, le sue parole chiave spiegate.
import { carta } from '../carta.js';
import { haIcona, icona } from '../disegni.js';
import { el } from './pezzi.js';
import { parole } from './parole.js';

export function riempiLente(e, c, stat = null) {
  const p = parole(c, stat), lettere = p.reduce((s, x) => s + x.nome.length + x.testo.length + 26, 0);
  e.innerHTML = ''; e.append(carta(c, { stat: stat && stat.attacco != null ? stat : null }));
  if (p.length) e.append(el(`<ul class="${lettere > 900 ? 'fitta' : lettere > 560 ? 'piena' : ''}">${p.map((x) => `<li class="${x.nuova ? 'nuova' : ''}"><b>${haIcona(x.nome) ? icona(x.nome) : ''}${x.nome}</b>${x.testo}</li>`).join('')}</ul>`));
}
