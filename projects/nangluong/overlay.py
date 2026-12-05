"""Lớp chữ + chuyển động cho video "Nạp lại năng lượng" (chủ kênh tự dựng, Claude chỉ thêm đồ hoạ).
Phong cách bảng trình bày kiến trúc: Montserrat (sans hình học kiểu Gotham/Futura) nét mảnh, giãn chữ rộng +
IBM Plex Mono cho chú thích kỹ thuật; khung tên bản vẽ, nét kẻ mảnh tự vẽ, đường ghi kích thước, thước tỷ lệ,
dấu góc khung. Trắng + 1 màu nhấn đồng (#e3b26b). Chuyển động chậm, êm, không nảy.
usage: python3 projects/nangluong/overlay.py work/nangluong/overlay.html
Mốc thời gian theo cảnh trong video gốc (22,6s). Vùng mặt người: work/nangluong/faces.json — chữ đặt né mặt."""
import glob, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FONTS = os.path.join(ROOT, ".cache", "fonts")


def ff(name, fam, weight):
    out = ""
    for sub in ("vietnamese", "latin", "latin-ext"):
        hits = glob.glob(f"{FONTS}/*/package/files/{fam}-{sub}-{weight}-normal.woff2")
        if hits:
            out += f"@font-face{{font-family:'{name}';src:url('file://{hits[0]}') format('woff2');font-weight:{weight};}}"
    if not out:
        sys.exit(f"Thiếu font {fam} {weight} — chạy bash setup.sh")
    return out


def el(t0, t1, x, y, html, anim="rise", w=None, cls=""):
    st = f"left:{x}px;top:{y}px;" + (f"width:{w}px;" if w else "")
    return f'<div class="el {cls}" data-t0="{t0}" data-t1="{t1}" data-a="{anim}" style="{st}">{html}</div>'


def block(no, kicker, title, t):
    """Khung tên bản vẽ: ô số lớn bên trái, chú thích + tiêu đề bên phải, nét gạch chân tự vẽ."""
    return (f'<div class="tb"><div class="no">{no}</div><div class="tx">'
            f'<div class="kick">{kicker}</div><div class="h2">{title}</div>'
            f'<div class="rule" data-t="{t}"></div></div></div>')


def svg(inner, w=1080, h=1920):
    return f'<svg class="full" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{inner}</svg>'


def path(d, t, dur=0.6, cls="ln"):
    return f'<path class="{cls} draw" data-t="{t}" data-d="{dur}" d="{d}"/>'


def corners(x0, y0, x1, y1, t, L=70):
    """4 dấu góc khung (crop marks) tự vẽ."""
    ds = [f"M{x0} {y0+L} V{y0} H{x0+L}", f"M{x1-L} {y0} H{x1} V{y0+L}",
          f"M{x1} {y1-L} V{y1} H{x1-L}", f"M{x0+L} {y1} H{x0} V{y1-L}"]
    return "".join(path(d, t + i * 0.05, 0.45) for i, d in enumerate(ds))


SCALE = "".join(f'<i style="left:{i*10}%"></i>' for i in range(11))

E = [
    # ── HOOK 0–1.22s: hiện đủ từ 0s (t0 âm). Mặt người ở nửa dưới (y ≥ 650) ──
    el(-1, 1.22, 0, 0, '<div class="shade top"></div>', "fade", w=1080),
    el(-1, 1.22, 80, 120, '<div class="kick">HỒ SƠ DỰ ÁN&nbsp;&nbsp;/&nbsp;&nbsp;A-01</div>'
       '<div class="h1">CHỐT HỒ SƠ</div><div class="h1 thin">rồi nạp lại năng lượng</div>', "fade", w=940),
    el(-1, 1.22, 0, 0, svg(path("M80 470 H560", -1)), "fade"),
    # Duyệt: vòng tròn + dấu tick tự vẽ đúng lúc ấn dấu (0.33s), đặt trên tờ giấy
    el(0.30, 1.22, 70, 1560, '<div class="chip">'
       '<svg width="84" height="84" viewBox="0 0 84 84">'
       '<circle class="ac draw" data-t="0.32" data-d="0.45" cx="42" cy="42" r="36" transform="rotate(-90 42 42)"/>'
       '<path class="ac draw" data-t="0.62" data-d="0.3" d="M26 43 L37 54 L59 31"/></svg>'
       '<div><div class="kick dim">TRẠNG THÁI</div><div class="h3">ĐÃ DUYỆT</div></div></div>', "rise"),

    # ── Làm việc 1.5–12.9s: khung tên ở dưới (mặt ở y 140–990) ───────────
    el(1.55, 6.45, 60, 1300, block("01", "BƯỚC 01 / 03", "RÀ SOÁT HỒ SƠ", 1.75), "rise", w=960),
    el(7.35, 8.55, 60, 1300, block("02", "BƯỚC 02 / 03", "SẮP XẾP HỒ SƠ", 7.5), "rise", w=960),
    el(10.25, 12.05, 60, 1300, block("03", "BƯỚC 03 / 03", "HOÀN THIỆN FILE", 10.4), "rise", w=960),
    # Thước tỷ lệ = tiến độ công việc
    el(1.55, 12.9, 60, 1560, '<div class="scale" data-k="1.55:0,6.5:40,8.6:62,10.2:78,12.1:100">'
       '<div class="row"><span class="kick">TIẾN ĐỘ CÔNG VIỆC</span><span class="pv">0%</span></div>'
       f'<div class="bar"><b></b>{SCALE}</div>'
       '<div class="row nums"><span>0</span><span>25</span><span>50</span><span>75</span><span>100</span></div></div>',
       "rise", w=960),
    # Cục sạc dự phòng 8.6–10.1s: chú thích có đường dẫn chỉ vào cục sạc
    el(8.65, 10.15, 0, 0, svg('<circle class="dot draw" data-t="8.7" data-d="0.2" cx="420" cy="1010" r="12"/>'
                              + path("M420 1010 L520 640 H1020", 8.8, 0.5)), "fade"),
    el(8.65, 10.15, 440, 470, '<div class="note">'
       '<div class="kick">CHÚ THÍCH</div>'
       '<div class="nrow"><span>Sạc dự phòng</span><b class="ok">100%</b></div>'
       '<div class="nrow rv" data-t="9.35"><span>Người làm</span><b class="low">12%</b></div></div>', "fade", w=580),
    # Hoàn thành 12.15s: đường ghi kích thước (vạch chéo 2 đầu kiểu bản vẽ)
    el(12.12, 12.95, 0, 0, svg(path("M110 1000 H970", 12.15, 0.45) + path("M95 1015 L125 985", 12.15, 0.15)
                               + path("M955 1015 L985 985", 12.5, 0.15) + path("M110 975 V1025", 12.15, 0.15)
                               + path("M970 975 V1025", 12.5, 0.15)), "fade"),
    el(12.25, 12.95, 0, 900, '<div class="dim">HOÀN THÀNH&nbsp;&nbsp;·&nbsp;&nbsp;100%</div>', "rise", w=1080),

    # ── Giờ nghỉ 13.0–20.3s (mặt ở góc phải trên x ≥ 760, y ≤ 750) ───────
    el(13.05, 17.95, 60, 120, '<div class="tag"><span class="kick">GIAI ĐOẠN</span><span class="h3">TẠM NGHỈ</span></div>', "wipe"),
    el(18.05, 20.3, 60, 120, '<div class="tag"><span class="kick">NHIÊN LIỆU</span><span class="h3">01 LY</span></div>', "wipe"),
    el(13.2, 20.6, 60, 1390, '<div class="batt" data-k="13.2:12,15:35,17:58,18.6:80,20.15:100">'
       '<div class="top"><div><div class="kick lab">ĐANG NẠP NĂNG LƯỢNG</div>'
       '<svg class="bi" width="120" height="56" viewBox="0 0 120 56"><rect x="2" y="2" width="104" height="52" rx="8"/>'
       '<rect class="cap" x="108" y="18" width="10" height="20" rx="3"/><rect class="lvl" x="9" y="9" width="90" height="38" rx="4"/></svg></div>'
       '<div class="pv">12<small>%</small></div></div>'
       f'<div class="bar"><b></b>{SCALE}</div></div>', "rise", w=960),

    # ── Kết 20.4–22.6s: ảnh có viền đen trên (0–210) và dưới (1680–1920) ──
    el(20.45, 23, 0, 0, svg(corners(40, 250, 1040, 1640, 20.5)), "fade"),
    el(20.6, 23, 0, 52, '<div class="end1">NẠP LẠI NĂNG LƯỢNG</div>', "rise", w=1080),
    el(20.6, 23, 0, 0, svg(path("M540 1736 H140", 20.95, 0.5) + path("M540 1736 H940", 20.95, 0.5)), "fade"),
    el(21.05, 23, 0, 1768, '<div class="end2">cho các dự án tiếp theo</div>', "rise", w=1080),
]

CSS = (ff("M", "montserrat", 200) + ff("M", "montserrat", 300) + ff("M", "montserrat", 500)
       + ff("M", "montserrat", 700) + ff("M", "montserrat", 800)
       + ff("Mono", "ibm-plex-mono", 400) + ff("Mono", "ibm-plex-mono", 500)) + """
html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden}
*{box-sizing:border-box}
:root{--ac:#e3b26b;--w:#fff;--panel:rgba(14,16,18,.62)}
.el{position:absolute;opacity:0;will-change:transform}
svg.full{position:absolute;left:0;top:0;overflow:visible}
.ln{fill:none;stroke:#fff;stroke-width:3;stroke-linecap:square;filter:drop-shadow(0 1px 3px rgba(0,0,0,.5))}
.ac{fill:none;stroke:var(--ac);stroke-width:5;stroke-linecap:round;stroke-linejoin:round}
.dot{fill:none;stroke:var(--ac);stroke-width:4}
.kick{font-family:Mono;font-weight:500;font-size:26px;letter-spacing:6px;color:rgba(255,255,255,.82);text-transform:uppercase}
.kick.dim{font-size:20px;letter-spacing:4px;color:rgba(255,255,255,.6)}
.shade.top{width:1080px;height:700px;background:linear-gradient(180deg,rgba(0,0,0,.72) 0,rgba(0,0,0,.6) 55%,rgba(0,0,0,0))}
.h1{font-family:M;font-weight:800;font-size:124px;line-height:1.05;letter-spacing:6px;color:#fff;margin-top:14px;
  text-shadow:0 2px 16px rgba(0,0,0,.35)}
.h1.thin{font-weight:500;font-size:56px;letter-spacing:4px;margin-top:8px;color:var(--ac);text-shadow:0 2px 10px rgba(0,0,0,.6)}
.h2{font-family:M;font-weight:700;font-size:62px;letter-spacing:5px;color:#fff;line-height:1.15;margin-top:6px}
.h3{font-family:M;font-weight:700;font-size:44px;letter-spacing:5px;color:#fff}
/* chip đã duyệt */
.chip{display:flex;align-items:center;gap:22px;background:var(--panel);padding:18px 34px 18px 20px;border:2px solid rgba(255,255,255,.35)}
.chip .kick{margin-bottom:2px}
/* khung tên bản vẽ */
.tb{display:flex;background:var(--panel);border:2px solid rgba(255,255,255,.55)}
.tb .no{width:170px;flex:none;display:flex;align-items:center;justify-content:center;border-right:2px solid rgba(255,255,255,.55);
  font-family:M;font-weight:200;font-size:110px;color:var(--ac);letter-spacing:-2px}
.tb .tx{padding:22px 34px 24px}
.rule{height:3px;background:var(--ac);margin-top:14px;width:0}
/* thước tỷ lệ */
.scale{background:var(--panel);border:2px solid rgba(255,255,255,.55);border-top:none;padding:18px 34px 14px}
.scale .row{display:flex;justify-content:space-between;align-items:baseline}
.scale .pv{font-family:M;font-weight:300;font-size:46px;color:#fff;letter-spacing:2px}
.bar{position:relative;height:26px;border:2px solid #fff;margin:10px 0 8px}
.bar b{position:absolute;left:0;top:0;bottom:0;width:0;background:var(--ac)}
.bar i{position:absolute;top:-10px;width:2px;height:12px;background:#fff;margin-left:-1px}
.bar i:nth-child(odd){height:0}
.nums{font-family:Mono;font-size:20px;color:rgba(255,255,255,.6);letter-spacing:2px}
/* chú thích sạc */
.note{background:var(--panel);border-left:4px solid var(--ac);padding:18px 28px 14px}
.nrow{display:flex;justify-content:space-between;gap:30px;align-items:baseline;font-family:M;font-weight:500;font-size:42px;color:#fff;
  letter-spacing:1px;margin-top:8px}
.nrow b{font-family:M;font-weight:300;font-size:50px}
.ok{color:#9fe0b0}.low{color:#ff8a7a}
.rv{opacity:0}
.dim{text-align:center;font-family:M;font-weight:700;font-size:60px;letter-spacing:10px;color:#fff;text-shadow:0 2px 14px rgba(0,0,0,.6)}
/* giờ nghỉ */
.tag{display:inline-flex;align-items:baseline;gap:22px;background:var(--panel);padding:16px 30px;border-left:4px solid var(--ac)}
.batt{background:var(--panel);border:2px solid rgba(255,255,255,.55);padding:22px 34px 22px}
.batt .top{display:flex;justify-content:space-between;align-items:flex-end}
.batt .bi{margin-top:16px}
.batt .bi rect{fill:none;stroke:#fff;stroke-width:4}
.batt .bi .cap{fill:#fff;stroke:none}.batt .bi .lvl{fill:var(--ac);stroke:none}
.batt .pv{font-family:M;font-weight:200;font-size:150px;line-height:.9;color:#fff;letter-spacing:-2px}
.batt .pv small{font-size:60px;font-weight:300;margin-left:6px;color:var(--ac)}
/* kết */
.end1{text-align:center;font-family:M;font-weight:700;font-size:68px;letter-spacing:12px;color:#fff;line-height:1.5;white-space:nowrap}
.end2{text-align:center;font-family:M;font-weight:500;font-size:56px;letter-spacing:8px;color:var(--ac);white-space:nowrap}
"""

JS = """
const els=[...document.querySelectorAll('.el')];
const cl=x=>Math.max(0,Math.min(1,x));
const eo=x=>1-Math.pow(1-x,3);
const eio=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const kf=(s,t)=>{const p=s.split(',').map(a=>a.split(':').map(Number));
  if(t<=p[0][0])return p[0][1]; for(let i=1;i<p.length;i++) if(t<=p[i][0]){const [a,va]=p[i-1],[b,vb]=p[i];
  return va+(vb-va)*eio((t-a)/(b-a));} return p[p.length-1][1];};
for(const d of document.querySelectorAll('.draw')){const L=d.getTotalLength();d.style.strokeDasharray=L;d.dataset.L=L;}
window.setT=function(t){
  for(const e of els){
    const t0=+e.dataset.t0,t1=+e.dataset.t1,A=e.dataset.a;
    if(t<t0-0.01||t>t1+0.01){e.style.opacity=0;continue}
    const out=cl((t1-t)/0.25), p=eo(cl((t-t0)/0.5));
    let op=out, tr='', cp='';
    if(A==='fade'){op=Math.min(out,cl((t-t0)/0.25));}
    else if(A==='rise'){op=Math.min(out,p); tr=`translateY(${(1-p)*36}px)`;}
    else if(A==='wipe'){cp=`inset(-10px ${(1-p)*100}% -10px -10px)`;}
    e.style.opacity=op; e.style.clipPath=cp; e.style.transform=tr;
    for(const d of e.querySelectorAll('.draw')){const q=eo(cl((t-(+d.dataset.t))/(+d.dataset.d)));
      d.style.strokeDashoffset=(+d.dataset.L)*(1-q);}
    for(const r of e.querySelectorAll('.rule')) r.style.width=(eo(cl((t-(+r.dataset.t))/0.6))*100)+'%';
    for(const r of e.querySelectorAll('.rv')){const q=eo(cl((t-(+r.dataset.t))/0.35));
      r.style.opacity=q; r.style.transform=`translateY(${(1-q)*16}px)`;}
    const sc=e.querySelector('.scale');
    if(sc){const v=kf(sc.dataset.k,t); sc.querySelector('.bar b').style.width=v+'%'; sc.querySelector('.pv').textContent=Math.round(v)+'%';}
    const bt=e.querySelector('.batt');
    if(bt){const v=kf(bt.dataset.k,t); bt.querySelector('.bar b').style.width=v+'%';
      bt.querySelector('.lvl').setAttribute('width',90*v/100);
      bt.querySelector('.pv').innerHTML=Math.round(v)+'<small>%</small>';
      bt.querySelector('.lab').textContent=v>=100?'ĐÃ ĐẦY NĂNG LƯỢNG':'ĐANG NẠP NĂNG LƯỢNG';}
  }
};
"""

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "work", "nangluong", "overlay.html")
open(out, "w").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
                     f'<body>{"".join(E)}<script>{JS}</script></body></html>')
print(len(E), "elements ->", out)
