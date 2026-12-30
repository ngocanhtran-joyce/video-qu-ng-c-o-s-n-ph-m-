"""Dựng video 'Từ bản vẽ thành biệt thự thật' — Villa Thúy Đương. Chạy: python3 -I render.py <img_dir> <txt_dir> <out.mp4>"""
import sys, subprocess, numpy as np, cv2
from PIL import Image, ImageFilter

IMG, TXT, OUT = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
BEAT = float(sys.argv[6]) if len(sys.argv) > 6 else 0.5

# (ảnh, số beat, pan p0->p1, zoom z0->z1, kiểu bản vẽ)
import os, re
IMGDIR = sys.argv[1]
def files(d):
    fs = [f for f in os.listdir(os.path.join(IMGDIR, d)) if f.lower().endswith(".jpg")]
    return [d + "/" + f for f in sorted(fs, key=lambda x: int(re.findall(r"\d+", x)[-1]))]
def chunks(lst):
    """chia thành bộ 3, phần lẻ chia thành bộ 2 (không để ảnh đơn)"""
    n = len(lst); k3 = n // 3; r = n - 3 * k3
    if r == 1: k3 -= 1; r += 3
    out = [tuple(lst[3 * i:3 * i + 3]) for i in range(k3)]
    rest = lst[3 * k3:]
    out += [tuple(rest[i:i + 2]) for i in range(0, len(rest), 2)]
    return out
PROJ = [("thuyduong", "thuyduong/thuyduong17.jpg", "c1", "l1"), ("lacerise", "lacerise/lacerise4.jpg", "c2", "l2"),
        ("mstrinh", "mstrinh/mstrinh4.jpg", "c3", "l3"), ("amy", "amy/amy11.jpg", "c4", "l4"),
        ("omsua", "omsua/omsua7.jpg", "c5", "l5"), ("nhakhoa", "nhakhoa/nhakhoa8.jpg", "c6", "l6")]
SHOTS = [
    ("PHOTO", 10, (.5, .5), (1.0, 1.08), "photo"),
    ("CHIBI_SCENE", 4, (.5, .5), (1.0, 1.22), "scene"),
]
CARD = []; LABEL = []
for d, hero, c, l in PROJ:
    i0 = len(SHOTS)
    SHOTS.append((hero, 5, (.4, .6), (1.0, 1.05), "short"))
    rest = [f for f in files(d) if f != hero]
    for g in chunks(rest):
        SHOTS.append((g, 3 if len(g) == 3 else 2, (.5, .5), (1.0, 1.0), "grid"))
    CARD.append((i0, c)); LABEL.append((i0 + 1, len(SHOTS), l))
I_TET = len(SHOTS)
HERO_NO = {i: k + 1 for k, (i, c) in enumerate(CARD)}
SHOTS += [("TET", 21, (.5, .5), (1.0, 1.06), "still"), ("CLIP", 23, (.5, .5), (1.0, 1.0), "clip")]
_st = np.cumsum([0] + [x[1] for x in SHOTS])
S0 = lambda i: _st[i] * BEAT
TEXTS = [("hookC", 0.0, S0(1), 230), ("nametag", 0.5, S0(1), 1745)] + \
        [(c, S0(i), S0(i + 1), 330) for i, c in CARD] + \
        [(l, S0(a), S0(b), 95) for a, b, l in LABEL] + \
        [("welcome", S0(I_TET), S0(I_TET) + 5.0, 330), ("invite", S0(I_TET) + 5.0, S0(I_TET + 1), 300)]
CHIBI_ON = []
if __name__ == "__main__" and len(sys.argv) > 10:
    print("ảnh:", sum(len(x[0]) if isinstance(x[0], tuple) else 1 for x in SHOTS[2:I_TET]), "dự án bắt đầu:", [round(S0(i), 2) for i, c in CARD],
          "tết", round(S0(I_TET), 2), "cta", round(S0(I_TET + 1), 2), "tổng", round(S0(len(SHOTS)), 2)); sys.exit()
PX, PY = 351, 1431  # đầu bút chạm bản vẽ
CHIBI = np.asarray(Image.open(sys.argv[4]).convert("RGBA"))
SCENE = np.asarray(Image.open(sys.argv[5]).convert("RGB"))
EXTRA = {"TET": np.asarray(Image.open(sys.argv[7]).convert("RGB")), "PHOTO": np.asarray(Image.open(sys.argv[8]).convert("RGB"))}
HOOKF = np.fromfile(os.environ["HOOK"], np.uint8).reshape(-1, int(os.environ.get("HOOKH", 930)), int(os.environ.get("HOOKW", 980)), 3) if os.environ.get("HOOK") else None
CLIPF = np.fromfile(sys.argv[9], np.uint8).reshape(-1, 646, 646, 3); EXTRA["CLIP"] = CLIPF[0]
_ys, _xs = np.where(CHIBI[..., 3] > 10)
CHIBI = CHIBI[_ys.min():_ys.max() + 1, _xs.min():_xs.max() + 1]
def chibi_img(h):
    w = int(CHIBI.shape[1] * h / CHIBI.shape[0])
    return cv2.resize(CHIBI, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
CH_S = chibi_img(380); CH_L = chibi_img(760)
def put(base, im, cx, by, alpha, scale=1.0):
    if alpha <= 0: return base
    if scale != 1.0:
        im = cv2.resize(im, (max(1, int(im.shape[1] * scale)), max(1, int(im.shape[0] * scale))))
    h, w = im.shape[:2]; x0 = int(cx - w / 2); y0 = int(by - h)
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return base
    sub = im[ya - y0:yb - y0, xa - x0:xb - x0]
    a = sub[..., 3:4] * alpha
    base[ya:yb, xa:xb] = base[ya:yb, xa:xb] * (1 - a) + sub[..., :3] * 255 * a
    return base
def pop(x):  # bật lên có nảy
    x = np.clip(x, 0, 1); return 1 + 0.12 * np.sin(x * np.pi * 2.2) * (1 - x) if x < 1 else 1.0

def load(n):
    if isinstance(n, tuple): return [load(x) for x in n]
    if n in EXTRA: return EXTRA[n]
    if n == "CHIBI_SCENE": return SCENE
    return np.asarray(Image.open(f"{IMG}/{n}").convert("RGB"))

def rgba(n):
    return np.asarray(Image.open(f"{TXT}/{n}.png").convert("RGBA")).astype(np.float32) / 255

CY = 1010  # tâm dọc của ảnh trong khung
_BG = {}
def background(img):
    """Nền: chính ảnh đó phóng kín khung, làm mờ và tối."""
    k = id(img)
    if k not in _BG:
        ih, iw = img.shape[:2]; sc = max(W / iw, H / ih) / 4
        sm = cv2.resize(img, (int(iw * sc) + 1, int(ih * sc) + 1), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), 9)
        y0 = (sm.shape[0] - H // 4) // 2; x0 = (sm.shape[1] - W // 4) // 2
        sm = sm[y0:y0 + H // 4, x0:x0 + W // 4]
        _BG[k] = (cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.42).astype(np.uint8)
    return _BG[k]

def crop(img, p, z):
    """Hiện TRỌN ảnh theo bề ngang (không cắt thiết kế), zoom nhẹ z, nền mờ."""
    ih, iw = img.shape[:2]
    z = 1 + (z - 1) * 0.5  # zoom rất nhẹ để gần như không mất mép ảnh
    s = W / iw * z; nw, nh = iw * s, ih * s
    x = (W - nw) * p; y = CY - nh / 2
    M = np.float32([[s, 0, x], [0, s, y]])
    return cv2.warpAffine(img, M, (W, H), dst=background(img).copy(), flags=cv2.INTER_AREA,
                          borderMode=cv2.BORDER_TRANSPARENT)

def crop_full(img, p, z):
    ih, iw = img.shape[:2]
    ch = ih / z; cw = ch * 9 / 16
    if cw > iw: cw = iw; ch = cw * 16 / 9
    x = (iw - cw) * p; y = (ih - ch) / 2
    M = np.float32([[W / cw, 0, -x * W / cw], [0, H / ch, -y * H / ch]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if W / cw < 1 else cv2.INTER_LINEAR)

_GC = {}
def grid(imgs, t, si):
    """2–3 ảnh xếp chồng, mỗi ảnh hiện trọn, trượt vào lần lượt."""
    fr = GRIDBG.copy()
    n = len(imgs); top, bot, gap = 170, 1890, 16
    sh = (bot - top - gap * (n - 1)) / n
    for i, im in enumerate(imgs):
        key = (si, i)
        if key not in _GC:
            ih, iw = im.shape[:2]; sc = min((W - 48) / iw, sh / ih)
            sm = cv2.resize(im, (int(iw * sc), int(ih * sc)), interpolation=cv2.INTER_AREA)
            sm = cv2.copyMakeBorder(sm, 3, 3, 3, 3, cv2.BORDER_CONSTANT, value=(240, 228, 200))
            _GC[key] = sm
        sm = _GC[key]; h, w = sm.shape[:2]
        a = ease((t - i * 0.07) / 0.2)
        if a <= 0: continue
        cx = W / 2 + (1 - a) * W * (0.7 if (i + si) % 2 else -0.7)
        cy = top + i * (sh + gap) + sh / 2
        x0, y0 = int(cx - w / 2), int(cy - h / 2)
        xa, xb = max(0, x0), min(W, x0 + w)
        if xa < xb: fr[y0:y0 + h, xa:xb] = sm[:, xa - x0:xb - x0]
    return fr

# nền bản vẽ: xanh blueprint + lưới
BP = np.zeros((H, W, 3), np.float32); BP[:] = (11, 52, 102)
for g, a in ((40, 0.10), (200, 0.22)):
    BP[::g, :] += 255 * a; BP[:, ::g] += 255 * a
    BP[1::g, :] += 255 * a * (g == 200); BP[:, 1::g] += 255 * a * (g == 200)
yy, xx = np.mgrid[0:H, 0:W]
BP *= (1 - 0.35 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)[..., None] * 2)
BP = np.clip(BP, 0, 255)
GRIDBG = (BP * 0.45).astype(np.uint8)
LINE = np.array([225, 242, 255], np.float32)
ROW = np.linspace(0, 1, H, dtype=np.float32)[:, None]  # 0 trên, 1 dưới

def blueprint(frame, prog):
    """Nét vẽ hiện dần từ dưới lên (prog 0..1)."""
    sm = cv2.resize(frame, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    g = cv2.GaussianBlur(cv2.cvtColor(sm, cv2.COLOR_RGB2GRAY), (3, 3), 0)
    e = cv2.Canny(g, 60, 140)
    e = cv2.resize(e, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    glow = cv2.GaussianBlur(e, (0, 0), 3) * 0.8
    m = np.clip((ROW - (1 - prog * 1.15)) / 0.15, 0, 1)
    a = np.clip(e + glow, 0, 1)[..., None] * m[..., None]
    return BP * (1 - a) + LINE * a

def reveal(bp, real, q):
    """Công trình thật mọc lên từ dưới, có vệt sáng ở ranh giới."""
    edge = 1 - q * 1.1
    m = np.clip((ROW - edge) / 0.04, 0, 1)[..., None]
    out = bp * (1 - m) + real * m
    band = np.exp(-((ROW - edge) / 0.012) ** 2)[..., None] * (q < 1) * 0.9
    return out * (1 - band) + np.array([255, 236, 190], np.float32) * band

def grade(f):
    f = f.astype(np.float32)
    gray = f.mean(2, keepdims=True)
    f = gray + (f - gray) * 1.08
    return (f - 128) * 1.04 + 128 + 3

def over(base, t, y, alpha):
    if alpha <= 0: return base
    h, w = t.shape[:2]; x0 = (W - w) // 2; y0 = int(y - h / 2)
    a = t[..., 3:4] * alpha
    base[y0:y0 + h, x0:x0 + w] = base[y0:y0 + h, x0:x0 + w] * (1 - a) + t[..., :3] * 255 * a
    return base

ease = lambda x: 0.5 - 0.5 * np.cos(np.pi * np.clip(x, 0, 1))
TX = {n: rgba(n) for n, *_ in TEXTS}; TX["cta"] = rgba("cta"); TX["board"] = rgba("board")
BPT = {i: rgba(f"bp{i}") for i in range(1, 31)}
TOP = np.clip(1 - ROW / 0.42, 0, 1)[..., None] ** 1.5 * 0.55  # tối nhẹ phía trên cho dễ đọc chữ

total = sum(s[1] for s in SHOTS) * BEAT
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                       "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
t0 = 0.0; cache = {}
FROM = int(os.environ.get("FROM", "0"))
for si, (name, nb, (p0, p1), (z0, z1), kind) in enumerate(SHOTS):
    if os.environ.get("TO") and si > int(os.environ["TO"]): break
    if si < FROM:
        t0 += nb * BEAT; continue
    if si == FROM and FROM: print("start_frame", int(round(t0 * FPS)), flush=True)
    img = cache.setdefault(name, load(name)) if not isinstance(name, tuple) else load(name); dur = nb * BEAT
    nfr = int(round((t0 + dur) * FPS)) - int(round(t0 * FPS))
    for k in range(nfr):
        t = k / FPS; u = t / dur
        punch = 1 + 0.05 * max(0, 1 - k / 6) if si else 1
        if kind == "scene":
            z = 1 + 0.45 * ease(u) ** 1.6
            M = np.float32([[z, 0, PX * (1 - z)], [0, z, PY * (1 - z)]])
            real = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)
        elif kind == "grid":
            real = grid(img, t, si).astype(np.float32)
        elif kind == "photo" and HOOKF is not None:
            hf = HOOKF[min(len(HOOKF) - 1, k)]
            sm = cv2.GaussianBlur(cv2.resize(hf, (W // 4, H // 4)), (0, 0), 9)
            real = cv2.resize(sm, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) * 0.42
            zz = 1 + 0.04 * u; fw = int(W * zz); fh = int(hf.shape[0] * fw / hf.shape[1])
            fg = cv2.resize(hf, (fw, fh), interpolation=cv2.INTER_CUBIC).astype(np.float32)
            y0h = CY - fh // 2; x0h = (W - fw) // 2
            xa = max(0, x0h); real[y0h:y0h + fh, xa:xa + min(W, fw)] = fg[:, xa - x0h:xa - x0h + min(W, fw)]
        elif kind == "clip":
            cf = CLIPF[min(len(CLIPF) - 1, int(u * (len(CLIPF) - 1)))]
            bgc = cv2.GaussianBlur(cv2.resize(cf, (W // 4, int(W // 4 * 1.0))), (0, 0), 8)
            real = (cv2.resize(bgc, (H, H))[:, (H - W) // 2:(H - W) // 2 + W].astype(np.float32) * 0.38)
            fw = 1000; fgi = cv2.resize(cf, (fw, fw), interpolation=cv2.INTER_CUBIC).astype(np.float32)
            y0c = 110; x0c = (W - fw) // 2
            real[y0c - 6:y0c + fw + 6, x0c - 6:x0c + fw + 6] = (246, 213, 142)
            real[y0c:y0c + fw, x0c:x0c + fw] = fgi
        elif kind in ("still", "cta"):
            real = crop_full(img, .5, z0 + (z1 - z0) * u).astype(np.float32)
        else: real = crop(img, p0 + (p1 - p0) * ease(u), (z0 + (z1 - z0) * u) * punch).astype(np.float32)
        if kind == "long":  draw, rev = (0.0, 1.5), (1.5, 2.1)
        elif kind == "mid": draw, rev = (0.0, 0.8), (0.8, 1.3)
        elif kind in ("end", "scene", "teaser", "flash", "still", "cta", "grid", "photo", "clip"): draw, rev = None, None
        else:               draw, rev = (0.0, 0.28), (0.28, 0.55)
        if draw and t < rev[1]:
            bp = blueprint(real.astype(np.uint8), 0.25 + 0.75 * ease((t - draw[0]) / (draw[1] - draw[0])) if kind == "long" else ease(t / draw[1]))
            fr = reveal(bp, grade(real), ease((t - rev[0]) / (rev[1] - rev[0]))) if t >= rev[0] else bp
            if t < rev[0] + 0.05:
                fr = over(fr, BPT[HERO_NO.get(si, 1)], 1560, 1.0)
        else:
            fr = grade(real)
        g = t0 + t
        if kind == "teaser":
            # kết quả trước: zoom giật nhanh, rồi tua ngược thành bản vẽ (biến mất từ trên xuống)
            zz = 1 + 0.25 * (1 - ease(t / 0.35))
            real = crop(img, .5, zz).astype(np.float32)
            fr = grade(real)
            back = (t - 0.95) / 0.5
            if back > 0:
                fr = reveal(blueprint(real.astype(np.uint8), 1.0), fr, 1 - ease(back))
        if kind == "scene":
            # vòng sáng lan ra từ chỗ bút chạm bản vẽ, rồi trắng loá chuyển sang bản vẽ
            r = max(0.0, (t - 1.2) / 0.8)
            if r > 0:
                cx, cy = PX, PY
                d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
                ring = np.exp(-((d - r * 900) / 60) ** 2)[..., None] * 0.8 + np.exp(-(d / (120 + r * 500)) ** 2)[..., None] * r
                fr = fr * (1 - np.clip(ring, 0, 1)) + np.array([255, 240, 200], np.float32) * np.clip(ring, 0, 1)
        if kind == "still":
            zz = z0 + (z1 - z0) * u; bx = W / 2 + (793 - W / 2) * zz; byy = H / 2 + (1080 - H / 2) * zz
            bt = TX["board"]
            if zz != 1: bt = cv2.resize(bt, (int(bt.shape[1] * zz), int(bt.shape[0] * zz)))
            fr = put(fr, bt, bx, byy + bt.shape[0] / 2, ease((t - 0.6) / 0.4), pop((t - 0.6) / 0.7))
        if kind == "clip":
            fr = over(fr, TX["cta"], 1420, ease((t - 0.3) / 0.5))
        if kind == "cta":
            fr = fr * (1 - TOP * 1.3)
            fr = over(fr, TX["cta"], 360, ease((t - 0.15) / 0.4))
        if kind == "end":
            d = ease(t / 0.5) * 0.55
            fr = fr * (1 - d)
            fr = over(fr, TX["end"], 720, ease((t - 0.25) / 0.35))
            fr = put(fr, CH_L, W / 2, H - 60, ease((t - 0.1) / 0.3), pop((t - 0.1) / 0.6))
            back = (t - (dur - 0.6)) / 0.6  # vòng lặp: quay về bản vẽ như khung đầu
            if back > 0:
                bp = blueprint(real.astype(np.uint8), 0.25)
                fr = reveal(bp, fr, 1 - ease(back))
        else:
            vis = [(n, a, b, y) for n, a, b, y in TEXTS if a <= g < b]
            if kind != "clip" and any(not n.startswith('l') for n, *_ in vis): fr = fr * (1 - TOP) + 0 * TOP
            for n, a, b, y in vis:
                al = 1.0 if (n.startswith("hook") and g < 0.2) else min(ease((g - a) / 0.25), ease((b - g) / 0.2))
                fr = over(fr, TX[n], y + 30 * (1 - ease((g - a) / 0.25)) * (not n.startswith("hook")), al)
        for a, b in CHIBI_ON:
            if a <= g < b and kind not in ("end", "cta", "still", "grid"):
                al = min(ease((g - a) / 0.2), ease((b - g) / 0.2))
                slide = 260 * (1 - ease((g - a) / 0.35))
                fr = put(fr, CH_S, 170 - slide, H - 20, al, pop((g - a) / 0.6))
        ff.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    t0 += dur
    print(f"cảnh {si + 1}/{len(SHOTS)}", flush=True)
ff.stdin.close(); ff.wait()
print("tổng", total)
