"""Lớp đồ hoạ "vòng tiền - hàng": bản đồ 5 trạm của doanh nghiệp thương mại.  python3 graphics.py <overlay.html>"""
import glob, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
def ff(fam, pkg, w, style="normal"):
    return "".join(f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{style};src:url('file://{p}');unicode-range:{r}}}"
        for sub, r in (("latin", "U+0000-00FF,U+2013-2026"), ("latin-ext", "U+0100-0101,U+0104-0109"),
                       ("vietnamese", "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0309,U+0323,U+1EA0-1EF9,U+20AB"))
        for p in glob.glob(f"{ROOT}/.cache/fonts/_fontsource_{pkg}/package/files/{pkg}-{sub}-{w}-{style}.woff2"))
fonts = ff("Osw", "oswald", 700) + ff("Be", "be-vietnam-pro", 600) + ff("Be", "be-vietnam-pro", 700) + ff("Be", "be-vietnam-pro", 800) + ff("Fr", "fraunces", 600, "italic")
C = 60 / 108
TRAM = [  # x, y trên bản đồ, phách tới trạm, tên, chỗ hay kẹt, câu hỏi, icon
 (225, 1075, 10, "Nhập hàng", "Đặt nhà máy", "Đặt sản xuất trước cho kịp", "<path d='M8 20h32v22H8zM8 20l5-8h22l5 8M24 3v24M17 20l7 8 7-8'/>"),
 (540, 1075, 15, "Tồn kho", "Hạn cũ đi trước", "Hạn cũ đi trước, hạn mới đi sau", "<path d='M5 43V17L24 6l19 11v26M13 43V25h22v18M13 34h22M24 25v18'/>"),
 (855, 1075, 19, "Chốt đơn", "Toàn đơn gấp", "Khách sỉ, khách thi công đơn gấp", "<path d='M11 8h26v35H11zM18 5h12v7H18zM17 27l5 6 10-12'/>"),
 (740, 1435, 24, "Giao hàng", "Xe dễ kẹt", "Tết xe dễ kẹt", "<path d='M3 11h26v23H3zM29 19h9l7 8v7H29z'/><circle cx=13 cy=36 r=4.5 /><circle cx=36 cy=36 r=4.5 />"),
 (340, 1435, 28, "Công nợ", "Đối chiếu + quà", "Đối chiếu sổ, tặng quà tích lũy", "<circle cx=24 cy=24 r=20 /><path d='M29 11v20M24 15h10M17 37h15'/><circle cx=23 cy=25.5 r=5.7 />")]
HOI = [(37, 41, 0, "<b>Mã nào, màu nào</b> đi nhiều?<br><b>Hàng nào</b> đang thịnh hành?", "Xem xu hướng cuối năm để đặt hàng"),
       (41, 46, 0, "<b>Đặt nhà máy</b><br>sản xuất trước cho kịp", "Xem xu hướng cuối năm để đặt hàng"),
       (46, 50, 3, "<b>Tết xe dễ kẹt</b><br>Công trình dồn dập", "Càng sát Tết càng phải giao sớm"),
       (50, 55, 3, "Khách sỉ, khách thi công<br><b>toàn đơn gấp</b>", "Càng sát Tết càng phải giao sớm"),
       (55, 59, 4, "<b>Đối chiếu công nợ</b><br>rõ ràng với khách", "Khép sổ đẹp với khách trước Tết"),
       (59, 64, 4, "<b>Tặng quà tích lũy</b><br>cả năm cho khách", "Khép sổ đẹp với khách trước Tết")]
data = json.dumps(dict(C=C, T=TRAM, H=HOI), ensure_ascii=False)
html = """<!doctype html><meta charset=utf-8><style>__F__
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;font-family:Be;color:#fff;background:transparent}
.a{position:absolute;left:0;width:1080px;text-align:center}
#g1,#g2,#sv{position:absolute;inset:0}
#g1{background:linear-gradient(transparent 670px,rgba(8,24,54,.78) 810px,rgba(8,24,54,.97) 950px,#081836 1050px)}
#g2{background:linear-gradient(transparent 760px,rgba(8,24,54,.72) 1060px,rgba(8,24,54,.95) 1400px,#081836 1560px)}
.tt{font:700 74px/1.3 Osw}.sb{font-weight:700;font-size:40px;color:#9fd0ff}
.bar{display:inline-block;background:#1769d6;border-radius:14px;padding:0 34px 10px;white-space:nowrap}
.n{position:absolute;border-radius:50%;background:#fff;border:7px solid #1769d6;display:flex;align-items:center;justify-content:center}
.n svg{width:62%;height:62%;fill:none;stroke:#1769d6;stroke-width:3.6;stroke-linejoin:round;stroke-linecap:round}
.n.r{background:#e5352b;border-color:#fff}.n.r svg{stroke:#fff}
.so{position:absolute;width:42px;height:42px;border-radius:50%;background:#0b2a5e;border:3px solid #fff;font-weight:800;font-size:23px;line-height:35px;text-align:center}
.nm{position:absolute;width:300px;text-align:center;font-weight:800;font-size:36px;line-height:1.2}
.tg{position:absolute;width:300px;text-align:center}.tg span{display:inline-block;font-weight:700;font-size:29px;line-height:1.2;background:rgba(255,255,255,.14);border-radius:9px;padding:3px 14px 5px}.tg.r span{background:#e5352b}
.box{position:absolute;width:92px;height:80px;border-radius:7px;background:linear-gradient(160deg,#e0b076,#bd8748);box-shadow:inset 0 0 0 3px rgba(90,55,15,.4),0 8px 16px rgba(0,0,0,.5)}
.box i{position:absolute;left:39px;top:0;width:14px;height:24px;background:rgba(255,240,205,.75)}.box b{position:absolute;left:7px;right:7px;top:30px;height:36px;background:#fff;border-radius:4px;color:#0d2f66;font-weight:800;font-size:22px;line-height:34px;text-align:center}
#q{position:absolute;left:80px;top:1240px;width:920px;height:345px;background:#fff;border-radius:26px;border-top:16px solid #e5352b;display:flex;align-items:center;justify-content:center;text-align:center;color:#0d2f66;font-weight:700;font-size:62px;line-height:1.42}#q b{color:#e5352b;font-weight:800}
</style><div id=g1></div><div id=g2></div>
<div id=hook><div class="a" style="top:0;height:1920px;background:linear-gradient(transparent 860px,rgba(8,24,54,.8) 1090px,rgba(8,24,54,.96) 1300px,#081836 1480px)"></div>
<div class="a sb" style="top:1062px;font-size:40px">Chủ doanh nghiệp thương mại</div>
<div class=a style="top:1108px;font:700 100px/1.4 Osw">MỘT THÙNG HÀNG</div>
<div class=a style="top:1234px;font:700 100px/1.4 Osw">PHẢI CHẠY BAO XA</div>
<div class=a style="top:1376px;font:700 106px/1.34 Osw"><span class=bar>MỚI THÀNH TIỀN?</span></div>
<svg width=1080 height=1920 style="position:absolute;inset:0" fill=none><path d="M110 1640H930" stroke="#33527f" stroke-width=40 stroke-linecap=round /><path d="M110 1640H880" stroke="#fff" stroke-opacity=.75 stroke-width=4 stroke-dasharray="20 18"/></svg>
<div class=n id=hd2 style="left:870px;top:1580px;width:120px;height:120px"><svg viewBox="0 0 48 48">__DONG__</svg></div><div class=box id=hb style="top:1548px"><i></i><b>HÀNG</b></div></div>
<div id=hd><div class="a tt" id=tt style="top:775px"></div><div class="a sb" id=sb style="top:878px"></div></div>
<div id=map><svg id=sv width=1080 height=1920 fill=none><g id=rd>
<path id=p1 d="M180 1075H900C1065 1075 1065 1435 900 1435H180C15 1435 15 1075 180 1075" stroke="#33527f" stroke-width=46 />
<path id=p2 d="M180 1075H900C1065 1075 1065 1435 900 1435H180C15 1435 15 1075 180 1075" stroke="#1f8bff" stroke-width=46 />
<path d="M180 1075H900C1065 1075 1065 1435 900 1435H180C15 1435 15 1075 180 1075" id=p3 stroke="#fff" stroke-opacity=.75 stroke-width=4 stroke-dasharray="20 18"/></g>
<path id=ln d="M130 1040H950" stroke="#33527f" stroke-width=14 /></svg>
<div class=a id=mid style="top:1243px;font-weight:800;font-size:38px;color:#9fd0ff">Tiền ra → hàng đi → tiền về</div><div id=ns></div><div id=box class=box><i></i><b>HÀNG</b></div></div>
<div id=q><span id=qt></span></div>
<div id=out><div class=a style="top:1100px;font:700 78px/1.3 Osw">DOANH NGHIỆP ANH CHỊ</div><div class=a style="top:1208px;font:700 122px/1.3 Osw"><span class=bar>KẸT Ở TRẠM MẤY?</span></div>
<div class="a sb" style="top:1430px;font-size:46px;color:#fff">Bình luận số trạm, từ 1 tới 5 nha!</div></div>
<script>const D=__D__,C=D.C,$=i=>document.getElementById(i),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),e=x=>1-Math.pow(1-cl(x),3),io=x=>{x=cl(x);return x*x*(3-2*x)},mx=(a,b,k)=>a+(b-a)*k;
const pa=$('p1'),L=pa.getTotalLength(),RED=[0,3,4];
const mk=(c,h)=>{const d=document.createElement('div');d.className=c;d.innerHTML=h;$('ns').append(d);return d};
const N=D.T.map((t,i)=>{let b=0,bd=1e9;for(let l=0;l<L*.9;l+=2){const p=pa.getPointAtLength(l),d=Math.hypot(p.x-t[0],p.y-t[1]);if(d<bd){bd=d;b=l}}
 return{t,l:b,n:mk('n','<svg viewBox="0 0 48 48">'+t[6]+'</svg>'),s:mk('so',i+1),m:mk('nm',t[3]),g:mk('tg','<span>'+t[4]+'</span>')}});
for(const p of['p1','p2','p3'])if(p!='p3')$(p).style.strokeDasharray=L;
window.setT=t=>{const b=t/C+1e-6,hook=b<5,out=b>=64,h=D.H.find(x=>b>=x[0]&&b<x[1]),z=!hook&&!out;
 $('hook').style.display=hook?'':'none';$('out').style.display=out?'':'none';$('g2').style.display=out?'':'none';$('g1').style.display=$('hd').style.display=$('map').style.display=z?'':'none';$('out').style.opacity=e((b-64)/.7);$('q').style.display=h?'':'none';if(hook){const k=io((b-.3)/3.7),w=1+.18*e((b-3.9)/.4);$('hb').style.left=80+k*690+'px';$('hb').style.transform='translateY('+(-7*Math.abs(Math.sin(b*Math.PI*2))*(k<1&&k>0?1:0))+'px)';$('hd2').style.transform='scale('+w+')'}if(!z)return;
 let T,s,b0,cur=-1;D.T.forEach((x,i)=>{if(b>=x[2])cur=i});
 if(h){T='TRẠM '+(h[2]+1)+': '+D.T[h[2]][3].toUpperCase();s=h[4];b0=D.H.find(x=>x[2]==h[2])[0]}
 else if(b>=32){T='KẸT 1 TRẠM, CẢ VÒNG CHẬM LẠI';s='Lo sớm 3 trạm này trước Tết';b0=32}
 else if(cur>=0){T='TRẠM '+(cur+1)+': '+D.T[cur][3].toUpperCase();s=D.T[cur][5];b0=D.T[cur][2]}
 else{T='MỘT VÒNG TIỀN RA, TIỀN VỀ';s='Doanh nghiệp thương mại sống nhờ vòng này';b0=5}
 $('tt').textContent=T;$('tt').style.fontSize=T.length>26?'66px':'';$('sb').textContent=s;$('hd').style.opacity=e((b-b0)/.45);
 const dr=io((b-5.2)/3),m0=cl((b-36.3)/.9),m=m0<.5?0:1,fa=e(Math.abs(2*m0-1));$('p1').style.strokeDashoffset=L*(1-dr);$('p3').style.opacity=cl((dr-.8)*5);$('rd').style.opacity=(1-m)*fa;$('ln').style.opacity=m*fa;$('ns').style.opacity=fa;$('mid').style.opacity=e((b-8)/.8)*(1-m)*fa;
 let l=N[0].l;N.forEach((o,i)=>{if(i)l=mx(l,o.l,io((b-o.t[2]+.7)/1.1))});
 $('p2').style.strokeDashoffset=L-(b<10?0:l);$('p2').style.opacity=b<10?0:1-.75*e((b-32)/.8);
 const p=pa.getPointAtLength(l),bo=$('box').style,a0=e((b-9.6)/.5);bo.left=p.x-46+'px';bo.top=p.y-134-30*(1-a0)+(-6*Math.abs(Math.sin(b*Math.PI)))*(b<32?1:0)+'px';bo.opacity=a0*(1-m)*fa;
 N.forEach((o,i)=>{const pop=e((b-6-i*.55)/.6),on=b>=o.t[2]-.05,red=RED.includes(i)&&b>=32.6+RED.indexOf(i)*.7,act=h&&h[2]==i,hr=h||m>0,
   x=mx(o.t[0],130+i*205,m),y=mx(o.t[1],1040,m),pu=red&&!h?1+.07*Math.sin((b-32)*Math.PI):1,r=mx(56,act?60:42,m)*pu*pop,dim=h&&!act?.45:1;
   o.n.className='n'+(red&&(!h||act)?' r':'');let q=o.n.style;q.left=x-r+'px';q.top=y-r+'px';q.width=q.height=2*r+'px';q.opacity=pop*(m>.99&&h&&!act?.6:1);
   q=o.s.style;q.left=x+r*.5+'px';q.top=y-r-10+'px';q.opacity=pop;
   q=o.m.style;q.left=x-150+'px';q.top=y+mx(62,act?64:50,m)+'px';q.opacity=pop*dim;q.fontSize=mx(36,act?34:27,m)+'px';
   o.g.className='tg'+(red?' r':'');q=o.g.style;q.left=x-150+'px';q.top=y+108+'px';const k=e((b-o.t[2]-.6)/.5);q.opacity=k*(1-m);q.transform='scale('+(.7+.3*k)+')'});
 if(h){const k=e((b-h[0]-.05)/.45);$('q').style.opacity=k;$('q').style.transform='translateY('+(1-k)*60+'px)';$('qt').innerHTML=h[3]}
};setT(0)</script>"""
open(sys.argv[1], "w").write(html.replace("__F__", fonts).replace("__D__", data).replace("__DONG__", TRAM[4][6]))
