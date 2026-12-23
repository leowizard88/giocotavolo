// Il solo passaggio fra il gioco e il programma: quale versione gira e che cosa fare con gli aggiornamenti.
const { contextBridge, ipcRenderer } = require('electron');
const chiama = async (nome) => { const r = await ipcRenderer.invoke('programma:' + nome); if (r.errore) throw new Error(r.errore); return r.ok; };
contextBridge.exposeInMainWorld('PROGRAMMA', {
  ...ipcRenderer.sendSync('programma:chi'),
  viva: () => chiama('viva'), pronto: () => chiama('pronto'), controlla: () => chiama('controlla'), scarica: () => chiama('scarica'), applica: () => chiama('applica'), installatore: () => chiama('installatore'),
  alPasso: (f) => { ipcRenderer.removeAllListeners('programma:passo'); ipcRenderer.on('programma:passo', (_, x) => f(x)); },
});
