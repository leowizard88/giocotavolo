// Senza scheda video il 3D lo disegna il processore e il motore delle regole resta senza: su Windows l'avvio passava da 4 a 80 secondi.
// Se i quadri arrivano lenti e il motore sta lavorando, dello sfondo se ne disegna uno ogni mezzo secondo. Quando il motore ha finito si torna a disegnarli tutti.
const LENTO = 45, QUANTI = 12, RADO = 500;
export class Passo {
  constructor(occupato = () => false) { this.occupato = occupato; this.lenti = 0; this.ultimo = null; this.saltati = false; }
  disegna(ora) {
    if (this.ultimo !== null) {
      if (!this.saltati) this.lenti = ora - this.ultimo > LENTO ? Math.min(QUANTI, this.lenti + 1) : Math.max(0, this.lenti - 1);
      if (this.lenti >= QUANTI && ora - this.ultimo < RADO && this.occupato()) { this.saltati = true; return false; }
    }
    this.saltati = false; this.ultimo = ora; return true;
  }
}
