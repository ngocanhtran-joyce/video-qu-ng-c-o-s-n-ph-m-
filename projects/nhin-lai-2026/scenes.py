"""Cảnh nền "Nhìn lại 2026: một năm, nhiều vai trò".  python3 scenes.py <src_dir> <cut_dir> <base.mp4>
Nguồn: sources.tsv. Đoạn cắt được lưu ở cut_dir, xoá file NN_*.mp4 tương ứng nếu muốn cắt lại."""
import os, subprocess, sys, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
BEAT = 60 / 80
# (số phách, nguồn, giây bắt đầu, tốc độ, zoom đầu, zoom cuối, mặt x, mặt y (hệ 1080x1920), y đích của mặt)
S = [(4, "chandung", 0, 1, 1.00, 1.14, 556, 600, 620),      # hook: chân dung, ánh vàng
     # công trường
     (4, "t53", 0.0, .6, 1.00, 1.08, 540, 900, 900), (3, "t176", 1.0, .7, 1.30, 1.42, 340, 1270, 1000),
     (3, "t215", 24.6, .9, 1.00, 1.08, 540, 1000, 1000), (3, "t209", 51.0, 1, 1.00, 1.07, 220, 640, 660),
     (3, "t178", 0.5, 1, 1.00, 1.10, 250, 900, 880),
     # kinh doanh
     (3, "sign", 8.6, 1, 1.00, 1.08, 420, 600, 640), (3, "a142", 15.5, .8, 1.30, 1.42, 600, 1000, 960),
     (3, "phatbieu", 0, 1, 1.00, 1.09, 490, 740, 740), (3, "truck65", 20.7, .8, 1.25, 1.12, 486, 907, 900),
     (4, "kho", 98.5, .8, 1.12, 1.24, 530, 960, 900),
     # học
     (4, "t214", 9.0, .9, 1.00, 1.06, 540, 960, 960), (4, "office", 2.0, .8, 1.00, 1.08, 250, 890, 860),
     (3, "t213", 18.0, .7, 1.00, 1.08, 400, 900, 900), (4, "t209", 62.5, .8, 1.00, 1.08, 390, 560, 600),
     (3, "type", 14.0, 1, 1.00, 1.08, 540, 900, 900),
     # ba con trai
     (3, "a58", 0.55, .7, 1.00, 1.05, 560, 800, 800), (2, "a54", 20.0, .7, 1.05, 1.10, 740, 420, 520),
     (2, "a69", 6.0, .7, 1.25, 1.32, 480, 950, 900), (2, "a71", 6.6, .7, 1.00, 1.05, 540, 640, 660),
     (3, "a64", 1.2, .7, 1.00, 1.05, 540, 700, 700),
     # chân dung
     (6, "kho", 107.35, .42, 1.20, 1.36, 625, 985, 830), (8, "chao27", 0, 1, 1.00, 1.12, 540, 640, 640)]
BG = (32, 20, 11)  # BGR nền tối
CW, CH = 1620, 2880
cuts = [0]
for s in S: cuts.append(cuts[-1] + s[0])
F = [round(c * BEAT * 30) for c in cuts]
TOTAL = F[-1]

ANH = {"chao27": (1100, 1900, 2000), "phatbieu": (0, 0, 1620), "chandung": (1400, 1330, 1300)}  # ảnh tĩnh: khung cắt 9:16 (x, y, rộng) trên ảnh gốc
NON = {21, 22}; BO = {1, 2, 3, 5, 6, 7, 9, 10, 11, 13, 15, 16, 17, 18, 19, 20}  # cảnh đội nón; cảnh không trang điểm
CHUONG = {1, 6, 11, 16, 21}  # đầu mỗi phần: hoà cảnh 12 khung
SANG = {5: .72}  # cảnh tối: nâng sáng (gamma)

def cut(i):
    _, f, ss, sp = S[i][:4]; n = F[i + 1] - F[i]; out = f"{sys.argv[2]}/{i+1:02d}_{f}_{ss}_{sp}.mp4"
    if os.path.exists(out): return out
    if f in ANH:
        import pillow_heif; from PIL import Image, ImageOps; pillow_heif.register_heif_opener()
        x, y, w = ANH[f]; a = ImageOps.exif_transpose(Image.open(f"{sys.argv[1]}/{f}." + ("jpg" if f == "phatbieu" else "heic"))).convert("RGB")
        k = Image.new("RGB", (w, w * 16 // 9), BG[::-1]); k.paste(a, (-x, -y)); k.resize((CW, CH), Image.LANCZOS).save(out + ".png")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-loop", "1", "-r", "30", "-i", out + ".png", "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
            "-frames:v", str(n), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", out + ".tmp.mp4"], check=True)
        os.rename(out + ".tmp.mp4", out); return out
    src = f"{sys.argv[1]}/{f}.mov"
    tr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", src], capture_output=True, text=True).stdout
    hdr = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv," if "arib" in tr else ""
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(ss), "-t", str(n / 30 * sp + .2), "-i", src, "-map", "0:v:0", "-vf",
        f"setpts=(PTS-STARTPTS)/{sp},fps=30,scale={CW}:{CH}:force_original_aspect_ratio=increase,crop={CW}:{CH},{hdr}format=yuv420p",
        "-frames:v", str(n), "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", out + ".tmp.mp4"], check=True)
    os.rename(out + ".tmp.mp4", out); return out

GIAY = {4: 1240, 11: 940, 14: 1300}  # giấy tờ: xoá chữ hợp đồng từ y này trở xuống
MAN = {13}                            # màn hình laptop: làm mờ
def che(i, im):
    if i in MAN:
        m = np.zeros((1920, 1080), np.uint8); cv2.fillPoly(m, [np.int32([(800, 200), (1080, 190), (1080, 960), (650, 760)])], 255)
        t = cv2.GaussianBlur(im, (0, 0), 14)
    elif i in GIAY:
        y = GIAY[i]; v = im[y:]; hsv = cv2.cvtColor(v, cv2.COLOR_BGR2HSV)
        if i == 11:                                      # giấy bị ám xanh do nắng cửa sổ
            b = (hsv[..., 0] > 95) & (hsv[..., 0] < 130) & (hsv[..., 1] > 70); hsv[..., 1] = np.where(b, hsv[..., 1] * .35, hsv[..., 1]).astype(np.uint8)
            v = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR); im = im.copy(); im[y:] = v; g = np.uint8(b) * 255; g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((25, 25)))
        else:
            c = cv2.morphologyEx(v, cv2.MORPH_CLOSE, np.ones((21, 21))); h = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
            g = np.uint8((h[..., 2] > 135) & (h[..., 1] < 85) & ((h[..., 0] > 100) | (h[..., 1] < 22))) * 255
            g = cv2.morphologyEx(cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((31, 31))), cv2.MORPH_CLOSE, np.ones((21, 21)))
        t = im.copy(); t[y:] = cv2.GaussianBlur(cv2.morphologyEx(v, cv2.MORPH_CLOSE, np.ones((13, 13))), (0, 0), 7)
        m = np.zeros((1920, 1080), np.uint8); m[y:] = g
    else: return im
    a = cv2.GaussianBlur(m, (0, 0), 5)[..., None] / 255.
    return np.uint8(im * (1 - a) + t * a)

def render(i):
    z0, z1, fx, fy, ty = S[i][4:]; n = F[i + 1] - F[i]; g = cut(i); mk = f"{sys.argv[2]}_mk/{os.path.basename(g)}"  # bản đã trang điểm (pipeline/makeup.py)
    c = cv2.VideoCapture(mk if os.path.exists(mk) else g); lut = np.uint8(255 * (np.arange(256) / 255) ** SANG.get(i, 1) + .5); out = []; im = None; got = 0
    anh = S[i][1] in ANH                                # ảnh tĩnh: dùng 1 khung giữa cho khỏi nhấp nháy
    if anh: c.set(cv2.CAP_PROP_POS_FRAMES, n // 2); im = c.read()[1]; got = n
    for k in range(n):
        ok, a = (False, None) if anh else c.read()
        if ok: im = cv2.LUT(a, lut); got += 1
        z = z0 + (z1 - z0) * k / n  # đẩy máy đều, chậm
        ox = min(0, max(1080 - 1080 * z, 540 - fx * z)); oy = min(0, max(1920 - 1920 * z, ty - fy * z)); q = z * 1080 / CW
        out.append(che(i, cv2.warpAffine(im, np.float32([[q, 0, ox], [0, q, oy]]), (1080, 1920), flags=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC, borderValue=BG)).tobytes())
    print(f"cảnh {i+1:02d} {S[i][1]}: {got}/{n} khung", flush=True)
    return b"".join(out)

if __name__ == "__main__" and sys.argv[3] == "list":  # danh sách cảnh cho makeup.py
    os.makedirs(sys.argv[2], exist_ok=True)
    for i in range(len(S)):
        if i not in BO: print(cut(i), S[i][6], S[i][7], *([1, "non"] if i in NON else []))
elif __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True)
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", sys.argv[3]], stdin=subprocess.PIPE)
    for a in range(0, len(S), 3):
        with ThreadPoolExecutor(3) as ex:
            for i, b in zip(range(a, len(S)), ex.map(render, range(a, min(a + 3, len(S))))):
                if i in CHUONG:
                    v = np.frombuffer(b, np.uint8).reshape(-1, 1920, 1080, 3).copy()
                    for k in range(12): v[k] = cv2.addWeighted(v[k], (k + 1) / 13, cuoi, 1 - (k + 1) / 13, 0)
                    b = v.tobytes()
                cuoi = np.frombuffer(b[-1920 * 1080 * 3:], np.uint8).reshape(1920, 1080, 3); e.stdin.write(b)
    e.stdin.close(); e.wait(); print("base", TOTAL, "khung", TOTAL / 30, "s")
