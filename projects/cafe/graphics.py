"""Đồ hoạ video "Nghiệm thu — phần ít ai thấy". Không voice: chỉ chữ trên màn hình + nhạc nền.
Chạy: python3 graphics.py <work_dir>  (tạo <work_dir>/overlay.html)
Cảnh (edl.txt): 1 mái 0–3.2 · 2 ôm hồ sơ 3.2–6.2 · 3 mái 6.2–8.8 · 4–5 quán 8.8–14.4 · 6–8 làm hồ sơ 14.4–22.8
                9–10 toàn quán / cửa sổ 22.8–28 · 11–12 gõ máy 28–32.4 · 13 phòng họp 32.4–36
Mặt người (faces.json): cảnh 1 nửa trên khung, cảnh 6–8 y 90–1060 → hook + danh sách đặt nửa dưới (y ≥ 1130)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "pipeline", "gfx"))
from lib import *
from lib import _ff

TOTAL = 36.0
E = []
# 1 hook kiểu viral Facebook — câu bỏ lửng (chủ kênh chọn): chữ đậm in hoa, viền đen, ô vàng cho từ khoá.
#   Hiện đủ ngay từ 0s, nửa dưới khung (nửa trên là mặt người). Cảnh 1 tua nhanh rồi chậm lại ở 2.0s
#   (work/cafe/hook01.mp4) → ô vàng nảy lên đúng lúc đó (PULSE).
PULSE = 2.0
VIRAL = ("<style>" + "".join(_ff("BVP", f"be-vietnam-pro-{s}-900-normal.woff2", 900) for s in ("vietnamese", "latin")) + """
.vr{width:1080px;text-align:center;font-family:BVP;font-weight:900;text-transform:uppercase;line-height:1.08}
.vr .pov{display:inline-block;font-size:64px;color:#111;background:#fff;padding:4px 22px;border-radius:10px;transform:rotate(-3deg);
  box-shadow:0 8px 18px rgba(0,0,0,.35)}
.vr .l1{font-size:70px;color:#fff;margin-top:22px;-webkit-text-stroke:12px #000;paint-order:stroke fill}
.vr .l2{font-size:104px;color:#fff;margin-top:6px;-webkit-text-stroke:14px #000;paint-order:stroke fill}
.vr .box{display:inline-block;margin-top:14px;font-size:126px;color:#111;background:#ffd400;padding:4px 30px 10px;
  border:7px solid #000;border-radius:14px;transform:rotate(-2deg);box-shadow:0 12px 0 #000}
</style><script>
(()=>{let f;Object.defineProperty(window,'setT',{configurable:true,get:()=>f,set:g=>{f=t=>{g(t);
  const p=Math.max(0,Math.min(1,(t-%s)/0.35)),s=1+0.2*Math.sin(Math.PI*p);
  for(const b of document.querySelectorAll('.vr .box'))b.style.transform=`rotate(-2deg) scale(${s})`;}}});})();
</script>""" % PULSE)
E.append(el(-1, 3.2, 0, 1090, VIRAL + '<div class="vr">'
            + '<div class="l1">công trình xong rồi,</div>'
            + '<div class="l2" style="font-size:62px;white-space:nowrap">nhưng chưa ký tờ này thì…</div>'
            + '<div class="box">chưa xong</div></div>', w=1080))
# 2 nghiệm thu = từng con số rõ ràng (cảnh 2–3, trên trời)
E.append(el(3.35, 8.7, 160, 130, paper('<div class="mono">quản lý dự án · nghiệm thu</div>'
            + '<div class="hand big">từng con số</div>'
            + R(4.6, '<div class="serif">' + H(4.8, "đều rõ ràng") + '</div>'), cls="paper torn"), rot=-2, w=760))
# 3 ra quán cà phê (cảnh 4–5)
E.append(el(8.95, 14.3, 0, 150, '<div class="hook">'
            + '<div class="script" style="margin-left:110px">mang cả dự án</div>'
            + '<div class="title" style="font-size:112px">ra quán cà phê</div></div>', w=1080))
# 4 việc hôm nay (cảnh 6–8, nửa dưới — mặt ở nửa trên)
items = [("đối chiếu khối lượng", 14.6), ("kiểm tra hồ sơ vật tư", 17.35), ("hoàn thiện biên bản", 20.15)]
lst = '<div class="sticky"><i class="tape"></i><div class="mono">việc hôm nay</div>' + "".join(
    R(t, star(i + 1, 70) + f'<span class="hand">{txt}</span>', "row") for i, (txt, t) in enumerate(items)) + "</div>"
E.append(el(14.45, 22.7, 190, 1150, lst, rot=-2, w=700))
# 5 ly thứ 2 (cảnh 9–10)
E.append(el(22.95, 27.9, 200, 150, paper('<div class="hand big">ly thứ 2…</div>'
            + R(24.4, '<div class="serif red">vẫn chưa xong</div>')), rot=3, w=640))
# 6 rà lại (cảnh 11–12)
E.append(el(28.1, 32.3, 230, 170, paper('<div class="label">rà lại lần cuối</div>'
            + R(29.6, '<div class="tick">✓ số liệu khớp</div>')
            + R(30.6, '<div class="tick">✓ hồ sơ đủ</div>'), tape=False), rot=-3, w=600))
# 7 kết (cảnh 13 — phòng họp)
E.append(el(32.5, TOTAL + 1, 0, 160, '<div class="hook">'
            + '<div class="script" style="margin-left:120px">hồ sơ chuẩn → nghiệm thu</div>'
            + '<div class="title" style="font-size:120px">suôn sẻ</div>'
            + R(33.9, '<div class="script" style="text-align:right;margin-right:100px;margin-top:-10px">đó là việc của mình</div>')
            + "</div>", w=1080))

build(E, [], os.path.join(sys.argv[1], "overlay.html"))
