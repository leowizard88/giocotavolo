// Foglio di controllo delle carte: carte([nomi] | da, quante, em)
import './stile/carta.css';
import { carta } from './carta.js';
import { dorso } from './disegni-carta.js';
window.carte = async (da, n, em = 9, col = 8) => { const t = await (await fetch('catalogo.json')).json(); const l = Array.isArray(da) ? da.map((x) => t.carte.find((c) => c.nome === x)) : t.carte.slice(da, da + n); document.body.style.cssText = `margin:0;padding:18px;background:#1b1c26;display:grid;grid-template-columns:repeat(${col},auto);gap:22px 20px;justify-content:center`; for (const c of l) { const k = c ? carta(c) : Object.assign(document.createElement('div'), { className: 'carta', style: `background-image:${dorso()};background-size:100% 100%` }); k.style.fontSize = em + 'px'; k.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; }); document.body.append(k); } await document.fonts.ready; await Promise.all([...document.images].map((i) => i.decode().catch(() => 0))); };
