"""Dựng video dọc 9:16 từ ảnh AI + voice AI (kịch bản "Chuyện từ bàn làm việc").
usage: python3 pipeline/faceless/build.py projects/<slug>

projects/<slug>/video.json:
  title: ["dòng 1", "dòng 2"]      tiêu đề hook, hiện đủ từ 0s
  voice: {"text": "...", "name": "vi-VN-HoaiMyNeural", "rate": "+5%"}
  scenes: [{"img": "1.jpg", "at": 0, "chip": "Tình huống quen thuộc"}, ...]
          at = chỉ số từ (0-based) trong voice mà cảnh bắt đầu
  endcard: true                      hiện tên kênh + CTA ở cảnh cuối
Ảnh để trong work/<slug>/img/. Ra: work/<slug>/final.mp4 (+ sheet.jpg, qa.json)
"""
import sys, os, json, re, ssl, asyncio, subprocess, math
import numpy as np, cv2

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
P = os.path.abspath(sys.argv[1]); SLUG = os.path.basename(P)
W = os.path.join(ROOT, "work", SLUG); os.makedirs(W, exist_ok=True)
V = json.load(open(os.path.join(P, "video.json")))
STUDIO = json.load(open(os.path.join(ROOT, "studio.json"))) if os.path.exists(os.path.join(ROOT, "studio.json")) else {}
CHANNEL = STUDIO.get("kenh", {}).get("ten", "")
HANDLE = STUDIO.get("kenh", {}).get("handle", "")
FW, FH, FPS = 1080, 1920, 30
SAFE = (50, 150, 950, 1600)  # x0,y0,x1,y1 — tránh nút bên phải và mép dưới của TikTok/Reels
GOLD, YEL, INK = "#E8A400", "#FFD23F", "#2A1A00"
MUSIC = ("https://assets.mixkit.co/music/801/801.mp3", "Happy Home — Mixkit Stock Music Free License")

# ---------- 1. voice ----------
voice = os.path.join(W, "voice.mp3"); srt = os.path.join(W, "voice.srt")
if not os.path.exists(voice):
    import edge_tts.communicate as c
    c.SSL_CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
    import edge_tts
    async def tts():
        com = edge_tts.Communicate(V["voice"]["text"], V["voice"]["name"], rate=V["voice"].get("rate", "+0%"),
                                   boundary="WordBoundary")
        sub = edge_tts.SubMaker()
        with open(voice, "wb") as f:
            async for ch in com.stream():
                if ch["type"] == "audio": f.write(ch["data"])
                elif ch["type"] == "WordBoundary": sub.feed(ch)
        open(srt, "w").write(sub.get_srt())
    asyncio.run(tts())
    # thêm khoảng lặng cuối để video không bị cắt cụt ngay khi giọng dừng (nhạc + thẻ kênh vẫn chạy)
    tmp = voice + ".tmp.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-af", f"apad=pad_dur={V['voice'].get('tail', 0.8)}",
                    "-b:a", "192k", tmp], check=True)
    os.replace(tmp, voice)
DUR = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice]))
ts = lambda s: (lambda h, m, x: int(h) * 3600 + int(m) * 60 + float(x.replace(",", ".")))(*s.split(":"))
WORDS = []
for blk in open(srt).read().strip().split("\n\n"):
    ln = blk.strip().split("\n")
    a, b = ln[1].split(" --> ")
    WORDS.append([ts(a), ts(b), " ".join(ln[2:]).strip()])
# gắn lại dấu câu từ văn bản gốc (SRT bỏ dấu)
toks = V["voice"]["text"].split()
if len(toks) == len(WORDS):
    for w, t in zip(WORDS, toks): w[2] = t
print(f"voice {DUR:.2f}s, {len(WORDS)} từ")

# ---------- 2. ảnh -> nền 1080x1920 + mặt người ----------
det = cv2.FaceDetectorYN.create(os.path.join(ROOT, ".cache", "models", "yunet.onnx"), "", (540, 960), 0.75, 0.3, 20)
def faces_of(img):
    small = cv2.resize(img, (540, 960)); det.setInputSize((540, 960))
    _, f = det.detect(small)
    out = []
    for r in (f if f is not None else []):
        x, y, w, h = [v * 2 for v in r[:4]]
        if w < 60: continue
        # nới rộng phủ tóc, cằm, cổ
        out.append([x - 0.45 * w, y - 0.6 * h, x + 1.45 * w, y + 1.45 * h])
    return out

PLATES = {}
for sc in V["scenes"]:
    if sc["img"] in PLATES: continue
    im = cv2.imread(os.path.join(W, "img", sc["img"]))
    h, w = im.shape[:2]; s = max(FW / w, FH / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_LANCZOS4)
    fb = faces_of(cv2.resize(im, (round(im.shape[1] * FH / im.shape[0]), FH)) if im.shape[0] != FH else im)
    cx = im.shape[1] / 2 if not fb else sum((b[0] + b[2]) / 2 for b in fb) / len(fb)
    x0 = int(min(max(cx - FW / 2, 0), im.shape[1] - FW)); y0 = (im.shape[0] - FH) // 2
    plate = np.ascontiguousarray(im[y0:y0 + FH, x0:x0 + FW])
    fb = faces_of(plate)
    # Ảnh hoạt hình / tí hon: máy nhận diện có thể bỏ sót mặt -> dùng vùng người khai báo trong video.json
    # ("people": [[x0,y0,x1,y1], ...] theo khung 1080x1920) hoặc mặc định cả vùng giữa khung
    if V.get("style", "photo") != "photo":
        fb = sc["people"] if "people" in sc else fb + [[60, 560, 1020, 1270]]
    PLATES[sc["img"]] = (plate, fb)

# ---------- 3. dòng thời gian: cảnh <= 3.4s, xen kẽ zoom in / zoom out ----------
norm = lambda x: re.sub(r"[^\w]", "", x.lower())
def word_index(at):
    """at = chỉ số từ, hoặc cụm từ trong voice mà cảnh bắt đầu"""
    if isinstance(at, int): return at
    ph = [norm(x) for x in at.split()]
    ws = [norm(w[2]) for w in WORDS]
    for k in range(len(ws) - len(ph) + 1):
        if ws[k:k + len(ph)] == ph: return k
    raise SystemExit(f"không tìm thấy cụm '{at}' trong voice")
starts = [0.0 if i == 0 else WORDS[word_index(sc["at"])][0] - 0.05 for i, sc in enumerate(V["scenes"])]
SHOTS = []
for i, sc in enumerate(V["scenes"]):
    a = starts[i]; b = starts[i + 1] if i + 1 < len(starts) else DUR
    n = max(1, math.ceil((b - a) / 3.4))
    for k in range(n):
        SHOTS.append(dict(sc=i, img=sc["img"], t0=a + (b - a) * k / n, t1=a + (b - a) * (k + 1) / n, part=k))
for j, s in enumerate(SHOTS):
    s["zoom"] = "in" if j % 2 == 0 else "out"
    # cảnh tách đôi: phần sau cắt sát hơn (đổi cỡ cảnh)
    s["base"] = 1.0 + 0.14 * s["part"]
HOOK_END = SHOTS[0]["t1"]

def xform(s, t):
    """tỉ lệ zoom + tâm zoom tại thời điểm t của shot s"""
    u = min(max((t - s["t0"]) / (s["t1"] - s["t0"]), 0), 1)
    u = u * u * (3 - 2 * u)
    z = s["base"] * (1 + 0.12 * u if s["zoom"] == "in" else 1.12 - 0.12 * u)
    fb = PLATES[s["img"]][1]
    if fb:
        cx = sum((b[0] + b[2]) / 2 for b in fb) / len(fb); cy = sum((b[1] + b[3]) / 2 for b in fb) / len(fb)
    else:
        cx, cy = FW / 2, FH / 2
    return z, cx, cy

def frame_faces(s, t):
    z, cx, cy = xform(s, t)
    return [[(b[0] - cx) * z + cx, (b[1] - cy) * z + cy, (b[2] - cx) * z + cx, (b[3] - cy) * z + cy]
            for b in PLATES[s["img"]][1]]

CHIPS = []  # (t0, t1, box) — nhãn từ khoá đã đặt, phụ đề phải tránh
def faces_between(t0, t1):
    out = [b for a, c, b in CHIPS if a < t1 and c > t0]
    for s in SHOTS:
        if s["t1"] <= t0 or s["t0"] >= t1: continue
        for t in np.arange(max(s["t0"], t0), min(s["t1"], t1) + 1 / FPS, 1 / FPS):
            out += [[b[0] - 12, b[1] - 12, b[2] + 12, b[3] + 12] for b in frame_faces(s, min(t, s["t1"]))]
    return out

def place(t0, t1, h, prefer, w=(SAFE[0], SAFE[2]), ymin=SAFE[1]):
    """chọn toạ độ y cho khối cao h, không đè mặt người trong [t0,t1]"""
    fb = faces_between(t0, t1)
    cands = prefer + list(range(SAFE[1], SAFE[3] - h + 1, 20))
    for y in cands:
        if y < ymin or y + h > SAFE[3]: continue
        if all(b[2] < w[0] or b[0] > w[1] or b[3] < y or b[1] > y + h for b in fb):
            return y
    return None

# ---------- 4. lớp chữ (HTML -> PNG trong suốt qua Playwright) ----------
FONT = os.path.join(ROOT, ".cache", "fonts", "_fontsource_be-vietnam-pro", "package", "files")
CSS = "".join(
    f"@font-face{{font-family:BVP;font-weight:{wt};src:url(file://{FONT}/be-vietnam-pro-{sub}-{wt}-normal.woff2);"
    f"unicode-range:{rng}}}"
    for wt in (600, 800, 900)
    for sub, rng in (("latin", "U+0000-00FF,U+2000-206F"), ("vietnamese", "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB"), ("latin-ext", "U+0100-02BA,U+1E00-1E9F,U+20A0-20AB")))
CSS += f"""
*{{margin:0;padding:0;box-sizing:border-box}} body{{width:{FW}px;height:{FH}px;background:transparent;font-family:BVP}}
.st{{position:absolute;left:0;top:0;width:{FW}px;height:{FH}px;display:none}}
.title{{position:absolute;left:60px;width:880px;padding:26px 34px 30px;border-radius:34px;
  background:linear-gradient(160deg,#FFE27A 0%,{YEL} 45%,{GOLD} 100%);box-shadow:0 14px 40px rgba(0,0,0,.35),inset 0 0 0 5px rgba(255,255,255,.35);
  color:{INK};font-weight:900;font-size:84px;line-height:1.1;letter-spacing:-1px}}
.title .tag{{display:inline-block;font-size:30px;font-weight:800;background:{INK};color:{YEL};padding:6px 18px;border-radius:40px;margin-bottom:14px;letter-spacing:1px}}
.cap{{position:absolute;left:60px;width:880px;text-align:center;font-weight:900;font-size:66px;line-height:1.15;color:#fff;
  -webkit-text-stroke:3px #1b1200;paint-order:stroke fill;text-shadow:0 5px 14px rgba(0,0,0,.6)}}
.cap b{{color:{YEL}}}
.chip{{position:absolute;left:60px;display:inline-block;padding:14px 28px;border-radius:50px;background:rgba(42,26,0,.85);
  border:4px solid {YEL};color:{YEL};font-weight:800;font-size:40px}}
.end{{position:absolute;left:60px;width:880px;padding:26px 30px;border-radius:30px;background:rgba(42,26,0,.88);border:5px solid {YEL};
  color:#fff;font-weight:800;font-size:42px;text-align:center}}
.end .ch{{color:{YEL};font-size:54px;font-weight:900}} .end .btn{{display:inline-block;margin-top:14px;background:{YEL};color:{INK};
  padding:10px 34px;border-radius:40px;font-weight:900}}
"""
STATES = []  # (t0, t1, html)
# tiêu đề hook: hiện đủ từ 0s đến hết cảnh đầu
for fs, cpl in ((84, 17), (72, 20), (62, 23)):
    nlines = sum(math.ceil(len(re.sub(r"<[^>]+>", "", l)) / cpl) for l in V["title"])
    th = 140 + int(fs * 1.1) * nlines
    ty = place(0, HOOK_END, th, [170, 230, 1180, 1300])
    if ty is not None: break
assert ty is not None, "không tìm được chỗ đặt tiêu đề né mặt"
STATES.append((0, HOOK_END, f'<div class="title" style="top:{ty}px;font-size:{fs}px"><div class="tag">{CHANNEL.upper()}</div><br>'
               + "<br>".join(V["title"]) + "</div>"))
# chip từ khoá mỗi cảnh (sau hook)
for i, sc in enumerate(V["scenes"]):
    if not sc.get("chip") or i == 0: continue
    a = starts[i]; b = starts[i + 1] if i + 1 < len(starts) else DUR
    y = place(a, b, 90, [170, 260])
    if y is not None:
        CHIPS.append((a, b, [SAFE[0], y - 10, SAFE[2], y + 100]))
        STATES.append((a, b, f'<div class="chip" style="top:{y}px">{sc["chip"]}</div>'))
# phụ đề: cụm 1–3 từ, ngắt ở dấu câu; từ đang đọc màu vàng
groups, cur = [], []
for k, w in enumerate(WORDS):
    cur.append(k)
    if len(cur) == 3 or re.search(r"[,.?!;:]$", w[2]) or (k + 1 < len(WORDS) and WORDS[k + 1][0] - w[1] > 0.25):
        groups.append(cur); cur = []
if cur: groups.append(cur)
for g in groups:
    g0, g1 = WORDS[g[0]][0], WORDS[g[-1]][1]
    nxt = [x for x in groups if WORDS[x[0]][0] > g0]
    g1 = max(g1, min(WORDS[nxt[0][0]][0], g1 + 0.4)) if nxt else DUR
    if g1 <= HOOK_END: continue  # trong hook chỉ hiện tiêu đề
    g0 = max(g0, HOOK_END)
    y = place(g0, g1, 170, [1290, 1360, 1200, 1100, 980])  # nhãn từ khoá đã là vật cản (CHIPS)
    if y is None: y = 1290  # QA sẽ báo nếu đè mặt
    for j, k in enumerate(g):
        a = max(WORDS[k][0], g0) if j else g0
        b = WORDS[g[j + 1]][0] if j + 1 < len(g) else g1
        if b <= a: continue
        txt = " ".join(f"<b>{WORDS[m][2]}</b>" if m == k else WORDS[m][2] for m in g)
        STATES.append((a, b, f'<div class="cap" style="top:{y}px">{txt}</div>'))
# end card
if V.get("endcard", True) and CHANNEL:
    a = starts[-1]
    y = place(a, DUR, 300, [170, 230, 300])
    if y is not None:
        STATES.append((a, DUR, f'<div class="end" style="top:{y}px"><div class="ch">{CHANNEL}</div>'
                       f'Mỗi ngày một góc nhìn<br><span class="btn">THEO DÕI {HANDLE}</span></div>'))

OV = os.path.join(W, "ov"); os.makedirs(OV, exist_ok=True)
for f in os.listdir(OV): os.remove(os.path.join(OV, f))
html = f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body>" + "".join(
    f'<div class="st" id="s{i}">{h}</div>' for i, (_, _, h) in enumerate(STATES)) + "</body></html>"
open(os.path.join(W, "ov.html"), "w").write(html)
js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();
const p=await b.newPage({{viewport:{{width:{FW},height:{FH}}}}});await p.goto('file://{W}/ov.html');await p.evaluate(()=>document.fonts.ready);
for(let i=0;i<{len(STATES)};i++){{await p.evaluate(i=>{{document.querySelectorAll('.st').forEach(e=>e.style.display='none');
document.getElementById('s'+i).style.display='block'}},i);await p.screenshot({{path:'{OV}/'+i+'.png',omitBackground:true}});}}
await b.close();}})();"""
open(os.path.join(W, "ov.js"), "w").write(js)
subprocess.run(["node", os.path.join(W, "ov.js")], check=True)
OVL = []
for i, (a, b, _) in enumerate(STATES):
    im = cv2.imread(os.path.join(OV, f"{i}.png"), cv2.IMREAD_UNCHANGED)
    ys, xs = np.nonzero(im[:, :, 3])
    bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    OVL.append((a, b, bb, im[bb[1]:bb[3], bb[0]:bb[2]].astype(np.float32)))

# dời khối chữ nếu kích thước thật vẫn chạm mặt (ước lượng chiều cao có thể sai)
moved = 0
for i, (a, b, bb, im) in enumerate(OVL):
    x0, y0, x1, y1 = bb
    fb = faces_between(a, b)
    if all(f[2] < x0 or f[0] > x1 or f[3] < y0 or f[1] > y1 for f in fb): continue
    y = place(a, b, y1 - y0, [], w=(x0, x1), ymin=SAFE[1] if i == 0 or y0 < 280 else 290)
    if y is not None:
        OVL[i] = (a, b, (x0, y, x1, y + y1 - y0), im); moved += 1
    else:  # không đủ chỗ: thu nhỏ khối chữ cho vừa khoảng trống phía trên mặt
        top = min(f[1] for f in fb if not (f[2] < x0 or f[0] > x1))
        k = (top - 10 - (SAFE[1] - 20)) / (y1 - y0)
        if k > 0.55:
            nw, nh = int((x1 - x0) * k), int((y1 - y0) * k)
            im = cv2.resize(im, (nw, nh), interpolation=cv2.INTER_AREA)
            OVL[i] = (a, b, (x0, SAFE[1] - 20, x0 + nw, SAFE[1] - 20 + nh), im); moved += 1
print("dời", moved, "khối chữ để né mặt")

# ---------- 5. nhạc ----------
mus = os.path.join(ROOT, "work", "_music_801.mp3")
if not os.path.exists(mus):
    subprocess.run(["curl", "-sSL", "-m", "60", "-o", mus, MUSIC[0]], check=True)

# ---------- 6. render khung hình ----------
out = os.path.join(W, "final.mp4")
ff = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-",
     "-i", voice, "-stream_loop", "-1", "-i", mus,
     "-filter_complex",
     "[1:a]aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=80,loudnorm=I=-15:TP=-1.5,asplit=2[v1][v2];"
     "[2:a]aresample=48000,volume=-22dB[m0];[m0][v2]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=300[m1];"
     f"[m1]afade=t=out:st={DUR - 1.2:.2f}:d=1.2[m];[v1][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9[a]",
     "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{DUR:.3f}", out], stdin=subprocess.PIPE)
N = math.ceil(DUR * FPS)
qa = {"frames": N, "overlay_on_face": 0, "hook_frames_with_face": 0, "hook_frames": 0}
for i in range(N):
    t = i / FPS
    s = next((x for x in SHOTS if x["t0"] <= t < x["t1"]), SHOTS[-1])
    z, cx, cy = xform(s, t)
    M = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]])
    fr = cv2.warpAffine(PLATES[s["img"]][0], M, (FW, FH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    fr = fr.astype(np.float32)
    mask = np.zeros((FH, FW), np.uint8)
    fb = frame_faces(s, t)
    for a, b, (x0, y0, x1, y1), im in OVL:
        if a <= t < b:
            # chốt chặn cuối: khối chữ chạm mặt ở khung này thì không vẽ khung này
            if any(not (f[2] < x0 or f[0] > x1 or f[3] < y0 or f[1] > y1) for f in fb):
                qa["an_chu"] = qa.get("an_chu", 0) + 1; continue
            al = im[:, :, 3:4] / 255.0
            fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - al) + im[:, :, :3] * al
            mask[y0:y1, x0:x1] |= (im[:, :, 3] > 10)
    for b in fb:
        x0, y0, x1, y1 = [int(max(0, v)) for v in b]
        if mask[y0:min(y1, FH), x0:min(x1, FW)].any():
            qa["overlay_on_face"] += 1; qa.setdefault("loi_khung", []).append(round(t, 2)); break
    if t < 3.0:
        qa["hook_frames"] += 1; qa["hook_frames_with_face"] += bool(fb)
    ff.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
qa.update(duration=DUR, shots=[(round(s["t0"], 2), round(s["t1"], 2), s["img"], s["zoom"]) for s in SHOTS],
          music=MUSIC[1], title_y=ty)
json.dump(qa, open(os.path.join(W, "qa.json"), "w"), ensure_ascii=False, indent=1)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-vf", "fps=1/1.5,scale=216:-1,tile=6x2", "-frames:v", "1",
                os.path.join(W, "sheet.jpg")])
print(json.dumps({k: v for k, v in qa.items() if k != "shots"}, ensure_ascii=False))
