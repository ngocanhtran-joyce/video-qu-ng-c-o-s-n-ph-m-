#!/usr/bin/env python3
"""Công cụ xử lý nhanh 1 video bất kỳ (không cần project). Không bao giờ ghi đè file gốc.
Kết quả nằm trong work/cong-cu/<tên video>/ trừ khi đặt --ra.

  xem    VIDEO [--moi 3]                       ảnh lưới có mốc thời gian để đọc nhanh video dài
  lang   VIDEO [--dai 0.7] [--chua 0.15]       cắt khoảng lặng, kèm danh sách đoạn đã cắt
  cat    VIDEO 00:15-00:52 02:10-02:58 ...     cắt thành clip-01, clip-02...
  doc    VIDEO [--thu 10] [--tu 0]             ngang -> dọc 1080x1920, nền mờ (--thu: chỉ xuất đoạn thử)
  phude  VIDEO [--goi-y "từ khoá"]             nhận dạng lời nói -> .srt (tối đa 32 ký tự/dòng)
  gan    VIDEO FILE.srt [--kieu vang] [...]    gắn phụ đề vào video
  ghep   CLIP CLIP ... [--mo 0.3] [--khung doc|ngang|goc]   ghép clip, cân -14 LUFS, chuyển cảnh mờ
  nhac   VIDEO NHAC [--nho 10] [--tu 0]        nhạc nền tự nhỏ khi có người nói
  xuat   VIDEO                                 bản đăng Reels/TikTok + ảnh lưới 12 khung chọn bìa
  bia    VIDEO GIÂY                            xuất 1 khung hình làm ảnh bìa
"""
import argparse, json, math, os, re, subprocess, sys, tempfile, unicodedata, wave
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FONTS = os.path.join(ROOT, ".cache", "fonts", "ttf")
SR = 48000
LUFS = -14
X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p"]
AAC = ["-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-movflags", "+faststart"]

# Kiểu phụ đề: font, đậm, màu chữ, màu viền, độ dày viền, cỡ (tỉ lệ cạnh ngắn), hộp nền
KIEU = {
    "vang":       dict(font="Be Vietnam Pro", dam=1, mau="#FFD400", vien="#000000", day_vien=5, co=0.058, hop=0),
    "trang":      dict(font="Be Vietnam Pro", dam=1, mau="#FFFFFF", vien="#000000", day_vien=5, co=0.058, hop=0),
    "cong-trinh": dict(font="Oswald",         dam=1, mau="#FFFFFF", vien="#E8590C", day_vien=12, co=0.066, hop=1),
    "vlog":       dict(font="Patrick Hand",   dam=0, mau="#FFF6DC", vien="#3B2A1E", day_vien=3, co=0.072, hop=0),
}


def loi(msg):
    sys.exit("LỖI: " + msg)


def ff(*args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *map(str, args)], capture_output=True, text=True, errors="replace")
    if r.returncode:
        loi("ffmpeg:\n" + r.stderr[-1500:])
    return r.stderr


def giay(s):
    """'01:02.5' / '1:02:03' / '75' -> giây"""
    try:
        t = 0.0
        for p in s.strip().split(":"):
            t = t * 60 + float(p.replace(",", "."))
        return t
    except ValueError:
        loi(f"mốc thời gian không hợp lệ: {s}")


def ngan(p):
    q = os.path.relpath(p); return p if q.startswith("..") else q


def moc(t):
    t = max(0, t); h, m = int(t // 3600), int(t % 3600 // 60)
    return (f"{h}:" if h else "") + f"{m:02d}:{t % 60:05.2f}"


def tin(path):
    if not os.path.isfile(path):
        loi(f"không thấy file {path}")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path], capture_output=True, text=True)
    if r.returncode:
        loi(f"không đọc được {path}")
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    o = dict(dur=float(d["format"]["duration"]), audio=a is not None, w=0, h=0, fps=30)
    if v:
        o["w"], o["h"] = v["width"], v["height"]
        xoay = next((abs(int(s["rotation"])) for s in v.get("side_data_list", []) if "rotation" in s), 0)
        if xoay % 180 == 90:                                  # điện thoại quay dọc lưu cờ xoay
            o["w"], o["h"] = o["h"], o["w"]
        o["dur"] = float(v.get("duration") or o["dur"])
        f = Fraction(v["avg_frame_rate"]) if not v["avg_frame_rate"].endswith("/0") else Fraction(30)
        o["fps"] = f if 10 <= f <= 60 else Fraction(30)
        # điện thoại quay tốc độ khung thay đổi -> làm tròn về chuẩn gần nhất
        chuan = [Fraction(24000, 1001), 24, 25, Fraction(30000, 1001), 30, 50, Fraction(60000, 1001), 60]
        gan = min(chuan, key=lambda c: abs(c - o["fps"]))
        if abs(gan - o["fps"]) < 1:
            o["fps"] = Fraction(gan)
    return o


def video(path):
    t = tin(path)
    if not t["w"]:
        loi(f"{path} không có hình")
    return t


def thu_muc(args, src):
    ten = os.path.splitext(os.path.basename(src))[0]
    d = args.ra or os.path.join(ROOT, "work", "cong-cu", ten)
    os.makedirs(d, exist_ok=True)
    return d, ten


def ra_file(d, ten, *nguon):
    out = os.path.join(d, ten)
    if any(os.path.exists(out) and os.path.samefile(out, n) for n in nguon):
        loi(f"{out} trùng file gốc — đặt --ra sang thư mục khác")
    return out


def bao(out):
    t = tin(out)
    print(f"-> {ngan(out)}  ({moc(t['dur'])}, {t['w']}x{t['h']}, {os.path.getsize(out) / 1e6:.1f} MB)")


def ha_1080(t, args):
    """Video lớn hơn 1080p hạ về cạnh ngắn 1080 cho xuất nhanh (--giu-co để giữ nguyên). Cập nhật t, trả về filter."""
    canh = min(t["w"], t["h"])
    if args.giu_co or canh <= 1080: return "null"
    t["w"], t["h"] = (round(x * 1080 / canh / 2) * 2 for x in (t["w"], t["h"]))
    return f"scale={t['w']}:{t['h']}"


def khung(w, h, W, H, nhan=""):
    """Filter đưa hình về WxH không kéo méo; lệch tỉ lệ thì lấp bằng chính video làm mờ.
    Bắt đầu từ nhãn vào, kết thúc bằng hình chưa đặt nhãn."""
    if abs(w / h - W / H) < 0.02:
        return f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
    nw, nh = W // 4 // 2 * 2, H // 4 // 2 * 2                  # làm mờ ở cỡ nhỏ cho nhanh
    return (f"split[a{nhan}][b{nhan}];[a{nhan}]scale={nw}:{nh}:force_original_aspect_ratio=increase,crop={nw}:{nh},"
            f"gblur=sigma=12,eq=brightness=-0.08,scale={W}:{H},setsar=1[n{nhan}];"
            f"[b{nhan}]scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos,setsar=1[t{nhan}];"
            f"[n{nhan}][t{nhan}]overlay=(W-w)/2:(H-h)/2")


def do_lufs(args_vao, loc=""):
    e = ff(*args_vao, "-map", "0:a:0", "-af", f"{loc}loudnorm=I={LUFS}:TP=-1.5:LRA=11:print_format=json", "-vn", "-f", "null", "-")
    return json.loads(e[e.rindex("{"):e.rindex("}") + 1])


def can_am(args_vao, dich=LUFS):
    """loudnorm 2 lượt, trả về chuỗi filter ('' nếu gần như im lặng)."""
    m = do_lufs(args_vao)
    if float(m["input_i"]) < -60 or m["input_i"] == "-inf":
        return ""
    return (f"loudnorm=I={dich}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
            f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample={SR}")


def luoi(src, d, ten, cot, hang, rong, moc_giay):
    """Ghép khung hình tại các mốc thành ảnh lưới. Nhảy thẳng tới từng mốc nên video dài / 4K vẫn nhanh."""
    font = os.path.join(FONTS, "BeVietnamPro-Bold.ttf")
    if not os.path.exists(font): loi("chưa có font — chạy: bash setup.sh")
    with tempfile.TemporaryDirectory() as tmp:
        def lay(i_t):
            i, t = i_t; nhan = moc(t).replace(":", "\\:")
            ff("-threads", 1, "-ss", f"{t:.3f}", "-i", src, "-map", "0:v:0", "-frames:v", 1, "-vf",
               f"scale={rong}:-2,drawtext=fontfile={font}:text='{nhan}':x=8:y=8:fontsize={max(18, rong // 16)}:"
               f"fontcolor=yellow:box=1:boxcolor=black@0.7:boxborderw=6", "-q:v", 2, "-update", 1, f"{tmp}/{i:05d}.jpg")
        with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex: list(ex.map(lay, enumerate(moc_giay)))
        # khung cuối có thể rơi ra ngoài phần hình -> đánh số lại cho liền
        for k, f in enumerate(sorted(os.listdir(tmp))): os.rename(f"{tmp}/{f}", f"{tmp}/s{k:05d}.jpg")
        ff("-framerate", 1, "-i", f"{tmp}/s%05d.jpg", "-vf", f"tile={cot}x{hang}:padding=6:margin=6", "-fps_mode", "passthrough", "-q:v", 3, os.path.join(d, ten))


# ---------------------------------------------------------------- 1
def c_xem(a):
    t = video(a.video); d, _ = thu_muc(a, a.video); d = os.path.join(d, "xem"); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if re.fullmatch(r"luoi-\d+\.jpg", f): os.remove(os.path.join(d, f))
    cot, hang, rong = (3, 4, 600) if t["w"] >= t["h"] else (5, 2, 380)
    luoi(a.video, d, "luoi-%02d.jpg", cot, hang, rong, np.arange(0, max(t["dur"] - 0.05, 0.01), a.moi).tolist())
    fs = sorted(os.listdir(d))
    print(f"video {moc(t['dur'])}, {t['w']}x{t['h']}; 1 khung / {a.moi:g}s, {cot * hang} khung / ảnh")
    for f in fs: print("->", ngan(os.path.join(d, f)))


# ---------------------------------------------------------------- 2
def doc_pcm(path, tmp):
    w = os.path.join(tmp, "a.wav")
    ff("-i", path, "-map", "0:a:0", "-af", "aresample=async=1:first_pts=0", "-ac", "2", "-ar", SR, "-c:a", "pcm_s16le", w)
    with wave.open(w) as f:
        return np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, 2)


def ghi_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(x, -32768, 32767).astype(np.int16).tobytes())


def tim_lang(pcm, dai, nguong):
    b = SR // 50                                              # cửa sổ 20 ms
    n = len(pcm) // b
    x = pcm[:n * b].astype(np.float32).mean(1).reshape(n, b) / 32768
    db = 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-6)
    if nguong is None:                                        # tự tính theo tiếng ồn nền (công trường, ngoài đường...)
        nen, noi = np.percentile(db, 5), np.percentile(db, 95)
        nguong = float(min(max(noi - 30, nen + 6), noi - 10))
    im = np.concatenate([[False], db < nguong, [False]]).astype(int)
    e = np.flatnonzero(np.diff(im))
    return [(s / 50, k / 50) for s, k in zip(e[::2], e[1::2]) if (k - s) / 50 > dai], nguong


def c_lang(a):
    t = video(a.video)
    if not t["audio"]: loi("video không có tiếng")
    if a.chua * 2 >= a.dai: loi("--chua quá lớn so với --dai")
    d, ten = thu_muc(a, a.video); out = ra_file(d, f"{ten}-bo-lang.mp4", a.video); fps = t["fps"]
    with tempfile.TemporaryDirectory() as tmp:
        pcm = doc_pcm(a.video, tmp)
        lang, ng = tim_lang(pcm, a.dai, a.nguong)
        N = int(t["dur"] * fps)
        bo = []                                               # đoạn bỏ, tính theo số khung để hình và tiếng luôn khớp
        for s, e in lang:
            i = 0 if s <= 0.03 else math.ceil((s + a.chua) * fps)
            k = N if e >= t["dur"] - 0.05 else math.floor((e - a.chua) * fps)
            if k > i: bo.append((i, k))
        if not bo:
            print(f"Không có khoảng lặng nào dài hơn {a.dai:g}s (ngưỡng {ng:.0f} dB)."); return
        giu, p = [], 0
        for i, k in bo:
            if i > p: giu.append((p, i))
            p = k
        if p < N: giu.append((p, N))
        if not giu: loi("cả video đều dưới ngưỡng im lặng — thử --nguong thấp hơn, vd -50")
        s_ = lambda f: int(round(f / fps * SR))
        phan = []
        for i, k in giu:
            seg = np.zeros((s_(k) - s_(i), 2), np.float32); g = pcm[s_(i):s_(k)]; seg[:len(g)] = g
            r = min(240, len(seg) // 2); f = np.linspace(0, 1, r)[:, None]   # vuốt 5 ms chống tiếng "tách"
            seg[:r] *= f; seg[-r:] *= f[::-1]; phan.append(seg.astype(np.int16))
        am = os.path.join(tmp, "b.wav")
        ghi_wav(am, np.concatenate(phan))
        loc = os.path.join(tmp, "f.txt")
        with open(loc, "w") as f:
            f.write(f"[0:v]fps={fps}:start_time=0,{ha_1080(t, a)},select='" + "+".join(f"between(n,{i},{k - 1})" for i, k in giu) + f"',setpts=N/({fps})/TB[v]")
        ff("-i", a.video, "-i", am, "-filter_complex_script", loc, "-map", "[v]", "-map", "1:a", "-r", fps, *X264, *AAC, out)
    ds = os.path.join(d, f"{ten}-doan-da-cat.txt")
    dong = [f"Ngưỡng im lặng {ng:.0f} dB. Mốc theo video gốc:"]
    dong += [f"{j:3d}. {moc(i / fps)} -> {moc(k / fps)}  (bỏ {float((k - i) / fps):.2f}s)" for j, (i, k) in enumerate(bo, 1)]
    dong.append(f"Tổng bỏ {float(sum(k - i for i, k in bo) / fps):.1f}s / {t['dur']:.1f}s, {len(bo)} đoạn")
    open(ds, "w").write("\n".join(dong) + "\n"); print("\n".join(dong)); bao(out); print("->", ngan(ds))


# ---------------------------------------------------------------- 3
def c_cat(a):
    t = video(a.video); d, _ = thu_muc(a, a.video); ds = []; ha = ha_1080(t, a)
    for m in a.moc:
        p = re.split(r"\s*[-–—]\s*", m.strip(" []"))
        if len(p) != 2: loi(f"mốc phải dạng 00:15-00:52, nhận được: {m}")
        s, e = giay(p[0]), giay(p[1])
        if not s < e: loi(f"{m}: mốc cuối phải sau mốc đầu")
        if s >= t["dur"]: loi(f"{m}: vượt độ dài video ({moc(t['dur'])})")
        if e > t["dur"] + 0.05: print(f"! {m}: video chỉ dài {moc(t['dur'])}, cắt tới hết"); e = t["dur"]
        ds.append((s, min(e, t["dur"])))
    for n, (s, e) in enumerate(ds, 1):
        out = ra_file(d, f"clip-{n:02d}.mp4", a.video)
        den = re.search(r"black_start:0(?:\.0\d*)? black_end:([\d.]+)",
                        ff("-ss", s, "-t", min(3, e - s), "-i", a.video, "-an", "-vf", "setpts=PTS-STARTPTS,blackdetect=d=0.03:pix_th=0.08", "-f", "null", "-"))
        if den and float(den[1]) > min(3, e - s) - 0.1:
            print(f"! clip-{n:02d}: hình đen suốt mấy giây đầu trong video gốc, giữ nguyên mốc — cần chọn mốc khác")
        elif den and s + float(den[1]) < e - 0.5:
            s += float(den[1]); print(f"! clip-{n:02d}: đầu đoạn bị đen {float(den[1]):.2f}s, dời điểm đầu tới {moc(s)}")
        fr = round((e - s) * t["fps"])
        am = ["-af", f"aresample=async=1:first_pts=0,apad=whole_dur={float(fr / t['fps']):.6f},atrim=0:{float(fr / t['fps']):.6f}"] if t["audio"] else []
        ff("-ss", f"{s:.6f}", "-i", a.video, "-map", "0:v:0", "-map", "0:a:0?", "-vf", f"fps={t['fps']}:start_time=0,{ha}", *am,
           "-frames:v", fr, *X264, *AAC, out)
        if re.search(r"freeze_start: 0(\.0\d*)?\s", ff("-t", 2, "-i", out, "-an", "-vf", "freezedetect=n=-60dB:d=0.4", "-f", "null", "-")):
            print(f"! clip-{n:02d}: hình đứng yên ở đầu — trong video gốc cũng vậy, cân nhắc dời mốc")
        print(f"{moc(s)}–{moc(e)}", end=" "); bao(out)


# ---------------------------------------------------------------- 4
def c_doc(a):
    t = video(a.video); d, ten = thu_muc(a, a.video)
    out = ra_file(d, f"{ten}-doc{'-thu' if a.thu else ''}.mp4", a.video)
    vao = ["-ss", a.tu, "-t", a.thu] if a.thu else []
    ff(*vao, "-i", a.video, "-filter_complex", f"[0:v]{khung(t['w'], t['h'], 1080, 1920)}[v]", "-map", "[v]", "-map", "0:a:0?", *X264, *AAC, out)
    bao(out)


# ---------------------------------------------------------------- 5
def srt_moc(t):
    ms = round(t * 1000); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def chia_dong(tu, toi_da):
    """tu: [(s, e, chữ, hết_câu)] -> [(s, e, dòng)]; ngắt ở dấu câu, chỗ nghỉ > 0.5s, hoặc khi quá số ký tự."""
    ra, cum = [], []
    chu = lambda c: " ".join(x[2] for x in c)
    def dong():
        if not cum: return
        t = ra[-1] if ra else None                            # tránh dòng cuối câu chỉ còn 1 chữ: mượn thêm 1 chữ dòng trước
        if len(cum) == 1 and t and len(t) > 2 and not t[-1][3] and cum[0][0] - t[-1][1] < 0.5 and len(chu([t[-1]] + cum)) <= toi_da:
            cum.insert(0, t.pop())
        ra.append(cum[:]); cum.clear()
    for w in tu:
        if cum and (len(chu(cum + [w])) > toi_da or w[0] - cum[-1][1] > 0.5): dong()
        cum.append(w)
        if w[3] or (re.search(r"[.!?…]$", w[2]) and w[2].lower() != "v.v.") or (w[2].endswith(",") and len(chu(cum)) > toi_da * 0.5): dong()
    dong()
    ra = [[c[0][0], c[-1][1], chu(c)] for c in ra]
    for i, c in enumerate(ra):                                # giữ chữ thêm chút cho kịp đọc, không chồng dòng sau
        sau = ra[i + 1][0] if i + 1 < len(ra) else c[1] + 0.3
        c[1] = min(max(c[1] + 0.15, c[0] + 0.7), sau) if sau > c[0] else c[1]
    return ra


def c_phude(a):
    t = tin(a.video)
    if not t["audio"]: loi("video không có tiếng")
    d, ten = thu_muc(a, a.video); out = os.path.join(d, f"{ten}.srt")
    if os.path.exists(out) and not a.lam_lai:
        loi(f"{ngan(out)} đã có (có thể bạn đã sửa chính tả). Thêm --lam-lai nếu muốn tạo lại.")
    with tempfile.TemporaryDirectory() as tmp:
        w, j = os.path.join(tmp, "v.wav"), os.path.join(tmp, "t.json")
        ff("-i", a.video, "-map", "0:a:0", "-af", "aresample=async=1:first_pts=0", "-ac", 1, "-ar", 16000, "-c:a", "pcm_s16le", w)
        subprocess.run([sys.executable, os.path.join(ROOT, "pipeline", "asr.py"), w, j, a.goi_y or "", "vad"], check=True)
        tu = []
        for s in json.load(open(j)):
            for k, x in enumerate(s["words"]):
                c = unicodedata.normalize("NFC", x["w"])
                het = k == len(s["words"]) - 1
                if tu and not c.startswith(" "): tu[-1] = (tu[-1][0], x["e"], tu[-1][2] + c.strip(), het)   # vd "P" + "300"
                elif c.strip(): tu.append((x["s"], x["e"], c.strip(), het))
    if not tu: loi("không nghe được lời nói nào")
    dg = chia_dong(tu, a.ky_tu)
    open(out, "w", encoding="utf-8").write("".join(f"{i}\n{srt_moc(s)} --> {srt_moc(e)}\n{c}\n\n" for i, (s, e, c) in enumerate(dg, 1)))
    print(f"-> {ngan(out)}  ({len(dg)} dòng). DỪNG: chờ chủ kênh sửa chính tả rồi mới chạy 'gan'.")


def doc_srt(path):
    s = unicodedata.normalize("NFC", open(path, encoding="utf-8-sig").read().replace("\r", ""))
    m = r"(\d+):(\d+):(\d+)[,.](\d+)"; ra = []
    for khoi in re.split(r"\n\s*\n", s.strip()):
        g = re.search(m + r"\s*-->\s*" + m + r"[^\n]*\n(.+)", khoi, re.S)
        if not g: print("! bỏ qua khối không đọc được:", khoi[:60].replace("\n", " | ")); continue
        v = [int(x) for x in g.groups()[:8]]
        ra.append((v[0] * 3600 + v[1] * 60 + v[2] + v[3] / 1000, v[4] * 3600 + v[5] * 60 + v[6] + v[7] / 1000, g[9].strip()))
    if not ra: loi(f"{path} không có dòng phụ đề nào")
    return ra


def ass_mau(h):
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", h): loi(f"màu phải dạng #RRGGBB, nhận được {h}")
    h = h.lstrip("#"); return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def c_gan(a):
    t = video(a.video); ha = ha_1080(t, a); dg = doc_srt(a.srt); k = dict(KIEU[a.kieu])
    for ten_, v in (("mau", a.mau), ("vien", a.vien), ("font", a.font), ("co", a.co and a.co / 1080), ("day_vien", a.day_vien)):
        if v is not None: k[ten_] = v
    if not os.path.isdir(FONTS): loi("chưa có font — chạy: bash setup.sh")
    for _, _, c in dg:
        for l in c.split("\n"):
            if len(l) > a.ky_tu: print(f"! dòng dài {len(l)} ký tự (> {a.ky_tu}): {l}")
    d, ten = thu_muc(a, a.video); out = ra_file(d, f"{ten}-phu-de{'-thu' if a.thu else ''}.mp4", a.video)
    canh = min(t["w"], t["h"]); vien = max(1, round(k["day_vien"] * canh / 1080))
    am = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
    sach = lambda c: re.sub(r"</?\w+[^>]*>", "", c).replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", "\\N")
    ass = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {t['w']}\nPlayResY: {t['h']}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
           "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
           "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           # cỡ chữ ASS tính theo chiều cao dòng nên nhân 1.3 để ra cỡ chữ thật
           f"Style: C,{k['font']},{round(k['co'] * canh * 1.3)},{ass_mau(k['mau'])},&H00FFFFFF,{ass_mau(k['vien'])},{ass_mau(k['vien'])},{-1 if k['dam'] else 0},"
           f"0,0,0,100,100,0,0,{3 if k['hop'] else 1},{vien},0,2,{t['w'] // 20},{t['w'] // 20},{round(t['h'] * a.day / 100)},1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
           + "".join(f"Dialogue: 0,{am(s)},{am(e)},C,,0,0,0,,{sach(c)}\n" for s, e, c in dg))
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, "s.ass"); open(f, "w", encoding="utf-8").write(ass)
        e = ff("-i", a.video, "-map", "0:v:0", "-map", "0:a:0?", "-vf", f"{ha},ass={f}:fontsdir={FONTS}", *(["-t", a.thu] if a.thu else []), *X264, *AAC, out)
        if "Glyph" in e and "not found" in e: print("! font thiếu ký tự, kiểm tra lại dấu trên hình")
    bao(out)


# ---------------------------------------------------------------- 6
def c_ghep(a):
    if len(a.clip) < 2: loi("cần ít nhất 2 clip")
    ts = [video(c) for c in a.clip]
    W, H = {"doc": (1080, 1920), "ngang": (1920, 1080), "goc": (ts[0]["w"] // 2 * 2, ts[0]["h"] // 2 * 2)}[a.khung]
    for c, t in zip(a.clip, ts):
        if t["dur"] <= 2 * a.mo + 0.1: loi(f"{c} quá ngắn ({t['dur']:.2f}s) so với chuyển cảnh {a.mo}s")
    d, _ = thu_muc(a, a.clip[0]); out = ra_file(d, "ghep.mp4", *a.clip)
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        vao, loc, N = [], [], []
        for i, (c, t) in enumerate(zip(a.clip, ts)):
            f, n = os.path.join(tmp, f"{i}.mkv"), int(t["dur"] * 30); N.append(n / 30)
            ca = can_am(["-i", c]) if t["audio"] else ""
            am = "[0:a:0]aresample=async=1:first_pts=0," + (ca + "," if ca else "") if t["audio"] else "[1:a]"
            ff("-i", c, *([] if t["audio"] else ["-f", "lavfi", "-t", n / 30, "-i", f"anullsrc=r={SR}:cl=stereo"]), "-filter_complex",
               f"[0:v]fps=30:start_time=0,{khung(t['w'], t['h'], W, H)},tpad=stop_duration=1:stop_mode=clone[v];"
               f"{am}aformat=sample_rates={SR}:channel_layouts=stereo,apad=whole_dur={n / 30:.6f},atrim=0:{n / 30:.6f}[a]",
               "-map", "[v]", "-map", "[a]", "-frames:v", n, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", f)
            vao += ["-i", f]
        pv, t0 = "0:v", N[0]
        for i in range(1, len(N)):
            if a.mo > 0:
                loc.append(f"[{pv}][{i}:v]xfade=transition=fade:duration={a.mo}:offset={t0 - a.mo:.6f}[v{i}]")
            else:
                loc.append(f"[{pv}][{i}:v]concat=n=2:v=1:a=0[v{i}]")
            pv, t0 = f"v{i}", t0 + N[i] - a.mo
        # tiếng: đặt từng clip đúng vị trí tới từng mẫu (acrossfade của ffmpeg làm trôi vài chục ms mỗi lần ghép)
        am, vt, mo = np.zeros((round(t0 * SR), 2), np.float32), 0.0, round(a.mo * SR)
        for i, n in enumerate(N):
            x = doc_pcm(vao[2 * i + 1], tmp).astype(np.float32)
            if mo and i: x[:mo] *= np.linspace(0, 1, mo)[:, None]
            if mo and i < len(N) - 1: x[-mo:] *= np.linspace(1, 0, mo)[:, None]
            b = round(vt * SR); x = x[:len(am) - b]; am[b:b + len(x)] += x; vt += n - a.mo
        w_ = os.path.join(tmp, "tron.wav"); ghi_wav(w_, am)
        ff(*vao, "-i", w_, "-filter_complex", ";".join(loc), "-map", f"[{pv}]", "-map", f"{len(N)}:a", *X264, *AAC, out)
    bao(out); print(f"âm lượng: {do_lufs(['-i', out])['input_i']} LUFS")


# ---------------------------------------------------------------- 7
def c_nhac(a):
    t = video(a.video); d, ten = thu_muc(a, a.video); out = ra_file(d, f"{ten}-nhac.mp4", a.video); D = t["dur"]
    m = tin(a.nhac)
    if not m["audio"]: loi("file nhạc không có tiếng")
    if a.tu >= m["dur"]: loi("--tu vượt độ dài bài nhạc")
    if m["dur"] - a.tu < D: print("! nhạc ngắn hơn video, sẽ lặp lại")
    fmt = f"aformat=sample_rates={SR}:channel_layouts=stereo"
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        nen, tron = os.path.join(tmp, "n.wav"), os.path.join(tmp, "t.wav")
        ff("-stream_loop", "-1", "-ss", a.tu, "-i", a.nhac, "-map", "0:a:0", "-t", D, "-af", fmt, nen)
        dich = LUFS - a.nho if t["audio"] else LUFS
        g = dich - float(do_lufs(["-i", nen])["input_i"])      # chỉnh âm lượng đều, không ép động
        fade = f"afade=t=in:d=1,afade=t=out:st={max(0, D - 2):.3f}:d=2"
        ca = can_am(["-i", a.video]) if t["audio"] else ""
        if t["audio"]:
            loc = (f"[1:a]aresample=async=1:first_pts=0,{ca + ',' if ca else ''}{fmt},apad=whole_dur={D:.3f},atrim=0:{D:.3f},asplit[g][k];"
                   f"[0:a]volume={g:.2f}dB[n];[n][k]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=400,{fade}[n2];"
                   f"[g][n2]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0[a]")
        else:
            loc = f"[0:a]volume={g:.2f}dB,{fade},alimiter=limit=0.84:level=0[a]"
        ff("-i", nen, "-i", a.video, "-filter_complex", loc, "-map", "[a]", tron)
        ff("-i", a.video, "-i", tron, "-map", "0:v:0", "-map", "1:a", "-c:v", "copy", *AAC, "-t", D, out)
    bao(out); print(f"âm lượng: {do_lufs(['-i', out])['input_i']} LUFS")


# ---------------------------------------------------------------- 8
def c_xuat(a):
    t = video(a.video); d, ten = thu_muc(a, a.video); out = ra_file(d, f"{ten}-dang.mp4", a.video)
    ca = can_am(["-i", a.video]) if t["audio"] else ""
    ff("-i", a.video, "-filter_complex", f"[0:v]fps=30:start_time=0,{khung(t['w'], t['h'], 1080, 1920)}[v]", "-map", "[v]", "-map", "0:a:0?",
       *(["-af", ca] if ca else []), "-c:v", "libx264", "-profile:v", "high", "-preset", "medium", "-crf", "20", "-maxrate", "10M", "-bufsize", "20M",
       "-pix_fmt", "yuv420p", *AAC, out)
    bao(out)
    dai = min(5, t["dur"])
    luoi(out, d, f"{ten}-chon-bia.jpg", 6, 2, 320, [k * dai / 12 for k in range(12)])
    print("->", ngan(os.path.join(d, f"{ten}-chon-bia.jpg")), " (chọn xong: cong_cu.py bia <bản đăng> <giây>)")


def c_bia(a):
    t = video(a.video); s = giay(a.giay)
    if s >= t["dur"]: loi(f"video chỉ dài {moc(t['dur'])}")
    d, ten = thu_muc(a, a.video); out = os.path.join(d, f"{ten}-bia.jpg")
    ff("-ss", s, "-i", a.video, "-frames:v", 1, "-update", 1, "-q:v", 2, out); print("->", ngan(out))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="lenh", required=True)
    def lenh(ten, fn, *vt):
        q = sp.add_parser(ten); q.set_defaults(fn=fn); q.add_argument("--ra", help="thư mục xuất")
        for v in vt: q.add_argument(v)
        return q
    q = lenh("xem", c_xem, "video"); q.add_argument("--moi", type=float, default=3)
    q = lenh("lang", c_lang, "video"); q.add_argument("--dai", type=float, default=0.7); q.add_argument("--chua", type=float, default=0.15)
    q.add_argument("--nguong", type=float, help="dB, mặc định tự tính theo tiếng ồn nền")
    q = lenh("cat", c_cat, "video"); q.add_argument("moc", nargs="+")
    q = lenh("doc", c_doc, "video"); q.add_argument("--thu", type=float); q.add_argument("--tu", type=float, default=0)
    q = lenh("phude", c_phude, "video"); q.add_argument("--goi-y"); q.add_argument("--ky-tu", type=int, default=32); q.add_argument("--lam-lai", action="store_true")
    q = lenh("gan", c_gan, "video", "srt"); q.add_argument("--kieu", choices=KIEU, default="vang"); q.add_argument("--thu", type=float)
    q.add_argument("--mau"); q.add_argument("--vien"); q.add_argument("--font"); q.add_argument("--day-vien", type=float)
    q.add_argument("--co", type=float, help="cỡ chữ px trên khung 1080"); q.add_argument("--day", type=float, default=15, help="cách đáy, %%")
    q.add_argument("--ky-tu", type=int, default=32)
    q = lenh("ghep", c_ghep); q.add_argument("clip", nargs="+"); q.add_argument("--mo", type=float, default=0.3)
    q.add_argument("--khung", choices=["goc", "doc", "ngang"], default="goc")
    q = lenh("nhac", c_nhac, "video", "nhac"); q.add_argument("--nho", type=float, default=10, help="nhạc nhỏ hơn giọng bao nhiêu dB"); q.add_argument("--tu", type=float, default=0)
    lenh("xuat", c_xuat, "video")
    lenh("bia", c_bia, "video", "giay")
    for ten in ("lang", "cat", "gan"): sp.choices[ten].add_argument("--giu-co", action="store_true", help="giữ nguyên độ phân giải gốc (chậm)")
    a = p.parse_args(); a.fn(a)


if __name__ == "__main__":
    main()
