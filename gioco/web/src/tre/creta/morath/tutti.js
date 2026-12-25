// Tutte le creature di Guerra di Morath.
import { UNO } from './uno.js';
import { DUE } from './due.js';
import { TRE } from './tre.js';
import { QUATTRO } from './quattro.js';
import { CINQUE } from './cinque.js';

/* fra un colore e l'altro il confine è netto, così i volti restano puliti */
const nette = (L) => Object.fromEntries(Object.entries(L).map(([n, r]) => [n, { ...r, fa(m) { m.stile = { kc: 0.004 }; r.fa(m); } }]));
export const MORATH = nette({ ...UNO, ...DUE, ...TRE, ...QUATTRO, ...CINQUE });
