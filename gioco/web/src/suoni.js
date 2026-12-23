// Suoni: i file di suoni/ caricati una volta, con volume e intonazione appena diversi ogni volta.
const NOMI = ['attack', 'click', 'cover', 'creature', 'damage', 'defeat', 'destroy', 'drag', 'draw', 'hover', 'impact', 'magic', 'phase', 'structure', 'terrain', 'trap', 'victory'];
const VOLUME = { hover: 0.12, click: 0.45, drag: 0.35, draw: 0.5, phase: 0.45, impact: 0.8 };
let ctx = null, uscita; const buffer = {};
export const opzioni = { volume: Number(localStorage.getItem('paesaggio.volume') ?? 0.7) };
export function accendi() {
  if (ctx) { if (ctx.state === 'suspended') ctx.resume(); return; }
  try { ctx = new AudioContext(); uscita = ctx.createGain(); uscita.gain.value = opzioni.volume; uscita.connect(ctx.destination); } catch { return; }
  for (const n of NOMI) fetch(`suoni/${n}.wav`).then((r) => r.arrayBuffer()).then((b) => ctx.decodeAudioData(b)).then((b) => { buffer[n] = b; }).catch(() => {});
}
export function volume(v) { opzioni.volume = v; localStorage.setItem('paesaggio.volume', v); if (uscita) uscita.gain.value = v; }
export function suona(n, { v = 1, tono = 1 } = {}) {
  if (!ctx || !buffer[n] || !opzioni.volume) return; const s = ctx.createBufferSource(); s.buffer = buffer[n]; s.playbackRate.value = tono * (0.95 + Math.random() * 0.1);
  const g = ctx.createGain(); g.gain.value = (VOLUME[n] ?? 0.65) * v; s.connect(g).connect(uscita); s.start();
}
