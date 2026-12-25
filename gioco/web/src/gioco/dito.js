// Leggere una carta col dito: la si tiene ferma, oppure ci si allargano sopra due dita. Tutto il resto (toccare, trascinare, scorrere) resta del gioco.
export const ATTESA = 360, FERMO = 9, ALLARGA = 14;
export class Dito {
  /* trova(bersaglio, x, y): la carta sotto il dito, o null. apri(carta). lascia(bersaglio): il gioco deve scordarsi il gesto cominciato */
  constructor({ trova, apri, lascia, timer = (f, ms) => setTimeout(f, ms), ferma = (t) => clearTimeout(t), quadro = (f) => (globalThis.requestAnimationFrame ? requestAnimationFrame(() => requestAnimationFrame(f)) : f()) }) { Object.assign(this, { trova, apri, lascia, timer, ferma, quadro }); this.dita = new Map(); this.mangia = false; this.giro = 0; this.scorda(); }
  scorda() { this.giro++; this.ferma(this.t); this.cosa = this.primo = null; this.due = 0; this.aperta = this.mosso = false; }
  larghezza() { const [a, b] = [...this.dita.values()]; return Math.hypot(a.x - b.x, a.y - b.y); }
  prende() { if (this.mangia) return; this.ferma(this.t); this.mangia = true; this.lascia(this.primo); }
  mostra() { if (this.aperta || !this.cosa) return; this.prende(); this.aperta = true; this.apri(this.cosa); }
  /* su un telefono lento i movimenti arrivano in ritardo, tutti insieme all'inizio del fotogramma: si aspetta quello, così un trascinamento non sembra un dito fermo */
  scade() { const g = this.giro; this.quadro(() => { if (g === this.giro && this.dita.size) this.mostra(); }); }
  /* ogni gesto risponde true se è della lettura: allora il gioco non deve vederlo */
  giu(id, x, y, bersaglio, primo) {
    if (primo) { this.dita.clear(); this.scorda(); this.mangia = false; }
    this.dita.set(id, { x, y, x0: x, y0: y });
    if (this.dita.size === 1) { this.primo = bersaglio; this.cosa = this.trova(bersaglio, x, y); if (this.cosa) this.t = this.timer(() => this.scade(), ATTESA); }
    else if (this.dita.size === 2 && !this.mosso && !this.aperta) { this.cosa ||= this.trova(bersaglio, x, y); if (this.cosa) { this.due = this.larghezza() || 1; this.prende(); } }
    return this.mangia;
  }
  muovi(id, x, y) {
    const d = this.dita.get(id); if (!d) return this.mangia; d.x = x; d.y = y;
    if (this.due) { if (this.dita.size === 2 && this.larghezza() - this.due > ALLARGA) this.mostra(); } else if (!this.mosso && !this.aperta && Math.hypot(x - d.x0, y - d.y0) > FERMO) { this.mosso = true; this.cosa = null; this.ferma(this.t); }
    return this.mangia;
  }
  su(id) { this.dita.delete(id); this.ferma(this.t); return this.mangia; }
  /* il telefono si è preso il gesto: con un dito sta scorrendo, con due voleva ingrandire */
  tolto(id) { if (this.due && this.dita.size === 2) this.mostra(); this.dita.delete(id); this.ferma(this.t); return this.mangia; }
}
