"""Lớp đồ hoạ bảng ô 5x5.  python3 graphics.py <overlay.html>"""
import glob, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def ff(fam, pkg, w, style="normal"):
    return "".join(f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{style};src:url('file://{p}');unicode-range:{r}}}"
        for sub, r in (("latin", "U+0000-00FF,U+2013-2026"), ("latin-ext", "U+0100-0101,U+0104-0109"),
                       ("vietnamese", "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0309,U+0323,U+1EA0-1EF9,U+20AB"))
        for p in glob.glob(f"{ROOT}/.cache/fonts/_fontsource_{pkg}/package/files/{pkg}-{sub}-{w}-{style}.woff2"))
fonts = ff("Osw", "oswald", 700) + ff("Be", "be-vietnam-pro", 600) + ff("Be", "be-vietnam-pro", 700) + ff("Be", "be-vietnam-pro", 800) + ff("Fr", "fraunces", 600, "italic")
C = 60 / 108
GRID = [["Nhà thầu", "Đại lý", "Chốt sổ cuối năm", "Nhà cung cấp", "Trước 23 tháng Chạp"],
        ["Khách nợ cũ", "Công nợ", "Dòng tiền", "Giá nhập", "Công trình chạy Tết"],
        ["Cửa hàng VLXD", "Tồn kho", "KEO<br>CUỐI NĂM", "Giao hàng", "Xe nghỉ Tết"],
        ["Thợ nhôm kính", "Hạn sử dụng", "Khách sỉ", "Thưởng Tết", "Kho nghỉ Tết"],
        ["Khách mới", "Đơn gấp", "Khách tỉnh xa", "Nhân viên", "Mở hàng đầu năm"]]
inner = [(1,1),(1,2),(1,3),(2,3),(3,3),(3,2),(3,1),(2,1)]
who = [(0,0),(0,1),(0,3),(1,0),(2,0),(3,0),(4,0),(4,2),(4,3)]
when = [(0,2),(0,4),(1,4),(2,4),(3,4),(4,4),(4,1)]
T0 = {(2,2): 5.8 * C}
for i, c in enumerate(inner): T0[c] = (10.7 + i * .8) * C
for i, c in enumerate(who): T0[c] = (20 + i * .6) * C
for i, c in enumerate(when): T0[c] = (26 + i * .6) * C
cells = [{"r": r, "c": c, "t": T0[(r, c)], "h": GRID[r][c]} for r in range(5) for c in range(5)]
Hd = [  # t0, t1 (phách), nhãn, tiêu đề, dòng phụ
 (5,10,"BƯỚC 1","GHI CHỦ ĐỀ VÀO Ô GIỮA",""), (10,19,"BƯỚC 2","ĐIỀN 8 Ô SÁT BÊN","Chủ doanh nghiệp đang lo gì?"),
 (19,25.7,"BƯỚC 3","ĐIỀN TIẾP VÒNG NGOÀI","Việc đó liên quan tới ai?"), (25.7,32,"BƯỚC 3","ĐIỀN TIẾP VÒNG NGOÀI","Vướng khi nào, dịp nào?"),
 (32,37,"BƯỚC 4","KHOANH 2 Ô ĐANG KẸT NHẤT","= 1 việc cần làm ngay"),
 (37,46,"VÍ DỤ A","ĐẠI LÝ + CÔNG NỢ",""), (46,55,"VÍ DỤ B","TỒN KHO + HẠN SỬ DỤNG",""), (55,64,"VÍ DỤ C","GIAO HÀNG + XE NGHỈ TẾT","")]
Ex = [(37,46,"A",(0,1),(1,1),"<b>Bán thêm đơn mới</b><br>hay <b>thu nợ cũ</b><br>trước Tết?"),
      (46,55,"B",(2,1),(3,1),"Thùng keo nào<br><b>sắp hết hạn</b><br>cần đẩy trước?"),
      (55,64,"C",(2,3),(2,4),"<b>Chốt đơn ngày nào</b><br>để keo tới công trình<br><b>kịp trước Tết?</b>")]
data = json.dumps(dict(C=C, cells=cells, Hd=Hd, Ex=Ex), ensure_ascii=False)
html = """<!doctype html><meta charset=utf-8><style>__F__
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;font-family:Be;color:#fff;background:transparent}
.a{position:absolute;left:0;width:1080px;text-align:center}
#g1,#g2{position:absolute;inset:0}
#g1{background:linear-gradient(transparent 670px,rgba(11,20,32,.78) 810px,rgba(11,20,32,.97) 960px,#0b1420 1080px)}
#g2{background:linear-gradient(transparent 760px,rgba(11,20,32,.72) 1060px,rgba(11,20,32,.95) 1400px,#0b1420 1560px)}
.pill{display:inline-block;background:#ffa51f;color:#0b1420;font-weight:800;font-size:32px;padding:5px 26px 7px;border-radius:40px}
.tt{font:700 70px/1.3 Osw}.sb{font-weight:600;font-size:36px;color:#e6ebf2}
.cell{position:absolute;display:flex;align-items:center;justify-content:center;text-align:center;border:2px solid rgba(255,255,255,.32);background:rgba(255,255,255,.07);font-weight:600;line-height:1.2}
.mid{background:#ffa51f;color:#0b1420;font-weight:800;border-color:#ffa51f}
#box{position:absolute;border:6px solid #fff;border-radius:18px}
#bl{position:absolute;width:52px;height:52px;border-radius:50%;background:#ffa51f;color:#0b1420;font-weight:800;font-size:32px;line-height:50px;text-align:center}
.q{font-weight:700;font-size:66px;line-height:1.55}.q b{background:#ffa51f;color:#0b1420;font-weight:800;border-radius:12px;padding:0 18px 4px}
</style><div id=g1></div><div id=g2></div>
<div id=hook><div class=a style="top:992px;font:italic 600 62px/1.2 Fr">Cuối năm, chủ doanh nghiệp</div>
<div class=a style="top:1080px;font:700 158px/1.3 Osw;color:#ffb02e">KEO HOÁ CHẤT</div>
<div class=a style="top:1305px;font:700 84px/1.3 Osw">ĐANG KẸT Ở ĐÂU?</div>
<div class=a style="top:1430px;font-weight:700;font-size:40px">(Vẽ 1 bảng, gỡ rối trước Tết 2027)</div></div>
<div id=hd><div class=a style="top:762px"><span class=pill id=pl></span></div><div class="a tt" id=tt style="top:820px"></div><div class="a sb" id=sb style="top:914px"></div></div>
<div id=grid></div><div id=box></div><div id=bl></div>
<div id=qq><div class="a sb" style="top:1040px">Việc cần trả lời ngay:</div><div class="a q" id=qt style="top:1110px"></div></div>
<div id=out><div class=a style="top:1110px;font:700 74px/1.3 Osw">ANH CHỊ ĐANG KẸT</div><div class=a style="top:1205px;font:700 172px/1.3 Osw;color:#ffb02e">Ở Ô NÀO?</div>
<div class=a style="top:1445px;font-weight:700;font-size:44px">Bình luận bên dưới nha!</div></div>
<script>const D=__D__,C=D.C,$=i=>document.getElementById(i),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),e=x=>1-Math.pow(1-cl(x),3);
const X=50,Y=985,W=980,H=590;
for(const c of D.cells){const d=document.createElement('div');d.className='cell'+(c.r==2&&c.c==2?' mid':'');d.innerHTML='<span>'+c.h+'</span>';$('grid').append(d);c.d=d}
const rect=(r,c,k)=>{ // k=0: bảng 3x3 lớn, k=1: bảng 5x5
 const w3=W/3,h3=H/3,w5=W/5,h5=H/5,m=(a,b)=>a+(b-a)*k;return[X+m((c-1)*w3,c*w5),Y+m((r-1)*h3,r*h5),m(w3,w5),m(h3,h5)]};
window.setT=t=>{const b=t/C+1e-6,hook=b<5,out=b>=64;
 $('hook').style.display=hook?'':'none';$('out').style.display=out?'':'none';$('g2').style.display=hook||out?'':'none';$('g1').style.display=hook||out?'none':'';
 $('out').style.opacity=e((b-64)/.7);
 const h=D.Hd.find(h=>b>=h[0]&&b<h[1]);$('hd').style.display=h?'':'none';
 if(h){$('pl').textContent=h[2];$('tt').textContent=h[3];$('sb').textContent=h[4];$('hd').style.opacity=h[0]==25.7?1:e((b-h[0])/.5)}
 const x=D.Ex.find(x=>b>=x[0]&&b<x[1]),q=x&&b>=x[0]+3.6;
 $('grid').style.display=!hook&&!out&&!q?'':'none';const k=e((b-19)/1);
 for(const c of D.cells){const[l,tp,w,hh]=rect(c.r,c.c,k),o=(c.r%4==0||c.c%4==0),s=c.d.style,m=c.r==2&&c.c==2;
  s.left=l+'px';s.top=tp+'px';s.width=w+1+'px';s.height=hh+1+'px';s.fontSize=(m?58-25*k:46-17*k)+'px';s.padding=(m?0:8)+'px';
  let op=o?k:1;const on=x&&[x[3],x[4]].some(p=>p[0]==c.r&&p[1]==c.c);if(x&&!on)op*=1-.75*e((b-x[0])/.5);s.opacity=op;
  const a=e((t-c.t)/.22),sp=c.d.firstChild.style;sp.opacity=a;sp.transform='scale('+(.7+.3*a)+')';sp.display='inline-block';
  if(m){s.background='rgba(255,165,31,'+a+')'}}
 const bx=x&&!q;$('box').style.display=$('bl').style.display=bx?'':'none';
 if(bx){const a=rect(...x[3],1),z=rect(...x[4],1),p=e((b-x[0]-.4)/.8),s=$('box').style;
  s.left=a[0]-3+'px';s.top=a[1]-3+'px';s.width=z[0]+z[2]-a[0]+7+'px';s.height=z[1]+z[3]-a[1]+7+'px';s.clipPath='inset(-4px '+(100-100*p)+'% -4px -4px)';
  $('bl').textContent=x[2];$('bl').style.left=a[0]-26+'px';$('bl').style.top=a[1]-26+'px';$('bl').style.opacity=p}
 $('qq').style.display=q?'':'none';if(q){$('qt').innerHTML=x[5];const a=e((b-x[0]-3.6)/.6);$('qq').style.opacity=a;$('qq').style.transform='translateY('+(1-a)*30+'px)'}
};setT(0)</script>"""
open(sys.argv[1], "w").write(html.replace("__F__", fonts).replace("__D__", data))
