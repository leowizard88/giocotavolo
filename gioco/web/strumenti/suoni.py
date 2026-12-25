"""Costruisce gli effetti sonori del gioco (gioco/web/suoni/*.mp3).

    python3 strumenti/suoni.py <cartella dei pacchetti> [nome ...]        servono numpy, scipy e ffmpeg

Materiale di pubblico dominio (CC0), elencato in suoni/FONTI.md: oggetti e strumenti registrati dal vero (tamburi,
cajon, frusta di legno, incudine, raganella, bicchieri suonati, campane, kalimba, arpa, ottoni, archi) più i fruscii
di carta e stoffa di un pacchetto di effetti. Di sintetico ci sono solo l'aria, il peso dei colpi e le scintille.
Ogni suono è un montaggio di più strati. Tutto ciò che ha una nota sta in re, così suoni sovrapposti non stonano;
tutto passa dalla stessa sala. I file sono già al volume giusto: `suoni.js` non deve aggiustarli.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np
from scipy import signal

SR = 44100
QUI = os.path.dirname(os.path.abspath(__file__))
USCITA = os.path.join(QUI, "..", "suoni")
PACCHI = sys.argv[1] if len(sys.argv) > 1 else "."
KIT = "_fastmotion_sfx/package/sounds/"
ORCHESTRA = "tiny-orchestra/package/samples/"
IDIO = "VCSL/Idiophones/Struck Idiophones/"
PELLI = "VCSL/Membranophones/Struck Membranophones/"
SPICCATO = "_minicut_music-samples-2/package/VSCO-2-CE/Strings/Cello Section/spic/"

NOTE = {"C": 0, "Cs": 1, "D": 2, "Ds": 3, "E": 4, "F": 5, "Fs": 6, "G": 7, "Gs": 8, "A": 9, "As": 10, "B": 11}


def m(nome):
    """'Fs4' diventa il numero della nota."""
    a, b = re.match(r"([A-G]s?)(\d)", nome).groups()
    return NOTE[a] + 12 * (int(b) + 1)


def db(x):
    return 10 ** (x / 20)


# ---- materiale ----
USATI = set()


def carica(percorso):
    USATI.add(percorso)
    return _apri(percorso)


@lru_cache(None)
def _apri(percorso):
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(PACCHI, percorso), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                           capture_output=True, check=True).stdout
    x = np.frombuffer(crudo, np.float32).astype(np.float64)
    x = x - x.mean()
    x = x / np.abs(x).max()
    via = np.argmax(np.abs(x) > 0.015)
    return x[max(0, via - 40):]


def intona(x, rapporto):
    """Suona x più veloce (e più acuto) di `rapporto`."""
    if abs(rapporto - 1) < 1e-4:
        return x.copy()
    n = max(8, int(round(len(x) / rapporto)))
    giri = len(x) // 8 + 64
    y = signal.resample(np.concatenate([x, np.zeros(giri)]), int(round((len(x) + giri) / rapporto)))
    return y[:n]


def sfuma(x, attacco=0.001, rilascio=0.02):
    x = x.copy()
    a, r = min(len(x), int(attacco * SR)), min(len(x), int(rilascio * SR))
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if r:
        x[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return x


def kit(nome, rapporto=1.0, durata=None, rilascio=0.02):
    x = intona(carica(KIT + nome + ".flac"), rapporto)
    if durata:
        x = x[: int(durata * SR)]
    return sfuma(x, 0.0008, rilascio)


@lru_cache(None)
def altezze(strumento):
    out = []
    for f in sorted(os.listdir(os.path.join(PACCHI, ORCHESTRA + strumento))):
        t = re.match(r"([A-G]s?\d)(-[fp])?\.mp3", f)
        if t:
            out.append((m(t[1]), t[2] or "", f))
    return out


CORREZIONE = {"harp": 0.10, "glockenspiel": -0.12}


def nota(strumento, quale, durata=1.0, attacco=0.002, rilascio=0.25, voce=""):
    """Una nota vera, presa dal campione più vicino."""
    alt = m(quale) if isinstance(quale, str) else quale
    scelte = [a for a in altezze(strumento) if a[1] == voce] or altezze(strumento)
    base, _, f = min(scelte, key=lambda a: abs(a[0] - alt))
    x = intona(carica(ORCHESTRA + strumento + "/" + f), 2 ** ((alt - base + CORREZIONE.get(strumento, 0)) / 12))
    return sfuma(x[: int((durata + rilascio) * SR)], attacco, rilascio)


def percussione(cartella, f, rapporto=1.0, durata=None, rilascio=0.1):
    x = intona(carica(cartella + f), rapporto)
    if durata:
        x = x[: int(durata * SR)]
    return sfuma(x, 0.0005, min(rilascio, len(x) / SR))


def vero(nome, rapporto=1.0, durata=None, rilascio=0.1, attacco=0.0005):
    """Un oggetto percosso della libreria VCSL, per esempio vero("Cajon/Cajon_hit3_f_rr1")."""
    for base in (IDIO, PELLI, "VCSL/Membranophones/Other Membranophones/", "VCSL/Idiophones/Friction Idiophones/"):
        if os.path.exists(os.path.join(PACCHI, base + nome + ".wav")):
            x = intona(carica(base + nome + ".wav"), rapporto)
            if durata:
                x = x[: int(durata * SR)]
            return sfuma(x, attacco, min(rilascio, len(x) / SR))
    raise FileNotFoundError(nome)


FAMIGLIE = {
    "chimes": (IDIO + "Hand Chimes/", r"sus_([A-G]#?)(\d)_"),
    "vibrafono": (IDIO + "Vibraphone/Soft Mallets/", r"_soft_([A-G]#?)(\d)_v2"),
    "archetto": (IDIO + "Vibraphone/Bowed/", r"_bowed_([A-G]#?)(\d)_"),
    "campane": (IDIO + "Tubular Bells 1/", r"chimes_([A-G]#?)(\d)_(?:pp?)_"),
    "campane-forti": (IDIO + "Tubular Bells 1/", r"chimes_([A-G]#?)(\d)_(?:f+)_"),
    "bicchieri": ("VCSL/Idiophones/Friction Idiophones/Wine Glasses/Sustains/Fast/", r"_([A-G]#?)(\d)_"),
    "kalimba": ("VCSL/Idiophones/Plucked Idiophones/Kalimba, Kenya/", r"_([A-G]#?)(\d)_k"),
    "balafon": (IDIO + "Balafon/Soft Mallet/", r"_softM_([A-G]#?)(\d)_vl3"),
}


@lru_cache(None)
def famiglia(nome):
    """Le altezze vere, misurate: nella libreria i nomi stanno un'ottava sotto e certi oggetti sono crescenti."""
    cartella, forma = FAMIGLIE[nome]
    out = []
    for f in sorted(os.listdir(os.path.join(PACCHI, cartella))):
        t = re.search(forma, f)
        if not t:
            continue
        attesa = m(t[1].replace("#", "s") + t[2]) + 12
        if nome.startswith("campane"):
            out.append((attesa, f))              # la nota di una campana è quella che si percepisce, non il parziale più forte
            continue
        x = carica(cartella + f)[4000:4000 + 65536]
        s, fr = np.abs(np.fft.rfft(x * np.hanning(len(x)), 1 << 18)), np.fft.rfftfreq(1 << 18, 1 / SR)
        zona = np.abs(12 * np.log2(np.maximum(fr, 1) / 440) + 69 - attesa) < 1.2
        out.append((12 * np.log2(fr[zona][np.argmax(s[zona])] / 440) + 69, f))
    return out


def suonato(nome, quale, durata=1.0, attacco=0.0008, rilascio=0.4):
    alt = m(quale)
    base, f = min(famiglia(nome), key=lambda a: abs(a[0] - alt))
    x = carica(FAMIGLIE[nome][0] + f)
    if nome == "bicchieri":                      # l'inizio è il dito che cerca il bordo: si entra quando canta
        x = x[int(2.0 * SR):]
    x = x[: int((durata + rilascio) * SR * 2 ** ((alt - base) / 12)) + 100]
    x = intona(x, 2 ** ((alt - base) / 12))[: int((durata + rilascio) * SR)]
    return sfuma(x / np.abs(x).max(), attacco, min(rilascio, len(x) / SR))


def timpano(quale="D2", durata=1.4, rilascio=0.6, forte=3):
    f = "Timpani 1/Hit/Timpani2_Hit_v%d_rr1_Sum" % forte
    x = vero(f)
    s, fr = np.abs(np.fft.rfft(x[2000:] * np.hanning(len(x) - 2000), 1 << 18)), np.fft.rfftfreq(1 << 18, 1 / SR)
    zona = (fr > 100) & (fr < 140)
    vera = fr[zona][np.argmax(s[zona])]
    return sfuma(intona(x, 440 * 2 ** ((m(quale) + (12 if m(quale) < m("G2") else 0) - 69) / 12) / vera)[: int((durata + rilascio) * SR)], 0.0005, rilascio)


# ---- sintesi ----
def rumore(caso, durata, pendenza=0.0):
    """Rumore: pendenza 0 bianco, -3 rosa, -6 bruno (dB per ottava)."""
    n = int(durata * SR)
    s = np.fft.rfft(caso.standard_normal(n))
    f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 20)
    x = np.fft.irfft(s * (f / 1000) ** (pendenza / 6.02), n)
    return x / np.abs(x).max()


def filtro(x, tipo, f, ordine=2):
    return signal.sosfilt(signal.butter(ordine, f, tipo, fs=SR, output="sos"), x)


def basso(x, f, o=2):
    return filtro(x, "low", f, o)


def alto(x, f, o=2):
    return filtro(x, "high", f, o)


def banda(x, a, b, o=2):
    return filtro(x, "band", [a, b], o)


def vento(caso, durata, da, a, larghezza=1.2, forma=(0.35, 1.5), pendenza=-3):
    """Aria che si muove: rumore con una banda che scivola da `da` a `a` Hz."""
    x = rumore(caso, durata, pendenza)
    f, t, s = signal.stft(x, SR, nperseg=1024, noverlap=768)
    q = np.clip(t / durata, 0, 1)
    centro = da * (a / da) ** q
    peso = np.exp(-0.5 * (np.log2(np.maximum(f, 20)[:, None] / centro[None, :]) / (larghezza / 2)) ** 2)
    _, y = signal.istft(s * peso, SR, nperseg=1024, noverlap=768)
    y = y[: len(x)]
    picco, chiude = forma
    k = np.linspace(0, 1, len(y))
    inv = np.where(k < picco, (k / picco) ** 1.6, (np.clip(1 - (k - picco) / (1 - picco), 0, 1)) ** chiude)
    y = y * inv
    return y / np.abs(y).max()


def corpo(da, a, durata, curva=4.0):
    """Il peso di un colpo: una sinusoide che cade di altezza."""
    t = np.arange(int(durata * SR)) / SR
    f = a + (da - a) * np.exp(-t * curva / durata * 2)
    return sfuma(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * curva / durata), 0.0012, 0.01)


def rovescia(x):
    return sfuma(x[::-1], 0.01, 0.004)


# ---- la sala ----
@lru_cache(None)
def sala(nome):
    caso = np.random.default_rng(7 if nome == "sala" else 11)
    t60 = {"sala": (2.0, 1.9, 1.6, 1.1, 0.6), "stanza": (0.6, 0.55, 0.45, 0.35, 0.22)}[nome]
    ritardo = 0.016 if nome == "sala" else 0.004
    n = int((max(t60) + 0.1) * SR)
    t = np.arange(n) / SR
    out = np.zeros((2, n + int(ritardo * SR)))
    bande = [(40, 200), (200, 700), (700, 2200), (2200, 6000), (6000, 13000)]
    livello = (0.7, 1.0, 0.9, 0.55, 0.25)
    for lato in range(2):
        coda = sum(v * banda(caso.standard_normal(n), a, b) * np.exp(-6.9 * t / k) for (a, b), k, v in zip(bande, t60, livello))
        coda *= 1 - np.exp(-t / 0.012)
        out[lato, int(ritardo * SR):] = coda
        for _ in range(9):
            i = int(caso.uniform(0.004, 0.055 if nome == "sala" else 0.018) * SR)
            out[lato, i] += caso.choice([-1, 1]) * caso.uniform(1.5, 4)
    return out / np.sqrt((out ** 2).sum(axis=1, keepdims=True))


class Pista:
    """Il montaggio: strati messi nel tempo, ognuno con volume (dB), posizione (-1 sinistra, 1 destra) e quanta sala."""

    def __init__(self, nome, durata):
        self.caso = np.random.default_rng(int(hashlib.md5(nome.encode()).hexdigest()[:8], 16))
        self.n = int(durata * SR)
        self.secco = np.zeros((2, self.n))
        self.bagnato = {"sala": np.zeros((2, self.n)), "stanza": np.zeros((2, self.n))}

    def metti(self, x, t=0.0, v=0.0, pan=0.0, sala=0.18, stanza=0.0):
        i = int(t * SR)
        x = x[: self.n - i] * db(v)
        a = (pan + 1) * np.pi / 4
        for lato, g in enumerate((np.cos(a) * 1.414, np.sin(a) * 1.414)):
            self.secco[lato, i:i + len(x)] += x * g
            for k, q in (("sala", sala), ("stanza", stanza)):
                if q:
                    self.bagnato[k][lato, i:i + len(x)] += x * (0.65 * g + 0.35) * q
        return self

    def chiudi(self):
        y = self.secco.copy()
        for k, b in self.bagnato.items():
            if np.abs(b).max() > 0:
                for lato in range(2):
                    y[lato] += signal.fftconvolve(b[lato], sala(k)[lato])[: self.n]
        return y


# ---- volume ----
def _k(x):
    """Pesatura K (ITU-R BS.1770), ricalcolata per 44,1 kHz."""
    f0, g, q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    k = np.tan(np.pi * f0 / SR)
    vh, vb = 10 ** (g / 20), (10 ** (g / 20)) ** 0.4996667741545416
    a0 = 1 + k / q + k * k
    x = signal.lfilter([(vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0], [1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0], x)
    f0, q = 38.13547087602444, 0.5003270373238773
    k = np.tan(np.pi * f0 / SR)
    a0 = 1 + k / q + k * k
    return signal.lfilter([1, -2, 1], [1, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0], x)


def lufs(x):
    """Il punto più forte su 400 ms (per i suoni più corti: come se il silenzio dopo ne facesse parte)."""
    y = np.stack([_k(c) for c in np.atleast_2d(x)])
    n = int(0.4 * SR)
    if y.shape[1] < n:
        y = np.pad(y, ((0, 0), (0, n - y.shape[1])))
    p = np.concatenate([[0], np.cumsum((y ** 2).sum(axis=0))])
    return -0.691 + 10 * np.log10(max(1e-12, (p[n:] - p[:-n]).max() / n))


def portatile(y):
    """Quanto forte si sente dalle casse di un portatile, che sotto i 200 Hz quasi tacciono."""
    return lufs(np.stack([alto(c, 200, 4) for c in y]))


def rifinisci(y, volume, picco=-1.5, calore=1.0):
    y = np.stack([alto(c, 32) for c in y])
    y /= np.abs(y).max()
    # armoniche dei bassi: così un colpo grave ha corpo anche dove la cassa non arriva
    for lato in range(2):
        g = basso(y[lato], 160, 4)
        y[lato] += banda(np.tanh(g * 5) + .5 * np.abs(np.tanh(g * 5)), 190, 950) * .3
    y /= np.abs(y).max()
    y = np.tanh(y * calore) / np.tanh(calore)
    y *= db(volume - lufs(y))
    # limitatore: abbassa solo i picchi che escono, guardando 3 ms avanti
    tetto = db(picco)
    g = np.minimum(1, tetto / np.maximum(np.abs(y).max(axis=0), 1e-9))
    w = int(0.003 * SR)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    y = y * uniform_filter1d(minimum_filter1d(g, 2 * w + 1), w)
    y = np.clip(y, -tetto, tetto)
    # coda: si ferma quando non si sente più
    forte = np.abs(y).max(axis=0)
    ultimi = np.nonzero(forte > max(db(-66), forte.max() * db(-58)))[0]
    fine = min(y.shape[1], ultimi[-1] + int(0.05 * SR))
    y = y[:, :fine]
    r = min(fine, int(0.06 * SR))
    y[:, -r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return y


# ---- le ricette ----
RICETTE = {}


def suono(volume, varianti=1, durata=2.0, picco=-1.5, calore=1.0):
    def registra(f):
        nome = f.__name__.strip("_").replace("_", "-")
        RICETTE[nome] = (f, volume, varianti, durata, picco, calore)
        return f
    return registra


def scegli(l, v):
    return l[v % len(l)]


# strati ricorrenti
def foglie(p, t, durata, v=-10, n=60, sala=0.2):
    """Fruscio di foglie: tanti granelli di carta e di semi, mai uguali."""
    c = p.caso
    grani = [carica(KIT + "foley/foley-paper-slide.flac"), carica(IDIO + "Shaker, Large/LShaker_Shake1U_rr1_Mid.wav"), carica(IDIO + "Cabasa/Cabasa1_Rub_v1_rr1_Mid.wav")]
    for _ in range(n):
        q = c.beta(1.6, 2.2)
        x = grani[c.integers(3)]
        i = int(c.uniform(0, max(1, len(x) - 3000)))
        g = intona(x[i:i + int(c.uniform(700, 2600))], c.uniform(.6, 1.5))
        g = basso(alto(g, 1100), 7500) * np.hanning(len(g))
        p.metti(g / (np.abs(g).max() + 1e-9), t + q * durata, v + c.uniform(-12, 0), c.uniform(-.7, .7), sala)


PEZZI = ["Cajon/Cajon_hit1_mp_rr1", "Cajon/Cajon_hit2_pp_rr1", "Cajon/Cajon_hit3_p_rr1", "Woodblock/wood_click_mp", "Slit Drum/LogDrumHi_MedM_v1_rr1_Sum", "Tom 1/TomH_rimS_v4_rr1_Mid",
         "Darbuka/Darbuka_3_hit_vl1_rr1", "Darbuka/Darbuka_5_hit_vl1_rr1", "Frame Drum/HDrumL_HitMuted_v2_rr1_Sum"]


def detriti(p, t, durata, v=-6, n=30, grave=1.0, sala=0.2):
    """Sassi e legni che rotolano e si fermano."""
    c = p.caso
    for _ in range(n):
        q = c.beta(0.9, 2.6)
        x = vero(PEZZI[c.integers(len(PEZZI))], grave * c.uniform(0.7, 1.9), .16, .1)
        p.metti(x, t + q * durata, v - 11 * q + c.uniform(-9, 0), c.uniform(-.6, .6), sala)


def braci(p, t, durata, v=-16, n=45):
    """Scoppiettio: scariche brevissime e irregolari."""
    c = p.caso
    for _ in range(n):
        x = banda(c.standard_normal(int(c.uniform(40, 260))), c.uniform(900, 2500), c.uniform(4000, 9000)) if c.random() < .8 else corpo(c.uniform(500, 1100), 200, .012)
        x = x * np.exp(-np.linspace(0, 5, len(x)))
        p.metti(x / (np.abs(x).max() + 1e-9), t + c.beta(1.1, 2.3) * durata, v + c.uniform(-14, 0), c.uniform(-.5, .5), .12)


CRISTALLI = ["Bell Tree/Individual/BellTree_Hit_%s_rr1_Mid" % n for n in ("A#5", "C5", "D5", "E5")]


def schegge(p, t, durata, v=-14, n=22):
    """Vetro e metallo fini che cadono."""
    c = p.caso
    for _ in range(n):
        q = c.beta(1, 2.4)
        p.metti(vero(CRISTALLI[c.integers(4)], c.uniform(.5, 1.1) * (1 - .2 * q), .16, .12), t + q * durata, v - 8 * q + c.uniform(-9, 0), c.uniform(-.7, .7), .3)


def arpeggio(p, strumento, note, t=0.0, passo=0.07, v=-8, durata=0.9, largo=0.4, cresce=0.0, sala=0.3):
    for i, n in enumerate(note):
        q = i / max(1, len(note) - 1)
        x = suonato(strumento, n, durata) if strumento in FAMIGLIE else nota(strumento, n, durata)
        p.metti(x, t + i * passo, v + cresce * q, largo * (2 * q - 1), sala)


def accordo(p, strumento, note, t=0.0, durata=0.8, v=-12, attacco=0.08, rilascio=0.5, largo=0.4, sala=0.35, voce=""):
    for i, n in enumerate(note):
        x = suonato(strumento, n, durata, attacco, rilascio) if strumento in FAMIGLIE else nota(strumento, n, durata, attacco, rilascio, voce)
        p.metti(x, t, v, largo * (2 * i / max(1, len(note) - 1) - 1) if len(note) > 1 else 0, sala)


# --- bustine: stagnola vera, vicina, poi lo scoppio di luce ---
@suono(-27, 1, 1.4)
def compra(p, v):
    p.metti(kit("money/money-coins-pour", 1.12, .8, .3), 0, -4, -.15, .1, .1)
    p.metti(kit("foley/foley-plastic-slide", .9), .42, -5, .15, .06, .14)
    arpeggio(p, "harp", ["D5", "A5"], .3, .09, -12, .8, .2)


@suono(-28, 3, 0.7)
def stagnola(p, v):
    r = scegli([1, .86, 1.15], v)
    p.metti(kit("foley/foley-plastic-touch", r), 0, -2, -.1, .03, .12)
    p.metti(kit("foley/foley-plastic-slide", r * 1.1, .3, .12), .03, -5, .1, .04, .12)


@suono(-26, 6, 0.32)
def strappo(p, v):
    c = p.caso
    for nome, lungo, forte in (("everyday-props/props-tape", .16, -2), ("foley/foley-plastic-slide", .14, -5), ("foley/foley-paper-slide", .1, -9)):
        x = kit(nome)
        i = int(c.uniform(.06, .5) * max(1, len(x) - lungo * SR))
        g = intona(x[i:i + int(lungo * SR)], c.uniform(1.0, 1.45))
        g = sfuma(alto(g, 700), .002, .05)
        p.metti(g / (np.abs(g).max() + 1e-9) * .5, c.uniform(0, .02), forte, c.uniform(-.2, .2), .03, .1)


@suono(-22, 1, 2.6)
def bustina_aperta(p, v):
    p.metti(alto(kit("everyday-props/props-tape", 1.3, .3, .1), 600), 0, -3, .1, .06, .12)
    p.metti(kit("foley/foley-plastic-slide", 1.25), .1, -3, .2, .08, .12)
    p.metti(vento(p.caso, 1.1, 300, 3200, 1.4, (.4, 1.6)), .12, -9, 0, .3)
    p.metti(kit("booms-and-bass/boom-hit-soft"), .2, -10, 0, .2)
    p.metti(timpano("D2", 1.2, .7, 3), .2, -10, 0, .35)
    accordo(p, "violins", ["D5", "A5"], .22, 1.3, -18, .2, .9, .5, .5)
    arpeggio(p, "harp", ["D4", "A4", "D5", "Fs5", "A5", "D6"], .24, .05, -8, 1.3, .6)
    p.metti(kit("shimmers/shimmer-medium-soft"), .25, -16, 0, .4)


@suono(-28, 3, 0.7)
def gira(p, v):
    r = scegli([1, 1.09, .93], v)
    p.metti(kit("appear-and-vanish/appear-flip-quick", r), 0, -7, -.1, .05, .1)
    p.metti(kit("foley/foley-card-touch", .9 * r), .16, -1, .08, .04, .14)
    p.metti(vero("Cajon/Cajon_hit1_mp_rr2", 1.7 * r, .08, .05), .16, -9, .08, .03, .14)


@suono(-24, 1, 2.6)
def gira_rara(p, v):
    p.metti(kit("foley/foley-card-touch", .85), .16, -3, 0, .06, .14)
    arpeggio(p, "harp", ["D4", "Fs4", "A4", "D5", "Fs5"], .14, .055, -5, 1.4, .6)
    p.metti(nota("glockenspiel", "A5", 1.2), .44, -11, .1, .45)
    accordo(p, "violins", ["Fs4", "A4", "D5"], .16, 1.2, -17, .15, .9, .5, .5)


@suono(-19, 1, 4.6)
def gira_leggendaria(p, v):
    p.metti(vento(p.caso, .9, 200, 2600, 1.3, (1.8, .4)), 0, -8, 0, .3)
    rullo = vero("Suspended Cymbal 1/susCymb1_cresc_1.5s", 1, 1.0, .05)
    p.metti(rullo * np.linspace(.2, 1, len(rullo)), 0, -11, 0, .3)
    t = .92
    p.metti(vero("Bass Drum 1/BDrumNew_hit_v7_rr1_Sum", 1, 1.4, .8), t, -4, 0, .35)
    p.metti(timpano("D2", 1.8, 1.0, 4), t, -4, 0, .35)
    for i, n in enumerate(["D3", "A3", "D4", "Fs4"]):
        p.metti(nota("horn", n, 1.7, .02, .7), t, -8, (-.4, .4, -.2, .2)[i], .5)
    p.metti(nota("trombone", "D3", 1.6, .015, .6), t, -9, 0, .4)
    p.metti(nota("trumpet", "A4", 1.4, .02, .5), t + .02, -11, .2, .5)
    accordo(p, "violins", ["D5", "Fs5", "A5"], t, 2.0, -11, .05, 1.3, .5, .55, "-f")
    p.metti(suonato("campane-forti", "D4", 3.0, .0008, 1.6), t, -8, 0, .5)
    arpeggio(p, "harp", ["D4", "A4", "D5", "Fs5", "A5", "D6", "Fs6", "A6"], t + .1, .06, -8, 1.5, .7)
    p.metti(kit("shimmers/shimmer-long-sparkle"), t + .15, -14, 0, .45)


# --- tavolo e carte: vicini, asciutti, fisici ---
@suono(-31, 3, 0.5)
def tocco(p, v):
    r = scegli([1, 1.1, .92], v)
    p.metti(vero("Cajon/Cajon_hit1_mp_rr%d" % (v % 2 + 1), 1.75 * r, .09, .06), 0, 0, 0, 0, .12)
    p.metti(basso(vero("Woodblock/wood_click_pp_rr%d" % (v % 3 + 1), .62 * r, .1, .07), 2200), 0, -5, 0, 0, .14)


@suono(-41, 4, 0.3)
def sfiora(p, v):
    p.metti(basso(kit("foley/foley-paper-touch", scegli([1.25, 1.4, 1.12, 1.32], v), .085, .05), 5200), 0, 0, 0, 0, .06)
    p.metti(basso(vero("Cajon/Cajon_hit1_mp_rr1", scegli([2.3, 2.5, 2.1, 2.4], v), .05, .04), 3000), .004, -8, 0, 0, .06)


@suono(-27, 5, 0.8)
def pesca(p, v):
    r = scegli([1, 1.12, .9, 1.06, .95], v)
    p.metti(kit("foley/foley-card-slide", r), 0, 0, -.12, .02, .1)
    p.metti(alto(kit("foley/foley-paper-slide", r * 1.45, .22, .1), 900), .01, -9, .1, .03, .1)
    p.metti(kit("foley/foley-card-touch", r * .95), .19 / r, -3, .12, .02, .14)
    p.metti(vero("Cajon/Cajon_hit1_mp_rr2", 1.9 * r, .07, .05), .19 / r, -11, .12, .02, .14)
    p.metti(vento(p.caso, .26, 700, 2400, 1.6), .02, -20, 0, .05, 0)


@suono(-30, 3, 0.6)
def prendi(p, v):
    r = scegli([1, 1.1, .92], v)
    p.metti(kit("foley/foley-card-touch", r), 0, 0, 0, .02, .12)
    p.metti(vento(p.caso, .2, 500, 1500, 1.8, (.3, 2)), .01, -9, 0, .05, 0)


@suono(-25, 3, 0.9)
def posa(p, v):
    """Una carta sul legno: il palmo, la carta, il tavolo che risponde."""
    r = scegli([1, 1.09, .93], v)
    p.metti(vero("Cajon/Cajon_hit2_mp_rr%d" % (v % 2 + 1), 1.15 * r, .2, .12), 0, -2, 0, .05, .14)
    p.metti(kit("foley/foley-card-touch", r * .72), 0, -1, 0, .04, .16)
    p.metti(basso(vero("Claps/SoloClap_vl1", .7 * r, .12, .08), 3500), .002, -12, 0, .04, .14)
    p.metti(alto(kit("foley/foley-paper-touch", r * 1.1, .14, .1), 1200), .012, -15, 0, .02, .1)


@suono(-25, 3, 1.4)
def gioca(p, v):
    r = scegli([1, .93, 1.08], v)
    p.metti(kit("foley/foley-card-slide", .86 * r), 0, -2, -.2, .05, .08)
    p.metti(vento(p.caso, .42, 420, 1900, 1.7, (.45, 1.6)), 0, -2, .15, .16, 0)
    p.metti(basso(vero("Shaker, Large/LShaker_Shake1U_rr%d_Mid" % (4 if v % 2 else 1), .8 * r, .35, .15), 6000), .02, -13, .1, .16)


@suono(-26, 1, 2.2)
def mescola(p, v):
    c = p.caso
    for i in range(30):
        q = i / 29
        p.metti(kit("foley/foley-card-touch", c.uniform(1.05, 1.5)), .62 * (1 - (1 - q) ** 1.5), -9 + 5 * q + c.uniform(-3, 0), c.uniform(-.35, .35), .03, .1)
    for i in range(26):
        q = i / 25
        p.metti(kit("foley/foley-card-touch", c.uniform(.85, 1.15)), .74 + .34 * q ** 1.3, -8 - 5 * q + c.uniform(-3, 0), c.uniform(-.25, .25), .03, .1)
    p.metti(kit("foley/foley-paper-slide", 1.25, .3, .15), .72, -11, 0, .04, .1)
    for t, r, g in ((1.22, 1.3, -5), (1.36, 1.2, 0)):                  # il mazzo battuto due volte sul tavolo
        p.metti(vero("Cajon/Cajon_hit2_mp_rr1", r, .18, .12), t, -3 + g, 0, .06, .16)
        p.metti(kit("foley/foley-card-touch", .7), t, -2 + g, 0, .05, .16)


@suono(-28, 2, 1.3)
def scarta(p, v):
    r = scegli([1, .9], v)
    p.metti(kit("foley/foley-card-slide", .78 * r), 0, 0, .1, .05, .1)
    p.metti(vero("Cajon/Cajon_hit2_pp_rr%d" % (v + 1), 1.3 * r, .16, .1), .26, -6, .2, .06, .14)
    p.metti(vento(p.caso, .4, 1500, 420, 1.6, (.25, 1.5)), .04, -12, 0, .12, 0)


@suono(-26, 2, 1.9)
def macina(p, v):
    p.metti(basso(vero("Guiro/Guiro_Slow_rr2_Mid" if v else "Guiro/Guiro_Med_rr1_Mid", .7, .75, .2), 3500), 0, -6, -.2, .14, .1)
    for i in range(6):
        p.metti(kit("foley/foley-card-slide", 1.28 - .06 * i + .05 * v), i * .1, -3 - i * .6, -.3 + .12 * i, .05, .1)
    p.metti(vero("Cajon/Cajon_hit3_mp_rr1", .95, .25, .15), .72, -1, .2, .12, .14)
    p.metti(vero("Cajon/Cajon_hit1_mp_rr1", .9, .2, .12), .72, -6, .2, .12, .14)


@suono(-28, 1, 1.1)
def negato(p, v):
    for t, r, g in ((0, 1, -2), (.13, .89, 0)):
        p.metti(vero("Slit Drum/LogDrumHi_MedM_v2_rr1_Sum", 1.55 * r, .13, .1), t, g, 0, .08, .12)
        p.metti(basso(vero("Woodblock/wood_click_mp", .5 * r, .12, .08), 1600), t, -5 + g, 0, .06, .12)


# --- i turni ---
@suono(-23, 1, 3.6)
def turno_mio(p, v):
    p.metti(suonato("campane", "D4", 1.6, .0008, 1.0), 0, -9, 0, .4)
    p.metti(vero("Tom 2/Mallet/TomL_HitM_v2_rr2_Mid", 1, .6, .4), 0, -9, 0, .3)
    arpeggio(p, "harp", ["D4", "A4", "D5", "Fs5"], .03, .075, -4, 1.1, .45, -2)
    p.metti(suonato("chimes", "A5", 1.2), .255, -11, .2, .4)
    accordo(p, "horn", ["D3", "A3"], .02, .75, -15, .14, .7, .3, .5)


@suono(-26, 1, 2.6)
def turno_suo(p, v):
    p.metti(vero("Tom 2/Mallet/TomL_HitM_v3_rr1_Mid", 1.15, .6, .3), 0, -8, 0, .3)
    p.metti(vero("Snare Drum, Rope Tension/Low/RopeSnare_low_ns_Main_vl2_rr1", 1.2, .5, .3), .2, -10, 0, .3)
    p.metti(nota("celliPizz", "D3", .8, .001, .4), 0, -2, -.15, .35)
    p.metti(nota("celliPizz", "A2", .7, .001, .4), .2, -3, .15, .35)
    p.metti(basso(nota("bassoon", "D3", .35, .06, .4), 1500), .2, -15, 0, .4)


# --- i Terreni: la terra che si apre, poi la voce del suo elemento. La botta cade a 0,47 secondi, con la scossa del tavolo ---
def apertura(p, peso=0.0):
    p.metti(basso(vero("Ocean Drum/OceanDrum_Sus_1_Mid", .35, .9, .4, .25), 900), 0, -12, 0, .25)
    p.metti(vento(p.caso, .75, 160, 900, 1.8, (.62, 1.2), -4), 0, -9, 0, .25)
    detriti(p, .05, .6, -15, 22, .8)
    p.metti(vero("Bass Drum 1/BDrumNew_hit_v5_rr1_Sum", 1.25, .8, .4), .47, -8 + peso, 0, .25)
    p.metti(vero("Tom 2/Mallet/TomL_HitM_v4_rr1_Mid", .95, .6, .3), .47, -5 + peso, 0, .28)
    p.metti(vero("Cajon/Cajon_hit3_f_rr1", .8, .25, .15), .47, -8 + peso, 0, .2)
    detriti(p, .5, .6, -11, 18, .8)


@suono(-21, 1, 3.8)
def terreno_generico(p, v):
    apertura(p)
    arpeggio(p, "harp", ["D3", "A3", "E4", "A4"], .5, .08, -5, 1.3, .4)
    p.metti(suonato("chimes", "D5", 1.6), .82, -13, .2, .4)
    accordo(p, "horn", ["D3", "A3"], .5, .7, -14, .12, .8)
    foglie(p, .45, .9, -20, 30)


@suono(-20, 1, 4.0)
def terreno_sangue(p, v):
    apertura(p, 1)
    for t, g in ((.5, 0), (.76, -4), (1.4, -5), (1.66, -9)):           # un cuore sotto la terra
        p.metti(vero("Frame Drum/HDrumL_Hit_v3_rr%d_Sum" % (1 if g > -5 else 2), .9, .6, .35), t, -3 + g, 0, .28)
    accordo(p, "celli", ["D2", "A2", "F3"], .48, 1.0, -8, .16, .9, .3, .4)
    p.metti(basso(vero("Gong 1/gong_mf", .82, 1.6, 1.2), 1200), .47, -15, .1, .4)
    p.metti(basso(nota("trombone", "D2", .7, .1, .8), 1100), .5, -13, 0, .4)


@suono(-21, 1, 4.4)
def terreno_mente(p, v):
    apertura(p, -4)
    p.metti(rovescia(vero("Suspended Cymbal 1/susCymb1_hit_mp1", 1, .5, .3)), 0, -20, 0, .3)
    for i, (n, t) in enumerate((("D5", .5), ("A5", .64), ("E5", .8))):
        p.metti(suonato("vibrafono", n, 1.3), t, -8 - i, (-.5, .35, -.2)[i], .5)
    accordo(p, "bicchieri", ["D5", "A5"], .4, 1.5, -12, .35, 1.2, .5, .5)
    p.metti(suonato("archetto", "E6", 1.0, .25, 1.0), .7, -20, .5, .6)
    p.metti(basso(nota("violas", "D4", 1.1, .35, 1.0), 2500), .45, -18, -.2, .6)


@suono(-20, 1, 4.4)
def terreno_luce(p, v):
    apertura(p, -3)
    arpeggio(p, "harp", ["D4", "Fs4", "A4", "D5", "Fs5", "A5", "D6"], .4, .052, -7, 1.3, .6, 1)
    p.metti(suonato("campane-forti", "D4", 2.2, .0008, 1.4), .47, -10, 0, .45)
    accordo(p, "horn", ["D4", "Fs4", "A4"], .5, .9, -12, .16, .9, .4, .5)
    p.metti(suonato("chimes", "D6", 1.5), .72, -15, .35, .5)
    p.metti(basso(vero("Mark Trees/Legacy/windchimes_fastAsc1", .8, 1.4, .8, .1), 9000), .3, -23, -.2, .5)


@suono(-20, 1, 3.4)
def terreno_meccanico(p, v):
    apertura(p)
    p.metti(basso(vero("Ratchet/Ratchet1_Crank_rr1_Mid", .55, .5, .1), 7000), .04, -9, -.3, .18, .1)
    p.metti(basso(vero("Anvil/Anvil_Hit2_v3_rr1_Mid", .5, .7, .4), 6500), .47, -8, .15, .35)
    for i, (t, r) in enumerate(((.66, 1), (.8, .84), (.94, 1), (1.12, .67))):
        p.metti(vero("Brake Drum/BrakeDrum1_Hammer_v1_rr1_Mid", .56 * r, .35, .2), t, -10 - i, (-.4, .4, -.2, .3)[i], .28)
    accordo(p, "tuba", ["D2"], .5, .28, -9, .02, .25)
    accordo(p, "trombone", ["A2", "D3"], .5, .28, -13, .02, .25)
    p.metti(alto(vento(p.caso, .8, 5200, 3000, 1.6, (.08, 2.2), 0), 2000), .62, -22, .35, .3)       # vapore


@suono(-20, 1, 3.6)
def terreno_botanico(p, v):
    apertura(p, -2)
    foglie(p, .15, 1.3, -10, 110)
    arpeggio(p, "kalimba", ["D4", "Fs4", "A4", "B4", "D5"], .5, .09, -5, .9, .5)
    arpeggio(p, "balafon", ["D4", "A4"], .5, .18, -8, .5, .3)
    p.metti(nota("flute", "A5", .28, .05, .45), .95, -17, .35, .5)
    p.metti(nota("celliPizz", "D3", .8), .5, -8, -.2, .3)


# --- chi entra: il peso del corpo che tocca terra, e subito dopo la voce dell'elemento (due file insieme) ---
@suono(-24, 3, 1.3)
def entra_piccola(p, v):
    r = scegli([1, 1.12, .92], v)
    for t, k, q in ((0, 1.0, -.1), (.11, .86, .1)):                    # due zampette
        p.metti(vero("Darbuka/Darbuka_5_hit_vl2_rr%d" % (v % 2 + 1), 1.25 * r * k, .25, .15), t, -3, q, .12, .08)
        p.metti(vero("Cajon/Cajon_hit2_mp_rr2", 1.35 * r * k, .16, .1), t, -5, q, .1, .1)
    p.metti(kit("foley/foley-fabric-touch", 1.2 * r), 0, -14, 0, .08)


@suono(-22, 3, 1.6)
def entra_media(p, v):
    r = scegli([1, 1.08, .93], v)
    p.metti(vero("Tom 1/Mallet/TomH_HitM_v4_rr%d_Mid" % (v % 2 + 1), .95 * r, .45, .25), 0, -4, 0, .18)
    p.metti(vero("Cajon/Cajon_hit3_mp_rr%d" % (v % 2 + 1), 1.0 * r, .25, .15), 0, -4, 0, .14, .1)
    p.metti(vero("Cajon/Cajon_hit1_f_rr1", .75 * r, .16, .1), 0, -8, 0, .14, .1)
    detriti(p, .04, .4, -13, 12, 1.0)


@suono(-19, 2, 2.4)
def entra_grande(p, v):
    r = scegli([1, .92], v)
    p.metti(vero("Bass Drum 1/BDrumNew_hit_v7_rr%d_Sum" % (v + 1), 1.2 * r, 1.0, .5), 0, -5, 0, .26)
    p.metti(vero("Tom 2/Mallet/TomL_HitM_v4_rr%d_Mid" % (v + 1), .85 * r, .6, .3), 0, -2, 0, .24)
    p.metti(vero("Cajon/Cajon_hit3_f_rr%d" % (v + 1), .7 * r, .3, .2), 0, -4, 0, .2, .08)
    p.metti(vero("Claps/Clap_rr2", .4 * r, .3, .2), 0, -10, 0, .25, .08)
    detriti(p, .03, .8, -6, 34, .8)
    p.metti(vero("Tom 2/Mallet/TomL_HitM_v3_rr2_Mid", .8 * r, .5, .3), .33, -12, 0, .24)


@suono(-25, 2, 2.2)
def voce_generico(p, v):
    p.metti(nota("celliPizz", scegli(["D3", "E3"], v), .7), 0, -1, -.15, .35)
    p.metti(nota("celliPizz", "A3", .6), .07, -2, .15, .35)
    p.metti(suonato("vibrafono", scegli(["D4", "E4"], v), .6), .0, -12, 0, .35)


@suono(-23, 2, 2.2)
def voce_sangue(p, v):
    p.metti(percussione(SPICCATO, "spic_D2_v2_RR%d.wav" % (v + 1), 1, .5, .3), 0, -1, -.1, .4)
    p.metti(percussione(SPICCATO, "spic_A2_v2_RR1.wav" if v else "spic_F2_v2_RR1.wav", 1, .5, .3), .1, -3, .1, .4)
    p.metti(vero("Frame Drum/HDrumL_Hit_v2_rr2_Sum", .95, .5, .35), .1, -7, 0, .3)
    p.metti(basso(nota("bassoon", "D3", .22, .03, .4), 1600), .1, -14, 0, .4)


@suono(-26, 2, 2.8)
def voce_mente(p, v):
    a, b = scegli([("A5", "E5"), ("D5", "A5")], v)
    p.metti(suonato("vibrafono", a, .9, .0008, .7), 0, -2, -.35, .5)
    p.metti(suonato("vibrafono", b, .9, .0008, .7), .1, -4, .4, .5)
    p.metti(suonato("bicchieri", a, .5, .12, .8), 0, -14, 0, .6)


@suono(-25, 2, 2.6)
def voce_luce(p, v):
    arpeggio(p, "harp", scegli([["A4", "D5", "Fs5"], ["D5", "A4", "D5"]], v), 0, .06, -2, .8, .35)
    p.metti(suonato("chimes", scegli(["D6", "A5"], v), .9), .12, -8, .2, .45)
    p.metti(nota("horn", "D4", .3, .08, .5), 0, -16, 0, .5)


@suono(-25, 2, 1.8)
def voce_meccanico(p, v):
    p.metti(basso(vero("Brake Drum/BrakeDrum1_Hammer_v2_rr1_Mid", scegli([.56, .5], v), .4, .25), 5500), 0, -3, .1, .3)
    p.metti(basso(vero("Ratchet/Ratchet2_Crank_v1_rr%d_Mid" % (v + 1), .6, .28, .08), 6500), .07, -8, -.2, .14, .1)
    p.metti(basso(vero("Anvil/Anvil_Hit3_v2_rr1_Mid", .62, .3, .2), 6000), .3, -9, .25, .3)
    p.metti(nota("trombone", "D3", .1, .01, .2), 0, -14, 0, .35)


@suono(-25, 2, 2.2)
def voce_botanico(p, v):
    for i, n in enumerate(scegli([("D4", "A4"), ("Fs4", "B4")], v)):
        p.metti(suonato("kalimba", n, .8), .085 * i, -1 - i, (-.25, .25)[i], .32)
        p.metti(suonato("balafon", n, .4), .085 * i, -6 - i, (-.25, .25)[i], .32)
    foglie(p, 0, .5, -13, 34)


@suono(-20, 2, 2.4)
def struttura(p, v):
    """Si posa di peso, poi le ultime assi vanno a posto e il chiavistello scatta."""
    r = scegli([1, .92], v)
    p.metti(vero("Tom 2/Stick/TomL_HitS_v4_rr%d_Mid" % (v + 1), .85 * r, .6, .3), 0, -3, 0, .24)
    p.metti(vero("Cajon/Cajon_hit3_f_rr2", .72 * r, .3, .2), 0, -3, 0, .2, .1)
    p.metti(vero("Slit Drum/LogDrumLo_MedM_v3_rr1_Sum", .8 * r, .5, .3), 0, -5, 0, .22)
    p.metti(vero("Slapstick/slapstick_quiet_rr1", .5 * r, .2, .1), 0, -9, 0, .2, .1)
    detriti(p, .03, .5, -12, 16, .85)
    for i, t in enumerate((.24, .37, .48)):
        p.metti(vero("Woodblock/wood_click_f_rr%d" % (i % 2 + 1), (.5, .58, .46)[i] * r, .2, .12), t, -9, (-.35, .3, -.1)[i], .2, .1)
        p.metti(vero("Cajon/Cajon_hit1_f_rr2", (1, 1.12, .92)[i] * r, .14, .1), t, -11, (-.35, .3, -.1)[i], .14, .1)
    p.metti(basso(vero("Anvil/Anvil_Hit3_v3_rr1_Mid", .55 * r, .35, .2), 5000), .62, -13, .15, .28)


# --- le magie: il gesto, poi l'elemento ---
def lancio(p, da=380, a=2600, v=-6):
    p.metti(vento(p.caso, .5, da, a, 1.6, (.5, 1.4)), 0, v, -.25, .3)
    p.metti(kit("whooshes/whoosh-medium-medium", .85), 0, v - 5, .2, .25)


@suono(-21, 1, 3.0)
def magia_generico(p, v):
    lancio(p)
    arpeggio(p, "harp", ["D4", "E4", "A4", "D5", "E5"], .1, .045, -4, 1.0, .5, 1)
    p.metti(suonato("chimes", "A5", 1.2), .3, -9, .2, .45)
    p.metti(vero("Tom 1/Mallet/TomH_HitM_v3_rr1_Mid", .9, .4, .3), .28, -9, 0, .25)


@suono(-20, 1, 3.2)
def magia_sangue(p, v):
    lancio(p, 900, 220, -6)
    p.metti(rovescia(vero("Suspended Cymbal 1/susCymb1_hit_f1", .8, .32, .2)), 0, -15, 0, .3)
    p.metti(vero("Frame Drum/HDrumL_Hit_v3_rr2_Sum", .85, .8, .4), .28, -2, 0, .3)
    p.metti(vero("Tom 2/Mallet/TomL_HitM_v4_rr2_Mid", .85, .6, .3), .28, -5, 0, .28)
    accordo(p, "trombone", ["D2", "A2", "F3"], .28, .35, -9, .02, .6, .3, .4)
    p.metti(percussione(SPICCATO, "spic_D2_v2_RR1.wav", 1, .5, .3), .28, -6, -.2, .4)
    p.metti(basso(vero("Gong 1/gong_mf", .82, 1.2, 1.0), 1500), .28, -16, .1, .4)
    p.metti(vero("Frame Drum/HDrumL_HitMuted_v2_rr1_Sum", .85, .4, .3), .6, -9, 0, .28)


@suono(-22, 1, 4.0)
def magia_mente(p, v):
    p.metti(rovescia(vero("Suspended Cymbal 1/susCymb1_hit_mp1", 1.1, .34, .2)), 0, -14, 0, .35)
    p.metti(vento(p.caso, .45, 500, 3000, 1.3, (.7, 1.5)), 0, -12, 0, .35)
    for i, n in enumerate(("A5", "E5", "D5", "A4", "E4")):
        p.metti(suonato("vibrafono", n, 1.0, .0008, .8), .32 + .075 * i, -6 + .6 * i, (-.6, .6, -.3, .3, 0)[i], .5)
    accordo(p, "bicchieri", ["E5", "A5"], .3, 1.1, -10, .2, 1.0, .5, .55)
    p.metti(basso(vero("Flexatone/flexatone_long2", .5, .9, .7, .15), 5000), .45, -24, .3, .6)


@suono(-20, 1, 3.8)
def magia_luce(p, v):
    lancio(p, 600, 4200, -9)
    arpeggio(p, "harp", ["A4", "D5", "Fs5", "A5", "D6", "Fs6"], .12, .042, -6, 1.0, .6, 1)
    p.metti(suonato("campane-forti", "D5", 1.8, .0008, 1.2), .34, -9, 0, .45)
    arpeggio(p, "chimes", ["Fs5", "A5", "D6"], .34, .03, -13, 1.4, .5)
    accordo(p, "violins", ["D5", "A5"], .3, .45, -14, .05, .7, .5, .5, "-f")
    accordo(p, "horn", ["D4", "Fs4", "A4"], .3, .5, -12, .05, .7, .4, .5)


@suono(-20, 1, 2.6)
def magia_meccanico(p, v):
    p.metti(basso(vero("Ratchet/Ratchet1_Crank_rr3_Mid", .7, .34, .05), 7000), 0, -8, -.3, .14, .1)
    p.metti(vento(p.caso, .3, 500, 1800, 1.5, (.7, 1.5)), .08, -11, .2, .2)
    p.metti(basso(vero("Anvil/Anvil_Hit2_v3_rr1_Mid", .56, .8, .5), 6500), .34, -5, .1, .35)
    p.metti(vero("Brake Drum/BrakeDrum1_Hammer_v3_rr1_Mid", .5, .5, .3), .34, -6, -.1, .3)
    p.metti(vero("Tom 1/Stick/TomH_HitS_v4_rr1_Mid", .85, .4, .25), .34, -4, 0, .22)
    accordo(p, "trombone", ["D3", "A3"], .345, .16, -10, .01, .3, .3, .35)
    p.metti(nota("trumpet", "D4", .14, .01, .3), .345, -14, .1, .35)
    p.metti(vero("Brake Drum/BrakeDrum1_Hammer_v1_rr1_Mid", .84, .3, .2), .58, -15, .35, .3)


@suono(-21, 1, 3.0)
def magia_botanico(p, v):
    foglie(p, 0, .9, -8, 110, .25)
    p.metti(vento(p.caso, .55, 300, 1700, 1.8, (.5, 1.4)), 0, -11, 0, .25)
    arpeggio(p, "kalimba", ["A3", "D4", "Fs4", "A4", "D5"], .16, .06, -4, .9, .5, 1)
    arpeggio(p, "balafon", ["D4", "A4", "D5"], .16, .12, -9, .4, .3)
    p.metti(nota("flute", "D5", .08, .02, .12), .38, -13, .2, .5)
    p.metti(nota("flute", "A5", .3, .03, .5), .46, -12, .25, .55)
    p.metti(nota("celliPizz", "D3", .7), .4, -7, -.15, .35)


@suono(-21, 3, 1.8)
def magia_colpo(p, v):
    r = scegli([1, 1.1, .9], v)
    p.metti(vero("Tom 1/Mallet/TomH_HitM_v4_rr%d_Mid" % (v % 2 + 1), 1.1 * r, .4, .25), 0, -3, 0, .24)
    p.metti(vero("Cajon/Cajon_hit1_fff_rr%d" % (v % 2 + 1), .85 * r, .2, .12), 0, -5, 0, .22)
    p.metti(vento(p.caso, .45, 3200, 500, 1.8, (.04, 2.4), -2), 0, -9, 0, .35)
    p.metti(suonato("chimes", scegli(["A5", "D6", "E5"], v), .5), .004, -13, .2, .4)


# --- trappole e risposte ---
@suono(-27, 2, 1.4)
def trappola_posa(p, v):
    r = scegli([1, .92], v)
    p.metti(kit("foley/foley-card-slide", .9 * r, .3, .1), 0, -6, 0, .05, .1)
    p.metti(basso(vero("Ratchet/Ratchet2_Crank_v1_rr%d_Mid" % (v + 1), .65 * r, .14, .05), 6000), .2, -8, .1, .1, .14)
    p.metti(vero("Woodblock/wood_click_mp", .6 * r, .15, .1), .34, -1, .1, .08, .15)
    p.metti(vero("Cajon/Cajon_hit2_mp_rr1", 1.1 * r, .15, .1), .34, -6, .1, .08, .15)


@suono(-18, 1, 3.0, calore=1.4)
def trappola_scatta(p, v):
    """La tagliola: molla, legno che batte, denti che tremano."""
    p.metti(basso(vero("Ratchet/Ratchet1_Crank_rr1_Mid", .9, .12, .03), 8000), 0, -9, -.2, .14, .1)
    p.metti(basso(vero("Slapstick/slapstick_rr2", .75, .25, .12), 7000), .11, 0, 0, .3)
    p.metti(vero("Tom 1/Stick/TomH_HitS_v4_rr2_Mid", 1, .45, .3), .11, -4, 0, .26)
    p.metti(basso(vero("Vibraslap/Legacy/vibraslap_rr1", .7, 1.0, .7), 5500), .12, -11, .25, .35)
    for f, t, q, g in (("spic_D2_v2_RR1.wav", .11, -.3, 0), ("spic_A2_v2_RR2.wav", .11, .3, 0), ("spic_D2_v2_RR2.wav", .27, -.2, -4), ("spic_G1_v2_RR1.wav", .11, 0, -3)):
        p.metti(percussione(SPICCATO, f, 2 ** (1 / 12) if "G1" in f else 1, .6, .35), t, -3 + g, q, .4)      # il sol diesis: la nota che non ci si aspetta


@suono(-22, 1, 2.4)
def risposta(p, v):
    p.metti(kit("whooshes/whoosh-fast-medium", .9), 0, -8, -.2, .2)
    for i, n in enumerate(("D5", "A5", "E5")):
        p.metti(nota("violinsPizz", n, .4), .08 + .07 * i, -2, (-.3, .3, 0)[i], .4)
    p.metti(suonato("vibrafono", "E5", .6), .22, -10, .1, .4)
    p.metti(nota("celliPizz", "A2", .5), .22, -4, 0, .35)
    p.metti(vero("Darbuka/Darbuka_1_hit_vl1_rr1", 1.05, .35, .25), .22, -8, 0, .25)


# --- il combattimento ---
@suono(-24, 3, 1.6)
def attacco(p, v):
    """Dichiarare un attacco: il ferro che striscia e il tamburo di guerra."""
    r = scegli([1, 1.09, .93], v)
    p.metti(basso(alto(vero("Suspended Cymbal 1/susCymb1_scrape_1", .9 * r, .3, .1, .08), 900), 8000), 0, -8, -.1, .22)
    p.metti(basso(vero("Finger Cymbals/Fing_Cymb", .62 * r, .6, .5), 8000), .2, -13, .15, .35)
    p.metti(vero("Tom 1/Stick/TomH_HitS_v3_rr%d_Mid" % (v % 2 + 1), 1.0 * r, .4, .25), .2, -1, 0, .22)
    p.metti(vero("Cajon/Cajon_hit1_f_rr1", .9 * r, .16, .1), .2, -8, 0, .16)


@suono(-22, 3, 1.3)
def scatto(p, v):
    r = scegli([.9, .98, .84], v)
    p.metti(kit(scegli(["whooshes/whoosh-fast-hard", "whooshes/whoosh-fast-medium", "swishes-and-zips/swish-hard"], v), r), 0, -2, 0, .12)
    p.metti(vento(p.caso, .3, 1100, 260, 1.7, (.4, 1.6), -4), 0, -4, 0, .12)


def botta(p, v, r):
    p.metti(basso(vero("Slapstick/slapstick_rr%d" % (v % 3 + 1), .62 * r, .2, .1), 6500), 0, -5, 0, .16, .08)
    p.metti(vero("Tom %d/Stick/Tom%s_HitS_v4_rr%d_Mid" % (scegli([(1, "H"), (2, "L")], v) + (v // 2 % 2 + 1,)), r, .4, .22), 0, -2, 0, .16, .06)
    p.metti(vero("Cajon/Cajon_hit3_f_rr%d" % (v % 2 + 1), .95 * r, .22, .12), 0, -4, 0, .14, .1)
    p.metti(vero("Cajon/Cajon_hit1_fff_rr%d" % (v % 2 + 1), .8 * r, .16, .1), 0, -4, 0, .14, .1)
    p.metti(vero("Claps/Clap_rr%d" % (v % 6 + 1), .5 * r, .22, .12), .003, -9, 0, .16, .1)


@suono(-18, 4, 1.3, calore=1.6)
def colpo(p, v):
    botta(p, v, scegli([1, 1.06, .92, 1.1], v))


@suono(-16, 3, 2.6, calore=1.6)
def colpo_forte(p, v):
    r = scegli([.86, .8, .92], v)
    botta(p, v, r)
    p.metti(vero("Bass Drum 1/BDrumNew_hit_v7_rr%d_Sum" % (v % 2 + 1), 1.3 * r, 1.0, .5), 0, -8, 0, .28)
    p.metti(vero("Snare Drum, Rope Tension/Low/RopeSnare_low_sn_Main_vl3_rr1", .9 * r, .5, .3), 0, -9, 0, .28)
    p.metti(basso(vero("Suspended Cymbal 1/susCymb1_hit_f1", .8, .9, .7), 4500), 0, -19, .15, .35)
    detriti(p, .05, .6, -11, 20, .9)


@suono(-20, 3, 1.4, calore=1.3)
def danno(p, v):
    r = scegli([1, 1.12, .9], v)
    p.metti(vero("Darbuka/Darbuka_1_hit_vl2_rr%d" % (v % 2 + 1), 1.25 * r, .3, .2), 0, -9, 0, .16)
    p.metti(vero("Cajon/Cajon_hit1_fff_rr%d" % (v % 2 + 1), .95 * r, .18, .1), 0, -2, 0, .15, .1)
    p.metti(vero("Claps/Clap_rr%d" % (v + 1), .62 * r, .2, .12), .002, -6, 0, .16, .1)


@suono(-18, 2, 2.6, calore=1.3)
def ferita(p, v):
    """Un giocatore perde vita: il colpo e il cuore che risponde."""
    p.metti(vero("Frame Drum/HDrumL_Hit_v3_rr%d_Sum" % (v + 1), 1, .8, .4), 0, -3, 0, .24)
    p.metti(vero("Tom 2/Mallet/TomL_HitM_v4_rr%d_Mid" % (v + 1), 1, .5, .3), 0, -3, 0, .22)
    p.metti(vero("Cajon/Cajon_hit1_fff_rr1", .7, .2, .12), 0, -6, 0, .2)
    p.metti(percussione(SPICCATO, "spic_D2_v2_RR%d.wav" % (v + 1), 1, .4, .3), .004, -5, -.1, .35)
    p.metti(percussione(SPICCATO, "spic_F2_v1_RR1.wav", 1, .4, .3), .004, -9, .1, .35)
    p.metti(vero("Frame Drum/HDrumL_HitMuted_v2_rr1_Sum", .95, .4, .25), .32, -9, 0, .24)


@suono(-22, 2, 1.8)
def difesa(p, v):
    r = scegli([1, .9], v)
    p.metti(vero("Brake Drum/BrakeDrum2_Hammer1_v2_rr1_Mid", .52 * r, .45, .25), 0, -4, .05, .28)
    p.metti(vero("Cajon/Cajon_hit3_f_rr1", 1.0 * r, .22, .12), 0, -3, 0, .16, .1)
    p.metti(vero("Slit Drum/LogDrumHi_MedM_v3_rr1_Sum", 1.1 * r, .3, .2), 0, -7, 0, .2)


@suono(-20, 1, 2.8)
def scudo(p, v):
    p.metti(vero("Brake Drum/BrakeDrum1_Hammer_v3_rr1_Mid", .75, .4, .25), 0, -6, 0, .3)
    p.metti(vero("Cajon/Cajon_hit1_f_rr1", 1.1, .16, .1), 0, -6, 0, .16)
    arpeggio(p, "chimes", ["D6", "A5", "Fs5"], 0, .012, -7, 1.0, .5)
    p.metti(suonato("bicchieri", "D6", .3, .01, .8), 0, -10, .2, .5)
    schegge(p, .03, .7, -8, 32)


@suono(-26, 2, 1.5)
def riparo(p, v):
    r = scegli([1, .93], v)
    p.metti(kit("foley/foley-fabric-slide", 1.2 * r, .3, .12), 0, -6, -.1, .08)
    p.metti(vero("Darbuka/Darbuka_5_hit_vl1_rr1", 1.2 * r, .2, .12), .12, -8, -.1, .1, .1)
    p.metti(vero("Slit Drum/LogDrumHi_MedM_v2_rr1_Sum", 1.0 * r, .3, .2), .36, -3, .1, .16, .1)
    p.metti(vero("Woodblock/wood_click3_vl1", .5 * r, .2, .12), .36, -4, .1, .14, .12)


@suono(-26, 2, 1.4)
def esce(p, v):
    r = scegli([1, 1.08], v)
    p.metti(vero("Woodblock/wood_click3_vl2", .62 * r, .16, .1), 0, -3, .1, .12, .12)
    p.metti(vero("Slit Drum/LogDrumHi_MedM_v1_rr1_Sum", 1.35 * r, .25, .15), .0, -6, .1, .14, .1)
    p.metti(vento(p.caso, .28, 500, 1600, 1.6), .05, -7, -.1, .12)
    p.metti(vero("Darbuka/Darbuka_5_hit_vl1_rr2", 1.35 * r, .18, .12), .24, -8, -.1, .1, .1)


@suono(-21, 3, 2.6)
def morte(p, v):
    """La creatura brucia come una tela: uno sbuffo, le braci, la cornice che cade."""
    r = scegli([1, 1.08, .92], v)
    p.metti(vento(p.caso, .5, 1900 * r, 220, 2.0, (.08, 1.8), -4), 0, -2, 0, .28)
    p.metti(vero("Frame Drum/HDrumL_Hit_v2_rr%d_Sum" % (v % 2 + 1), 1.05 * r, .7, .4), .01, -6, 0, .28)
    p.metti(suonato("kalimba", scegli(["D4", "F4", "A3"], v), 1.0), .02, -11, -.1, .4)
    p.metti(suonato("kalimba", scegli(["A3", "D4", "F3"], v), 1.0), .16, -13, .1, .4)
    braci(p, .05, 1.0, -11, 70)
    for t, k, g in ((.74, .95, -7), (.86, 1.1, -12), (.93, 1.2, -17)):
        p.metti(vero("Cajon/Cajon_hit1_mp_rr2", k * r, .2, .12), t, g, .1, .2, .1)


@suono(-18, 2, 3.0, calore=1.3)
def crollo(p, v):
    r = scegli([1, .9], v)
    p.metti(vero("Bass Drum 1/BDrumNew_hit_v7_rr%d_Sum" % (v + 1), 1.1 * r, 1.0, .5), 0, -7, 0, .26)
    p.metti(vero("Tom 2/Stick/TomL_HitS_v4_rr2_Mid", .75 * r, .6, .3), 0, -3, 0, .24)
    p.metti(vero("Slapstick/slapstick_rr1", .42 * r, .3, .15), 0, -6, 0, .24)
    p.metti(vero("Slit Drum/LogDrumLo_MedM_v3_rr1_Sum", .6 * r, .6, .3), .02, -6, -.2, .22)
    detriti(p, .02, 1.4, 1, 85, .8 * r)
    p.metti(vento(p.caso, 1.1, 900, 220, 2.0, (.12, 1.6), -4), .05, -12, 0, .3)


# --- gli effetti buoni e quelli strani ---
@suono(-24, 1, 3.0)
def cura(p, v):
    arpeggio(p, "harp", ["D4", "Fs4", "A4", "D5"], 0, .075, -3, 1.0, .35)
    arpeggio(p, "chimes", ["A5", "D6"], .26, .1, -9, 1.0, .3)
    p.metti(nota("flute", "A5", .5, .14, .6), .16, -16, .15, .55)
    accordo(p, "violas", ["D4", "A4"], .1, .6, -18, .2, .7, .3, .5)


@suono(-24, 2, 2.4)
def forza(p, v):
    a, b = scegli([("D4", "A4"), ("Fs4", "D5")], v)
    p.metti(suonato("balafon", a, .4), 0, -2, -.2, .28)
    p.metti(suonato("balafon", b, .4), .1, 0, .2, .3)
    p.metti(nota("marimba", b, .7), .1, -3, .2, .35)
    p.metti(suonato("chimes", "D5" if v == 0 else "Fs5", .7), .1, -11, .1, .4)
    p.metti(nota("horn", "D4", .28, .16, .4), .02, -14, 0, .45)


@suono(-27, 3, 2.4)
def innesco(p, v):
    p.metti(suonato("chimes", scegli(["A5", "D6", "E5"], v), .9), 0, -3, .1, .45)
    p.metti(nota("harp", scegli(["A4", "D5", "E5"], v), .7), .002, -2, -.1, .4)


@suono(-25, 2, 2.2)
def abilita(p, v):
    p.metti(kit("whooshes/whoosh-fast-soft", .95), 0, -10, -.15, .2)
    p.metti(vero("Darbuka/Darbuka_2_hit_vl1_rr%d" % (v + 1), .8, .2, .12), .05, -7, 0, .2, .08)
    for i, n in enumerate(scegli([("D4", "A4"), ("A3", "E4")], v)):
        p.metti(nota("harp", n, .7), .05 + .05 * i, -2, (-.2, .2)[i], .4)


@suono(-22, 3, 2.4)
def potenzia(p, v):
    """Due martellate sull'incudine, la seconda è quella buona, e i corni che salgono."""
    r = scegli([1, .94, 1.06], v)
    for i, t in enumerate((0, .2)):
        p.metti(basso(vero("Anvil/Anvil_Hit%d_v%d_rr1_Mid" % ((3, 2)[i], (2, 3)[i]), (.6, .56)[i] * r, .6, .35), 6500), t, (-10, -5)[i], (-.2, .1)[i], .32)
        p.metti(vero("Cajon/Cajon_hit3_mp_rr%d" % (v % 2 + 1), .9 * r, .2, .12), t, (-11, -5)[i], 0, .16)
    a, b, alto_ = scegli([("D3", "A3", "D6"), ("A3", "D4", "A5"), ("D3", "Fs3", "D6")], v)
    p.metti(nota("horn", a, .13, .02, .3), 0, -8, -.1, .4)
    p.metti(nota("horn", b, .32, .02, .4), .2, -7, .1, .4)
    p.metti(suonato("chimes", alto_, .9), .21, -12, .3, .45)


@suono(-22, 1, 3.8)
def dominio(p, v):
    """Una mente ne prende un'altra: comitato, ossessione, cambio di controllo."""
    p.metti(rovescia(vero("Gong 1/gong_p", 1.1, .6, .4)), 0, -9, 0, .35)
    for s, a, b, q in (("violas", "D4", "E4", -.35), ("violins", "A4", "Gs4", .35)):
        p.metti(nota(s, a, .45, .15, .2), 0, -9, q, .5)
        p.metti(nota(s, b, .55, .08, .8), .5, -8, -q, .55)
    p.metti(suonato("archetto", "E5", 1.0, .12, 1.0), .55, -11, 0, .55)
    p.metti(basso(vero("Flexatone/flexatone_long", .45, .8, .6, .05), 4500), .1, -22, .3, .5)
    p.metti(vero("Tom 2/Mallet/TomL_HitM_v3_rr1_Mid", .85, .6, .35), .62, -6, 0, .3)
    p.metti(nota("celliPizz", "D2", .7), .62, -6, 0, .35)


@suono(-34, 5, 1.8)
def mana(p, v):
    """Le gemme che arrivano: cinque note che salgono, una per gemma."""
    n = ("D5", "E5", "Fs5", "A5", "B5")[v]
    p.metti(suonato("vibrafono", n, .3, .0008, .3), 0, -2, 0, .28)
    p.metti(nota("harp", n, .3, .001, .2), 0, -4, 0, .3)


@suono(-28, 2, 1.3)
def ingranaggio(p, v):
    p.metti(basso(vero("Ratchet/Ratchet2_Crank_v1_rr%d_Mid" % (v + 1), .72, .26, .06), 7000), 0, -4, 0, .1, .12)
    p.metti(basso(vero("Anvil/Anvil_Hit3_v2_rr1_Mid", (.74, .66)[v], .3, .2), 7000), .25, -3, .1, .3)
    p.metti(vero("Woodblock/wood_click_mp", .7, .12, .08), .25, -8, .1, .1, .12)


@suono(-22, 1, 2.8)
def annullata(p, v):
    p.metti(rovescia(vero("Suspended Cymbal 1/susCymb1_hit_mp1", .9, .46, .25)), 0, -9, 0, .25)
    p.metti(vero("Tom 1/Mallet/TomH_HitM_v4_rr1_Mid", .8, .35, .2), .44, -5, 0, .26)
    p.metti(vero("Slapstick/slapstick_quiet_rr2", .5, .2, .12), .44, -8, 0, .22)
    for n, t in (("F3", .44), ("E3", .62)):
        p.metti(basso(nota("trombone", n, .13, .01, .12 if n == "F3" else .5), 1200), t, -4, 0, .35)
    p.metti(vento(p.caso, .6, 3000, 300, 1.6, (.04, 2.2), -2), .44, -12, 0, .3)


@suono(-22, 1, 4.2)
def sospesa(p, v):
    """Il tempo si ferma: i bicchieri cantano e un orologio di legno rallenta."""
    p.metti(vento(p.caso, .3, 2400, 600, 1.6, (.6, 1.6)), 0, -10, 0, .2)
    p.metti(suonato("campane", "A4", 1.4, .0008, 1.0), .22, -7, 0, .45)
    accordo(p, "bicchieri", ["D5", "A5"], .22, 1.4, -8, .12, 1.2, .5, .5)
    for i in range(6):
        p.metti(vero("Woodblock/wood_click_mp", (.95, .8)[i % 2] - .02 * i, .1, .06), .3 + .13 * i + .035 * i * i, -8 - 1.6 * i, (-.3, .3)[i % 2], .3)


@suono(-25, 2, 2.2)
def rivelata(p, v):
    p.metti(kit("appear-and-vanish/appear-flip-quick", scegli([.9, 1], v)), 0, -6, -.1, .08, .1)
    p.metti(kit("foley/foley-card-touch", .85), .15, -2, .1, .06, .14)
    p.metti(vero("Cajon/Cajon_hit2_pp_rr1", 1.3, .16, .1), .15, -7, .1, .06, .14)
    p.metti(nota("harp", scegli(["A4", "D5"], v), .7), .16, -5, 0, .4)


@suono(-22, 1, 3.6)
def benvenuto(p, v):
    arpeggio(p, "harp", ["D4", "A4", "D5", "Fs5", "A5"], 0, .08, -4, 1.1, .5)
    p.metti(suonato("campane", "D4", 1.6, .0008, 1.0), 0, -11, 0, .4)
    arpeggio(p, "chimes", ["A5", "D6"], .4, .1, -10, 1.2, .3)
    accordo(p, "horn", ["D4", "A4"], .16, .5, -13, .08, .7, .3, .5)


@suono(-25, 1, 2.6)
def salvato(p, v):
    p.metti(vero("Cajon/Cajon_hit2_mp_rr1", 1.0, .25, .15), 0, -3, 0, .08, .14)
    p.metti(kit("foley/foley-paper-touch", .8), 0, -5, 0, .06, .14)
    arpeggio(p, "harp", ["A4", "D5"], .1, .09, -5, .9, .2)
    p.metti(suonato("chimes", "D5", .9), .19, -11, .1, .4)


# --- la fine ---
@suono(-17, 1, 6.8)
def vittoria(p, v):
    ottoni = lambda t, d, v, *n: [p.metti(nota("trumpet", x, d, .012, .22), t, v, (-.25, .25, 0)[i % 3], .42) for i, x in enumerate(n)]
    corni = lambda t, d, v, *n: [p.metti(nota("horn", x, d, .02, .3), t, v, (-.4, .4, 0)[i % 3], .45) for i, x in enumerate(n)]
    bassi = lambda t, d, v, *n: [p.metti(nota("trombone", x, d, .015, .3), t, v, (-.15, .15)[i % 2], .4) for i, x in enumerate(n)]
    tamburo = lambda t, v: p.metti(vero("Snare Drum, Rope Tension/Low/RopeSnare_low_sn_Main_vl3_rr1", 1.05, .5, .3), t, v, 0, .28)
    for i, t in enumerate((0, .17, .34)):                               # ta ta ta
        ottoni(t, .09, -9 + i, "A4"); corni(t, .09, -11 + i, "D4", "Fs4"); tamburo(t, -13 + i)
    ottoni(.51, .62, -6, "D5", "Fs4"); corni(.51, .62, -8, "A4", "D4"); bassi(.51, .62, -10, "D3", "A3"); tamburo(.51, -8); p.metti(timpano("D2", .6, .5), .51, -5, 0, .3)
    ottoni(1.19, .3, -7, "B4", "D5"); corni(1.19, .3, -8, "G4", "D4"); bassi(1.19, .3, -10, "G2", "D3"); tamburo(1.19, -10)
    ottoni(1.53, .3, -6, "Cs5", "E5"); corni(1.53, .3, -8, "A4", "E4"); bassi(1.53, .3, -9, "A2", "E3"); tamburo(1.53, -9); tamburo(1.7, -12)
    rullo = vero("Suspended Cymbal 1/susCymb1_cresc_1.5s", 1, 1.75, .05)
    p.metti(rullo * np.linspace(.2, 1, len(rullo)), .12, -14, 0, .3)
    ottoni(1.87, 1.5, -5, "D5", "Fs5", "A4"); corni(1.87, 1.6, -7, "D4", "Fs4", "A4"); bassi(1.87, 1.6, -9, "D3", "A3", "D2")
    accordo(p, "violins", ["D5", "Fs5", "A5"], 1.87, 1.5, -11, .03, 1.0, .5, .5, "-f")
    p.metti(nota("tuba", "D2", 1.4, .02, .8), 1.87, -10, 0, .35)
    p.metti(timpano("D2", 1.4, .8, 4), 1.87, -4, 0, .3)
    p.metti(vero("Bass Drum 1/BDrumNew_hit_v7_rr1_Sum", 1, 1.2, .6), 1.87, -8, 0, .3)
    p.metti(basso(vero("Suspended Cymbal 1/susCymb1_hit_f1", 1, 2.6, 1.6), 10000), 1.87, -15, .1, .4)
    p.metti(suonato("campane-forti", "D4", 3.0, .0008, 1.4), 1.87, -9, 0, .45)
    arpeggio(p, "harp", ["D4", "Fs4", "A4", "D5", "Fs5", "A5", "D6", "Fs6", "A6"], 1.9, .055, -10, 1.3, .6)
    arpeggio(p, "chimes", ["D6", "A5", "D6"], 2.05, .2, -14, 1.6, .4)


@suono(-19, 1, 7.4)
def sconfitta(p, v):
    for t, melodia, acc, fondo in ((0, "A3", ("D3", "F3"), "D2"), (.95, "F3", ("As2", "D3"), "As1"), (1.9, "E3", ("Cs3", "A2"), "A1"), (2.85, "D3", ("A2", "F3"), "D2")):
        fine = t > 2.8
        d = 1.6 if fine else .8
        p.metti(nota("celli", melodia, d, .09, 1.2 if fine else .3), t, -4, -.1, .45)
        for i, n in enumerate(acc):
            p.metti(nota("violas" if m(n) >= m("C3") else "celli", n, d, .16, 1.2 if fine else .35), t, -11, (-.35, .35)[i], .5)
        p.metti(nota("basses", fondo, d, .1, 1.2 if fine else .3), t, -7, 0, .35)
    p.metti(nota("horn", "A3", 1.2, .2, 1.0), 2.85, -14, .2, .5)
    for t in (0, 1.9, 2.85):
        p.metti(vero("Frame Drum/HDrumL_Hit_v2_rr1_Sum", .9, 1.0, .5), t, -8, 0, .3)
    p.metti(timpano("D2", 1.2, .8), 2.85, -9, 0, .35)
    p.metti(suonato("campane-forti", "D4", 3.0, .0008, 1.4), 2.87, -10, 0, .5)


# ---- giro ----
PACCHETTI = [
    ("VCSL/", "Versilian Community Sample Library (github.com/sgossner/VCSL, versione c1ea7bcc)"),
    ("_minicut_music-samples-2/package/", "VSCO 2 Community Edition (npm: @minicut/music-samples-2 1.0.0)"),
    ("tiny-orchestra/package/samples/", "VSCO 2 Community Edition, note scelte (npm: tiny-orchestra 0.2.0)"),
    ("_fastmotion_sfx/package/sounds/", "SFX Kit by Wyzowl (npm: @fastmotion/sfx 0.7.0)"),
]
FONTI = """# Da dove vengono i suoni

I file mp3 di questa cartella sono montaggi fatti con `strumenti/suoni.py` a partire da registrazioni donate al pubblico
dominio con licenza CC0 1.0: si possono usare, modificare e vendere senza chiedere e senza obbligo di citazione.
Grazie comunque a Versilian Studios, a chi ha suonato gli strumenti e a Wyzowl.

Per rifarli servono i quattro pacchetti qui sotto, ognuno nella cartella con il nome che usa la ricetta.

## File usati
"""


def costruisci(compito):
    nome, i = compito
    f, volume, varianti, durata, picco, calore = RICETTE[nome]
    USATI.clear()
    file = nome + (f"-{i + 1}" if varianti > 1 else "")
    p = Pista(file, durata)
    f(p, i)
    y = rifinisci(p.chiudi(), volume, picco, calore)
    pcm = (y.T * 32767 + np.random.default_rng(1).uniform(-.5, .5, y.T.shape)).round().clip(-32768, 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-map_metadata", "-1", "-c:a", "libmp3lame", "-q:a", "2",
                    os.path.join(USCITA, file + ".mp3")], input=pcm, check=True)
    return file, y.shape[1] / SR, lufs(y), portatile(y), 20 * np.log10(np.abs(y).max()), set(USATI)


if __name__ == "__main__":
    os.makedirs(USCITA, exist_ok=True)
    scelti = sys.argv[2:] or list(RICETTE)
    with open(os.path.join(QUI, "..", "src", "dati", "suoni.json"), "w") as f:      # nome: quante varianti
        json.dump({n: RICETTE[n][2] for n in sorted(RICETTE)}, f, indent=1)
        f.write("\n")
    compiti = [(n, i) for n in scelti for i in range(RICETTE[n][2])]
    fonti = {}
    with ProcessPoolExecutor(4) as e:
        for file, durata, forte, piccole, picco, usati in e.map(costruisci, compiti, chunksize=2):
            print(f"{file:22s} {durata:5.2f} s  {forte:6.1f} LUFS  casse piccole {piccole - forte:+5.1f}  picco {picco:5.1f} dB")
            fonti[file] = usati
    if len(sys.argv) < 3:
        with open(os.path.join(USCITA, "FONTI.md"), "w") as f:
            f.write(FONTI)
            for inizio, titolo in PACCHETTI:
                f.write("\n### %s\n\n" % titolo)
                for x in sorted({x for u in fonti.values() for x in u if x.startswith(inizio)}):
                    f.write("- %s\n" % x[len(inizio):])
