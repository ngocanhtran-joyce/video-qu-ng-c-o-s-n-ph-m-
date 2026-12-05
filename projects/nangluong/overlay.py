"""Lớp chữ + chuyển động cho video "Nạp lại năng lượng" (chủ kênh tự dựng, Claude chỉ thêm đồ hoạ).
Phong cách công trình: chữ stencil (Big Shoulders Stencil), Anton, băng cảnh báo vàng–đen, mộc đỏ, thanh tiến độ, pin sạc.
usage: python3 projects/nangluong/overlay.py work/nangluong/overlay.html
Mốc thời gian theo cảnh trong video gốc (22,6s). Vùng mặt người lấy từ work/nangluong/faces.json — chữ đặt né mặt."""
import glob, json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FONTS = os.path.join(ROOT, ".cache", "fonts")


def ff(name, pat, weight):
    out = ""
    for sub in ("vietnamese", "latin", "latin-ext"):
        hits = glob.glob(f"{FONTS}/*/package/files/{pat.format(sub=sub)}")
        if hits:
            out += f"@font-face{{font-family:'{name}';src:url('file://{hits[0]}') format('woff2');font-weight:{weight};}}"
    if not out:
        sys.exit(f"Thiếu font {pat} — chạy bash setup.sh")
    return out


BOLT = ('<svg class="bolt" viewBox="0 0 24 40"><path d="M15 0 L2 23 H11 L8 40 L22 15 H13 Z" '
        'fill="currentColor" stroke="#111" stroke-width="1.6" stroke-linejoin="round"/></svg>')
TICK = '<svg class="tick" viewBox="0 0 40 40"><path d="M6 21 L16 31 L35 8" fill="none" stroke="currentColor" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def el(t0, t1, x, y, html, anim="slide", rot=0, w=None, cls=""):
    st = f"left:{x}px;top:{y}px;--r:{rot}deg;" + (f"width:{w}px;" if w else "")
    return f'<div class="el {cls}" data-t0="{t0}" data-t1="{t1}" data-a="{anim}" style="{st}">{html}</div>'


def sign(text, small=None):
    s = f'<div class="sm">{small}</div>' if small else ""
    return f'<div class="sign"><i class="haz"></i><div class="in">{s}<div class="big">{text}</div></div></div>'


E = [
    # ── HOOK 0–1.25s: hiện đủ từ 0s (t0 âm) ─────────────────────────────
    el(-1, 1.22, 0, 92, '<div class="tagline"><span>KHU VỰC VĂN PHÒNG CÔNG TRÌNH</span></div>', "fade", w=1080),
    el(-1, 1.22, 0, 160, '<div class="title"><div class="l1">CHỐT HỒ SƠ</div>'
       f'<div class="l2">RỒI NẠP PIN {BOLT}</div></div>', "fade", w=1080),
    el(0.30, 1.22, 60, 1540, '<div class="stamp"><div>ĐÃ DUYỆT</div></div>', "slam", rot=-11),

    # ── Đọc hồ sơ 1.3–6.5s (mặt ở y 140–990 → chữ ở dưới) ───────────────
    el(1.55, 6.45, 60, 1330, sign("RÀ SOÁT TỪNG TRANG", "BƯỚC 01"), "slide", rot=-2),
    # ── Sắp xếp hồ sơ 7.3–8.6s ─────────────────────────────────────────
    el(7.35, 8.55, 60, 1330, sign("SẮP XẾP HỒ SƠ", "BƯỚC 02"), "slide", rot=-2),
    # ── Cục sạc dự phòng 8.6–10.1s: chơi chữ "sạc" ───────────────────────
    el(8.65, 10.15, 70, 250, '<div class="board">'
       '<div class="row">Sạc dự phòng <span class="mini full"><b style="width:100%"></b></span><span class="pct g">100%</span></div>'
       '<div class="row rv" data-t="9.35">Còn người làm <span class="mini low"><b style="width:12%"></b></span><span class="pct r">12%</span></div>'
       '</div>', "pop", rot=1.5),
    # ── Gõ máy 10.2–12.4s ─────────────────────────────────────────────
    el(10.25, 12.1, 60, 1330, sign("CHỐT FILE CUỐI", "BƯỚC 03"), "slide", rot=-2),
    # Thanh tiến độ công việc chạy suốt phần làm việc
    el(1.55, 12.9, 60, 1590, '<div class="prog" data-k="1.55:0,6.5:40,8.6:62,10.2:78,12.1:100">'
       '<div class="lab"><span>TIẾN ĐỘ CÔNG VIỆC</span><span class="pv">0%</span></div>'
       '<div class="track"><b></b></div></div>', "slide", w=960),
    el(12.15, 12.95, 120, 860, '<div class="stamp big"><div>HOÀN THÀNH</div></div>', "slam", rot=-8),

    # ── Giờ nghỉ 13.0–20.3s (mặt ở góc phải trên x≥760, y≤750) ────────────
    el(13.05, 17.95, 50, 120, '<div class="tagline left"><span>TẠM DỪNG THI CÔNG</span></div>', "wipe", rot=-2),
    el(18.05, 20.3, 50, 120, f'<div class="tagline left"><span>NHIÊN LIỆU: 1 LY {BOLT}</span></div>', "wipe", rot=-2),
    el(13.2, 20.55, 90, 1400, '<div class="batt" data-k="13.2:12,15:35,17:58,18.6:80,20.15:100">'
       '<div class="lab">ĐANG NẠP NĂNG LƯỢNG</div>'
       f'<div class="cell"><b></b><div class="pv">12%</div>{BOLT}</div></div>', "pop", w=900),

    # ── Kết 20.4–22.6s: ảnh có viền đen trên (0–210) và dưới (1680–1920) ──
    el(20.55, 23, 0, 38, f'<div class="end1">{BOLT}NẠP LẠI NĂNG LƯỢNG{BOLT}</div>', "slam", w=1080),
    el(20.85, 23, 0, 1684, '<div class="haztape"></div>', "wipe", w=1080),
    el(21.0, 23, 0, 1736, '<div class="end2">CHO CÁC DỰ ÁN TIẾP THEO</div>', "slide", w=1080),
]

CSS = (ff("Stencil", "big-shoulders-stencil-display-{sub}-900-normal.woff2", 900)
       + ff("Stencil", "big-shoulders-stencil-display-{sub}-800-normal.woff2", 800)
       + ff("Anton", "anton-{sub}-400-normal.woff2", 400)
       + ff("BVP", "be-vietnam-pro-{sub}-700-normal.woff2", 700)
       + ff("BVP", "be-vietnam-pro-{sub}-800-normal.woff2", 800)) + """
html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden}
*{box-sizing:border-box}
:root{--y:#ffc61a;--k:#111;--red:#d8262e;--g:#38d16a}
.el{position:absolute;opacity:0;transform-origin:50% 50%;will-change:transform}
.bolt{width:.55em;height:.9em;vertical-align:-.08em;color:var(--y);margin:0 .12em}
.haz,.haztape{display:block;background:repeating-linear-gradient(-45deg,var(--k) 0 26px,var(--y) 26px 52px)}
/* hook */
.tagline{text-align:center}
.tagline span{display:inline-block;font-family:BVP;font-weight:800;font-size:34px;letter-spacing:3px;color:var(--k);
  background:var(--y);padding:8px 22px;border:5px solid var(--k);box-shadow:0 8px 20px rgba(0,0,0,.35)}
.tagline.left{text-align:left}.tagline.left span{font-size:40px}
.tagline .bolt{color:var(--k)}
.title{text-align:center;font-family:Stencil;font-weight:900;line-height:.92;
  text-shadow:0 6px 0 rgba(0,0,0,.55),0 0 30px rgba(0,0,0,.5)}
.title .l1{font-size:178px;color:#fff;letter-spacing:2px}
.title .l2{font-size:150px;color:var(--y);letter-spacing:2px}
.title .bolt{filter:drop-shadow(0 6px 0 rgba(0,0,0,.55))}
/* mộc đỏ */
.stamp{display:inline-block;padding:10px;border:9px solid var(--red);border-radius:14px;
  background:rgba(255,255,255,.06);box-shadow:0 0 0 3px rgba(216,38,46,.25)}
.stamp div{font-family:Stencil;font-weight:900;font-size:120px;line-height:1;color:var(--red);
  border:4px solid var(--red);border-radius:6px;padding:10px 30px 4px;letter-spacing:4px;
  -webkit-mask:repeating-radial-gradient(circle at 30% 40%,#000 0 3px,rgba(0,0,0,.75) 3px 5px)}
.stamp.big div{font-size:150px}
/* biển báo bước */
.sign{display:inline-block;background:var(--y);border:7px solid var(--k);box-shadow:0 14px 30px rgba(0,0,0,.45);overflow:hidden}
.sign .haz{height:22px;border-bottom:5px solid var(--k)}
.sign .in{padding:10px 30px 14px}
.sign .sm{font-family:BVP;font-weight:800;font-size:30px;letter-spacing:6px;color:var(--k);opacity:.75}
.sign .big{font-family:Anton;font-size:84px;line-height:1.08;color:var(--k);letter-spacing:1px}
/* bảng chơi chữ sạc */
.board{background:#fff;border:6px solid var(--k);border-radius:10px;padding:20px 30px;box-shadow:0 14px 30px rgba(0,0,0,.4);
  border-left:22px solid var(--y)}
.board .row{display:flex;align-items:center;gap:18px;font-family:BVP;font-weight:800;font-size:50px;color:var(--k);height:84px}
.mini{position:relative;display:inline-block;width:110px;height:50px;border:6px solid var(--k);border-radius:8px;padding:4px}
.mini::after{content:"";position:absolute;right:-16px;top:12px;width:10px;height:16px;background:var(--k);border-radius:0 3px 3px 0}
.mini b{display:block;height:100%;border-radius:2px}
.mini.full b{background:var(--g)}.mini.low b{background:var(--red)}
.pct{font-family:Anton;font-weight:400;font-size:56px}.pct.g{color:#1f9d4c}.pct.r{color:var(--red)}
.rv{opacity:0}
/* thanh tiến độ */
.prog{background:rgba(17,17,17,.82);border:5px solid var(--y);padding:14px 22px 20px;box-shadow:0 12px 26px rgba(0,0,0,.4)}
.prog .lab{display:flex;justify-content:space-between;font-family:Anton;font-size:50px;color:#fff;letter-spacing:2px;line-height:1.2}
.prog .pv{color:var(--y)}
.prog .track{height:46px;border:4px solid #fff;background:#2a2a2a;padding:4px}
.prog .track b{display:block;height:100%;width:0;background:repeating-linear-gradient(-45deg,var(--k) 0 18px,var(--y) 18px 36px);
  background-size:51px 100%}
/* pin */
.batt .lab{font-family:Anton;font-size:62px;color:#fff;letter-spacing:3px;margin-bottom:14px;text-shadow:0 4px 14px rgba(0,0,0,.7)}
.batt .cell{position:relative;width:840px;height:190px;border:12px solid #fff;border-radius:28px;padding:12px;
  background:rgba(0,0,0,.45);box-shadow:0 12px 30px rgba(0,0,0,.45)}
.batt .cell::after{content:"";position:absolute;right:-42px;top:50px;width:26px;height:66px;background:#fff;border-radius:0 10px 10px 0}
.batt .cell b{display:block;height:100%;width:12%;border-radius:12px;background:var(--red)}
.batt .pv{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:Anton;font-size:110px;color:#fff;
  text-shadow:0 4px 0 rgba(0,0,0,.6)}
.batt .cell .bolt{position:absolute;left:40px;top:32px;font-size:120px;color:#fff}
/* kết */
.end1{text-align:center;font-family:Stencil;font-weight:900;font-size:112px;line-height:1.2;color:var(--y);letter-spacing:1px;white-space:nowrap}
.end1 .bolt{font-size:.8em}
.haztape{height:34px;width:1080px}
.end2{text-align:center;font-family:Anton;font-size:92px;color:#fff;letter-spacing:4px;line-height:1.3}
"""

JS = """
const els=[...document.querySelectorAll('.el')];
const cl=x=>Math.max(0,Math.min(1,x));
const eo=x=>1-Math.pow(1-x,3);
const back=x=>{const c1=1.9,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const kf=(s,t)=>{const p=s.split(',').map(a=>a.split(':').map(Number));
  if(t<=p[0][0])return p[0][1]; for(let i=1;i<p.length;i++) if(t<=p[i][0]){const [a,va]=p[i-1],[b,vb]=p[i];
  return va+(vb-va)*((t-a)/(b-a));} return p[p.length-1][1];};
const mix=(a,b,k)=>a.map((v,i)=>Math.round(v+(b[i]-v)*k));
window.setT=function(t){
  for(const e of els){
    const t0=+e.dataset.t0,t1=+e.dataset.t1,A=e.dataset.a;
    if(t<t0-0.01||t>t1+0.01){e.style.opacity=0;continue}
    const out=cl((t1-t)/0.2); let op=out, tr='', cp='';
    if(A==='fade'){op=Math.min(out,cl((t-t0)/0.2));}
    else if(A==='slam'){const p=cl((t-t0)/0.16), q=t-t0-0.16;
      const sh=q>0&&q<0.22?Math.sin(q*90)*(1-q/0.22)*9:0;
      op=Math.min(out,cl(p*2.5)); tr=`translate(${sh}px,${sh*0.6}px) scale(${2.3-1.3*(p*p)})`;}
    else if(A==='slide'){const p=cl((t-t0)/0.38); op=Math.min(out,cl(p*4)); tr=`translateX(${(1-back(p))*-1150}px)`;}
    else if(A==='pop'){const p=cl((t-t0)/0.3); op=Math.min(out,eo(p)); tr=`scale(${0.6+0.4*back(p)})`;}
    else if(A==='wipe'){const p=eo(cl((t-t0)/0.35)); cp=`inset(-20px ${(1-p)*100}% -20px -20px)`;}
    e.style.opacity=op; e.style.clipPath=cp;
    e.style.transform=`${tr} rotate(var(--r))`;
    for(const r of e.querySelectorAll('.rv')){const p=cl((t-(+r.dataset.t))/0.25);
      r.style.opacity=eo(p); r.style.transform=`translateX(${(1-back(p))*-60}px)`;}
    const pg=e.querySelector('.prog');
    if(pg){const v=kf(pg.dataset.k,t); pg.querySelector('b').style.width=v+'%';
      pg.querySelector('b').style.backgroundPosition=`${t*80}px 0`; pg.querySelector('.pv').textContent=Math.round(v)+'%';}
    const bt=e.querySelector('.batt');
    if(bt){const v=kf(bt.dataset.k,t), b=bt.querySelector('.cell b');
      b.style.width=v+'%';
      const c=v<35?mix([216,38,46],[255,198,26],v/35):mix([255,198,26],[56,209,106],cl((v-35)/45));
      b.style.background=`rgb(${c})`;
      bt.querySelector('.pv').textContent=Math.round(v)+'%';
      const full=v>=100; bt.querySelector('.lab').textContent=full?'ĐÃ ĐẦY PIN!':'ĐANG NẠP NĂNG LƯỢNG';
      const bo=bt.querySelector('.bolt'); bo.style.opacity=full?1:0.55+0.45*Math.abs(Math.sin(t*5));
      bt.querySelector('.cell').style.boxShadow=full?`0 0 ${40+30*Math.abs(Math.sin(t*9))}px rgba(56,209,106,.9)`:'0 12px 30px rgba(0,0,0,.45)';}
  }
};
"""

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "work", "nangluong", "overlay.html")
open(out, "w").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
                     f'<body>{"".join(E)}<script>{JS}</script></body></html>')
print(len(E), "elements ->", out)
