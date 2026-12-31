"""Video nhìn lại 2026 — Lương Thuận BMA. Dựng theo nhịp nhạc.
usage: python3 projects/2026/dung.py [--tieng = chỉ làm lại tiếng] [--nhacB = bản nhạc B, ra final_B.mp4]   (đọc work/2026/{fb,src,img,mus}, ra work/2026/final.mp4)"""
import subprocess, sys, math, os, glob
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W = f"{R}/work/2026"
B = 60 / 140          # 1 nhịp (140 BPM)
# nhạc: (file, giây bắt đầu, co giãn về 140 BPM, chỉnh dB). Bắt đầu sao cho đoạn bùng lên rơi đúng chương "Về đích"
NHAC = {"A": ("801", 24.42, 1, -2.5), "B": ("508", 19.07, 140 / 138.98, -5.5)}
BAN = "B" if "--nhacB" in sys.argv else "A"; MF, M0, MT, GM = NHAC[BAN]
FPS, VW, VH = 30, 1080, 1920
F = f"{R}/.cache/fonts/ttf/"
GOLD, WHITE = (255, 205, 84), (255, 255, 255)

# (file, bắt đầu, số nhịp, tuỳ chọn)  z = phóng, cx/cy = tâm khung, cx2 = lia tới, tit = tiêu đề chương, cap = chú thích
S = [
 ("src/IMG_4016", 0.45, 4, dict(hook=1, z=1.3, cy=.42)), ("img/portrait.jpg", 0, 4, dict(cy=.42, hook=1)),
 ("fb/c4_namsan", 4.4, 1, {}), ("src/IMG_1212", 12.2, 1, {}), ("fb/d4_nhaxuong", 33.3, 1, {}),
 ("src/IMG_2185", 3.2, 1, {}), ("src/IMG_3114", 0.5, 2, {}), ("src/IMG_3541", 9.0, 2, {}),
 # Tháng 1
 ("src/IMG_4913", 19.5, 4, dict(tit=("THÁNG 1", "Chạy công trình trước Tết"))),
 ("src/IMG_4918", 5.0, 3, {}), ("src/IMG_5060", 5.5, 3, {}), ("src/IMG_5070", 26, 2, {}),
 # Tháng 2
 ("fb/a2_banhchung", 12.2, 4, dict(tit=("THÁNG 2", "Tết & khởi động năm"))), ("fb/a2_banhchung", 22.95, 2, {}),
 ("fb/a1_28tet", 6.88, 3, {}), ("fb/a3_thantai", 1.45, 4, {}), ("fb/a3_thantai", 20.0, 3, {}),
 # Đối tác  (các clip m*: phóng vào người để khung không dính logo / dải chân trang BNI)
 ("img/tan1.jpg", 0, 4, dict(cx=.36, cx2=.62, tit=("KẾT NỐI", "Gặp gỡ đối tác"))),
 ("img/k1.jpg", 0, 4, dict(cx=.40, cx2=.64)), ("img/k2.jpg", 0, 3, {}), ("img/tan2.jpg", 0, 3, dict(cx=.27, cx2=.70)),
 ("fb/m3_0211", 9.5, 3, dict(z=1.85, cx=.476, cy=.338, pin=(724, 1512))), ("src/1K354B6RK", 1, 3, dict(z=1.25, cy=.55, cap="Đội ngũ Lương Thuận BMA")),
 # Mùa công trình
 ("fb/c1_chayxe", 22.0, 4, dict(z=1.05, cy=.56, tit=("THÁNG 3 – 5", "Vào mùa công trình"))),
 ("fb/c1_chayxe", 3.2, 4, {}), ("fb/c2_epoxyxanhla", 23.6, 3, {}),
 ("fb/c3_hamxe", 34, 2, dict(z=1.45, cy=.345)), ("fb/c3_hamxe", 44.9, 4, dict(z=1.45, cy=.345, cap="Hầm xe 2.400m epoxy")),
 ("fb/c4_namsan", 1.0, 4, {}), ("fb/c4_namsan", 4.1, 3, {}),
 # Tăng tốc
 ("fb/d1_quannui", 14.2, 4, dict(tit=("THÁNG 9 – 11", "Tăng tốc"))),
 ("fb/d2_betongdat", 25, 3, {}), ("fb/d3_ks9tang", 1.0, 3, {}), ("fb/d3_ks9tang", 34, 2, {}),
 ("src/IMG_1181", 1.2, 3, {}), ("src/IMG_1212", 11.6, 3, {}),
 ("fb/d4_nhaxuong", 0.4, 2, {}), ("fb/d4_nhaxuong", 33.1, 3, {}),
 ("src/IMG_2185", 2.6, 3, dict(cap="Chống thấm giữa trời mây")), ("src/IMG_3089", 14.0, 2, {}),
 ("src/IMG_3114", 0.3, 3, dict(cap="Sân bóng rổ & pickleball")), ("fb/d6_santhethao", 2.2, 2, {}), ("fb/d6_santhethao", 17.85, 3, {}),
 # Sân khấu
 ("fb/s1_showcase", 36.9, 4, dict(wide=1, tit=("SHOWCASE THÁNG 9", "Đứng trên sân khấu"))),
 ("fb/s1_showcase", 439.5, 4, dict(cx=.41)), ("img/k3.jpg", 0, 4, dict(cx=.415, cx2=.43, cap="Nhà tài trợ Kim Cương")), ("img/portrait.jpg", 0, 3, dict(cy=.42, z=1.05)),
 ("fb/m1_2312", 5.80, 9, dict(voice=1, z=1.85, cx=.476, cy=.338)),
 # Về đích
 ("fb/e1_rap", 8.2, 4, dict(tit=("THÁNG 12", "Về đích"))), ("fb/e1_rap", 15.4, 4, {}),
 ("src/Video_277264", 1.0, 4, dict(cap="Xuất kho cuối năm")), ("fb/e2_selfie", 8.6, 2, {}),
 ("src/IMG_3467", 11.3, 4, dict(cap="Epoxy xưởng VinFast")), ("src/IMG_3524", 28.4, 4, {}), ("src/IMG_3541", 6.4, 4, {}),
 # Kết
 ("fb/d5_chongtham", 27.9, 2, {}),
 ("src/IMG_3089", 0.5, 12, dict(end=1)),
 ("fb/e1_rap", 21.9, 8, dict(logo=1)),
]
SUB = [(0.05, 1.45, "Đối với năm sắp tới"), (1.45, 3.55, "bên em sẽ ra nhiều\ngiải pháp hơn")]

def find(p):
    if "." in os.path.basename(p): return f"{W}/{p}"
    g = sorted(glob.glob(f"{W}/{p}*")); assert g, p; return g[0]

def va(im, x, y, w, h, dx, dy):
    """vá ô (x,y,w,h) bằng vải bên cạnh (lệch dx,dy), viền mềm, khớp độ sáng"""
    a = im[y:y+h, x:x+w].astype(np.float32); b = im[y+dy:y+dy+h, x+dx:x+dx+w].astype(np.float32)
    m = np.zeros((h, w), np.float32); m[6:-6, 6:-6] = 1; m = cv2.GaussianBlur(m, (0, 0), 3)[..., None]
    e = np.ones((h, w), bool); e[6:-6, 6:-6] = False; b = b + np.median(a[e], 0) - np.median(b[e], 0)
    return np.clip(a * (1 - m) + b * m, 0, 255).astype(np.uint8)

def frames(n, p, st, o):
    """trả về n khung 9:16 rộng dư (1188x2112) để phóng / lia không vỡ"""
    f = find(p); w, h = 1134, 2016
    if f.endswith(".jpg"):
        im = cv2.imread(f)
        if "portrait" in p:   # xoá huy hiệu BNI trên ve áo
            im[1000:1050, 768:824] = va(im, 768, 1000, 56, 50, 0, 52)
        H, Wd = im.shape[:2]; z = o.get("z", 1); ch = H / z; cw = ch * 9 / 16
        if cw > Wd: cw = Wd; ch = cw * 16 / 9
        out = []
        for i in range(n):
            t = i / max(1, n - 1); t = t * t * (3 - 2 * t); cx = o.get("cx", .5); cx = cx + (o.get("cx2", cx) - cx) * t
            x = min(max(cx * Wd, cw / 2), Wd - cw / 2); y = min(max(o.get("cy", .5) * H, ch / 2), H - ch / 2)
            A = np.float32([[w / cw, 0, (cw / 2 - x) * w / cw], [0, h / ch, (ch / 2 - y) * h / ch]])
            out.append(cv2.warpAffine(im, A, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
        return out
    if o.get("wide"):
        vf = f"split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=40:3,eq=brightness=-0.25[bg];[b]crop=ih*1.18:ih:iw*0.17:0,scale={w}:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)*0.42"
    else:
        z = o.get("z", 1)
        vf = (f"crop=w='min(iw,ih*9/16)/{z}':h='min(ih,iw*16/9)/{z}':"
              f"x='max(0,min(iw-ow,iw*{o.get('cx',.5)}-ow/2))':y='max(0,min(ih-oh,ih*{o.get('cy',.5)}-oh/2))',scale={w}:{h}:flags=lanczos")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(st), "-i", f, "-t", str(n / FPS + .3), "-an", "-filter_complex", f"[0:v]fps={FPS},{vf},format=bgr24", "-f", "rawvideo", "-"], capture_output=True)
    a = np.frombuffer(raw.stdout, np.uint8); a = a[:len(a) // (w * h * 3) * (w * h * 3)].reshape(-1, h, w, 3); assert len(a), (p, raw.stderr[-300:])
    out = [a[min(i, len(a) - 1)] for i in range(n)]
    if "pin" in o:   # bám theo huy hiệu nhỏ trên ve áo và vá bằng vải bên cạnh
        x, y = o["pin"]; T = out[0][y-28:y+28, x-36:x+36].copy(); R_ = []
        for g in out:
            Z = g[y-68:y+68, x-76:x+76]; _, _, _, m = cv2.minMaxLoc(cv2.matchTemplate(Z, T, cv2.TM_CCOEFF_NORMED))
            x, y = x - 76 + m[0] + 36, y - 68 + m[1] + 28; g = g.copy(); g[y-28:y+28, x-36:x+36] = va(g, x - 36, y - 28, 72, 56, 0, 54); R_.append(g)
        out = R_
    return out

def font(n, s): return ImageFont.truetype(F + n, s)
OS, BV, PH = "Oswald-Bold.ttf", "BeVietnamPro-Bold.ttf", "PatrickHand-Regular.ttf"
def layer(items, grad=None):
    """items: (text, font, size, màu, y, canh, x)"""
    im = Image.new("RGBA", (VW, VH)); sh = Image.new("RGBA", (VW, VH))
    if grad:
        y0, y1, a = grad; g = np.zeros((VH, VW, 4), np.uint8); yy = np.arange(VH)
        g[..., 3] = (np.interp(yy, [y0, (y0 + y1) / 2, y1], [0, a, a * .75]) * (yy >= y0))[:, None]; g[y1:, :, 3] = int(a * .75)
        sh = Image.fromarray(g)
    ds = Image.new("RGBA", (VW, VH)); d1 = ImageDraw.Draw(ds); d = ImageDraw.Draw(im)
    for it in items:
        if it[0] == "bar": d.rounded_rectangle(it[1], 8, fill=it[2]); continue
        t, fn, s, c, y, al, x = it; ft = font(fn, s)
        while max(d.textlength(l, font=ft) for l in t.split("\n")) > 960: s -= 4; ft = font(fn, s)
        for q, l in enumerate(t.split("\n")):
            X = x if al == "l" else VW / 2; an = "ls" if al == "l" else "ms"; Y = y + q * s * 1.22
            d1.text((X + 2, Y + 5), l, font=ft, fill=(0, 0, 0, 210), anchor=an, stroke_width=4, stroke_fill=(0, 0, 0, 170)); d.text((X, Y), l, font=ft, fill=c + (255,), anchor=an)
    ds = ds.filter(ImageFilter.GaussianBlur(7)); out = Image.alpha_composite(Image.alpha_composite(sh, ds), im)
    a = np.asarray(out).astype(np.float32); return a[..., 2::-1].copy(), a[..., 3:] / 255
def tit_layer(a, b):
    lines = b.upper().split(" "); s = b.upper(); f = font(OS, 112); d = ImageDraw.Draw(Image.new("L", (1, 1)))
    if d.textlength(s, font=f) > 900:
        k = min(range(1, len(lines)), key=lambda i: max(d.textlength(" ".join(lines[:i]), font=f), d.textlength(" ".join(lines[i:]), font=f)))
        s = " ".join(lines[:k]) + "\n" + " ".join(lines[k:])
    n = s.count("\n"); y = 1520 - n * 137
    return layer([("bar", (70, y - 175, 82, 1535 + 10), GOLD + (255,)), (a, BV, 50, GOLD, y - 128, "l", 112), (s, OS, 112, WHITE, y, "l", 110)], (1000, 1500, 150))
def put(fr, L, al, dx=0, dy=0):
    if al <= 0: return fr
    c, a = L; ys = np.where(a.max((1, 2)) > 0)[0]
    if dx or dy:
        A = np.float32([[1, 0, dx], [0, 1, dy]]); c = cv2.warpAffine(c, A, (VW, VH)); a = cv2.warpAffine(a, A, (VW, VH))[..., None]
        ys = np.where(a.max((1, 2)) > 0)[0]
    y0, y1 = ys[0], ys[-1] + 1; al = min(1, al); f = fr[y0:y1].astype(np.float32); m = a[y0:y1] * al
    fr[y0:y1] = (f * (1 - m) + c[y0:y1] * m).astype(np.uint8); return fr
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3

cuts = [0]
for s in S: cuts.append(cuts[-1] + s[2])
fr_of = [round(c * B * FPS) for c in cuts]; N = fr_of[-1]; DUR = N / FPS
HOOK = layer([("LƯƠNG THUẬN BMA", BV, 50, GOLD, 1500, "c", 0), ("NHÌN LẠI 2026", OS, 176, WHITE, 1676, "c", 0), ("một năm chạy hết mình", PH, 72, GOLD, 1768, "c", 0)], (1330, 1650, 175))
END = [layer([("CẢM ƠN 2026", OS, 150, WHITE, 1420, "c", 0)], (1150, 1550, 150)),
       layer([("Cảm ơn anh em, đối tác và quý khách", PH, 62, WHITE, 1515, "c", 0)]), layer([("2027 — ĐI TIẾP!", OS, 118, GOLD, 1665, "c", 0)])]
SUBL = [layer([(t, BV, 66, WHITE, 1570, "c", 0)]) for _, _, t in SUB]

def shot(k):
    p, st, _, o = S[k]; n = fr_of[k + 1] - fr_of[k]; src = frames(n, p, st, o); out = []
    T = tit_layer(*o["tit"]) if "tit" in o else None; C = None
    if "cap" in o:
        x1 = 118 + ImageDraw.Draw(Image.new("L", (1, 1))).textlength(o["cap"], font=font(BV, 50))
        C = layer([("bar", (70, 1518, 80, 1582), GOLD + (255,)), (o["cap"], BV, 50, WHITE, 1568, "l", 104)], (1300, 1560, 110))
    for i in range(n):
        t = i / FPS; u = i / max(1, n - 1)
        q = 1 + .035 * (u if k % 2 else 1 - u) + .05 * (1 - ease(t / .28)) * (k > 0)   # trôi chậm + nhún theo phách
        q = 1 if o.get("voice") or o.get("logo") else q; q = min(1.05 * 1.03, q); w, h = 1134 / q, 2016 / q
        A = np.float32([[VW / w, 0, -(1134 - w) / 2 * VW / w], [0, VH / h, -(2016 - h) / 2 * VH / h]])
        f = cv2.warpAffine(src[i], A, (VW, VH), flags=cv2.INTER_AREA if q < 1 else cv2.INTER_LINEAR)
        if T is not None:
            fl = 1 - t / .2
            if fl > 0: f = cv2.addWeighted(f, 1 - .55 * fl, np.full_like(f, 255), .55 * fl, 0)
            f = put(f, T, ease(t / .25), int(-70 * (1 - ease(t / .35))))
        if C is not None: f = put(f, C, ease(t / .2), int(-50 * (1 - ease(t / .3))))
        if o.get("hook"): f = put(f, HOOK, 1)
        if o.get("end"):
            for j, L in enumerate(END):
                x = (t - .3 - j * B * 2) / .35
                f = put(f, L, ease(x), 0, int(40 * (1 - ease(x))))
        if o.get("voice"):
            for (a, b, _), L in zip(SUB, SUBL):
                if a <= t < b: f = put(f, L, 1)
        if o.get("logo") and u > .75: f = (f * (1 - (u - .75) * 4)).astype(np.uint8)
        out.append(f)
    return out

def main():
    print("cảnh", len(S), "dài %.2fs" % DUR)
    for k, s in enumerate(S): print(f"{cuts[k]*B:6.2f} {s[0]}")
    vo = next(cuts[k] * B for k, s in enumerate(S) if s[3].get("voice")); vlen = 3.55
    au = "--tieng" in sys.argv
    vin = ["-i", f"{W}/final.mp4"] if au else ["-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{VW}x{VH}", "-r", "30", "-i", "-"]
    out = f"{W}/final_moi.mp4"
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", *vin,
        "-ss", str(M0), "-i", f"{W}/mus/{MF}.mp3", "-ss", "5.80", "-t", str(vlen), "-i", find("fb/m1_2312"), "-filter_complex",
        ("" if au else f"[0:v]eq=saturation=1.05:contrast=1.02,format=yuv420p[v];") +
        f"[2:a]highpass=f=90,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3,loudnorm=I=-13:TP=-1.5,aresample=48000,afade=t=out:st={vlen-.12}:d=0.12,adelay={int(vo*1000)}|{int(vo*1000)},apad=whole_dur={DUR}[vc];"
        f"[1:a]aresample=48000,atempo={MT},volume={GM}dB,volume='1-0.86*clip((t-{vo-.25})/0.25,0,1)*clip(({vo+vlen+.2}-t)/0.3,0,1)':eval=frame,afade=t=in:d=0.04,afade=t=out:st={DUR-2.4}:d=2.4[m];"
        f"[m][vc]amix=inputs=2:normalize=0,aresample=192000,alimiter=limit=0.76:level=0:attack=2:release=60,aresample=48000[a]",
        "-map", "0:v" if au else "[v]", "-map", "[a]", "-t", str(DUR), *(["-c:v", "copy"] if au else ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "7M", "-bufsize", "14M", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]),
        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    if not au:
     with ThreadPoolExecutor(3) as ex:
        fut = []; nx = 0
        for k in range(len(S)):
            while nx < min(len(S), k + 3): fut.append(ex.submit(shot, nx)); nx += 1
            for f in fut[k].result(): e.stdin.write(f.tobytes())
            fut[k] = None
    e.stdin.close(); c = e.wait(); print("ffmpeg", c)
    if c == 0: os.replace(out, f"{W}/final{'_B' if BAN == 'B' else ''}.mp4")
if __name__ == "__main__": main()
