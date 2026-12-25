// Di chi è una carta mostrata in partita: serve per vestirla con la variante scelta da chi la possiede (la vedono tutti e due).
// Prima si cerca la figura in campo (conta il proprietario, non chi la controlla), poi vale il lato detto dalla scelta, poi la zona in cui sta il nome.
export function diChi(giocatori, io, o) {
  if (o.uid != null) for (let g = 0; g < 2; g++) for (const x of [...giocatori[g].reliquiario, ...giocatori[g].lane.flatMap((l) => [l.terreno, ...l.creature, ...l.strutture, ...(l.trappole || []), ...l.incantesimi])]) if (x?.uid === o.uid) return x.di ?? g;
  const g = o.g ?? o.cimitero ?? o.giocatore; if (g != null) return g;
  const ha = (x) => [x.mano, x.cimitero, x.esilio].some((z) => Array.isArray(z) && z.some((y) => (y?.nome || y) === o.carta)); return !ha(giocatori[io]) && ha(giocatori[1 - io]) ? 1 - io : io;
}
