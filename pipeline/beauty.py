"""Make up nhẹ + che khuyết điểm quần áo trên video đã ghép (chỉ khi chủ kênh yêu cầu).
usage: python3 beauty.py <in.mp4> <out.mp4> [t1,t2,... = chỉ xuất ảnh trước/sau tại các mốc giây vào <out>_cmp.jpg]
- Tách lớp bằng MediaPipe selfie multiclass: 1 tóc · 2 da người · 3 da mặt · 4 quần áo.
- Da: làm mịn giữ chi tiết (tách tần số), sáng + ấm nhẹ, che quầng mắt.
- Make up (MediaPipe face landmarker): son hồng đất, má hồng nhẹ.
- Quần áo: làm mịn nếp nhăn / xơ vải, giữ đường viền.
Mặt nạ được làm mượt theo thời gian để không nhấp nháy. Độ mạnh chỉnh ở STRENGTH."""
import sys, os, subprocess
import numpy as np, cv2
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

M = os.path.join(os.path.dirname(__file__), "..", ".cache", "models")
for f, u in [("selfie_multiclass_256x256.tflite", "image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite"),
             ("face_landmarker.task", "face_landmarker/face_landmarker/float16/latest/face_landmarker.task")]:
    if not os.path.exists(os.path.join(M, f)):
        subprocess.run(["curl", "-sSL", "--fail", "--create-dirs", "-o", os.path.join(M, f),
                        "https://storage.googleapis.com/mediapipe-models/" + u], check=True)

STRENGTH = dict(skin_smooth=0.7, skin_bright=0.06, lip=0.38, blush=0.16, under_eye=0.10, cloth=0.75)
W, H = 1080, 1920

seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=os.path.join(M, "selfie_multiclass_256x256.tflite")),
    running_mode=vision.RunningMode.IMAGE, output_category_mask=False, output_confidence_masks=True))
lmk = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=os.path.join(M, "face_landmarker.task")),
    running_mode=vision.RunningMode.IMAGE, num_faces=2, min_face_detection_confidence=0.5))

LIPS_OUT = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146]
LIPS_IN = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95]
CHEEKS = [(205, 0.055), (425, 0.055)]           # (điểm giữa gò má, bán kính theo bề rộng mặt)
UNDER_EYE = [[226, 25, 110, 24, 23, 22, 26, 112, 243, 230, 229, 228], [446, 255, 339, 254, 253, 252, 256, 341, 463, 450, 449, 448]]


def feather(m, k):
    k = max(3, int(k) | 1)
    return cv2.GaussianBlur(m, (k, k), 0)


def smooth_detail(img, d, sc, mask, amt):
    """Tách tần số: làm mịn tầng thấp, giữ một phần chi tiết cao để da không bị bệt."""
    small = cv2.resize(img, (W // 2, H // 2))
    low = cv2.resize(cv2.bilateralFilter(small, d, sc, d), (W, H)).astype(np.float32)
    f = img.astype(np.float32)
    detail = f - cv2.GaussianBlur(f, (0, 0), 1.2)
    out = low + 0.35 * detail
    a = (mask * amt)[..., None]
    return (f * (1 - a) + out * a)


def process(frame, state):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    im = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    cm = seg.segment(im).confidence_masks
    face_skin, body_skin, cloth = (cm[3].numpy_view().copy(), cm[2].numpy_view().copy(), cm[4].numpy_view().copy())
    masks = np.stack([face_skin, body_skin, cloth])
    if state.get("m") is not None:                      # làm mượt theo thời gian
        masks = 0.55 * masks + 0.45 * state["m"]
    state["m"] = masks
    if masks[[0, 2]].max() < 0.3:
        return frame
    skin = np.clip(masks[0] + 0.6 * masks[1], 0, 1)
    skin = feather(skin, 21)
    clothm = feather(masks[2], 9)

    f = frame.astype(np.float32)
    # quần áo: mịn nếp nhăn, xơ vải
    f = smooth_detail(f.astype(np.uint8), 9, 28, clothm, STRENGTH["cloth"])
    # da: mịn + sáng ấm
    f = smooth_detail(np.clip(f, 0, 255).astype(np.uint8), 9, 38, skin, STRENGTH["skin_smooth"])
    lab = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    lab[..., 0] += skin * 255 * STRENGTH["skin_bright"] * (1 - lab[..., 0] / 255)
    lab[..., 1] += skin * 1.5                           # hồng hào nhẹ
    lab[..., 2] += skin * 1.0

    res = lmk.detect(im)
    for fl in res.face_landmarks or []:
        P = np.array([[p.x * W, p.y * H] for p in fl], np.float32)
        fw = np.ptp(P[:, 0])
        if fw < 90:
            continue
        # son
        lm = np.zeros((H, W), np.float32)
        cv2.fillPoly(lm, [P[LIPS_OUT].astype(np.int32)], 1.0)
        cv2.fillPoly(lm, [P[LIPS_IN].astype(np.int32)], 0.0)
        lm = feather(lm, fw * 0.04) * STRENGTH["lip"]
        target = np.array([0, 22, 8], np.float32)       # hồng đất: tăng a (đỏ), b nhẹ
        lab[..., 1] += lm * target[1]; lab[..., 2] += lm * target[2]
        lab[..., 0] -= lm * 6
        # má hồng
        bm = np.zeros((H, W), np.float32)
        for idx, r in CHEEKS:
            c = tuple(P[idx].astype(int)); rr = int(fw * r * 2.2)
            cv2.ellipse(bm, c, (rr, int(rr * 0.75)), 0, 0, 360, 1.0, -1)
        bm = feather(bm, fw * 0.25) * STRENGTH["blush"] * skin
        lab[..., 1] += bm * 18; lab[..., 2] += bm * 4
        # che quầng mắt
        em = np.zeros((H, W), np.float32)
        for poly in UNDER_EYE:
            cv2.fillPoly(em, [P[poly].astype(np.int32)], 1.0)
        em = feather(em, fw * 0.08) * STRENGTH["under_eye"]
        lab[..., 0] += em * 255 * 0.5 * (1 - lab[..., 0] / 255)
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def frames(path, ss=None, n=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + ["-i", path]
    cmd += (["-frames:v", str(n)] if n else []) + ["-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


src, out = sys.argv[1], sys.argv[2]
if len(sys.argv) > 3:                                   # ảnh so sánh trước / sau
    rows = []
    for t in sys.argv[3].split(","):
        st = {}
        for fr in frames(src, max(0, float(t) - 0.2), 7):
            last, after = fr, process(fr, st)
        rows.append(np.hstack([cv2.resize(last, (540, 960)), cv2.resize(after, (540, 960))]))
    cv2.imwrite(out, np.vstack(rows) if len(rows) < 3 else np.hstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    sys.exit()

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30",
                        "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", out],
                       stdin=subprocess.PIPE)
st = {}; k = 0
for fr in frames(src):
    enc.stdin.write(process(fr, st).tobytes()); k += 1
    if k % 150 == 0:
        print(k, "khung", flush=True)
enc.stdin.close(); enc.wait()
print("xong", k, "khung ->", out)
