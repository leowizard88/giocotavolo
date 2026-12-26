// Il Caveau: dietro una porta blindata, i set di varianti speciali che si comprano interi e non si trovano nelle bustine (dati/caveau.json).
import { carta } from '../carta.js';
import { suona } from '../suoni.js';
import { attendi, borsa, comeRubini, mille, quanti, RUBINO } from './espansioni.js';
import { avviso, el, pulisci } from './pezzi.js';
import { pezzi } from '../vestiario.js';
import * as Raccolta from './raccolta.js';

const giro = (n, f) => Array.from({ length: n }, (_, i) => f(i * 360 / n)).join('');
/* la porta: acciaio brunito, ottone, dodici perni e il volante con il rubino al centro */
export const PORTA = (id) => `<svg class="porta" viewBox="0 0 400 400" aria-hidden="true"><defs>
  <linearGradient id="${id}a" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8d93a3"/><stop offset=".3" stop-color="#4a4f5e"/><stop offset=".55" stop-color="#767c8d"/><stop offset="1" stop-color="#252833"/></linearGradient>
  <linearGradient id="${id}o" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe9ae"/><stop offset=".35" stop-color="#c8923d"/><stop offset=".6" stop-color="#f3d182"/><stop offset="1" stop-color="#7b5120"/></linearGradient>
  <radialGradient id="${id}b" cx=".38" cy=".3" r=".85"><stop offset="0" stop-color="#5d6374"/><stop offset=".6" stop-color="#343846"/><stop offset="1" stop-color="#1b1d27"/></radialGradient></defs>
  <circle cx="200" cy="200" r="196" fill="#0d0b10"/><circle cx="200" cy="200" r="190" fill="url(#${id}a)"/><circle cx="200" cy="200" r="190" fill="none" stroke="url(#${id}o)" stroke-width="6"/>
  ${giro(12, (a) => `<g transform="rotate(${a} 200 200)"><circle cx="200" cy="34" r="13" fill="#15161e"/><circle cx="200" cy="33" r="10.5" fill="url(#${id}o)"/><path d="M194 33H206" stroke="#6b4417" stroke-width="2.5"/></g>`)}
  <circle cx="200" cy="200" r="142" fill="#0f1017"/><circle cx="200" cy="200" r="137" fill="url(#${id}b)"/><circle cx="200" cy="200" r="137" fill="none" stroke="url(#${id}o)" stroke-width="5"/><circle cx="200" cy="200" r="122" fill="none" stroke="#fff" stroke-opacity=".09" stroke-width="2"/>
  ${giro(24, (a) => `<path d="M200 70V${a % 45 ? 78 : 84}" stroke="#d9a852" stroke-opacity=".7" stroke-width="2.4" transform="rotate(${a} 200 200)"/>`)}
  <g class="volante">${giro(5, (a) => `<g transform="rotate(${a} 200 200)"><path d="M193 196L195 116H205L207 196Z" fill="url(#${id}o)" stroke="#2b1a08" stroke-width="2.5"/><circle cx="200" cy="108" r="13" fill="url(#${id}o)" stroke="#2b1a08" stroke-width="2.5"/></g>`)}<circle cx="200" cy="200" r="58" fill="none" stroke="#2b1a08" stroke-width="15"/><circle cx="200" cy="200" r="58" fill="none" stroke="url(#${id}o)" stroke-width="10"/><circle cx="200" cy="200" r="31" fill="url(#${id}o)" stroke="#2b1a08" stroke-width="3"/><path d="M200 180L217 200L200 220L183 200Z" fill="#c4182f" stroke="#4a0612" stroke-width="3"/><path d="M200 180L217 200H183Z" fill="#ff7f8b"/></g></svg>`;

export class Caveau {
  constructor({ radice, testata, cat, chiudi }) {
    this.cat = cat; const s = Raccolta.CAVEAU; this.e = el(`<section class="schermo caveau">${testata('Caveau').replace('</header>', `${borsa()}</header>`)}<div class="sala"></div><div class="entrata">${PORTA('g')}</div></section>`); radice.append(this.e); this.q = (x) => this.e.querySelector(x);
    this.disegna(); this.e.addEventListener('click', (x) => { const t = (c) => x.target.closest(c); if (t('.dietro')) return chiudi(); if (t('.borsa')) return comeRubini(); if (t('.compra')) return this.compra(t('.nicchia').dataset.set); if (t('.ventaglio')) return this.guarda(t('.nicchia').dataset.set); if (t('.mostra')) t('.mostra').remove(); });
    this.e.classList.toggle('vuoto', !s.length); this.entra();
  }
  async entra() { await attendi(120); this.e.classList.add('sblocca'); suona('ingranaggio'); setTimeout(() => suona('scatto'), 620); await attendi(850); this.e.classList.add('aperto'); suona('dominio', { v: 0.6 }); await attendi(1000); this.q('.entrata')?.remove(); }
  disegna() {
    const st = Raccolta.stato(), l = Raccolta.CAVEAU; this.q('.borsa').innerHTML = RUBINO + quanti(st); const sala = this.q('.sala'); sala.innerHTML = '';
    for (const x of l) { const mio = st.caveau.includes(x.id), n = el(`<article class="nicchia" data-set="${pulisci(x.id)}"><button class="ventaglio" title="Guarda le carte"></button><div class="insegna-c"><b>${pulisci(x.nome)}</b><p>${pulisci(x.detto || `${pezzi(x).length} varianti.`)}</p>${mio ? '<span class="completa-t">Tuo</span>' : `<button class="compra${st.infiniti || st.rubini >= x.prezzo ? '' : ' manca'}"><span>Compra il set</span><em>${RUBINO}<b>${mille(x.prezzo)}</b></em></button>`}</div></article>`); const v = n.querySelector('.ventaglio'), tutte = pezzi(x), m = Math.min(5, tutte.length); tutte.slice(0, m).forEach(([c, variante], i) => { const k = carta({ ...this.cat[c], variante }); k.style.setProperty('--g', i - (m - 1) / 2); v.append(k); }); sala.append(n); }
    for (let i = l.length; i < 3; i++) sala.append(el(`<article class="nicchia chiusa"><div class="ventaglio">${PORTA('n' + i)}</div><div class="insegna-c"><b>In arrivo</b><p>Un set di varianti che non esce dalle bustine.</p></div></article>`));
  }
  guarda(id) { const x = Raccolta.CAVEAU.find((y) => y.id === id), m = el(`<div class="mostra"><h2>${pulisci(x.nome)}</h2><div class="fila-c"></div></div>`), f = m.querySelector('.fila-c'); const l = pezzi(x), n = l.length, file = n > 5 ? 2 : 1; f.style.setProperty('--file', file); f.style.setProperty('--n', Math.ceil(n / file)); m.classList.toggle('tante', n > 10); for (const [c, variante] of l) { const k = carta({ ...this.cat[c], variante }); k.classList.add('viva'); f.append(k); } this.e.append(m); suona('gira'); }
  async compra(id) {
    const x = Raccolta.CAVEAU.find((y) => y.id === id), st = Raccolta.stato(); if (this.occupato) return; if (!st.infiniti && st.rubini < x.prezzo) { suona('negato'); return comeRubini(); } this.occupato = true;
    try { await Raccolta.compraSet(id); suona('compra'); setTimeout(() => suona('gira-leggendaria'), 260); this.disegna(); this.guarda(id); } catch (y) { avviso(y.message); } finally { this.occupato = false; }
  }
  remove() { this.e.remove(); }
}
