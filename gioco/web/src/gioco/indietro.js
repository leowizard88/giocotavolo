// Il tasto Indietro del telefono (gioco/android): chiude una cosa alla volta, quella che sta davanti. Risponde false solo quando non resta
// niente da chiudere, cioè sul menu: allora l'app può uscire. Non sceglie mai al posto di chi gioca: se non c'è un modo di annullare, non fa niente.
export function indietro(radice, partita) {
  const l = radice.querySelector('.lettura'); if (l) { l.click(); return true; }
  const v = [...radice.querySelectorAll('.velo')].at(-1);
  if (v && v !== partita?.dlg) {
    if (v.classList.contains('attesa')) return true; if (v.classList.contains('finale')) { v.querySelector('.menu')?.click(); return true; }
    const tasti = v.querySelectorAll('.opz'); (tasti.length === 1 ? tasti[0] : v.querySelector('.opz.grigio'))?.click(); return true;
  }
  if (partita) { partita.indietro(); return true; } const d = radice.querySelector('.schermo .dietro'); d?.click(); return !!d;
}
