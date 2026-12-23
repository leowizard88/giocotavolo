// L'indirizzo del server del gioco (gioco/server). Finché non risponde, account e inoltro proprio restano nascosti e tutto il resto va lo stesso.
const q = new URLSearchParams(globalThis.location?.search || '').get('server');
export const SERVER = q || 'https://gioco.mancuspie.com';
let vivo;
/* risponde? Si chiede una volta sola; se non risponde si può richiedere */
export function serverVivo() { return (vivo ??= fetch(SERVER + '/vivo', { signal: AbortSignal.timeout(5000) }).then((r) => r.json()).then((x) => x.paesaggio === 1).catch(() => false).then((si) => { if (!si) vivo = undefined; return si; })); }
/* all'avvio un telefono lento può non fare in tempo a sentire la risposta: si richiede finché serve ancora (`vale`) */
export async function quandoVivo(vale, ogni = 10000) { while (!(await serverVivo())) { await new Promise((r) => setTimeout(r, ogni)); if (!vale()) return false; } return true; }
