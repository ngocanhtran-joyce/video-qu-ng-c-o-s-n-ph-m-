"""Lớp đồ hoạ "8 thùng việc" trên kệ kho.  python3 graphics.py <overlay.html>"""
import glob, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def ff(fam, pkg, w, style="normal"):
    return "".join(f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{style};src:url('file://{p}');unicode-range:{r}}}"
        for sub, r in (("latin", "U+0000-00FF,U+2013-2026"), ("latin-ext", "U+0100-0101,U+0104-0109"),
                       ("vietnamese", "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0309,U+0323,U+1EA0-1EF9,U+20AB"))
        for p in glob.glob(f"{ROOT}/.cache/fonts/_fontsource_{pkg}/package/files/{pkg}-{sub}-{w}-{style}.woff2"))
fonts = ff("Osw", "oswald", 700) + ff("Be", "be-vietnam-pro", 600) + ff("Be", "be-vietnam-pro", 700) + ff("Be", "be-vietnam-pro", 800) + ff("Fr", "fraunces", 600, "italic")
C = 60 / 108
VIEC = ["Dòng tiền", "Công nợ", "Giá nhập", "Khách sỉ", "Tồn kho", "Thưởng Tết", "Giao hàng", "Nhân viên"]
CHON = [(1, 20.5, "Nợ cũ chưa thu"), (4, 24.5, "Keo sắp hết hạn sử dụng"), (6, 28.5, "Xe sắp nghỉ Tết")]  # (thùng, phách, lý do)
HOI = [(37, 46, "THU CÔNG NỢ", "Bán thêm đơn mới<br>hay <b>thu nợ cũ</b><br>trước Tết?"),
       (46, 55, "SOÁT TỒN KHO", "Thùng keo nào<br><b>sắp hết hạn</b><br>cần đẩy trước?"),
       (55, 64, "CHỐT GIAO HÀNG", "<b>Chốt đơn ngày nào</b><br>để keo tới công trình<br>kịp trước Tết?")]
data = json.dumps(dict(C=C, V=VIEC, K=CHON, H=HOI), ensure_ascii=False)
html = """<!doctype html><meta charset=utf-8><style>__F__
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;font-family:Be;color:#fff;background:transparent}
.a{position:absolute;left:0;width:1080px;text-align:center}
#g1,#g2{position:absolute;inset:0}
#g1{background:linear-gradient(transparent 670px,rgba(11,20,32,.78) 810px,rgba(11,20,32,.97) 960px,#0b1420 1080px)}
#g2{background:linear-gradient(transparent 760px,rgba(11,20,32,.72) 1060px,rgba(11,20,32,.95) 1400px,#0b1420 1560px)}
.tt{font:700 74px/1.3 Osw}.sb{font-weight:700;font-size:40px;color:#9fd0ff}
.bar{display:inline-block;background:#1769d6;border-radius:14px;padding:0 34px 10px}
.ke{position:absolute;left:34px;width:1012px;height:20px;border-radius:5px;background:linear-gradient(#2fa65a,#1c7a3e)}
.cot{position:absolute;top:975px;width:20px;height:625px;border-radius:5px;background:linear-gradient(90deg,#f08a24,#c96a10)}
.th{position:absolute;border-radius:8px;background:linear-gradient(160deg,#d9a86c,#bd8748);box-shadow:inset 0 0 0 3px rgba(90,55,15,.35),0 8px 18px rgba(0,0,0,.35)}
.th:before{content:'';position:absolute;left:43%;width:14%;top:0;height:27%;background:rgba(255,240,205,.6)}
.nh{position:absolute;left:7%;right:7%;top:36%;bottom:13%;background:#fff;border-radius:7px;color:#0d2f66;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:800;line-height:1.15;font-size:34px}
.so{position:absolute;border-radius:50%;background:#e5352b;color:#fff;font-weight:800;text-align:center;border:5px solid #fff}
#q{position:absolute;left:0;top:0;width:1080px;height:1920px}
#to{left:90px;top:965px;width:900px;height:590px}#to .nh{top:21%;bottom:8%;left:5%;right:5%;font-size:66px;line-height:1.42;font-weight:700}#to:before{height:15%}
#to b{color:#e5352b;font-weight:800}
</style><div id=g1></div><div id=g2></div>
<div id=hook><div class=a style="top:985px;font:700 74px/1.3 Osw">CUỐI NĂM LÀM</div>
<div class=a style="top:1090px;font:700 142px/1.25 Osw"><span class=bar>KEO HOÁ CHẤT</span></div>
<div class=a style="top:1300px;font:700 92px/1.3 Osw">GỠ VIỆC NÀO TRƯỚC?</div>
<div class="a sb" style="top:1435px">8 thùng việc, chọn 3 thùng gỡ trước Tết 2027</div></div>
<div id=hd><div class="a tt" id=tt style="top:775px"></div><div class="a sb" id=sb style="top:878px"></div></div>
<div id=kho><div class=cot style="left:34px"></div><div class=cot style="left:1026px"></div><div class=ke style="top:1262px"></div><div class=ke style="top:1562px"></div></div>
<div id=ths></div><div id=q><div class=th id=to><div class=nh><span id=qt></span></div></div></div>
<div id=out><div class=a style="top:1100px;font:700 78px/1.3 Osw">ANH CHỊ GỠ</div><div class=a style="top:1205px;font:700 116px/1.3 Osw;white-space:nowrap"><span class=bar>THÙNG NÀO TRƯỚC?</span></div>
<div class="a sb" style="top:1425px;font-size:46px;color:#fff">Bình luận số 1, 2 hay 3 nha!</div></div>
<script>const D=__D__,C=D.C,$=i=>document.getElementById(i),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),e=x=>1-Math.pow(1-cl(x),3),mx=(a,b,k)=>a+(b-a)*k;
const BW=218,BH=232,T=D.V.map((v,i)=>{const d=document.createElement('div');d.className='th';d.innerHTML='<div class=nh>'+v+'</div>';$('ths').append(d);
 const k=D.K.findIndex(x=>x[0]==i);let s=null;if(k>=0){s=document.createElement('div');s.className='so';s.textContent=k+1;$('ths').append(s)}
 return{d,s,k,x:68+(i%4)*241.5,y:(i<4?1262:1562)-BH,t:5.9+i*1.5}});
const TB=document.createElement('div');TB.className='so';$('q').append(TB);
const HD=b=>b<19?['8 THÙNG VIỆC DỒN MỘT LÚC','Anh chị đang ôm mấy thùng?',5]:b<32?['THÙNG NÀO KHÔNG ĐỂ LÂU ĐƯỢC?',...(D.K.filter(k=>b>=k[1]).map(k=>[k[2],k[1]]).pop()||['',19])]:b<37?['GỠ 3 THÙNG NÀY TRƯỚC','Mỗi thùng, trả lời 1 câu',32]:null;
window.setT=t=>{const b=t/C+1e-6,hook=b<5,out=b>=64,h=D.H.find(x=>b>=x[0]&&b<x[1]);
 $('hook').style.display=hook?'':'none';$('out').style.display=out?'':'none';$('g2').style.display=hook||out?'':'none';$('g1').style.display=hook||out?'none':'';$('out').style.opacity=e((b-64)/.7);
 const a=HD(b),z=!hook&&!out;$('hd').style.display=z?'':'none';
 if(h){$('tt').textContent=h[2];$('tt').style.fontSize='';$('sb').textContent='Trả lời 1 câu này trước:';$('hd').style.opacity=e((b-h[0])/.5)}
 else if(z){$('tt').textContent=a[0];$('tt').style.fontSize=a[0].length>26?'66px':'';$('sb').textContent=a[1];$('sb').style.opacity=e((b-a[2])/.4);$('hd').style.opacity=b<19?e((b-5)/.5):b<32?e((b-19)/.4):e((b-32)/.4)}
 if(h)$('sb').style.opacity=1;
 const g=z&&!h,m=e((b-32.2)/1.1);$('kho').style.display=$('ths').style.display=g?'':'none';$('kho').style.opacity=(b<19?e((b-5)/.6):1)*(1-m);
 if(g)T.forEach((o,i)=>{const p=cl((b-o.t)/.7),dy=-150*(1-p)*(1-p)-(p>=1?14*Math.sin(cl((b-o.t-.7)/.45)*Math.PI):0);let x=o.x,y=o.y+dy,w=BW,hh=BH,op=cl(p*2.5),f=34;
  if(o.k<0){op*=1-.62*e((b-20.5)/.8);op*=1-m;y+=60*m}
  else{const X=50+o.k*335;x=mx(x,X,m);y=mx(y,1090,m);w=mx(BW,310,m);hh=mx(BH,330,m);f=34+13*m}
  const s=o.d.style;s.left=x+'px';s.top=y+'px';s.width=w+'px';s.height=hh+'px';s.opacity=op;o.d.firstChild.style.fontSize=f+'px';
  if(o.s){const q=e((b-D.K[o.k][1])/.4),r=mx(68,92,m),u=o.s.style;u.opacity=q;u.width=u.height=r+'px';u.fontSize=r*.56+'px';u.lineHeight=r-12+'px';u.left=x+w-r*.72+'px';u.top=y-r*.3+'px';u.transform='scale('+(1.9-.9*q)+')'}});
 $('q').style.display=h?'':'none';if(h){const k=D.H.indexOf(h),q=e((b-h[0])/.8);$('q').style.opacity=cl(q*1.6);$('to').style.transform='translateY('+(1-q)*70+'px) scale('+(.9+.1*q)+')';
  $('qt').innerHTML=h[3];$('qt').style.opacity=e((b-h[0]-.9)/.6);TB.textContent=k+1;TB.style.cssText='left:905px;top:915px;width:122px;height:122px;font-size:70px;line-height:108px;transform:scale('+(1.6-.6*e((b-h[0]-.3)/.5))+')'}
};setT(0)</script>"""
open(sys.argv[1], "w").write(html.replace("__F__", fonts).replace("__D__", data))
