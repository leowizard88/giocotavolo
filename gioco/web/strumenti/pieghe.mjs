// La mappa delle pieghe della bustina, calcolata una volta per tutte: node strumenti/pieghe.mjs → src/materia/pieghe.png
import fs from 'node:fs';
import zlib from 'node:zlib';
import { ALTA, LARGA, pieghe } from '../src/buste/pieghe.js';
const w = 640, h = Math.round(w * ALTA / LARGA), q = LARGA / w, H = new Float32Array(w * h), riga = w * 3 + 1, d = Buffer.alloc(riga * h);
for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) H[j * w + i] = pieghe((i + 0.5) * q - 1, (j + 0.5) * q - ALTA / 2);
for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
  const dx = (H[j * w + Math.min(w - 1, i + 1)] - H[j * w + Math.max(0, i - 1)]) / (2 * q), dy = (H[Math.min(h - 1, j + 1) * w + i] - H[Math.max(0, j - 1) * w + i]) / (2 * q), l = Math.hypot(dx, dy, 1);
  const k = (h - 1 - j) * riga + 1 + i * 3; d[k] = 127.5 - 127.5 * dx / l; d[k + 1] = 127.5 - 127.5 * dy / l; d[k + 2] = 127.5 + 127.5 / l;      // la prima riga dell'immagine è quella in alto
}
for (let j = 0; j < h; j++) { const o = j * riga; d[o] = 1; for (let i = riga - 1; i > 3; i--) d[o + i] = (d[o + i] - d[o + i - 3]) & 255; }
const pezzo = (t, b) => { const x = Buffer.concat([Buffer.from(t), b]), n = Buffer.alloc(4), c = Buffer.alloc(4); n.writeUInt32BE(b.length); c.writeUInt32BE(zlib.crc32(x)); return Buffer.concat([n, x, c]); }, testa = Buffer.alloc(13); testa.writeUInt32BE(w, 0); testa.writeUInt32BE(h, 4); testa.set([8, 2, 0, 0, 0], 8);
fs.writeFileSync(new URL('../src/materia/pieghe.png', import.meta.url), Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), pezzo('IHDR', testa), pezzo('IDAT', zlib.deflateSync(d, { level: 9 })), pezzo('IEND', Buffer.alloc(0))]));
