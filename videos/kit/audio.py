"""Tiny numpy music synth for the Meme Critter Mart sing-along videos.
Everything here is synthesized from scratch: no samples, no copyrighted audio."""
import numpy as np
from scipy.signal import butter, lfilter, resample_poly
import subprocess, wave, os, hashlib

SR = 44100
rng = np.random.default_rng(7)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def n(name):
    """'C4' -> 60, 'F#4' -> 66, 'Bb3' -> 58"""
    p = NOTE[name[0]]
    i = 1
    while name[i] in '#b':
        p += 1 if name[i] == '#' else -1
        i += 1
    return 12 * (int(name[i:]) + 1) + p


CHORDS = {
    'C': [0, 4, 7], 'Cm': [0, 3, 7], 'D': [2, 6, 9], 'Dm': [2, 5, 9], 'E': [4, 8, 11], 'Em': [4, 7, 11],
    'F': [5, 9, 12], 'G': [7, 11, 14], 'G7': [7, 11, 14, 17], 'A': [9, 13, 16], 'Am': [9, 12, 16],
    'Bb': [10, 14, 17], 'Bdim': [11, 14, 17],
}


def lp(x, fc, order=2):
    b, a = butter(order, min(fc / (SR / 2), 0.99), 'low')
    return lfilter(b, a, x)


def hp(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), 'high')
    return lfilter(b, a, x)


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def env_adsr(nsamp, a=0.01, d=0.1, s=0.7, r=0.08, hold=None):
    t = np.arange(nsamp) / SR
    hold = hold if hold is not None else nsamp / SR - r
    e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = np.clip(1 - (t - hold) / r, 0, 1)
    return e * np.where(t > hold, rel, 1)


# ---------------- instruments ----------------

def marimba(f, dur=0.6, bright=1.0):
    t = tt(max(dur, 0.5) + 0.3)
    x = (np.sin(2 * np.pi * f * t) * np.exp(-t * 6)
         + 0.25 * bright * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 22)
         + 0.08 * bright * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 40))
    return x * np.minimum(1, t / 0.002)


def glock(f, dur=0.8):
    t = tt(1.2)
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 4)
         + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9))
    return x * np.exp(-t * 3.2) * np.minimum(1, t / 0.001)


def lead(f, dur, vib=True):
    """Sing-along lead: bright pluck attack + soft hollow 'ooh' sustain with vibrato."""
    total = dur + 0.12
    t = tt(total)
    vibr = 1 + (0.006 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - 0.18) / 0.2, 0, 1) if vib else 0)
    ph = 2 * np.pi * np.cumsum(f * vibr) / SR
    # hollow, flute-ish: odd harmonics rolled off
    sus = np.sin(ph) + 0.28 * np.sin(3 * ph) + 0.1 * np.sin(5 * ph) + 0.18 * np.sin(2 * ph)
    sus = lp(sus, 2600)
    e = env_adsr(len(t), a=0.025, d=0.18, s=0.75, r=0.1, hold=dur)
    x = 0.55 * sus * e
    pl = marimba(f * 2, 0.3, 0.7)[:len(t)]
    x[:len(pl)] += 0.35 * pl[:len(x)]
    return x


def ks_pluck(f, dur=1.2, bright=0.6, decay=0.996):
    """Karplus-Strong ukulele-ish pluck (block-vectorized)."""
    N = max(2, int(SR / f))
    total = int((dur + 0.2) * SR)
    z = np.zeros(total + 1)  # z[0] is a leading zero, y = z[1:]
    burst = lp(rng.uniform(-1, 1, N), 1500 + 6000 * bright)
    z[1:N + 1] = burst
    pos = N
    while pos < total:
        end = min(pos + N, total)
        k = end - pos
        z[pos + 1:end + 1] = decay * 0.5 * (z[pos - N + 1:pos - N + 1 + k] + z[pos - N:pos - N + k])
        pos = end
    y = z[1:]
    y = y[:total]
    fade = np.ones(total)
    rl = int(0.15 * SR)
    fade[-rl:] = np.linspace(1, 0, rl)
    return y * fade


def bass(f, dur):
    t = tt(dur + 0.05)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    x = np.tanh(1.6 * x)
    return x * env_adsr(len(t), a=0.005, d=0.15, s=0.55, r=0.05, hold=dur)


def pad(freqs, dur):
    t = tt(dur + 0.3)
    x = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.12):
            ff = f * 2 ** (det / 12)
            x += 2 * ((ff * t) % 1) - 1
    x = lp(x / (2 * len(freqs)), 1400)
    return x * env_adsr(len(t), a=0.25, d=0.3, s=0.8, r=0.3, hold=dur)


def kick():
    t = tt(0.35)
    f = 50 + 110 * np.exp(-t * 30)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    click = rng.uniform(-1, 1, len(t)) * np.exp(-t * 300) * 0.3
    return np.tanh(1.5 * (x + click))


def clap():
    t = tt(0.3)
    nz = hp(rng.uniform(-1, 1, len(t)), 900)
    nz = lp(nz, 6000)
    e = np.zeros_like(t)
    for off in (0, 0.011, 0.022):
        e += np.where(t >= off, np.exp(-(t - off) * 70), 0) * 0.6
    e += np.where(t >= 0.03, np.exp(-(t - 0.03) * 18), 0)
    return nz * e * 0.8


def hat(open_=False):
    t = tt(0.25 if open_ else 0.06)
    nz = hp(rng.uniform(-1, 1, len(t)), 7000)
    return nz * np.exp(-t * (18 if open_ else 70))


def shaker():
    t = tt(0.09)
    nz = hp(rng.uniform(-1, 1, len(t)), 5000)
    return nz * np.sin(np.pi * np.clip(t / 0.09, 0, 1)) ** 2 * 0.6


def tamb():
    t = tt(0.18)
    nz = hp(rng.uniform(-1, 1, len(t)), 6000)
    ring = sum(np.sin(2 * np.pi * f * t) for f in (5200, 6600, 8100)) * 0.15
    return (nz + ring) * np.exp(-t * 25)


def snare_roll(dur):
    t = tt(dur)
    nz = hp(rng.uniform(-1, 1, len(t)), 1200)
    rate = 16 + 26 * t / dur
    mod = 0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(rate) / SR)
    return nz * mod * (0.3 + 0.7 * t / dur)


# ---------------- fx ----------------

def boing(f0=220, dur=0.45):
    t = tt(dur)
    f = f0 * (1 + 0.9 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6)) * (1 + 1.2 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5)


def pop():
    t = tt(0.12)
    f = 400 + 1600 * np.exp(-t * 60)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45)


def sparkle(base=n('C6'), steps=8, gap=0.045):
    out = np.zeros(int((steps * gap + 1.3) * SR))
    scale = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
    for i in range(steps):
        g = glock(mtof(base + scale[i % len(scale)]))
        s = int(i * gap * SR)
        out[s:s + len(g)] += g * 0.5 * (1 - i / steps * 0.4)
    return out


def whoosh(dur=0.6, up=True):
    t = tt(dur)
    nz = rng.uniform(-1, 1, len(t))
    out = np.zeros_like(nz)
    nseg = 24
    seg = len(t) // nseg
    for i in range(nseg):
        fr = i / nseg if up else 1 - i / nseg
        fc = 400 + 5000 * fr
        chunk = lp(nz[i * seg:(i + 1) * seg + 200], fc)[:seg]
        out[i * seg:i * seg + len(chunk)] = chunk
    return out * np.sin(np.pi * t / dur) ** 2


def slide_whistle(f0, f1, dur):
    t = tt(dur)
    f = f0 * (f1 / f0) ** (t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_adsr(len(t), 0.02, 0.1, 0.9, 0.05)


def flop_sfx():
    """Wet cartoon 'flop'."""
    t = tt(0.25)
    f = 300 * np.exp(-t * 12) + 90
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)
    nz = lp(rng.uniform(-1, 1, len(t)), 900) * np.exp(-t * 30) * 0.6
    return x + nz


# ---------------- mixer ----------------

class Mix:
    def __init__(self, dur):
        self.L = np.zeros(int((dur + 2) * SR))
        self.R = np.zeros_like(self.L)
        self.voice = np.zeros_like(self.L)
        self.dur = dur

    def add(self, t, sig, gain=1.0, pan=0.0, voice=False):
        s = int(t * SR)
        if s >= len(self.L):
            return
        sig = sig[:len(self.L) - s]
        if voice:
            self.voice[s:s + len(sig)] += sig * gain
            return
        gl, gr = np.sqrt((1 - pan) / 2) * 1.414, np.sqrt((1 + pan) / 2) * 1.414
        self.L[s:s + len(sig)] += sig * gain * gl
        self.R[s:s + len(sig)] += sig * gain * gr

    def render(self, path):
        # duck music under the voice
        env = np.abs(self.voice)
        env = lp(env, 8)
        env = np.clip(env / (env.max() + 1e-9) * 3, 0, 1)
        duck = 1 - 0.58 * env
        L = self.L * duck + self.voice
        R = self.R * duck + self.voice
        n = int((self.dur) * SR)
        L, R = L[:n], R[:n]
        # gentle end fade
        fl = int(0.35 * SR)
        L[-fl:] *= np.linspace(1, 0, fl)
        R[-fl:] *= np.linspace(1, 0, fl)
        st = np.stack([L, R], 1)
        st = st / (np.abs(st).max() + 1e-9) * 0.9
        st = np.tanh(st * 1.3) / np.tanh(1.3)
        st = (st * 0.95 * 32767).astype(np.int16)
        raw = path + '.raw.wav'
        with wave.open(raw, 'wb') as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(st.tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af',
                        'loudnorm=I=-14:TP=-1.0:LRA=9', '-ar', str(SR), path], check=True)
        os.remove(raw)


# ---------------- voice (Piper TTS, open model) ----------------
VOICE_MODEL = os.environ.get('PIPER_VOICE', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices', 'en_US-amy-medium.onnx'))
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.voicecache')


def say(text, pitch=1.2, length_scale=1.0, model=None):
    """Speak a line with Piper, then pitch it up/down for a critter voice.
    Returns mono float array at SR."""
    os.makedirs(CACHE, exist_ok=True)
    model = model or VOICE_MODEL
    key = hashlib.md5(f'{text}|{length_scale}|{os.path.basename(model)}'.encode()).hexdigest()[:12]
    wav = f'{CACHE}/{key}.wav'
    if not os.path.exists(wav):
        subprocess.run(['python3', '-m', 'piper', '-m', model, '-f', wav,
                        '--length-scale', str(length_scale), '--sentence-silence', '0'],
                       input=text.encode(), check=True, capture_output=True)
    with wave.open(wav) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    # trim silence
    a = np.abs(x)
    idx = np.where(a > 0.02)[0]
    if len(idx):
        x = x[max(0, idx[0] - 200):idx[-1] + 800]
    # pitch shift by resampling (changes speed too: cartoon voice)
    up, down = int(round(SR * 100)), int(round(sr * pitch * 100))
    from math import gcd
    g = gcd(up, down)
    y = resample_poly(x, up // g, down // g)
    y = hp(y, 120)
    return y / (np.abs(y).max() + 1e-9)


def echo(x, delay=0.12, fb=0.35, taps=3):
    out = np.concatenate([x, np.zeros(int(delay * taps * SR) + 10)])
    for k in range(1, taps + 1):
        s = int(delay * k * SR)
        out[s:s + len(x)] += x * fb ** k
    return out
