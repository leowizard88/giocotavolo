// Prova del tavolo con una vista finta: tavolo(vista)
import { Tavolo } from './tre/tavolo.js';
import { avanza } from './tre/anima.js';
import { TEMPO } from './tre/materiali.js';
document.body.style.cssText = 'margin:0;overflow:hidden'; const c = document.createElement('canvas'); c.style.cssText = 'width:100vw;height:100vh;display:block'; document.body.append(c);
window.apri = async (v, ora) => { const t = window.t = new Tavolo(c, { ora }); t.vivo = false; await t.applica(v, { animato: false }); TEMPO.value = 3; t.disegna(); };
window.passo = (dt, n = 1) => { for (let i = 0; i < n; i++) { TEMPO.value += dt; avanza(dt); window.t.disegna(dt); } };
