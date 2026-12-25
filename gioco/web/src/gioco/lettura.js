// La carta letta sul telefono: a tutto schermo, resta finché non la si tocca. Vale ovunque ci sia una carta: mano, tavolo, finestre, mazzi, bustine.
import { carta, elencoTesto } from '../carta.js';
import { derivate } from './derivate.js';
import { Dito } from './dito.js';
import { spiegate } from './lente.js';
import { el } from './pezzi.js';
import { suona } from '../suoni.js';

const LETTO = 'paesaggio.letto', LEGGIBILE = 14;      // sotto questa misura il testo si riscrive in grande
export function chiudiLettura() { document.querySelector('.lettura')?.remove(); }
export function apriLettura(radice, { c, stat = null }, cat) {
  chiudiLettura(); const nate = derivate(c, cat), e = el('<section class="lettura" role="dialog" aria-modal="true"><div class="scorri"><div class="madre"></div><div class="fianco"></div></div><p>Tocca per chiudere</p></section>'), f = e.querySelector('.fianco'); e.setAttribute('aria-label', c.nome);
  const k = carta(stat?.token ? { ...c, token: true } : c, { stat: stat && stat.attacco != null ? stat : null }); e.querySelector('.madre').append(k); radice.append(e);
  if (parseFloat(getComputedStyle(k.querySelector('.c-testo')).fontSize) < LEGGIBILE) f.append(el(`<div class="in-grande">${elencoTesto(c)}</div>`));
  const p = spiegate(c, stat, nate); if (p) f.append(p);
  for (const n of nate) { const g = el(`<figure><figcaption>${n.come}</figcaption></figure>`), d = carta(n.carta); g.append(d); f.append(g); if (parseFloat(getComputedStyle(d.querySelector('.c-testo')).fontSize) < LEGGIBILE) g.append(el(`<div class="in-grande">${elencoTesto(n.carta)}</div>`)); }
  if (!f.childNodes.length) f.remove(); e.onclick = () => { e.remove(); suona('posa', { v: 0.4 }); }; suona('gira', { v: 0.5 }); navigator.vibrate?.(12); requestAnimationFrame(() => e.classList.add('su'));
}
/* la carta disegnata sotto il dito; se lì c'è solo il suo nome (la riga di un mazzo) si legge il nome */
function sottoIlDito(b, x, y, S) {
  if (!b?.closest || b.closest('.lettura,.coperta,input,.cambia-v')) return null; const P = S.partita, k = b.closest('.carta') || b.closest('.pezzo,.in-mano,.trovata,.opz-carta')?.querySelector('.carta'); if (k?._c) return k._c;
  if (P && P.r.contains(b) && (b.closest('button[data-nome]') || !b.closest('button,.velo,.menu-figura'))) return P.daLeggere(b, x, y);
  const n = b.closest('[data-nome]')?.dataset.nome; return n && S.cat?.[n] ? document.querySelector(`.pezzo[data-nome="${CSS.escape(n)}"] .carta`)?._c || { c: S.cat[n] } : null;
}
export function accendiLettura(S, radice) {
  const letto = () => { try { return !!localStorage.getItem(LETTO); } catch { return true; } }; let detto = -1e9;
  const d = new Dito({ trova: (b, x, y) => sottoIlDito(b, x, y, S), lascia: (b) => b?.dispatchEvent(new PointerEvent('pointercancel', { bubbles: true, isPrimary: true, pointerType: 'touch' })), apri: (x) => { apriLettura(radice, x, S.cat); radice.querySelector('.consiglio-dito')?.remove(); try { localStorage.setItem(LETTO, '1'); } catch { /* senza memoria il consiglio tornerà */ } } });
  /* si ascolta per primi, dalla finestra: un gesto della lettura non arriva al gioco */
  const senti = (n, f) => addEventListener(n, (e) => { if (e.isTrusted && e.pointerType !== 'mouse' && f(e)) { e.stopPropagation(); } }, { capture: true });
  senti('pointerdown', (e) => { const si = d.giu(e.pointerId, e.clientX, e.clientY, e.target, e.isPrimary); if (e.isPrimary && !letto() && performance.now() - detto > 45000 && [...radice.querySelectorAll('.in-mano,.pezzo,.opz-carta,.trovata')].some((x) => x.offsetWidth)) { detto = performance.now(); const c = el('<p class="consiglio-dito" role="status"><span>Tieni il dito su una carta per <b>leggerla in grande</b></span></p>'); radice.append(c); setTimeout(() => c.remove(), 5200); } return si; });
  senti('pointermove', (e) => d.muovi(e.pointerId, e.clientX, e.clientY)); senti('pointerup', (e) => d.su(e.pointerId)); senti('pointercancel', (e) => d.tolto(e.pointerId));
  addEventListener('click', (e) => { if (e.isTrusted && d.mangia) { d.mangia = false; e.stopPropagation(); e.preventDefault(); } }, { capture: true });
  /* tenendo premuto, Android manda anche il tasto destro: nel creatore di mazzi toglierebbe la carta */
  let dito = false; addEventListener('pointerdown', (e) => { dito = e.pointerType !== 'mouse'; }, { capture: true }); addEventListener('contextmenu', (e) => { if (dito && !e.target.closest?.('input,textarea')) { e.preventDefault(); e.stopPropagation(); } }, { capture: true });
}
