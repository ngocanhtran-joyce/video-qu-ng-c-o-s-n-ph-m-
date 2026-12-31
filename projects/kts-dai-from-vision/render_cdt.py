"""Video 60s 'Từ nét vẽ đầu tiên đến chiếc chìa khoá cuối cùng' — cinematic documentary 9:16.
usage: render_cdt.py <cdt_dir> <out.mp4> <hook_face.rgb> [x]"""
import sys, os, json, subprocess, numpy as np, cv2
from PIL import Image
C = sys.argv[1]; OUT = sys.argv[2]; FACE = sys.argv[3]
W, H, FPS = 1080, 1920, 30
SEG = os.path.join(C, "seg"); SRC = os.path.join(C, "src"); TXT = os.path.join(C, "txt")
TL = json.load(open(os.path.join(C, "timeline.json")))  # mốc voice
V = TL["voice"]  # [[start, dur], ...] 11 câu
END = TL["end"]

# ---------- nguồn ----------
class Vid:
    def __init__(s, name, w=W, h=H, speed=1.0, path=None):
        p = path or os.path.join(SEG, name + ".rgb")
        s.m = np.memmap(p, np.uint8, "r"); s.n = s.m.size // (w * h * 3); s.m = s.m.reshape(s.n, h, w, 3)
        s.speed = speed; s.w, s.h = w, h
    def at(s, t, rev=False):
        i = int(t * FPS * s.speed); i = max(0, min(s.n - 1, i))
        return np.asarray(s.m[i])
def img(n): return np.asarray(Image.open(os.path.join(SRC, n)).convert("RGB"))
IM = {}
def still(n):
    if n not in IM: IM[n] = img(n)
    return IM[n]

def fill(im, z=1.0, px=.5, py=.5):
    """phủ kín 9:16 (cắt hai bên), zoom z quanh tâm (px,py)."""
    ih, iw = im.shape[:2]
    s = max(W / iw, H / ih) * z
    nw, nh = iw * s, ih * s
    x = (W - nw) * px; y = (H - nh) * py
    M = np.float32([[s, 0, x], [0, s, y]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR if s > 1 else cv2.INTER_AREA)
_BG = {}
def fit(im, z=1.0, cy=960, key=None):
    """hiện trọn ảnh theo bề ngang, nền là chính ảnh làm mờ tối."""
    ih, iw = im.shape[:2]
    k = key or id(im)
    if k not in _BG:
        sm = cv2.resize(im, (W // 6, int(W // 6 * ih / iw)))
        sm = cv2.GaussianBlur(sm, (0, 0), 6)
        _BG[k] = (fill(sm) * 0.5).astype(np.uint8)
    s = W / iw * z; nw, nh = iw * s, ih * s
    M = np.float32([[s, 0, (W - nw) / 2], [0, s, cy - nh / 2]])
    return cv2.warpAffine(im, M, (W, H), dst=_BG[k].copy(), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)

def rgba(n):
    return np.asarray(Image.open(os.path.join(TXT, n + ".png")).convert("RGBA")).astype(np.float32) / 255
def over(base, t, cx, cy, a):
    if a <= 0: return base
    h, w = t.shape[:2]; x0 = int(cx - w / 2); y0 = int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    sub = t[ya - y0:yb - y0, xa - x0:xb - x0]; al = sub[..., 3:4] * a
    base[ya:yb, xa:xb] = base[ya:yb, xa:xb] * (1 - al) + sub[..., :3] * 255 * al
    return base
ease = lambda x: 0.5 - 0.5 * np.cos(np.pi * np.clip(x, 0, 1))

# ---------- bản vẽ ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
ROW = yy / H
GRID = np.zeros((H, W, 3), np.float32); GRID[:] = (14, 30, 58)
GRID[(yy % 60 < 1.5) | (xx % 60 < 1.5)] = (32, 58, 98)
def blueprint(real, prog):
    g = cv2.cvtColor(real.astype(np.uint8), cv2.COLOR_RGB2GRAY)
    e = cv2.Canny(cv2.GaussianBlur(g, (0, 0), 1.6), 40, 110).astype(np.float32) / 255
    e = cv2.dilate(e, np.ones((2, 2), np.uint8))
    glow = cv2.GaussianBlur(e, (0, 0), 3) * 0.6
    m = np.clip((ROW - (1 - prog * 1.15)) / 0.12, 0, 1)
    a = np.clip(e + glow, 0, 1)[..., None] * m[..., None]
    return GRID * (1 - a) + np.array([200, 228, 255], np.float32) * a

# ---------- màu điện ảnh ----------
VIG = (1 - 0.42 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2, 0, 1))[..., None]
LUT = np.clip((np.linspace(0, 1, 256) - 0.5) * 1.12 + 0.5, 0, 1)
LUT = (LUT * LUT * (3 - 2 * LUT) * 0.35 + LUT * 0.65) * 255
rng = np.random.default_rng(1)
GRAIN = [rng.normal(0, 5, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
def grade(fr, k):
    f = LUT[np.clip(fr, 0, 255).astype(np.uint8)]
    lum = f.mean(axis=2, keepdims=True) / 255
    f = f * 0.9 + lum * 255 * 0.1                      # bớt bão hoà
    f = f + (1 - lum) * np.array([-6, 2, 8]) + lum * np.array([8, 2, -6])  # bóng xanh, sáng cam
    f = f * VIG
    g = cv2.resize(GRAIN[k % 6], (W, H))[..., None]
    return f + g

SUBBAND = (np.clip(1 - np.abs(yy - 1700) / 230, 0, 1) ** 0.7 * 0.5)[..., None]
# ---------- danh sách cảnh ----------
# (bắt đầu, kết thúc, loại, nguồn, tham số)
VD = {n: Vid(n) for n in ["exc", "piles", "kts1", "kts2", "approach", "roof", "rawroom", "pano"]}
FACEV = Vid(None, 900, 1150, path=FACE)
SH = TL["shots"]
TX = {}
def tx(n):
    if n not in TX: TX[n] = rgba(n)
    return TX[n]

def shot_frame(sh, t, u):
    kind = sh["k"]; a = sh.get("a")
    if kind == "vid":
        return VD[a].at(t * sh.get("sp", 1.0) + sh.get("off", 0)).astype(np.float32)
    if kind == "fill":
        z = sh.get("z0", 1.0) + (sh.get("z1", 1.08) - sh.get("z0", 1.0)) * u
        return fill(still(a), z, sh.get("px", .5), sh.get("py", .5)).astype(np.float32)
    if kind == "fit":
        z = sh.get("z", 1.32) + 0.05 * u
        return fit(still(a), z, key=a).astype(np.float32)
    if kind == "bp":     # bản vẽ vẽ dần rồi hiện công trình thật
        real = fit(still(a), 1.32 + 0.03 * u, key=a).astype(np.float32)
        d = sh["d"]
        if sh.get("only"): return blueprint(real, ease(t / (d * 0.8)))
        if t < d * 0.62: return blueprint(real, ease(t / (d * 0.55)))
        m = np.clip((ROW - (1 - ease((t - d * 0.62) / (d * 0.3)) * 1.1)) / 0.05, 0, 1)[..., None]
        return blueprint(real, 1.0) * (1 - m) + real * m
    if kind == "tl":     # time-lapse
        L = sh["list"]; i = min(len(L) - 1, int(t / sh["step"]))
        n = L[i]; im = still(n)
        return (fill(im, 1.04 + 0.02 * ((t % sh["step"]) / sh["step"])) if im.shape[0] > im.shape[1] else fit(im, 1.32, key=n)).astype(np.float32)
    if kind == "wipe":   # before → after, cùng khung
        A = shot_frame(sh["A"], t, u); B = shot_frame(sh["B"], t, u)
        p = ease((t - sh["at"]) / 0.7)
        edge = W * (1 - p)
        m = np.clip((xx - edge) / 6, 0, 1)[..., None]
        out = A * (1 - m) + B * m
        if 0 < p < 1:
            ln = np.exp(-((xx - edge) / 3) ** 2)[..., None]
            out = out * (1 - ln) + 255 * ln
        return out
    if kind == "face":
        f = FACEV.at(t * sh.get("sp", 1.0))
        return fit(f, 1.0 + 0.04 * u, cy=760, key="face").astype(np.float32)
    raise ValueError(kind)

def frame(T, k):
    for i, sh in enumerate(SH):
        if sh["t0"] <= T < sh["t1"]: break
    t = T - sh["t0"]; d = sh["t1"] - sh["t0"]; sh["d"] = d; u = t / d
    fr = shot_frame(sh, t, u)
    # chuyển cảnh mềm 6 khung giữa các phần (đánh dấu x=1)
    if sh.get("x") and t < 0.2 and i > 0:
        p = SH[i - 1]; p["d"] = p["t1"] - p["t0"]
        prev = shot_frame(p, p["d"] - 0.001 + t, 1.0)
        fr = prev * (1 - t / 0.2) + fr * (t / 0.2)
    # hook: tua ngược
    if sh.get("rew"):
        sh2 = {"k": "vid", "a": "approach"}
        rf = VD["approach"].at(max(0, 2.2 - t * 4.4)).astype(np.float32)
        sh3 = still("p08.jpg")
        b = rf if t < d * 0.6 else fill(still(["p06.jpg", "p04.jpg", "p01.jpg"][min(2, int((t - d * .6) / (d * .4 / 3)))])).astype(np.float32)
        sx = 14
        fr = b.copy(); fr[..., 0] = np.roll(b[..., 0], sx, 1); fr[..., 2] = np.roll(b[..., 2], -sx, 1)
        fr = fr * (0.85 + 0.15 * ((yy // 4) % 2)[..., None])
    if sh.get("freeze"):
        fl = 0.7 * max(0, 1 - t / 0.2)
        fr = fr * (1 - fl) + 255 * fl
        g = fr.mean(axis=2, keepdims=True); fr = (fr * 0.55 + g * 0.45) * 1.05
    fr = grade(fr, k)
    # chữ
    for n, a, b, cx, cy in TL["texts"]:
        if a <= T < b:
            al = min(ease((T - a) / 0.35), ease((b - T) / 0.3))
            dy = 18 * (1 - ease((T - a) / 0.5))
            if n.startswith("s") and n[1:].isdigit():
                fr = fr * (1 - SUBBAND * al)
            if n == "end" or n.startswith("c") or n.startswith("h"):
                band = np.clip(1 - np.abs(yy - cy) / (tx(n).shape[0] * 0.9), 0, 1)[..., None] * 0.45 * al
                fr = fr * (1 - band)
            fr = over(fr, tx(n), cx, cy + dy, al)
    return np.clip(fr, 0, 255).astype(np.uint8)

if len(sys.argv) > 4:
    print("tổng", END); sys.exit()
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
N = int(round(END * FPS))
for k in range(N):
    ff.stdin.write(frame(k / FPS, k).tobytes())
    if k % 150 == 0: print(f"{k}/{N}", flush=True)
ff.stdin.close(); ff.wait(); print("xong", N / FPS)
