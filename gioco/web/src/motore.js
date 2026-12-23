// Il lato interfaccia del motore: ogni chiamata è una promessa.
export class Motore {
  constructor() {
    this.w = new Worker('motore.worker.js', { type: 'module' });
    this.attese = new Map();
    this.n = 0;
    this.w.onmessage = ({ data }) => {
      const a = this.attese.get(data.id);
      this.attese.delete(data.id);
      if (data.errore) a.no(new Error(data.errore));
      else a.si(data.ok);
    };
    this.pronto = this.chiama('avvia', new URL('.', location.href).href);
  }

  chiama(metodo, ...args) {
    return new Promise((si, no) => {
      const id = ++this.n;
      this.attese.set(id, { si, no });
      this.w.postMessage({ id, metodo, args });
    });
  }
}
