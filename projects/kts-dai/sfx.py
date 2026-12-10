# Tạo track hiệu ứng âm thanh 30s (tự tổng hợp, không bản quyền) theo kịch bản v2.
import numpy as np, wave, sys
SR = 44100; N = SR * 30
out = np.zeros(N)
rng = np.random.default_rng(7)
def add(t, x, g=1.0):
    i = int(t * SR); n = min(len(x), N - i); out[i:i + n] += g * x[:n]
def env(n, a=.005, d=.3):
    t = np.arange(n) / SR; return np.minimum(t / a, 1) * np.exp(-t / d)
def impact(dur=1.6, f0=70, f1=32):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 6)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .003, .45)
    nz = rng.normal(0, 1, n) * env(n, .001, .05) * .35
    return np.tanh((s + nz) * 1.6)
def whoosh(dur=.55):
    n = int(dur * SR); x = rng.normal(0, 1, n)
    # lọc thông thấp động: trung bình trượt có độ dài thay đổi
    k = np.sin(np.linspace(0, np.pi, n)); y = np.zeros(n); a = 0.0
    for i in range(n):
        c = .02 + .25 * k[i]; a += c * (x[i] - a); y[i] = a
    return y * k * 2.5
def click(dur=.05, f=2400):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, .0005, .008) + rng.normal(0, 1, n) * env(n, .0003, .003) * .3
def paper(dur=.35):
    n = int(dur * SR); x = rng.normal(0, 1, n) * (rng.random(n) < .25)
    return x * env(n, .01, .12) * .6
def snap(f=900):
    n = int(.12 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * .5 + rng.normal(0, 1, n) * .5) * env(n, .001, .025)
def shimmer(dur=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for f in (1760, 2217, 2637, 3520): y += np.sin(2 * np.pi * f * t) * np.exp(-t * 3) * (1 + np.sin(2 * np.pi * 9 * t)) / 2
    return y * np.minimum(t / .02, 1) * .25
MODE = sys.argv[2] if len(sys.argv) > 2 else 'v2'
if MODE == 'v3':
    add(0.05, impact(), .9)                       # STOP
    for tt in (3.0, 7.0, 11.0): add(tt, impact(.9, 95, 45), .6); add(tt + .45, snap(500), .7)   # SAI LẦM + dấu ✗
    for tt in (5.0, 9.0, 13.0): add(tt - .1, whoosh(.4), .6); add(tt + .5, click(), .9); add(tt + .55, shimmer(.8), .4)   # dấu ✓
    for i in range(5): add(13.6 + i * .3, snap(800 + 100 * i), .5)   # thẻ công trình bật lên
    add(15.5, whoosh(.5), .7); add(15.9, shimmer(), .5)
    add(19.0, whoosh(.5), .7); add(19.3, shimmer(1.2), .5)
    add(23.0, whoosh(.5), .7); add(24.0, paper(), .7)
    add(27.0, impact(2.0, 60, 28), .9)
elif MODE == 'v1':
    add(0.05, impact(), .9)                       # hook
    add(3.0, impact(1.0, 90, 40), .6)             # cảnh báo
    add(5.4, whoosh(.5), .8); add(5.6, shimmer(), .5)   # giới thiệu
    add(8.2, whoosh(.4), .6); add(9.6, shimmer(), .5)   # số 20
    for tt in (11.2, 12.4, 13.6, 14.8, 16.0): add(tt - .1, whoosh(.3), .45)
    add(17.2, whoosh(.5), .7)
    for tt in (17.8, 18.4, 19.0): add(tt, click(), .8)
    add(21.0, whoosh(.5), .7); add(24.4, whoosh(.5), .7)
    add(27.0, impact(2.0, 60, 28), .9)
else:
    add(0.12, impact(), .9)                      # 2027 bass impact
    add(1.0, paper(), .8)                        # mở giấy
    for i, tt in enumerate(np.linspace(1.15, 2.5, 7)): add(tt, snap(700 + 90 * i), .55)   # lắp ghép mô hình
    add(3.2, shimmer(), .6)                      # tên vàng champagne
    for tt in (6.0, 7.0, 8.0, 9.0, 10.0): add(tt - .12, whoosh(.3), .45)   # chuyển cảnh theo nhịp
    add(12.0, whoosh(.6), .9)                    # xoay người đổi trang phục
    for tt in (14.6, 15.3, 16.0): add(tt, click(), .8)   # 3 dấu tick
    add(17.9, shimmer(1.2), .6)                  # ánh sáng chạy qua số 20
    add(21.0, whoosh(.5), .8)                    # zoom through
    add(23.5, whoosh(1.4), .35)                  # ánh sáng quét before/after
    add(28.1, impact(2.0, 60, 28), 1.0)          # cinematic impact cuối
out = out / max(1e-9, np.abs(out).max()) * .9
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
