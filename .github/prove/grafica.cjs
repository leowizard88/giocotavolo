// Quale grafica ha questa macchina: apre una pagina vuota con Electron e dice se WebGL 2 c'è e chi lo disegna.
const { app, BrowserWindow } = require('electron');
app.commandLine.appendSwitch('ignore-gpu-blocklist'); app.commandLine.appendSwitch('enable-unsafe-swiftshader');
app.whenReady().then(async () => {
  const f = new BrowserWindow({ width: 400, height: 300 }); await f.loadURL('data:text/html,<canvas></canvas>');
  console.log('GRAFICA', process.argv.slice(2).join(' ') || '(niente)', '->', await f.webContents.executeJavaScript(`(() => { const g = document.createElement('canvas').getContext('webgl2'); if (!g) return 'manca'; const x = g.getExtension('WEBGL_debug_renderer_info'); return g.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : g.RENDERER); })()`)); app.exit(0);
});
setTimeout(() => { console.log('GRAFICA', process.argv.slice(2).join(' '), '-> fermo'); app.exit(1); }, 25000);
