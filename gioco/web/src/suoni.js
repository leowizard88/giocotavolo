// Gli effetti sonori. Ogni momento del gioco ha il suo (dati/suoni.json: nome e quante varianti), costruito da strumenti/suoni.py
// già al volume giusto: qui si sceglie la variante, si decide da che parte del tavolo arriva e si evita che troppi suoni insieme gracchino.
import ELENCO from './dati/suoni.json';
export const opzioni = { volume: Number(localStorage.getItem('paesaggio.volume') ?? 0.7) };
const SUBITO = ['tocco', 'sfiora', 'prendi', 'pesca', 'gioca', 'posa'];      // questi rispondono alla mano: pronti prima di servire
let ctx = null, uscita, tavolo, mossa = -99; const crudi = new Map(), pronti = new Map(), ultima = {}, quando = {};
const file = (n, i) => (ELENCO[n] > 1 ? `${n}-${i + 1}` : n);
/* Nella versione a pacchi (costruisci.mjs --pacchi) i suoni arrivano tutti in un file. */
const PACCO = typeof __PACCHI__ !== 'undefined' && __PACCHI__ > 0; let pacco = null;
const delPacco = (f) => (pacco ||= fetch('suoni.json').then((r) => { if (!r.ok) throw new Error('suoni.json'); return r.json(); }).catch((e) => { pacco = null; throw e; })).then((t) => Uint8Array.from(atob(t[f]), (c) => c.charCodeAt(0)).buffer);
const scarica = (f) => { if (!crudi.has(f)) crudi.set(f, (PACCO ? delPacco(f) : fetch(`suoni/${f}.mp3`).then((r) => { if (!r.ok) throw new Error(f); return r.arrayBuffer(); })).catch(() => { crudi.delete(f); return null; })); return crudi.get(f); };
/* Si tiene il file compresso e lo si apre alla prima volta: tutti aperti insieme occuperebbero decine di MB. Certi browser lasciano un silenzio davanti agli mp3: si salta. */
function apri(f) {
  if (!pronti.has(f)) pronti.set(f, scarica(f).then((b) => b && ctx.decodeAudioData(b)).then((b) => { if (!b) { pronti.delete(f); return null; } const c = b.getChannelData(0), n = Math.min(c.length, b.sampleRate * 0.12); let i = 0; while (i < n && Math.abs(c[i]) < 0.0004) i++; return { b, da: i < n ? Math.max(0, i / b.sampleRate - 0.002) : 0 }; }).catch(() => { pronti.delete(f); crudi.delete(f); return null; }));
  return pronti.get(f);
}
/* all'apertura del gioco: i browser vietano di suonare prima del primo tocco, ma scaricare si può */
export const anticipa = () => Promise.all(SUBITO.flatMap((n) => Array.from({ length: ELENCO[n] }, (_, i) => scarica(file(n, i)))));
export function accendi() {
  if (ctx) { if (ctx.state === 'suspended') ctx.resume(); return; }
  try {
    ctx = new AudioContext(); uscita = ctx.createGain(); uscita.gain.value = opzioni.volume; tavolo = ctx.createDynamicsCompressor();
    for (const [k, x] of Object.entries({ threshold: -10, knee: 6, ratio: 12, attack: 0.003, release: 0.16 })) tavolo[k].value = x; tavolo.connect(uscita).connect(ctx.destination);
  } catch { ctx = null; return; }
  for (const n of SUBITO) for (let i = 0; i < ELENCO[n]; i++) apri(file(n, i));
  for (const n in ELENCO) for (let i = 0; i < ELENCO[n]; i++) scarica(file(n, i));
}
export function volume(v) { opzioni.volume = v; localStorage.setItem('paesaggio.volume', v); if (uscita) uscita.gain.value = v; }
/* v: volume; pan: da sinistra (-1) a destra (1); tono: più di 1 più acuto; quale: una variante precisa (le note del mana), altrimenti una a caso ma mai la stessa di prima */
export function suona(n, { v = 1, pan = 0, quale = null, tono = 1 } = {}) {
  mossa = performance.now(); const k = ELENCO[n]; if (!ctx || !k || !opzioni.volume) return; const ora = ctx.currentTime; let i;
  if (quale != null) i = quale % k; else { if (ora - (quando[n] ?? -1) < 0.05) return; quando[n] = ora; i = Math.floor(Math.random() * (k > 1 && ultima[n] != null ? k - 1 : k)); if (k > 1 && ultima[n] != null && i >= ultima[n]) i++; ultima[n] = i; }
  apri(file(n, i)).then((x) => {
    if (!x || ctx.currentTime - ora > 0.5) return; const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = x.b; if (tono !== 1) s.playbackRate.value = tono; g.gain.value = v; let u = s.connect(g);
    if (pan && ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, pan)); u = u.connect(p); } u.connect(tavolo); s.start(0, x.da);
  });
}
/* un pulsante premuto: fa «tocco», se quello che ha fatto non ha già il suo suono */
export function pulsante() { if (performance.now() - mossa > 40) suona('tocco'); }
/* 'magia' e una carta di Mente fanno 'magia-mente' */
export const perElemento = (n, c) => `${n}-${(c?.identita?.[0] || 'Generico').toLowerCase()}`;
/* il peso con cui una creatura tocca terra */
export const taglia = (c) => { const n = (c?.attacco || 0) + (c?.vita || 0); return n < 4 ? 'piccola' : n < 10 ? 'media' : 'grande'; };
/* la lane da cui arriva il suono: 0, 1, 2 da sinistra a destra */
export const daLane = (l) => (l == null ? 0 : (l - 1) * 0.4);
