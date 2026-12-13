"""Tự tạo hiệu ứng âm thanh (không bản quyền): whoosh tua ngược, ting chạm bút, shimmer khi công trình mọc lên."""
import sys, numpy as np, wave
SR = 48000; OUT, DUR = sys.argv[1], float(sys.argv[2]); EV = [tuple(map(float, x.split(':'))) if ':' in x else x for x in sys.argv[3:]]
buf = np.zeros(int(SR * DUR) + SR)
rng = np.random.default_rng(1)
def add(t, x): i = int(t * SR); buf[i:i + len(x)] += x[:len(buf) - i]
def whoosh(d=0.6, rev=True):
    n = int(SR * d); t = np.arange(n) / SR; x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); out = np.zeros(n)
    # quét bộ lọc theo từng đoạn
    seg = 512; win = np.hanning(seg * 2)
    for s in range(0, n - seg * 2, seg):
        p = s / n; fc = 3500 * (1 - p) + 250 * p if rev else 250 * (1 - p) + 3500 * p
        Y = np.fft.rfft(x[s:s + seg * 2] * win); ff = np.fft.rfftfreq(seg * 2, 1 / SR)
        Y *= np.exp(-((np.log(ff + 1) - np.log(fc)) / 0.5) ** 2)
        out[s:s + seg * 2] += np.fft.irfft(Y, seg * 2)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return out / np.abs(out).max() * env * 0.55
def ting(d=1.6):
    t = np.arange(int(SR * d)) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in
            ((2093, 1, 3.2), (3136, .45, 4.5), (4186, .25, 6), (5274, .12, 8)))
    x *= np.minimum(1, t / 0.004)
    return x / np.abs(x).max() * 0.42
def shimmer(d=1.4):
    t = np.arange(int(SR * d)) / SR; x = np.zeros_like(t)
    for i, f in enumerate((1568, 1976, 2349, 2637, 3136, 3951)):
        t0 = i * 0.07; m = t >= t0; tt = t[m] - t0
        x[m] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5) * 0.5
    return x / np.abs(x).max() * 0.28
for ev in EV:
    t, k = ev
    add(t, {0: whoosh(0.6), 1: ting(), 2: shimmer(), 3: whoosh(0.45, False)}[int(k)])
buf = np.clip(buf[:int(SR * DUR)], -1, 1)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype(np.int16).tobytes())
