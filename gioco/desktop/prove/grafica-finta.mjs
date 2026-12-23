// WebGL che risponde a tutto e non disegna niente: per provare il resto sulle macchine senza scheda grafica, dove il 3D calcolato dal
// processore ferma tutto. Gira dentro la pagina, prima del gioco.
export const graficaFinta = () => {
  const vera = HTMLCanvasElement.prototype.getContext, W = WebGL2RenderingContext, fatti = new WeakMap(), P = WebGL2RenderingContext.prototype;
  const finto = (tela) => new Proxy({}, { get(_, k) {
    if (k === 'canvas') return tela; if (k === 'drawingBufferWidth') return tela.width; if (k === 'drawingBufferHeight') return tela.height; if (typeof k === 'string' && typeof W[k] === 'number') return W[k];
    if (typeof k !== 'string' || !(k in P)) return undefined;
    if (k === 'getParameter') return (n) => (n === W.VERSION ? 'WebGL 2.0 finto' : n === W.SHADING_LANGUAGE_VERSION ? 'WebGL GLSL ES 3.00' : n === W.SCISSOR_BOX || n === W.VIEWPORT ? new Int32Array([0, 0, tela.width, tela.height]) : n === W.RENDERER || n === W.VENDOR ? 'finto' : 4096);
    if (k === 'getShaderPrecisionFormat') return () => ({ precision: 23, rangeMin: 127, rangeMax: 127 }); if (k === 'getContextAttributes') return () => ({ alpha: true, antialias: true, stencil: true, depth: true }); if (k === 'getSupportedExtensions') return () => [];
    if (/^getProgramParameter$/.test(k)) return (_p, n) => (n === W.ACTIVE_UNIFORMS || n === W.ACTIVE_ATTRIBUTES || n === W.ACTIVE_UNIFORM_BLOCKS ? 0 : true); if (k === 'getShaderParameter') return () => true; if (/InfoLog$/.test(k)) return () => ''; if (k === 'checkFramebufferStatus') return () => W.FRAMEBUFFER_COMPLETE;
    if (/^create|^fenceSync/.test(k)) return () => ({}); if (k === 'getError') return () => 0; if (k === 'isContextLost') return () => false; if (k === 'clientWaitSync') return () => W.CONDITION_SATISFIED; if (k === 'getAttribLocation' || k === 'getUniformBlockIndex') return () => 0; return () => null;
  } });
  HTMLCanvasElement.prototype.getContext = function (tipo, ...a) { if (!/^webgl/.test(tipo)) return vera.call(this, tipo, ...a); if (!fatti.has(this)) fatti.set(this, finto(this)); return fatti.get(this); };
};
