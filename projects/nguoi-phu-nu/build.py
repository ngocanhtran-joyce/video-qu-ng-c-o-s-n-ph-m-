"""Dựng reel "Người phụ nữ có tất cả" (không voice, cắt theo nhịp nhạc).
Chạy trong work/reel-phu-nu:  python3 ../../projects/nguoi-phu-nu/build.py
Cần: src/ (ảnh studio + clip), m/modnet.onnx (tách nền), m/bvp.ttf (Be Vietnam Pro), audio/850.mp3."""
import os, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2, onnxruntime as ort
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS, BEAT = 1080, 1920, 30, 60 / 108
MUSIC_IN = 0.519 + 72 * BEAT          # vào nhạc đúng phách, đoạn sôi động
_o = ort.SessionOptions(); _o.intra_op_num_threads = 4
S = ort.InferenceSession('m/modnet.onnx', _o, providers=['CPUExecutionProvider'])

# khung cắt: ảnh, tâm x, tâm y, bề ngang (toạ độ ảnh rộng 1568)
C = dict(
 bangle=('0707',1250,1740,560), hands=('0713',740,1840,560), cuff=('0710',1230,1540,440), tuft=('0696',1210,1740,600),
 knee=('0686',620,1880,620), btnA=('0674',930,1440,480), shoeA=('0670',800,2170,400), shoeB=('0665',810,2180,400),
 btnC=('0726',775,1180,560), chair=('0654',640,1800,640), shoeE=('0651',380,2000,560), neck=('0654',900,1090,640),
 pock=('0674',1070,1620,480),
 p0654=('0654',784,1100,1240), p0696=('0696',784,1060,1300), p0539=('0539',784,1080,1300), p0707=('0707',800,1130,1300),
 p0710=('0710',784,1080,1300), p0726=('0726',784,1100,1300), p0651=('0651',784,1178,1326))
T62 = 1.5
# (nguồn, số phách, zoom đầu, zoom cuối, trôi ngang px) — clip: ('v', file, giây bắt đầu, zoom, tâm x, tâm y)
SHOTS = [
 ('p0654',1.5,1.00,1.07,0), ('chair',1,1.10,1.02,14), (('v','6733',0.4,1.0,.5,.5),1.5,1,1.05,0), ('shoeE',.5,1.02,1.08,0), ('neck',.5,1.08,1.02,0),
 ('p0707',1,1.00,1.05,0), ('bangle',1,1.02,1.09,-14), ('btnC',.5,1.08,1.02,0), (('v','6762',T62,1.0,.5,.5),1,1,1.04,0), ('tuft',.5,1.02,1.08,0),
 ('p0539',1,1.00,1.06,0), ('hands',.5,1.08,1.02,0),
 ('p0696',1,1.05,1.00,0), ('cuff',.5,1.02,1.08,0),
 ('shoeA',.5,1.02,1.08,0), ('btnA',.5,1.08,1.02,0), ('pock',.5,1.02,1.08,0),
 ('p0651',.25,1.0,1.02,0), ('knee',.25,1.04,1.06,0), ('p0726',.25,1.0,1.02,0), ('shoeB',.25,1.04,1.06,0),
 ('chair',.25,1.12,1.14,0), ('p0654',.25,1.12,1.14,0), ('neck',.25,1.04,1.06,0), ('bangle',.25,1.14,1.16,0),
 ('p0710',3.5,1.00,1.09,0)]
# chữ: (phách vào, phách ra, các dòng, cỡ)
TEXT = [(0,5,['Đừng chỉ là','người phụ nữ đẹp'],78), (5,9,['Hãy là người phụ nữ','có tất cả'],78),
        (9,10.5,['Nhan sắc'],92), (10.5,12,['Trí tuệ'],92), (12,13.5,['Tiền bạc'],92), (13.5,19,['& một tâm hồn đẹp'],80)]
TEXT_Y = 1270     # dưới mọi khuôn mặt

def matte(img):
    h, w = img.shape[:2]; r = 672 / min(h, w); a, b = [int(round(v * r / 32)) * 32 for v in (w, h)]
    x = cv2.resize(img, (a, b), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 127.5 - 1
    m = S.run(None, {S.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)

def tight(m, k):
    """Co mép tách nền vào k px để không còn viền sáng của phông cũ."""
    m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
    return np.clip((cv2.GaussianBlur(m, (0, 0), k * .6) - .08) / .84, 0, 1)

GAIN = {'6733': (.97, 1.0, 1.0, 1.05), '6762': (.82, .89, .94, 1.15)}   # b, g, r, gamma: kéo clip điện thoại về cùng tông ảnh studio
def grade(img, m):
    """Màu phim nâu ấm: nền hạ sâu có quầng sáng, người giữ sáng (da, trang sức). Không chỉnh gì trên khuôn mặt ngoài tông màu."""
    h, w = img.shape[:2]; f = img.astype(np.float32) / 255; m = m[..., None]
    Y = f @ np.array([.114, .587, .299], np.float32)
    X, V = np.meshgrid(np.linspace(-1, 1, w, dtype=np.float32), np.linspace(-1, 1, h, dtype=np.float32))
    glow = np.exp(-((X / 1.0) ** 2 + ((V + .15) / .95) ** 2))
    bg = (Y ** 1.35)[..., None] * np.array([.36, .62, 1.0], np.float32) * (.10 + .75 * glow)[..., None]
    fg = f * np.array([.90, .985, 1.03], np.float32)
    fg = np.where(fg < .5, .5 * (2 * np.clip(fg, 0, 1)) ** 1.28, fg)      # vùng tối sâu hơn, vùng sáng giữ nguyên
    vig = 1 - .38 * np.clip(X ** 2 * .45 + V ** 2 * .55, 0, 1) ** 1.3
    o = (fg * m + bg * (1 - m)) * vig[..., None]
    hi = cv2.GaussianBlur(cv2.resize(np.clip(o - .62, 0, 1), (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), 7)
    o = o + .35 * cv2.resize(hi, (w, h))                                   # ánh sáng loé nhẹ ở đá, khuy, vòng
    return (np.clip(o, 0, 1) * 255).astype(np.uint8)

PW, PH = 1296, 2304
def photo(k):
    p, cx, cy, w = C[k]; im = cv2.imread(f'src/{p}.jpg'); s = im.shape[1] / 1568; w = min(w, (im.shape[0] / s - 2) * 9 / 16); h = w * 16 / 9
    x0 = min(max(0, cx - w / 2), 1568 - w); y0 = max(0, min(cy - h / 2, im.shape[0] / s - h))
    mp = f'src/{p}.mask.png'                 # tách nền trên ảnh thu còn 1568 px ngang, lưu lại cho lần sau
    if not os.path.exists(mp):
        cv2.imwrite(mp, (matte(cv2.resize(im, (1568, round(im.shape[0] / s)), interpolation=cv2.INTER_AREA)) * 255).astype(np.uint8))
    m = tight(cv2.imread(mp, 0).astype(np.float32) / 255, 3)
    assert m.mean() > .08, f'{p}: tách nền hụt'
    m = cv2.resize(m, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC)
    a, b, c, d = [int(v * s) for v in (y0, y0 + h, x0, x0 + w)]
    ip = cv2.INTER_AREA if w * s > PW else cv2.INTER_LANCZOS4
    return grade(cv2.resize(im[a:b, c:d], (PW, PH), interpolation=ip), np.clip(cv2.resize(m[a:b, c:d], (PW, PH)), 0, 1))

def clip(v, n):
    _, f, t, z, cx, cy = v
    raw = subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f'src/{f}.mov','-frames:v',str(n),'-vf','fps=30,scale=1080:1920:flags=lanczos',
                          '-f','rawvideo','-pix_fmt','bgr24','-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); out = []; pm = None
    for x in fr:
        b, g, r_, gm = GAIN[f]
        x2 = ((x.astype(np.float32) / 255) ** gm * np.array([b, g, r_], np.float32) * 255).astype(np.uint8)
        m = matte(x)
        if f == '6733':                      # ghế trắng góc dưới phải: coi như nền
            sat = x.max(2).astype(np.float32) - x.min(2); wh = ((x.min(2) > 95) & (sat < 42)).astype(np.uint8); wh[:int(H * .72)] = 0
            wh = cv2.dilate(cv2.morphologyEx(wh, cv2.MORPH_OPEN, np.ones((25, 25), np.uint8)), np.ones((13, 13), np.uint8))
            m = m * (1 - cv2.GaussianBlur(wh.astype(np.float32), (0, 0), 4))
        m = tight(m, 4); pm = m if pm is None else .85 * m + .15 * pm; out.append(grade(x2, pm))
    return out

def text_layer(lines, size):
    L = Image.new('L', (W, H), 0); d = ImageDraw.Draw(L); ft = ImageFont.truetype('m/bvp.ttf', size); lh = int(size * 1.32)
    y = TEXT_Y - lh * (len(lines) - 1) / 2
    for t in lines:
        assert d.textlength(t, ft) < W - 160, t
        d.text((W / 2, y), t, font=ft, fill=255, anchor='mm'); y += lh
    sh = L.filter(ImageFilter.GaussianBlur(20))
    return (np.asarray(L, np.float32) / 255)[..., None], (np.clip(np.asarray(sh, np.float32) / 255 * 2.2, 0, 1) * .72)[..., None]

def main():
    f = lambda b: int(round(b * BEAT * FPS)); total = f(sum(s[1] for s in SHOTS))
    keys = sorted({s[0] for s in SHOTS if isinstance(s[0], str)})
    with ThreadPoolExecutor(3) as ex: ph = dict(zip(keys, ex.map(photo, keys)))
    tx = [(f(a), f(b), *text_layer(l, s)) for a, b, l, s in TEXT]
    enc = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',f'{MUSIC_IN:.3f}','-i','audio/850.mp3',
        '-t',f'{total/FPS:.4f}','-vf','noise=alls=2:allf=t,format=yuv420p','-af',f'loudnorm=I=-15:TP=-1.5,alimiter=limit=0.8:level=0,afade=t=in:d=0.03,afade=t=out:st={total/FPS-.7:.3f}:d=0.7',
        '-ar','48000','-c:v','libx264','-crf','19','-maxrate','18M','-bufsize','24M','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','final.mp4'], stdin=subprocess.PIPE)
    b = 0; jobs = []
    for src, n, z0, z1, dx in SHOTS:
        a, e = f(b), f(b + n); b += n; N = e - a
        cl = clip(src, N) if not isinstance(src, str) else None
        base_ = ph.get(src) if isinstance(src, str) else None
        def frame(j, i, cl=cl, base_=base_, N=N, z0=z0, z1=z1, dx=dx):
            u = j / max(1, N - 1); u = 1 - (1 - u) ** 1.6
            base = cl[min(j, len(cl) - 1)] if cl else base_; bh, bw = base.shape[:2]
            z = (z0 + (z1 - z0) * u) * W / bw
            M = np.float32([[z, 0, W / 2 - z * bw / 2 + dx * (u - .5) * (z*bw > W + 40)], [0, z, H / 2 - z * bh / 2]])
            o = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            for s, t, L, sh in tx:
                if s <= i < t:                       # chỉ tính dải có chữ
                    q = slice(TEXT_Y - 220, TEXT_Y + 220)
                    o[q] = np.clip(o[q] * (1 - sh[q]) * (1 - L[q]) + 250 * L[q], 0, 255).astype(np.uint8)
            return o.tobytes()
        jobs += [(frame, j, a + j) for j in range(N)]
    with ThreadPoolExecutor(4) as ex:
        for k in range(0, len(jobs), 16):
            for buf in ex.map(lambda q: q[0](q[1], q[2]), jobs[k:k + 16]): enc.stdin.write(buf)
    enc.stdin.close(); enc.wait(); print(total, 'khung', total / FPS, 's')
main()
