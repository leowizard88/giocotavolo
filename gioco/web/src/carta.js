// Una carta come elemento della pagina. Tutte le misure sono in em: la grandezza si decide con font-size (1em = 1/25 della larghezza).
import { cornice, EL, gemma, haIcona, icona, nastro, ORDINE, quadrante, tipoIcona } from './disegni.js';
import ARTE from './dati/arte.json';
import RILIEVI from './dati/rilievi.json';

export const elementiDi = (c) => { const e = ORDINE.filter((x) => (c.identita || []).includes(x)); return e.length ? e.slice(0, 2) : ['Generico']; };
/* Nella versione a pacchi (costruisci.mjs --pacchi) le illustrazioni arrivano in pochi file: prima le piccole, poi le grandi in sottofondo. */
const PACCHI = typeof __PACCHI__ === 'undefined' ? 0 : __PACCHI__; const pronte = new Map();
async function apriPacco(file, k) { for (const [f, b] of Object.entries(await (await fetch(`arte/${file}.json`)).json())) pronte.set(`${f}.${k}`, URL.createObjectURL(new Blob([Uint8Array.from(atob(b), (c) => c.charCodeAt(0))], { type: 'image/webp' }))); }
export async function caricaArte() { if (!PACCHI) return; await Promise.all([apriPacco('piccole', 'p'), apriPacco('rilievi', 'r')]); (async () => { await Promise.all([apriPacco('forme', 'f'), apriPacco('figure', 'c')]).catch(console.error); for (let i = 0; i < PACCHI; i++) await apriPacco(`grandi-${i}`, 'g').catch(console.error); })(); }
export const urlArte = (nome, k = 'g') => { const f = ARTE[nome]?.f; return f ? pronte.get(`${f}.${k}`) || pronte.get(`${f}.p`) || `arte/${f}.${k}.webp` : ''; };
/* L'indirizzo di un'illustrazione quando c'è davvero: a pacchi aspetta che arrivi, al massimo `limite` millisecondi, poi si accontenta della piccola. */
export async function arteCerta(nome, k = 'g', limite = 2500) {
  const f = ARTE[nome]?.f; if (!f || !PACCHI) return urlArte(nome, k); const fine = performance.now() + limite;
  while (!pronte.has(`${f}.${k}`) && (performance.now() < fine || !pronte.has(`${f}.p`))) await new Promise((si) => setTimeout(si, 60));
  return urlArte(nome, k);
}

const TITOLI = /(Innesco|Continuo|Attivata|Rapida|Mantenimento speciale|Studia [^—:]+?|Reliquia|Oggetto|Trappola|Incantesimo|Coperta|Scoperta|Leggendaria|Fede)(?=\s*(?:—|:|\.))/g;
const PAROLE = ['Indistruttibile', 'Primo colpo', 'Doppio colpo', 'Sorpassare', 'Trascendenza', 'Furtivo', 'Letale', 'Drenaggio', 'Ossessione', 'Incorruttibile', 'Marino', 'Furiosa', 'Viaggiare', 'Pacifizzata', 'Rianimare', 'Dolore'];
const RE_PAROLE = new RegExp(`\\b(${PAROLE.join('|')})\\b`, 'g');
const pulisci = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
export function testoRicco(t) {
  return pulisci(t).split(/(?<=\.)\s+(?=(?:Innesco|Continuo|Attivata|Rapida|Mantenimento speciale|Studia )[^.]{0,60}?(?:—|:))/).map((p) => `<span class="riga">${p.replace(/^Leggendaria\.\s*/, '').replace(TITOLI, '<b>$1</b>').replace(/\s+—\s+/g, ': ').replace(/<\/b>:\s*:/g, '</b>:').replace(RE_PAROLE, '<i class="kw">$1</i>')}</span>`).join('');
}
/* dove finisce l'illustrazione (su 700) e grandezza del testo, secondo quanto c'è da scrivere */
function misure(c) {
  const n = c.testo.length + (c.tipo === 'Terreno' ? 78 : 0) + 24 * (c.testo.match(/(?<=\.)\s+(?=Innesco|Continuo|Attivata)/g) || []).length; const v = n <= 48 ? [500, 1.2] : n <= 100 ? [462, 1.13] : n <= 170 ? [436, 1.1] : n <= 240 ? [408, 1.02] : n <= 320 ? [380, 0.96] : n <= 400 ? [350, 0.91] : n <= 520 ? [318, 0.86] : n <= 660 ? [280, 0.82] : n <= 820 ? [240, 0.78] : [206, 0.73]; return v;
}
/* l'illustrazione: il punto focale sta sempre sull'asse della carta e al centro della parte visibile */
function posa(nome, giu) {
  const a = ARTE[nome]; if (!a) return ''; const W = 446, su = 26, vuoto = giu - su; const r = a.w / a.h; let w = Math.max(W, vuoto * r) * 1.02; const dx = Math.abs(a.x - 0.5); if (dx > 0.012) w = Math.max(w, Math.min(1.35, 1 / (1 - 2 * dx)) * W); const cy = su + vuoto * 0.5; w = Math.max(w, vuoto * r * Math.min(1.42, Math.max(1, 0.5 / a.y, 0.5 / (1 - a.y)))); const h = w / r;
  let x = 250 - a.x * w, y = cy - a.y * h; x = Math.min(27, Math.max(473 - w, x)); y = Math.min(su, Math.max(giu + 4 - h, y));
  return `left:${(x / 5).toFixed(2)}%;top:${(y / 7).toFixed(2)}%;width:${(w / 5).toFixed(2)}%`;
}
/* sfondo CSS con il volto di una carta al centro di un riquadro largo r volte la sua altezza */
export function volto(nome, r = 1, zoom = 1.5) {
  const a = ARTE[nome]; if (!a) return ''; const ri = a.w / a.h; let W = ri > r ? ri / r : 1, H = ri > r ? 1 : r / ri; const alto = a.giu - a.su; const z = Math.max(1, Math.min(zoom, 0.98 / (alto * H))); W *= z; H *= z; const fy = Math.abs(a.y - (a.su + a.giu) / 2) > 0.12 ? a.y : Math.min(a.y - 0.04, a.su + 0.36 * alto); const pos = (f, D) => (D <= 1.0001 ? 50 : Math.min(100, Math.max(0, (f * D - 0.5) / (D - 1) * 100)));
  return `background:#17120e url(${urlArte(nome)}) ${pos(a.x, W).toFixed(1)}% ${pos(fy, H).toFixed(1)}%/${(W * 100).toFixed(1)}% ${(H * 100).toFixed(1)}% no-repeat`;
}
export function costoHtml(c) { return ORDINE.slice(0, 5).concat('Generico').filter((e) => c.costo[e]).map((e) => gemma(e, c.costo[e])).join('') || (c.tipo === 'Terreno' ? '' : gemma('Generico', 0)); }
export function carta(c, { arte = 'g', stat = null, classe = '' } = {}) {
  const el = elementiDi(c), [giu, corpo] = misure(c); const d = document.createElement('div'); d.className = `carta ${classe} ${c.leggendaria ? 'leggendaria' : ''}`; d.dataset.nome = c.nome;
  const cre = c.tipo === 'Creatura', att = stat ? stat.attacco : c.attacco, vit = stat ? stat.vita : c.vita; const seg = (x, b) => (x > b ? 'su' : x < b ? 'giu' : '');
  const sotto = c.sottotipi.filter((s) => s !== 'Token'); const tipo = c.tipo.replace('Magia normale', 'Magia').replace('Magia ', '').replace(/^./, (x) => x.toUpperCase()); const nl = c.nome.length;
  const fig = RILIEVI[ARTE[c.nome]?.f]?.s && !['Terreno', 'Magia trappola'].includes(c.tipo) ? urlArte(c.nome, 'r') : '';
  const mana = c.tipo === 'Terreno' ? `<div class="c-mana">${Object.entries(c.produzione).map(([e, n]) => Array(n).fill(gemma(e)).join('')).join('') || '<span>nessun mana</span>'}</div>` : '';
  const slot = c.tipo === 'Terreno' && c.slot ? `<div class="c-slot" title="Spazi per Strutture">${Array(c.slot).fill(icona('Struttura')).join('')}</div>` : '';
  d.innerHTML = `<div class="c-arte"><img alt="" draggable="false" loading="lazy" width="${ARTE[c.nome]?.w || 3}" height="${ARTE[c.nome]?.h || 4}" src="${urlArte(c.nome, arte)}" style="${posa(c.nome, giu)}"></div><div class="c-cornice" style='background-image:${cornice(el, c.tipo, giu)}'></div>${fig ? `<div class="c-figura" style="clip-path:inset(0 0 ${((700 - giu) / 7 + 1.5).toFixed(2)}% 0)"><img alt="" draggable="false" loading="lazy" width="${ARTE[c.nome].w}" height="${ARTE[c.nome].h}" src="${urlArte(c.nome, arte)}" style="${posa(c.nome, giu)};--r:url(${fig})"></div>` : ''}
    <div class="c-nome" style='top:${((giu - 34) / 7).toFixed(2)}%;background-image:${nastro(el[0], el[1])}'><span style="font-size:${nl > 34 ? 1.06 : nl > 27 ? 1.22 : nl > 21 ? 1.42 : nl > 16 ? 1.66 : 1.86}em">${pulisci(c.nome)}</span></div>
    <div class="c-testo${corpo < 0.8 ? ' fitto' : ''}" style="top:${((giu + 40) / 7).toFixed(2)}%;font-size:${corpo}em"><div>${testoRicco(c.testo)}${mana}</div></div>
    <div class="c-tipo"><span>${icona(tipoIcona(c.tipo))}${pulisci(cre ? (sotto.filter((s) => s !== 'Leggendaria').join(' ') || 'Creatura') : tipo)}</span></div>
    <div class="c-costo">${costoHtml(c)}</div>${slot}${cre ? `<div class="c-att">${quadrante('att', att, seg(att, c.attacco))}</div><div class="c-vit">${quadrante('vit', vit, seg(vit, c.vita))}</div>` : ''}${c.leggendaria ? `<div class="c-corona">${icona('Leggendaria')}</div>` : ''}`;
  return d;
}
export { EL, haIcona };
