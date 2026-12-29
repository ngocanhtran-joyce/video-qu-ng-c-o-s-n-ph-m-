"""Cảnh nền: người ở nửa trên, đáy để trống cho bảng ô.  python3 scenes.py <src_dir> <cut_dir> <base.mp4>
Nguồn: sources.tsv. Đoạn cắt được lưu ở cut_dir, xoá file NN_*.mp4 tương ứng nếu muốn cắt lại."""
import os, subprocess, sys, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
BEAT = 60 / 108
# (số phách, nguồn, giây bắt đầu, tốc độ, zoom đầu, zoom cuối, mặt x, mặt y (hệ 1080x1920), y đích của mặt)
S = [(5, "office", 3.5, 1, 1.02, 1.12, 250, 940, 560),     # hook: chủ doanh nghiệp làm việc với laptop
     (5, "kho", 10.3, 1, 1.75, 1.95, 500, 1020, 390),      # toàn cảnh: đi một vòng kho
     (5, "dgp", 1.5, 1, 1.60, 1.45, 440, 655, 370),        # trạm 1 nhập hàng: cầm phiếu kiểm hàng
     (4, "kho", 105.7, 1, 1.15, 1.25, 625, 970, 390),      # trạm 2 tồn kho: ghi sổ, ngẩng lên cười
     (5, "office", 6.6, 1, 1.00, 1.12, 240, 930, 350),     # trạm 3 chốt đơn: văn phòng
     (4, "driver", 45.6, 1, 1.18, 1.28, 390, 800, 380),    # trạm 4 giao hàng: bốc hàng lên xe
     (4, "demtien", 0, 1, 1.00, 1.04, 589, 300, 300),      # trạm 5 công nợ: đếm tiền (chủ kênh cho dùng ở giữa)
     (5, "peli50", 0.0, 1, 1.45, 1.30, 640, 900, 400),     # kẹt 1 trạm: đội giao hàng
     (4, "stock", 2.2, 1, 1.40, 1.55, 680, 950, 390),      # việc 1 nhập hàng: xem mã nào đi nhiều
     (5, "dgp", 12.3, 1, 1.45, 1.30, 640, 760, 350),
     (4, "peli52", 2.55, 1, 1.00, 1.04, 640, 870, 500),     # việc 2 giao hàng: đơn gấp
     (5, "load67", 1.3, 1, 1.10, 1.00, 500, 520, 310),
     (4, "soso", 0, 1, 1.00, 1.09, 728, 330, 330),         # việc 3 công nợ: đối chiếu sổ sách
     (5, "clip", 86.0, 1, 1.85, 2.0, 119, 700, 380),
     (7, "anhao", 0, 1, 1.00, 1.14, 540, 421, 421)]        # kết: áo trắng váy đen
BG = (32, 20, 11)  # BGR nền tối
CW, CH = 1620, 2880
cuts = [0]
for s in S: cuts.append(cuts[-1] + s[0])
F = [round(c * BEAT * 30) for c in cuts]
TOTAL = F[-1]

ANH = {"demtien": (809, 2209, 3360), "soso": (1584, 2102, 2700), "anhao": (1175, 2334, 1900)}  # ảnh tĩnh: khung cắt 9:16 (x, y, rộng) trên ảnh gốc
NON = {1, 3, 5, 8}; BO = {9}  # cảnh đội nón; cảnh mặt khuất, không trang điểm
SANG = {5: .85, 11: .76, 13: .92}  # cảnh tối: nâng sáng (gamma)

def cut(i):
    _, f, ss, sp = S[i][:4]; n = F[i + 1] - F[i]; out = f"{sys.argv[2]}/{i+1:02d}_{f}_{ss}_{sp}.mp4"
    if os.path.exists(out): return out
    if f in ANH:
        import pillow_heif; from PIL import Image, ImageOps; pillow_heif.register_heif_opener()
        x, y, w = ANH[f]; a = ImageOps.exif_transpose(Image.open(f"{sys.argv[1]}/{f}.heic")).convert("RGB")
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

def render(i):
    z0, z1, fx, fy, ty = S[i][4:]; n = F[i + 1] - F[i]; g = cut(i); mk = f"{sys.argv[2]}_mk/{os.path.basename(g)}"  # bản đã trang điểm (pipeline/makeup.py)
    c = cv2.VideoCapture(mk if os.path.exists(mk) else g); lut = np.uint8(255 * (np.arange(256) / 255) ** SANG.get(i, 1) + .5); out = []; im = None; got = 0
    anh = S[i][1] in ANH                                # ảnh tĩnh: dùng 1 khung giữa cho khỏi nhấp nháy
    if anh: c.set(cv2.CAP_PROP_POS_FRAMES, n // 2); im = c.read()[1]; got = n
    for k in range(n):
        ok, a = (False, None) if anh else c.read()
        if ok: im = cv2.LUT(a, lut); got += 1
        z = z0 + (z1 - z0) * (1 - (1 - k / n) ** 2)
        ox = min(0, max(1080 - 1080 * z, 540 - fx * z)); oy = min(0, ty - fy * z); q = z * 1080 / CW
        out.append(cv2.warpAffine(im, np.float32([[q, 0, ox], [0, q, oy]]), (1080, 1920), flags=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC, borderValue=BG).tobytes())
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
            for b in ex.map(render, range(a, min(a + 3, len(S)))): e.stdin.write(b)
    e.stdin.close(); e.wait(); print("base", TOTAL, "khung", TOTAL / 30, "s")
