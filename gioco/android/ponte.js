// Dentro l'app Android: dà al gioco lo stesso window.PROGRAMMA del programma per computer (gioco/desktop/ponte.cjs).
(() => {
  const A = window.PAESAGGIO_ANDROID, attese = new Map(); let n = 0, passo = null; if (!A) return;
  const chiama = (nome) => new Promise((si, no) => { attese.set(++n, [si, no]); A.chiama(n, nome); });
  window.PONTE_ANDROID = {
    risposta(id, r) { const a = attese.get(id); if (!a) return; attese.delete(id); if (r.errore) a[1](new Error(r.errore)); else a[0](r.ok); },
    passo(x) { passo?.(x); },
  };
  window.PROGRAMMA = { ...JSON.parse(A.chi()), viva: async () => A.viva(), pronto: () => chiama('pronto'), controlla: () => chiama('controlla'), scarica: () => chiama('scarica'), applica: () => chiama('applica'), installatore: () => chiama('installatore'), alPasso: (f) => { passo = f; } };
})();
