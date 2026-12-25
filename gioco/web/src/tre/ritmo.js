// A che risoluzione disegnare il 3D: piena finché il dispositivo la regge, più bassa se i quadri arrivano lenti.
// Se abbassarla non li rende più svelti (uno schermo fermo a 30 quadri, il processore occupato) si torna indietro e non si riprova.
const LENTO = 23, VUOTO = 250, QUANTI = 24, PASSO = 0.82, MINIMO = 0.5, SERVE = 0.93;
const mediana = (l) => [...l].sort((a, b) => a - b)[l.length >> 1];
export class Ritmo {
  constructor(k = 1) { this.k = k; this.tempi = []; this.prima = null; this.fermo = false; }
  /* ms: quanto è passato dal quadro di prima. Rende la risoluzione nuova quando cambia, altrimenti null */
  quadro(ms) {
    if (this.fermo || !(ms > 0) || ms > VUOTO) return null; this.tempi.push(ms); if (this.tempi.length < QUANTI) return null;
    const m = mediana(this.tempi); this.tempi = [];
    if (this.prima && m > this.prima.m * SERVE) { this.fermo = true; this.k = this.prima.k; return this.k; }
    this.prima = null; if (m <= LENTO || this.k <= MINIMO) return null;
    this.prima = { m, k: this.k }; this.k = Math.max(MINIMO, this.k * PASSO); return this.k;
  }
}
const noti = new Map();
/* ogni scena ha il suo, e lo ritrova quando si riapre */
export const ritmoDi = (scena) => { if (!noti.has(scena)) noti.set(scena, new Ritmo()); return noti.get(scena); };
