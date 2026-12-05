"""Đồ hoạ video "Nghiệm thu — phần ít ai thấy". Không voice: chỉ chữ trên màn hình + nhạc nền.
Chạy: python3 graphics.py <work_dir>  (tạo <work_dir>/overlay.html)
Cảnh (edl.txt): 1 mái 0–3.2 · 2 ôm hồ sơ 3.2–6.2 · 3 mái 6.2–8.8 · 4–5 quán 8.8–14.4 · 6–8 làm hồ sơ 14.4–22.8
                9–10 toàn quán / cửa sổ 22.8–28 · 11–12 gõ máy 28–32.4 · 13 phòng họp 32.4–36
Mặt người (faces.json): cảnh 1 nửa trên khung, cảnh 6–8 y 90–1060 → hook + danh sách đặt nửa dưới (y ≥ 1130)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "pipeline", "gfx"))
from lib import *

TOTAL = 36.0
E = []
# 1 hook — hiện đủ ngay từ 0s, nửa dưới khung (nửa trên là mặt người)
E.append(el(-1, 3.2, 0, 1170, '<div class="hook">'
            + '<div class="script" style="margin-left:90px">công trình xong rồi…</div>'
            + '<div class="title">việc của mình</div>'
            + '<div class="script" style="text-align:right;margin-right:110px;margin-top:-20px">mới bắt đầu</div>'
            + "</div>", w=1080))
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
