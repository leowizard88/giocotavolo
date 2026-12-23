// Piccoli pezzi comuni dell'interfaccia.
export const el = (html) => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstChild; };
export const pulisci = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
const radice = () => document.getElementById('gioco');
export function finestra(titolo, corpo, { tasti = [['Chiudi', null]], cl = '' } = {}) {
  const e = el(`<div class="velo"><div class="foglio ${cl}" role="dialog" aria-label="${pulisci(titolo)}"><h2>${pulisci(titolo)}</h2>${corpo}<div class="scelte"></div></div></div>`); const chiudi = () => { e.classList.remove('su'); setTimeout(() => e.remove(), 200); };
  for (const [t, f, c] of tasti) { const b = el(`<button class="opz ${c || ''}"><span>${pulisci(t)}</span></button>`); b.onclick = () => { if (f?.(e) !== false) chiudi(); }; e.querySelector('.scelte').append(b); } radice().append(e); requestAnimationFrame(() => e.classList.add('su')); return e;
}
export const avviso = (t, poi) => finestra('Attenzione', `<p>${pulisci(t)}</p>`, { tasti: [['Va bene', () => { poi?.(); }]] });
export const conferma = (t, si, f) => finestra(t, '', { tasti: [[si, () => { f(); }, 'rosso'], ['Annulla', null, 'grigio']] });
export function chiediTesto(titolo, valore, f) { const e = finestra(titolo, `<input class="testo-lungo" value="${pulisci(valore)}">`, { tasti: [['Va bene', (x) => { f(x.querySelector('input').value); }], ['Annulla', null, 'grigio']] }); const i = e.querySelector('input'); i.focus(); i.select(); return e; }
