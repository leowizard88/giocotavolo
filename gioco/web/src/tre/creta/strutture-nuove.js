// Le Strutture arrivate il 22 dicembre: l'ascensore, la chiesa diroccata e la cattedrale di Golash.
import { buio, C, condotto, due, erbetta, finestra, fumo, gira, massa, mattone, merli, muro, omarino, PI, pietruzze, poligono, porta, rampicante, S, sagoma, tornito, tubo, VIVA } from './cantiere.js';
import { pentola } from './bestiario-nuovi.js';

const casa = (m) => m.osso('corpo', 'radice', [0, 0, 0], 'corpo');
const nel = (m, o, fn) => m.su(o, () => fn(m));
const oro = { c: '#c8862c', b: '#ffe08a', mat: 'metallo' };
const cerchio = (x, y, z, r, k = 1, n = 24) => [...Array(n + 1)].map((_, i) => [x + S(i / n * 2 * PI) * r, y, z + C(i / n * 2 * PI) * r * k]);

export const STRUTTURE_NUOVE = {
  'Ascensore tubolare': { inclina: -0.08, fa(m) {
    casa(m); const F = { c: '#6a7a8c', b: '#d4e4f0', mat: 'metallo' }, R = { c: '#a83a34', b: '#f08a70', mat: 'metallo' }, r = 0.27, H = 1.40;
    nel(m, 'corpo', () => {
      m.metti(tornito([[0.50, 0], [0.50, 0.05], [0.44, 0.08], [0.40, 0.10], [0.38, 0.17], [0.001, 0.17]], { seg: 28 }), F); m.metti(tornito([[0.34, 0], [0.38, 0.02], [0.37, 0.10], [0.30, 0.18], [0.14, 0.24], [0.10, 0.34], [0.001, 0.35]], { seg: 28 }), { t: [0, H + 0.12, 0], ...R });
      // la gabbia di tubi: dietro fitta, davanti aperta perché si veda chi sale
      for (let i = 0; i < 10; i++) { const a = PI + (i - 4.5) * 0.36; m.metti(tubo([[S(a) * r, 0.15, C(a) * r], [S(a) * r, 0.8, C(a) * r], [S(a) * r, H + 0.14, C(a) * r]], 0.024, 0.024, { seg: 6 }), F); } due((s) => m.metti(tubo([[s * 0.17, 0.15, 0.225], [s * 0.17, 0.8, 0.225], [s * 0.17, H + 0.14, 0.225]], 0.034, 0.034, { seg: 8 }), R)); [0.52, 0.92, 1.30].forEach((y) => m.metti(tubo(cerchio(0, y, 0, r), 0.026, 0.026, { seg: 7 }), F)); m.metti(mattone(0.44, H - 0.1, 0.02, { sm: 0.005 }), { t: [0, 0.18 + (H - 0.1) / 2, -0.20], c: '#ffb84a', b: '#fff0b0', luce: VIVA });
      for (let i = 0; i < 10; i++) { const a = i / 10 * 2 * PI; m.metti(massa({ liv: 1, bozzi: 0 }), { t: [S(a) * 0.45, 0.075, C(a) * 0.45], s: 0.022, c: '#ffe0a0', lucido: 0.8 }); }
      condotto(m, [[0.40, 0.08, -0.05], [0.56, 0.20, -0.05], [0.56, 0.62, -0.05], [0.40, 0.78, -0.05], [0.27, 0.78, -0.05]], 0.062, ['#6a7a8c', '#d4e4f0']); condotto(m, [[-0.40, 0.08, -0.05], [-0.58, 0.26, -0.05], [-0.58, 1.02, -0.05], [-0.42, 1.18, -0.05], [-0.27, 1.18, -0.05]], 0.062, ['#a8683a', '#f0b880']);
      m.metti(mattone(0.13, 0.17, 0.05, { sm: 0.015 }), { t: [0.33, 0.26, 0.30], r: [0, 0.5, 0], c: '#3a4454', b: '#7a8a9c' }); [['#ff6a4a', 0.295], ['#8af08a', 0.235]].forEach(([c, y]) => m.metti(massa({ liv: 2, bozzi: 0 }), { t: [0.345, y, 0.33], s: 0.022, c, luce: 1 })); });
    m.osso('cabina', 'corpo', [0, 0.36, 0.02], 'sale', { k: 0.55, su: 0.80 }); m.su('cabina', () => { m.metti(tornito([[0.001, -0.02], [0.20, -0.02], [0.215, 0.0], [0.215, 0.035], [0.001, 0.035]], { seg: 22 }), { t: [0, 0.20, 0.0], ...oro }); m.metti(tornito([[0.215, 0], [0.20, 0.05], [0.10, 0.09], [0.001, 0.10]], { seg: 22 }), { t: [0, 0.55, 0.0], ...oro }); due((s) => m.metti(tubo([[s * 0.19, 0.22, 0.0], [s * 0.19, 0.56, 0.0]], 0.018, 0.018, { seg: 6 }), oro)); m.metti(tubo([[0, 0.64, 0], [0, 0.72, 0]], 0.03, 0.03, { seg: 6 }), { c: '#3a4454' }); omarino(m, 0, 0.235, 0.03, 0.21, { c: '#3a8ad0' }); });
    gira(m, 0.0, H + 0.60, 0, 0.15, { c: ['#c8862c', '#ffe08a'], denti: 10, k: 1.1, razze: 5 }); gira(m, 0.20, H + 0.46, 0.05, 0.09, { c: ['#6a7a8c', '#d4e4f0'], denti: 8, k: -1.7 }); fumo(m, -0.58, 1.12, -0.05, { c: '#f0e4d8', n: 2, r: 0.05 });
  } },
  'Chiesa diroccata': { inclina: -0.08, fa(m) {
    casa(m); const c = ['#9a8a78', '#ece0c8'], T = ['#7a3c34', '#c87a60'], W = { sm: 0.03, storto: 0.05 };
    nel(m, 'corpo', () => {
      // la facciata, con un angolo che non c'è più
      m.metti(sagoma(poligono([[-0.40, 0], [0.40, 0], [0.40, 0.50], [0.33, 0.58], [0.35, 0.66], [0.22, 0.72], [0.20, 0.83], [0.10, 0.86], [0, 1.00], [-0.40, 0.66]]), 0.12, 0.018), { t: [0, 0, 0.14], c: c[0], b: c[1], mat: 'pietra' }); muro(m, -0.36, 0, -0.10, 0.10, 0.62, 0.50, c, W); muro(m, 0.36, 0, -0.08, 0.10, 0.36, 0.44, c, { ...W, seme: 3 }); muro(m, 0.36, 0.34, -0.22, 0.10, 0.18, 0.16, c, { ...W, seme: 5 }); muro(m, 0, 0, -0.32, 0.72, 0.46, 0.09, c, { ...W, seme: 7 });
      // metà tetto, con le travi scoperte
      m.dentro({ t: [-0.215, 0.80, -0.08], r: [0, 0, 0.70] }, () => { for (let i = 0; i < 4; i++) m.metti(mattone(0.125, 0.034, 0.50 - (i === 3 ? 0.12 : 0), { sm: 0.012, storto: 0.02, seme: i }), { t: [-0.21 + i * 0.118, 0.018 * (i % 2), i === 3 ? 0.06 : 0], c: T[0], b: T[1] }); }); [-0.24, -0.06, 0.10].forEach((z) => { m.metti(tubo([[0.02, 0.95, z - 0.06], [0.20, 0.77, z - 0.06], [0.33, 0.62 - 0.1 * (z > 0), z - 0.06]], 0.020, 0.014, { seg: 5 }), { c: '#5a4030', b: '#9a7450', mat: 'legno' }); });
      // il rosone acceso e il portale
      m.metti(sagoma(poligono([...Array(24)].map((_, i) => [C(i / 12 * PI) * 0.135, S(i / 12 * PI) * 0.135])), 0.012, 0), { t: [-0.02, 0.655, 0.262], c: '#ffca5a', b: '#fff0b0', luce: VIVA, macchia: 0 }); ['#e8584a', '#58a8f0', '#8ad05a', '#c87af0', '#ffb03a', '#58d0c8'].forEach((k, i) => { const a = i / 6 * 2 * PI; m.metti(massa({ liv: 2, bozzi: 0 }), { t: [-0.02 + S(a) * 0.078, 0.655 + C(a) * 0.078, 0.276], s: [0.036, 0.036, 0.008], c: k, luce: VIVA, macchia: 0 }); }); m.metti(tubo([...Array(25)].map((_, i) => [-0.02 + S(i / 24 * 2 * PI) * 0.145, 0.655 + C(i / 24 * 2 * PI) * 0.145, 0.275]), 0.024, 0.024, { seg: 6 }), { c: '#8a7a68', b: '#f4e8d0' });
      buio(m, -0.02, 0, 0.268, 0.24, 0.40, { c: '#2a1c24', bordo: '#8a7a68', rb: 0.030, occhi: null }); m.metti(mattone(0.12, 0.30, 0.024, { sm: 0.01 }), { t: [-0.10, 0.155, 0.31], r: [0.05, 0.75, 0.10], c: '#6a4030', b: '#a87048', mat: 'legno' }); m.metti(mattone(0.36, 0.04, 0.14, { sm: 0.015 }), { t: [-0.02, 0.02, 0.36], c: c[0], b: c[1], mat: 'pietra' });
      // il campanile, storto
      m.dentro({ t: [-0.52, 0, 0.02], r: [0, 0, 0.055] }, () => { muro(m, 0, 0, 0, 0.26, 0.92, 0.26, c, { ...W, seme: 9 }); due((s) => due((k) => m.metti(mattone(0.055, 0.24, 0.055, { sm: 0.012 }), { t: [s * 0.095, 1.03, k * 0.095], c: c[0], b: c[1], mat: 'pietra' }))); m.metti(mattone(0.31, 0.05, 0.31, { sm: 0.015 }), { t: [0, 0.92, 0], c: '#8a7a68', b: '#f4e8d0' }); m.metti(tornito([[0.23, 0], [0.235, 0.02], [0.13, 0.17], [0.045, 0.40], [0.001, 0.42]], { seg: 4 }), { t: [0, 1.14, 0], r: [0, PI / 4, 0], c: T[0], b: T[1] }); finestra(m, 0, 0.52, 0.134, 0.09, 0.19, { c: '#ffca5a', telaio: '#8a7a68', croce: 0 }); });
      pietruzze(m, [[0.52, 0.26, 0.11], [0.44, 0.42, 0.08], [0.62, 0.06, 0.09], [0.30, 0.46, 0.055], [-0.34, 0.44, 0.06]], ['#9a8a78', '#ece0c8']); m.metti(mattone(0.16, 0.13, 0.12, { sm: 0.02, storto: 0.05 }), { t: [0.50, 0.08, 0.12], r: [0.2, 0.5, 0.3], c: c[0], b: c[1], mat: 'pietra' }); erbetta(m, [[-0.24, 0.42], [0.22, 0.44, 1.1], [0.66, 0.24], [-0.68, 0.24, 1.2]], {});
      rampicante(m, [[0.42, 0.0, 0.20], [0.40, 0.24, 0.29], [0.30, 0.44, 0.29], [0.26, 0.64, 0.28]], 7, { seme: 4 }); rampicante(m, [[-0.64, 0.0, 0.18], [-0.62, 0.34, 0.18], [-0.54, 0.62, 0.17]], 5, { seme: 6 }); });
    m.osso('campana', 'corpo', [-0.575, 1.10, 0.02], 'pendolo', { k: 0.4 }); m.su('campana', () => { m.metti(tornito([[0.080, -0.12], [0.072, -0.10], [0.048, -0.05], [0.040, -0.01], [0.001, 0.0]], { seg: 16 }), { t: [-0.575, 1.11, 0.02], ...oro }); m.metti(massa({ liv: 1, bozzi: 0 }), { t: [-0.575, 0.985, 0.02], s: 0.024, c: '#6a4a2c' }); });
  } },
  'Cattedrale di Golash': { inclina: -0.06, fa(m) {
    casa(m); const c = ['#a86a4c', '#f4d4a8'], R = ['#8a2430', '#e8685a'], W = { sm: 0.025, storto: 0.015 };
    nel(m, 'corpo', () => {
      m.metti(mattone(1.24, 0.07, 0.86, { sm: 0.02 }), { t: [0, 0.035, 0.03], c: '#8a7068', b: '#dcc4b0', mat: 'pietra' }); m.metti(mattone(0.52, 0.06, 0.22, { sm: 0.02 }), { t: [0, 0.03, 0.50], c: '#8a7068', b: '#dcc4b0', mat: 'pietra' }); muro(m, 0, 0.06, -0.04, 0.78, 0.62, 0.58, c, W);
      // la facciata a punta fra le due torri
      m.metti(sagoma(poligono([[-0.24, 0], [0.24, 0], [0.24, 0.62], [0, 0.94], [-0.24, 0.62]]), 0.12, 0.015), { t: [0, 0.06, 0.22], c: c[0], b: c[1], mat: 'pietra' }); due((s) => m.metti(tubo([[s * 0.26, 0.67, 0.36], [0, 1.02, 0.36]], 0.030, 0.030, { seg: 6 }), oro));
      due((s) => { muro(m, s * 0.42, 0.06, 0.18, 0.26, 0.98, 0.28, c, { ...W, seme: 3 + s }); m.metti(mattone(0.32, 0.05, 0.34, { sm: 0.015 }), { t: [s * 0.42, 1.05, 0.18], ...oro }); merli(m, s * 0.42, 1.07, 0.33, 0.30, 4, c, { s: 0.06, d: 0.05 }); m.metti(tornito([[0.185, 0], [0.19, 0.02], [0.11, 0.18], [0.045, 0.44], [0.001, 0.48]], { seg: 8 }), { t: [s * 0.42, 1.08, 0.18], c: R[0], b: R[1] }); m.metti(massa({ liv: 2, bozzi: 0 }), { t: [s * 0.42, 1.58, 0.18], s: 0.036, ...oro }); [0.24, 0.56, 0.80].forEach((y, i) => finestra(m, s * 0.42, y, 0.328, 0.085, i === 1 ? 0.22 : 0.16, { c: '#ffc85a', b: '#fff0b0', telaio: '#8a4a34', croce: 0, r: 0.013 })); });
      // il rosone e il portale
      m.metti(sagoma(poligono([...Array(28)].map((_, i) => [C(i / 14 * PI) * 0.135, S(i / 14 * PI) * 0.135])), 0.010, 0), { t: [0, 0.66, 0.352], c: '#ffb84a', b: '#fff0a8', luce: VIVA, macchia: 0 }); for (let i = 0; i < 8; i++) { const a = i / 8 * 2 * PI; m.metti(massa({ liv: 2, bozzi: 0 }), { t: [S(a) * 0.083, 0.66 + C(a) * 0.083, 0.365], s: [0.028, 0.034, 0.007], r: [0, 0, -a], c: i % 2 ? '#e8483c' : '#ff9a4a', luce: VIVA, macchia: 0 }); } m.metti(tubo([...Array(25)].map((_, i) => [S(i / 24 * 2 * PI) * 0.15, 0.66 + C(i / 24 * 2 * PI) * 0.15, 0.365]), 0.024, 0.024, { seg: 7 }), oro);
      porta(m, 0, 0.06, 0.352, 0.24, 0.38, { c: ['#6a2428', '#b84c40'], telaio: '#e0a03c', assi: 4 }); due((s) => m.metti(tornito([[0.035, 0], [0.030, 0.03], [0.026, 0.34], [0.038, 0.38]], { seg: 10 }), { t: [s * 0.175, 0.06, 0.39], ...oro }));
      // la cupola: un coperchio di pentola
      m.metti(tornito([[0.36, 0], [0.37, 0.05], [0.36, 0.13]], { seg: 28 }), { t: [0, 0.67, -0.10], c: c[0], b: c[1], mat: 'pietra' }); m.metti(tornito([[0.40, -0.02], [0.42, 0.0], [0.41, 0.03], [0.36, 0.16], [0.24, 0.29], [0.09, 0.36], [0.001, 0.37]], { seg: 32 }), { t: [0, 0.80, -0.10], ...oro, lucido: 0.5 }); for (let i = 0; i < 9; i++) { const a = (i - 4) * 0.36; finestra(m, S(a) * 0.372, 0.70, -0.10 + C(a) * 0.372, 0.055, 0.085, { c: '#ffc85a', croce: 0, r: 0.008, ry: a }); } });
    m.osso('calice', 'corpo', [0, 1.16, -0.10], 'pendolo', { k: 0.03 }); m.su('calice', () => pentola(m, [0, 1.34, -0.10], 1.75, { luce: 0.35, vapore: false })); fumo(m, 0, 1.46, -0.10, { c: '#fff4e0', n: 4, r: 0.085, k: 0.8, luce: 0.3 });
  } },
};
