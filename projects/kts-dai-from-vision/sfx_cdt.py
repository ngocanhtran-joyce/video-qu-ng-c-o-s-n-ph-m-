"""Hiệu ứng âm thanh cho video cinematic. usage: sfx_cdt.py out.wav dur"""
import sys, numpy as np, wave
SR = 48000; D = float(sys.argv[2]); N = int(SR * D)
out = np.zeros(N); rng = np.random.default_rng(3)
def add(t, x, g=1.0):
    i = int(t * SR); j = min(N, i + len(x)); out[i:j] += x[:j - i] * g
def env(n, a, r): e = np.ones(n); ka = int(a * SR); e[:ka] = np.linspace(0, 1, ka); e *= np.exp(-np.arange(n) / (r * SR)); return e
def lp(x, k): return np.convolve(x, np.ones(k) / k, "same")
def boom(dur=2.2):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 30 + 40 * np.exp(-t * 6); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 1.6) + lp(rng.normal(0, 1, n), 30) * np.exp(-t * 18) * 0.8
    return np.tanh(x * 1.6)
def rewind(dur=0.6):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = rng.normal(0, 1, n); x = nz - lp(nz, 8)
    f = 2400 - 1900 * t / dur; tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    e = (t / dur) ** 2
    return (x * 0.6 + tone) * e
def whoosh(dur=0.8):
    n = int(dur * SR); t = np.arange(n) / SR; nz = rng.normal(0, 1, n)
    k = (6 + 40 * (1 - np.sin(np.pi * t / dur))).astype(int)
    x = lp(nz, 10) * np.sin(np.pi * t / dur) ** 2
    return x * 1.2
def paper(dur=0.7):
    n = int(dur * SR); x = np.zeros(n)
    for _ in range(26):
        i = rng.integers(0, n - 2000); L = rng.integers(300, 1600)
        b = rng.normal(0, 1, L); b = b - lp(b, 3); x[i:i + L] += b * np.hanning(L) * rng.uniform(.2, .8)
    return x * 0.5
def rumble(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = lp(rng.normal(0, 1, n), 120) * 6 * (1 + 0.4 * np.sin(2 * np.pi * 9 * t))
    x += np.sin(2 * np.pi * 38 * t) * 0.3 * (1 + 0.3 * np.sin(2 * np.pi * 7 * t))
    e = np.minimum(1, np.minimum(t / 0.4, (dur - t) / 0.6))
    return x * e * 0.5
def site(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = lp(rng.normal(0, 1, n), 60) * 2.0
    for _ in range(int(dur * 1.5)):
        add_at = rng.integers(0, n - 6000); L = 5000
        f = rng.uniform(900, 2200); tt = np.arange(L) / SR
        x[add_at:add_at + L] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 40) * 0.5
    e = np.minimum(1, np.minimum(t / 0.8, (dur - t) / 0.8))
    return x * e * 0.25
def clank(dur=0.6):
    n = int(dur * SR); t = np.arange(n) / SR
    fs = [523, 1187, 1731, 2449, 3301]; x = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * (6 + i * 4)) / (1 + i) for i, f in enumerate(fs))
    x += rng.normal(0, 1, n) * np.exp(-t * 120) * 0.6
    return x * 0.5
def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR; nz = rng.normal(0, 1, n)
    x = (nz - lp(nz, 5)) * (t / dur) ** 2.5
    return x * 0.4
def shimmer(dur=2.0):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t) for f in (1568, 2093, 2637, 3136)) * np.exp(-t * 1.8) * np.minimum(1, t / 0.05)
    return x * 0.12
add(1.25, rewind(0.62), 0.9)
add(1.85, boom(2.4), 1.0)
add(2.4, rumble(2.3), 0.9)
add(4.6, paper(0.8), 1.0)
add(4.55, whoosh(0.6), 0.6)
add(7.1, rumble(2.3), 0.7)
add(11.0, clank(), 0.5)
add(12.95, whoosh(0.7), 0.6)
add(13.0, site(12.0), 1.0)
for i in range(8): add(25.0 + i * 0.45, clank(0.5), 0.45 + 0.05 * i)
add(23.6, riser(1.4), 0.8)
add(28.55, whoosh(0.8), 0.7)
add(36.9, whoosh(0.7), 0.6)
add(38.55, whoosh(0.8), 0.9)
add(41.65, whoosh(0.8), 0.9)
add(48.2, boom(2.0), 0.45)
add(55.3, shimmer(3.0), 1.0)
out = out / max(1e-6, np.abs(out).max()) * 0.85
w = wave.open(sys.argv[1], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
