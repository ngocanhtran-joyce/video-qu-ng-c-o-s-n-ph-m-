"""Lớp chữ "Nhìn lại 2026".  python3 graphics.py <overlay.html>"""
import glob, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def ff(fam, pkg, w, style="normal"):
    return "".join(f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{style};src:url('file://{p}');unicode-range:{r}}}"
        for sub, r in (("latin", "U+0000-00FF,U+2013-2026"), ("latin-ext", "U+0100-0101,U+0104-0109"),
                       ("vietnamese", "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0309,U+0323,U+1EA0-1EF9,U+20AB"))
        for p in glob.glob(f"{ROOT}/.cache/fonts/_fontsource_{pkg}/package/files/{pkg}-{sub}-{w}-{style}.woff2"))
fonts = ff("Be", "be-vietnam-pro", 600) + ff("Fr", "fraunces", 600, "italic")
C = 60 / 80
# phách bắt đầu, phách kết thúc, dòng nhỏ, dòng lớn, cỡ chữ lớn, y
CHU = [(.3, 1.9, "", "Nếu phải dùng một từ<br>để gọi tên 2026?", 76, 1290), (2, 4.1, "", "Trưởng thành.", 136, 1280),
       (4.6, 8, "", "Một năm,<br>nhiều vai trò.", 100, 1290),
       (8.4, 15.6, "Công trường · bản vẽ · hồ sơ", "Khi là người<br>quản lý dự án.", 92, 1290),
       (20.6, 29, "Kho hàng · đơn hàng · đối tác", "Khi là người<br>kinh doanh keo sơn.", 92, 1290),
       (36.6, 45, "Mỗi ngày thêm một chút tri thức", "Khi là<br>người đi học.", 92, 1290),
       (54.6, 62.9, "", "Và luôn là mẹ<br>của ba con trai.", 92, 1330),
       (66.5, 71.8, "", "2026, mình có thêm<br>nhiều trải nghiệm, nhiều trách nhiệm<br>và nhiều điều phải học.", 54, 1330),
       (72.4, 81, "", "2027, vẫn là Ngọc Anh,<br>nhưng với nhiều tri thức hơn.", 68, 1290), (75.5, 81, "", "Chào 2027!", 104, 1530)]
html = """<!doctype html><meta charset=utf-8><style>__F__
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;color:#fdf6e7;background:transparent;text-align:center}
.c{position:absolute;left:0;width:1080px}.b{font:italic 600 90px/1.28 Fr;text-shadow:0 2px 24px rgba(0,0,0,.55)}
.s{font:600 43px/1.4 Be;color:#f0cf8e;margin-bottom:22px;text-shadow:0 2px 12px rgba(0,0,0,.6)}
#g{position:absolute;inset:0;background:linear-gradient(transparent 900px,rgba(12,14,20,.55) 1300px,rgba(12,14,20,.82) 1700px)}</style><div id=g></div>__H__
<script>const D=__D__,C=__C__,u=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)};
window.setT=t=>{const b=t/C;let m=0;D.forEach((d,i)=>{const n=i<2?.35:.9,o=u((b-d[0])/n)*(1-u((b-d[1]+(i<2?.25:.8))/(i<2?.25:.8))),x=document.getElementById('c'+i).style;x.opacity=o;x.transform='translateY('+(1-u((b-d[0])/n))*18+'px)';m=Math.max(m,o)});
 if(b<4||b>=72.4)m=1;document.getElementById('g').style.opacity=m};setT(0)</script>"""
H = "".join(f"<div class=c id=c{i} style='top:{y}px'>" + (f"<div class=s>{s}</div>" if s else "") + f"<div class=b style='font-size:{z}px'>{b}</div></div>" for i, (_, _, s, b, z, y) in enumerate(CHU))
open(sys.argv[1], "w").write(html.replace("__F__", fonts).replace("__H__", H).replace("__D__", json.dumps([c[:2] for c in CHU])).replace("__C__", str(C)))
