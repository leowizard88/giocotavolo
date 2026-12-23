// Divide in sillabe le parole italiane con trattini invisibili: una riga giustificata va a capo dentro le parole lunghe e non resta bucata.
const V = 'aeiouàèéìíòóùú', vocale = (c) => V.includes(c);
/* due consonanti che stanno insieme all'inizio di una sillaba: tra, bli, gno, chi, sco */
const insieme = (a, b) => a === 's' ? b !== 's' : b === 'h' ? 'cg'.includes(a) : a === 'g' && b === 'n' ? true : 'lr'.includes(b) && 'bcdfgptv'.includes(a);
export function sillabe(parola, coda = 3) {
  const p = parola.toLowerCase(), n = p.length, tagli = [];
  for (let i = 1; i < n; i++) {
    if (!vocale(p[i]) || vocale(p[i - 1])) continue;
    let k = i - 1; while (k > 0 && !vocale(p[k - 1]) && insieme(p[k - 1], p[k])) k--;      /* le consonanti che vanno con questa vocale */
    if (k >= 3 && n - k >= coda && [...p.slice(0, k)].some(vocale)) tagli.push(k);
  }
  return [0, ...tagli].map((da, i) => parola.slice(da, tagli[i] ?? n));
}
/* in un pezzo di pagina: solo il testo, mai i nomi dei tag; restano intere le parole di meno di 6 lettere, e l'ultima non lascia una sillaba da sola */
export const divisibile = (html) => html.replace(/(<[^>]+>|&\w+;)|(?<!\p{L})(\p{L}{6,})(?!\p{L})/gu, (tutto, tag, parola, dove) => tag || sillabe(parola, /^(?:<[^>]+>|[^\p{L}\s<])*$/u.test(html.slice(dove + parola.length)) ? 5 : 3).join('\u00ad'));
