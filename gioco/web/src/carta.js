// Una carta come elemento della pagina. Tutte le misure sono in em: la grandezza si decide con font-size (1em = 1/25 della larghezza).
import { EL, haIcona, I, icona, ORDINE, tipoIcona } from './disegni.js';
import { BARRA, disco, FONDO, FORMA, segnoEdizione, segnoElemento, segnoIcona, segnoScelta, targhetta, telaio } from './disegni-carta.js';
import ARTE from './dati/arte.json';
import METRICHE from './dati/metriche.json';
import SOGGETTI from './dati/soggetti.json';
import { SPIEGA } from './gioco/parole.js';
import { divisibile } from './sillabe.js';
import { VESTI } from './vesti.js';
import { nomeDi, setDi, vestiDi } from './vestiario.js';

export const elementiDi = (c) => { const e = c.identita || []; return e.length ? e.slice(0, 2) : ['Generico']; };
/* Nella versione a pacchi (costruisci.mjs --pacchi) le illustrazioni arrivano in pochi file: prima le piccole, poi le grandi in sottofondo. */
const PACCHI = typeof __PACCHI__ === 'undefined' ? 0 : __PACCHI__; const pronte = new Map();
async function apriPacco(file, k) { for (const [f, b] of Object.entries(await (await fetch(`arte/${file}.json`)).json())) pronte.set(`${f}.${k}`, URL.createObjectURL(new Blob([Uint8Array.from(atob(b), (c) => c.charCodeAt(0))], { type: 'image/webp' }))); }
export async function caricaArte() { if (!PACCHI) return; await Promise.all([apriPacco('piccole', 'p'), apriPacco('rilievi', 'r')]); (async () => { for (let i = 0; i < PACCHI; i++) await apriPacco(`grandi-${i}`, 'g').catch(console.error); })(); }
export const urlArte = (nome, k = 'g') => { const f = ARTE[nome]?.f; return f ? pronte.get(`${f}.${k}`) || pronte.get(`${f}.p`) || `arte/${f}.${k}.webp` : ''; };
/* L'indirizzo di un'illustrazione quando c'è davvero: a pacchi aspetta che arrivi, al massimo `limite` millisecondi, poi si accontenta della piccola. */
export async function arteCerta(nome, k = 'g', limite = 2500) {
  const f = ARTE[nome]?.f; if (!f || !PACCHI) return urlArte(nome, k); const fine = performance.now() + limite;
  while (!pronte.has(`${f}.${k}`) && (performance.now() < fine || !pronte.has(`${f}.p`))) await new Promise((si) => setTimeout(si, 60));
  return urlArte(nome, k);
}

const TITOLI = /(Innesco|Continuo|Attivata|Rapida|Mantenimento speciale|Mantenimento cumulativo|Mantenimento|Studia|Salute|Comitato \d|Reliquia|Oggetto|Trappola|Incantesimo|Coperta|Scoperta|Leggendaria|Fede)(?=\s*(?:—|:|\.|\([^)]*\)\s*(?:—|:)))/g;
/* in grassetto le parole che l'anteprima spiega, solo se scritte con la maiuscola come sulla carta */
const PAROLE = [...Object.keys(SPIEGA), 'Rianimare', 'Aperta', 'Infette', 'Pacifizza', 'Sospende', 'Sospendi', 'Sospendile', 'macina', 'arti oscure', 'psicologia'].filter((x) => !['Rapida', 'Leggendaria', 'Studia', 'Comitato'].includes(x)).sort((a, b) => b.length - a.length);
const RE_PAROLE = new RegExp(`(?<![\\p{L}<>/])(${PAROLE.join('|')})(?![\\p{L}])`, 'gu');
const pulisci = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
/* le parole chiave in testa al testo stanno su una riga loro */
const IN_TESTA = `(?:${PAROLE.join('|')}|(?:Ciclo|Comitato|Temporalizza) \\d)`, SOLE = new RegExp(`^(?:${IN_TESTA}(?:, ${IN_TESTA})*\\. )+(?=\\S)`, 'u');
/* dove comincia o finisce un'abilità si va a capo */
const A_CAPO = /(?<=\.)\s+(?=(?:Innesco|Continuo|Attivata|Rapida|Mantenimento|Upgrade|Solace|Risposta|Costo aggiuntivo)\b[^.]{0,60}?(?:—|:))|(?<=(?:^|\s)(?:Mantenimento|Costo aggiuntivo)\b[^.]*\.)\s+|(?<=\.)\s+(?=«[^»]+»$)/;
/* le righe di un testo: { punto, html }. In carte-testi.json un elenco ha un punto per riga ("\n• "). */
export function testoRicco(t) {
  /* un numero non si stacca dalla sua parola, e una parola corta non resta sola sull'ultima riga */
  const unisci = (p) => p.replace(/(?<=(?:^|\s)\d+) (?=\p{L})/gu, '\u00a0').replace(/ (?=\S{1,3}$)/, '\u00a0');
  const formatta = (p) => divisibile(unisci(p).replace(TITOLI, '<b>$1</b>').replace(/\s+—\s+/g, ': ').replace(/<\/b>:\s*:/g, '</b>:').replace(RE_PAROLE, '<i class="kw">$1</i>').replace(/^«.*»$/, '<em class="detto">$&</em>'));
  /* quello che l'etichetta del tipo dice già non si ripete */
  return pulisci(t.replace(/^(?:Leggendaria|Reliquia|Token)\.(?:\s+|$)/, '') || 'Nessuna abilità.').split('\n').flatMap((r) => (r.startsWith('• ') ? [{ punto: true, html: formatta(r.slice(2)) }] : r.replace(SOLE, (k) => k.trim() + '\n').split('\n').flatMap((p) => p.split(A_CAPO)).map((p) => ({ punto: false, html: formatta(p) }))));
}
const pagina = (blocchi) => blocchi.map((b, i) => `${b.punto && !blocchi[i - 1]?.punto ? '<span class="lista">' : ''}<span class="riga">${b.html}</span>${b.punto && !blocchi[i + 1]?.punto ? '</span>' : ''}`).join('');
/* il testo da solo, per leggerlo in grande fuori dalla carta */
export const elencoTesto = (c) => pagina(testoRicco(c.testo));
/* quanto è largo un testo, in em: 'nome', 'testo' o 'forte' (dati/metriche.json, da strumenti/metriche.py) */
const largo = (s, f) => { let n = 0; for (const ch of s) n += METRICHE[f][ch] ?? 560; return n / 1000; };
const nudo = (s) => s.replace(/&amp;/g, '&').replace(/&lt;/g, '<');
/* quante righe occupa il testo in una colonna larga `colonna` em; un punto d'elenco ha il rientro, una parola si spezza fra due sillabe */
const RIENTRO = 0.95;
function righe(blocchi, colonna, chiaro = 'testo', scuro = 'forte') {
  const spazio = largo(' ', chiaro), trattino = largo('-', chiaro); let n = 0;
  for (const { punto, html } of blocchi) {
    const parole = [[0]]; let forte = false;
    for (const pezzo of html.split(/(<[^>]+>)/)) { if (pezzo[0] === '<') { forte = pezzo[1] !== '/'; continue; } for (const ch of nudo(pezzo)) { const p = parole.at(-1); if (ch === ' ') parole.push([0]); else if (ch === '\u00ad') p.push(0); else p[p.length - 1] += ch === '\u00a0' ? spazio : largo(ch, forte ? scuro : chiaro); } }
    const posto = colonna - (punto ? RIENTRO : 0); let x = 0; n++;
    for (const p of parole) {
      const tutta = p.reduce((s, w) => s + w, 0), da = x ? x + spazio : 0; if (da + tutta <= posto || !x) { x = da + tutta; continue; }
      let k = 0, w = da; while (k < p.length - 1 && w + p[k] + trattino <= posto) w += p[k++]; n++; x = p.slice(k).reduce((s, v) => s + v, 0);
    }
  }
  return n;
}
/* il riquadro è alto quanto il testo: prima si prova grande, poi si scende; [corpo, altezza massima] in unità */
const CORPI = [[29, 72], [27.5, 104], [26, 136], [24.5, 160], [23, 178], [21.5, 196], [20.5, 214], [19.5, 232], [18.5, 252], [17.5, 280], [16.5, 999]]; const COLONNA = 398, RIGA = 1.17, STACCO = 0.3;
function misure(blocchi) {
  for (const [corpo, tetto] of CORPI) { const n = righe(blocchi, COLONNA / corpo - 0.15), alto = (n * RIGA + (blocchi.length - 1) * STACCO) * corpo; if (alto <= tetto) return { corpo, giu: Math.round(FONDO - 20 - Math.max(58, alto) - 50) }; }
  return { corpo: 16, giu: 250 };
}
/* lo stesso conto per le carte vestite dei set del Caveau, che hanno i loro caratteri e finiscono tutte alla stessa altezza */
const intero = (blocchi) => blocchi.map((b) => ({ ...b, html: b.html.replaceAll('\u00ad', '') }));
const misuraVeste = (blocchi) => ({ corpi, tetto, colonna, f, forte, riga, fondo, prima, minimo = 0 }) => {
  const l = intero(prima ? [...testoRicco(prima), ...blocchi] : blocchi); let t;
  for (const corpo of corpi) { const alto = (righe(l, colonna / corpo - 0.2, f, forte) * riga + (l.length - 1) * STACCO) * corpo; t = { corpo, alto: Math.max(minimo, alto), ci_sta: alto <= tetto }; if (t.ci_sta) break; }
  return { ...t, lato: (500 - colonna) / 2, su: fondo - t.alto, html: pagina(l) };
};
/* il nome su una riga, o su due righe pari se non ci sta */
function targa(nome, spazio) {
  const uno = Math.min(35, spazio / largo(nome, 'nome')); if (uno >= 23) return { corpo: uno, righe: [nome] }; const p = nome.split(' '); let m = null;
  for (let i = 1; i < p.length; i++) { const r = [p.slice(0, i).join(' '), p.slice(i).join(' ')], w = Math.max(...r.map((x) => largo(x, 'nome'))); if (!m || w < m.w) m = { w, r }; }
  const due = m ? Math.min(22.5, spazio / m.w) : 0; return due > uno ? { corpo: due, righe: m.r } : { corpo: uno, righe: [nome] };
}
/* L'illustrazione riempie tutta la carta, ma la figura sta sull'asse e al centro di quello che si vede, fra la targa e il
   riquadro (dati/soggetti.json: asse, cima e fondo). Se è troppo alta si tiene la testa. Dove il quadro finisce continua allo specchio. */
function quadro(nome, alto, basso, img) {
  const a = ARTE[nome]; if (!a) return ''; const [ax, su, giu] = SOGGETTI[nome] || [a.x, a.su, a.giu], W = 466, r = a.w / a.h, vede = basso - alto, orlo = r > 1.2 ? 0.01 : 0;
  let w = Math.max(W, (vede + 12) * r); w = Math.max(w, Math.min(1.34 * w, W / (1 - 2 * Math.abs(ax - 0.5)))); w = Math.max(w, Math.min(1.3 * W, 0.86 * vede / (giu - su) * r)) * (1 + 3 * orlo);
  const h = w / r, m = orlo * w, x = Math.min(17 - m, Math.max(483 + m - w, 250 - ax * w));
  let y = h * (giu - su) <= vede - 12 ? (alto + basso) / 2 - h * (su + giu) / 2 : alto + 8 - h * su;
  y = Math.min(alto + 2 - orlo * h, Math.max(basso + 4 - h + orlo * h, y)); const copia = (cl) => `<img class="${cl}" ${img}>`;
  return `<div class="c-tela${orlo ? ' orlo' : ''}" style="left:${(x / 5).toFixed(2)}%;top:${(y / 7).toFixed(2)}%;width:${(w / 5).toFixed(2)}%;height:${(h / 7).toFixed(2)}%">${copia('')}${y > 15 ? copia('sopra') : ''}${y + h < 685 ? copia('sotto') : ''}</div>`;
}
/* Le varianti sono a tutto dipinto: si vede intero da bordo a bordo, e sale quanto serve perché la figura stia sopra il testo */
function pieno(nome, basso, img) {
  const a = ARTE[nome], [ax, su, giu] = SOGGETTI[nome] || [a.x, a.su, a.giu], r = a.w / a.h, w = Math.max(500, 700 * r), h = w / r, x = Math.min(0, Math.max(500 - w, 250 - ax * w)), vede = basso - 12;
  const y = Math.min(0, Math.max(-0.75 * (700 - basso), h * (giu - su) <= vede ? 6 + vede / 2 - h * (su + giu) / 2 : 14 - h * su)), copia = (cl) => `<img class="${cl}" ${img}>`;
  return `<div class="c-tela" style="left:${(x / 5).toFixed(2)}%;top:${(y / 7).toFixed(2)}%;width:${(w / 5).toFixed(2)}%;height:${(h / 7).toFixed(2)}%">${copia('')}${y + h < 698 ? copia('sotto') : ''}</div>`;
}
/* sfondo CSS con il volto di una carta al centro di un riquadro largo r volte la sua altezza */
export function volto(nome, r = 1, zoom = 1.5) {
  const a = ARTE[nome]; if (!a) return ''; const ri = a.w / a.h; let W = ri > r ? ri / r : 1, H = ri > r ? 1 : r / ri; const alto = a.giu - a.su; const z = Math.max(1, Math.min(zoom, 0.98 / (alto * H))); W *= z; H *= z; const fy = Math.abs(a.y - (a.su + a.giu) / 2) > 0.12 ? a.y : Math.min(a.y - 0.04, a.su + 0.36 * alto); const pos = (f, D) => (D <= 1.0001 ? 50 : Math.min(100, Math.max(0, (f * D - 0.5) / (D - 1) * 100)));
  return `background:#17120e url(${urlArte(nome)}) ${pos(a.x, W).toFixed(1)}% ${pos(fy, H).toFixed(1)}%/${(W * 100).toFixed(1)}% ${(H * 100).toFixed(1)}% no-repeat`;
}
/* le forme che una carta prende durante la partita non sono token: hanno la sagoma del loro tipo */
const FORME = new Set(['Fossa Aberrante', 'G.R. Evolving Machine 0.1', 'G.R. Evolving Machine 0.2', 'G.R. Perfect Machine', 'Ingegnere Mk II', 'Ominidi']);
export const costoHtml = (c) => [...new Set([...(c.identita || []), ...ORDINE])].filter((e) => c.costo[e]).map((e) => disco(e, c.costo[e])).join('') || (c.tipo === 'Terreno' || c.token ? '' : disco('Generico', 0));
const PLURALI = { Struttura: 'strutture' };
/* le targhette: attacco e vita per le creature, mana e spazi per i Terreni */
function valori(c, el, forma, att, vit) {
  const seg = (x, b) => (x > b ? 'su' : x < b ? 'giu' : ''); let l;
  if (c.tipo === 'Creatura') l = [{ el: 'Sangue', segno: segnoIcona(I['Primo colpo']), num: att, testo: 'attacco', stato: seg(att, c.attacco) }, { el: el[0], segno: segnoIcona(I.Ossessione), num: vit, testo: 'vita', stato: seg(vit, c.vita) }];
  else if (c.tipo === 'Terreno') { const m = Object.entries(c.produzione); l = [...m.map(([e, n]) => (c.a_scelta && e === 'Generico' ? { el: e, segno: segnoScelta, num: '+' + n, testo: 'a scelta' } : { el: e, segno: segnoElemento(e), num: '+' + n, testo: e })), { el: el[0], segno: segnoIcona(I.casa), num: c.slot, testo: c.slot === 1 ? 'struttura' : PLURALI.Struttura }]; } else return '';
  const larga = l.length > 3 ? 104 : l.length > 2 ? 138 : 204, stretta = l.length > 2, scala = l.length > 3 ? Math.min(1, 432 / l.length / 104) : 1;
  return l.map((x) => targhetta({ ...x, forma, larga, scala, testo: stretta ? '' : x.testo.toUpperCase(), spazi: { num: largo(String(x.num), 'forte') * 33, testo: largo(x.testo.toUpperCase(), 'forte') * 16.5 + x.testo.length * 0.8 } })).join('');
}
/* `variante`: la seconda illustrazione, sempre olografica. Può arrivare anche dentro la carta (c.variante) */
export const conVariante = (nome) => !!ARTE[nome + ' ★'];
/* le varianti del Caveau hanno il loro dipinto, con la chiave «nome ◆set» o «nome ◆set:volto»; ogni set può avere anche il suo stile (.veste-set) */
const vesteDi = (nome, v) => { v = v === true ? '★' : v || ''; if (v === '★') return conVariante(nome) ? v : ''; const x = setDi(v); return x && vestiDi(x, nome).includes(v) ? v : ''; };
export const chiaveArte = (nome, v) => { v = vesteDi(nome, v); return v && ARTE[`${nome} ${v}`] ? `${nome} ${v}` : nome; };
const ROMBO = '<svg viewBox="0 0 64 64"><path d="M32 6L54 32L32 58L10 32Z" fill="none" stroke="currentColor" stroke-width="7"/><path d="M32 22L41 32L32 42L23 32Z" fill="currentColor"/></svg>';
const STELLA = '<svg viewBox="0 0 64 64"><path d="M32 4C35 24 40 29 60 32C40 35 35 40 32 60C29 40 24 35 4 32C24 29 29 24 32 4Z" fill="currentColor"/></svg>';
/* una carta con la veste di un set: il titolo è dipinto, tutto il resto viene dalla carta vera (vesti.js) */
function vestita(d, c, set, faccia, quale, arte, stat, token) {
  const a = ARTE[quale], att = stat ? stat.attacco : c.attacco, vit = stat ? stat.vita : c.vita, rapporto = a.w / a.h; d.classList.add('vestita');
  const dipinto = (x, y, w) => `<div class="c-tela" style="left:${(x / 5).toFixed(2)}%;top:${(y / 7).toFixed(2)}%;width:${(w / 5).toFixed(2)}%;height:${(w / rapporto / 7).toFixed(2)}%"><img alt="" draggable="false" loading="lazy" width="${a.w}" height="${a.h}" src="${urlArte(quale, arte)}"></div>`;
  d.innerHTML = `${VESTI[set]({ ...c, token }, { misura: misuraVeste(testoRicco(c.testo)), att, vit, dipinto, faccia })}<i class="olo"></i><div class="c-cornice"></div><span class="nome-letto">${pulisci(c.nome)}</span><div class="c-costo">${costoHtml(c)}</div>${segnoEdizione(c.edizione, elementiDi(c).at(-1), c.rarita)}`;
}
export function carta(c, { arte = 'g', stat = null, classe = '', variante = c.variante } = {}) {
  variante = vesteDi(c.nome, variante); const [set, faccia] = variante[0] === '◆' ? variante.slice(1).split(':') : [''], quale = chiaveArte(c.nome, variante), olo = c.leggendaria || variante;
  const el = elementiDi(c), cre = c.tipo === 'Creatura', token = c.sottotipi.includes('Token') || (c.token && !FORME.has(c.nome)), forma = FORMA(c, token); const d = document.createElement('div'); d.className = `carta ${classe} ${c.leggendaria ? 'leggendaria' : ''} ${olo ? 'holo' : ''} ${variante ? 'variante' : ''} ${set ? 'veste-' + set : ''} ${costoHtml(c) ? 'c-paga' : ''}`; d.dataset.nome = c.nome;
  if (VESTI[set] && ARTE[quale]) { vestita(d, c, set, faccia, quale, arte, stat, token); d._c = { c: { ...c, variante }, stat }; return d; }
  const testo = testoRicco(c.testo), { corpo, giu } = misure(testo), att = stat ? stat.attacco : c.attacco, vit = stat ? stat.vita : c.vita; const costo = costoHtml(c), n = (costo.match(/<svg/g) || []).length;
  const nome = targa(c.nome, 446 - 36 - (n ? n * 50 + 4 : 0)), v = valori(c, el, forma, att, vit), cima = giu - (forma === 'arco' ? 50 : 54);
  const sotto = c.sottotipi.filter((s) => s !== 'Token' && s !== 'Leggendaria'); const pillola = token ? ['Token', 'Token'] : c.tipo === 'Magia reliquia' ? ['Reliquia', 'Magia reliquia'] : [c.tipo.startsWith('Magia') || c.tipo === 'Incantesimo' ? 'Magia' : c.tipo, tipoIcona(c.tipo)];
  const tipo = [c.tipo, ...(cre && sotto.length ? [sotto.join(' ')] : []), ...(c.leggendaria ? ['Leggendaria'] : []), ...(c.iniziale ? ['Iniziale'] : [])].join(' · '); const lt = largo(tipo.toUpperCase(), 'forte') * 17 + tipo.length * 0.9;
  const img = `alt="" draggable="false" loading="lazy" width="${ARTE[quale]?.w || 3}" height="${ARTE[quale]?.h || 4}" src="${urlArte(quale, arte)}"`;
  d.innerHTML = `<div class="c-arte">${(variante ? pieno(quale, giu - (v ? 86 : 30), img) : quadro(quale, BARRA.giu, v ? cima : giu - 4, img)) || `<i class="c-vuota" style="--p:${EL[el[0]].p};--q:${EL[el[0]].q};bottom:${((700 - (v ? cima : giu)) / 7).toFixed(1)}%">${icona(pillola[1])}</i>`}${olo ? '<i class="olo"></i>' : ''}</div>${variante ? `<i class="c-ombra" style="top:${((giu - 150) / 7).toFixed(2)}%;--fermo:${(150 / (850 - giu) * 100).toFixed(1)}%"></i>` : ''}<div class="c-cornice"${variante ? '' : ` style='background-image:${telaio(el, forma, giu, c.leggendaria, c.edizione)}'`}></div>
    <div class="c-nome${nome.righe.length > 1 ? ' due' : ''}"><span style="font-size:${(nome.corpo / 20).toFixed(3)}em${variante ? `;top:${((giu - 34) / nome.corpo).toFixed(3)}em` : ''}">${nome.righe.map(pulisci).join('<br>')}</span><div class="c-costo">${costo}</div></div>
    <div class="c-pillola" style="--p:${EL[el[0]].p};--q:${EL[el[0]].q}"><span>${icona(pillola[1])}${variante ? '' : pillola[0]}</span>${c.leggendaria ? `<em class="c-corona" title="Leggendaria">${icona('Leggendaria')}</em>` : ''}${variante ? `<em class="c-corona c-stella" title="${set ? nomeDi(variante) : 'Variante'}">${set ? ROMBO : STELLA}</em>` : ''}</div>
    ${v ? `<div class="c-valori" style="top:${((variante ? giu - 88 : cima) / 7).toFixed(2)}%">${v}</div>` : ''}
    <div class="c-tipo" style="top:${((giu + 15) / 7).toFixed(2)}%;font-size:${(Math.min(17, 17 * COLONNA / lt) / 20).toFixed(3)}em"><span>${pulisci(tipo)}</span></div>
    <div class="c-testo" style="top:${((giu + 48) / 7).toFixed(2)}%;font-size:${corpo / 20}em"><div>${pagina(testo)}</div></div>${segnoEdizione(c.edizione, el.at(-1), c.rarita)}`;
  d._c = { c: { ...c, variante }, stat }; return d;
}
export { EL, haIcona };
