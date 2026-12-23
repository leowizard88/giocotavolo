// Due pagine cercano di parlarsi SOLO attraverso un ponte (mai direttamente), come fra due router che non si aprono:
// dice quali ponti funzionano davvero. Poi prova i servizi che inoltrano messaggi su WebSocket.   node sonda-rete.mjs
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || 'playwright');
const PONTI = {
  'nessun ponte, solo diretto': null,
  'peerjs eu': { urls: 'turn:eu-0.turn.peerjs.com:3478', username: 'peerjs', credential: 'peerjsp' },
  'peerjs us': { urls: 'turn:us-0.turn.peerjs.com:3478', username: 'peerjs', credential: 'peerjsp' },
  'peerjs eu tcp': { urls: 'turn:eu-0.turn.peerjs.com:3478?transport=tcp', username: 'peerjs', credential: 'peerjsp' },
};
const b = await chromium.launch(process.env.PLAYWRIGHT ? { channel: 'chrome' } : {}), p = await b.newPage(); await p.goto('about:blank');
for (const [nome, ponte] of Object.entries(PONTI)) {
  const r = await p.evaluate(async (ponte) => {
    const c = ponte ? { iceServers: [ponte], iceTransportPolicy: 'relay' } : { iceServers: [{ urls: 'stun:stun.l.google.com:19302' }] }, a = new RTCPeerConnection(c), z = new RTCPeerConnection(c), t = performance.now(), visti = new Set(), guai = new Set();
    for (const [x, y] of [[a, z], [z, a]]) { x.onicecandidate = (e) => { if (e.candidate) { visti.add(e.candidate.type); y.addIceCandidate(e.candidate).catch(() => {}); } }; x.onicecandidateerror = (e) => guai.add(e.errorCode + ' ' + e.errorText); }
    const d = a.createDataChannel('x'), ok = new Promise((si) => { z.ondatachannel = (e) => { e.channel.onmessage = () => si(true); }; d.onopen = () => d.send('ciao'); setTimeout(() => si(false), 20000); });
    await a.setLocalDescription(await a.createOffer()); await z.setRemoteDescription(a.localDescription); await z.setLocalDescription(await z.createAnswer()); await a.setRemoteDescription(z.localDescription);
    const v = await ok; const r = { passa: v, ms: Math.round(performance.now() - t), candidati: [...visti], guai: [...guai] }; a.close(); z.close(); return r;
  }, ponte); console.log('PONTE', nome, JSON.stringify(r));
}
await b.close();
for (const [url, sub] of [['wss://broker.emqx.io:8084/mqtt', 'mqtt'], ['wss://broker.hivemq.com:8884/mqtt', 'mqtt'], ['wss://test.mosquitto.org:8081/mqtt', 'mqtt'], ['wss://0.peerjs.com/peerjs?key=peerjs&id=paesaggio-sonda-' + Math.floor(Math.random() * 1e9) + '&token=abc&version=1.5.5', undefined]]) {
  const t = Date.now(); const r = await new Promise((si) => { const w = new WebSocket(url, sub); w.onopen = () => { si('aperto'); w.close(); }; w.onerror = () => si('errore'); setTimeout(() => si('muto'), 15000); }); console.log('MESSAGGERO', url.split('?')[0], r, Date.now() - t, 'ms');
}
process.exit(0);
