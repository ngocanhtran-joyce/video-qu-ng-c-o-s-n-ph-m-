// Nhân vật chibi KTS Lê Đăng Đại — vẽ bằng SVG để giữ đồng nhất mọi cảnh.
// Đặc điểm lấy từ ảnh mẫu: tóc nâu đen xoăn rối bồng, kính gọng đen chữ nhật tròng cam nhạt,
// cười tươi lộ răng, mặt thon, râu lún phún cằm, vest than chì, sơ mi xanh navy có chữ thêu trắng ở cổ.
// chibi({pose, armL, armR, hat, vest, blink, mouth, item}) -> chuỗi <g> trong hệ toạ độ 400×620 (chân ở y=610).

const C = {
  skin: '#f4cba8', skinSh: '#e3aa86', skinHi: '#fde1c8',
  hair: '#2e211b', hairHi: '#4a372c', hairSh: '#1c1411',
  blazer: '#3d3c42', blazerHi: '#55545b', blazerSh: '#2a2a2f',
  shirt: '#1f3269', shirtHi: '#2c448a',
  pants: '#2b2b30', shoe: '#141416',
  lens: 'rgba(246,168,84,0.30)', frame: '#17171a',
};

function hairBack() {
  return `<path d="M88 200 C70 120 110 52 200 46 C292 42 336 110 318 200 C316 230 300 236 296 210 L104 210 C98 236 86 228 88 200Z" fill="${C.hairSh}"/>`;
}

function hairFront() {
  // Tóc bồng vuốt lên, gợn sóng, lệch sang phải; một lọn rơi xuống trán bên trái; hai bên mai ngắn
  return `
  <g fill="${C.hair}">
    <path d="M94 214 C84 160 94 112 122 90 C118 66 142 46 170 50 C186 30 222 30 238 46 C264 36 296 54 296 80
             C322 92 328 130 314 156 C320 178 314 200 306 214 L298 176 C292 156 274 146 254 148
             C242 134 220 130 204 140 C190 148 180 170 160 182 C166 166 162 156 152 154
             C132 154 114 170 104 206Z"/>
    <circle cx="150" cy="62" r="22"/><circle cx="206" cy="40" r="20"/><circle cx="262" cy="52" r="20"/><circle cx="300" cy="96" r="18"/><circle cx="112" cy="104" r="18"/>
  </g>
  <g fill="none" stroke="${C.hairHi}" stroke-width="5" stroke-linecap="round" opacity=".95">
    <path d="M132 96 C142 76 162 66 182 68"/>
    <path d="M196 52 C214 46 232 50 244 62"/>
    <path d="M254 62 C272 62 286 74 290 92"/>
    <path d="M150 118 C164 100 186 96 204 104"/>
    <path d="M218 96 C238 92 258 100 270 116"/>
    <path d="M286 124 C298 134 304 148 304 162"/>
    <path d="M112 140 C116 128 124 120 134 116"/>
  </g>
  <g fill="none" stroke="${C.hairSh}" stroke-width="4" stroke-linecap="round" opacity=".8">
    <path d="M170 140 C178 126 192 120 206 122"/>
    <path d="M232 124 C248 120 262 126 272 136"/>
    <path d="M124 160 C130 150 140 144 150 142"/>
  </g>`;
}

function face({ blink = 0, mouth = 'grin', brow = 0 } = {}) {
  const eyeH = Math.max(1.5, 11 * (1 - blink));
  const eye = (x) => mouth === 'shock'
    ? `<ellipse cx="${x}" cy="226" rx="9" ry="${Math.max(1.5, 12 * (1 - blink))}" fill="#2a1c16"/><circle cx="${x + 3}" cy="222" r="3" fill="#fff"/>`
    : `<g><ellipse cx="${x}" cy="226" rx="12" ry="${Math.max(1.5, 14 * (1 - blink))}" fill="#2a1c16"/>
        ${blink > .5 ? '' : `<circle cx="${x + 4}" cy="221" r="4" fill="#fff"/><circle cx="${x - 4}" cy="231" r="2" fill="#fff" opacity=".7"/>`}
        <path d="M${x - 16} 214 Q${x} 206 ${x + 16} 214" fill="none" stroke="#2a1c16" stroke-width="4" stroke-linecap="round"/></g>`;
  let m;
  if (mouth === 'grin') m = `
    <path d="M160 266 Q200 318 240 266 Q200 276 160 266Z" fill="#7a2c26"/>
    <path d="M163 267 Q200 278 237 267 L233 279 Q200 290 167 279Z" fill="#fff"/>
    <path d="M182 300 Q200 296 218 300 Q200 308 182 300Z" fill="#e0716a"/>
    <path d="M182 296 Q200 304 218 296" fill="none" stroke="#d98a80" stroke-width="3" stroke-linecap="round" opacity=".6"/>`;
  else if (mouth === 'shock') m = `<ellipse cx="200" cy="284" rx="15" ry="19" fill="#7a2c26"/><path d="M188 272 Q200 268 212 272 L210 278 Q200 276 190 278Z" fill="#fff"/>`;
  else if (mouth === 'talk') m = `<path d="M176 272 Q200 300 224 272 Q200 278 176 272Z" fill="#7a2c26"/><path d="M178 273 Q200 278 222 273 L220 278 Q200 282 180 278Z" fill="#fff"/>`;
  else m = `<path d="M178 274 Q200 292 222 274" fill="none" stroke="#7a2c26" stroke-width="5" stroke-linecap="round"/>`;
  return `
  <!-- tai -->
  <ellipse cx="92" cy="232" rx="17" ry="25" fill="${C.skin}"/><ellipse cx="94" cy="234" rx="8" ry="13" fill="${C.skinSh}"/>
  <ellipse cx="308" cy="232" rx="17" ry="25" fill="${C.skin}"/><ellipse cx="306" cy="234" rx="8" ry="13" fill="${C.skinSh}"/>
  <!-- mặt thon -->
  <path d="M98 190 C96 150 130 124 200 124 C270 124 304 150 302 190 C302 262 268 326 200 330 C132 326 98 262 98 190Z" fill="${C.skin}"/>
  <path d="M110 250 C124 300 160 326 200 330 C168 318 134 290 118 240Z" fill="${C.skinSh}" opacity=".45"/>
  <!-- râu lún phún -->
  <path d="M170 312 Q200 334 230 312 Q218 326 200 328 Q182 326 170 312Z" fill="#6b5446" opacity=".35"/>
  <g fill="#6b5446" opacity=".35">${[[178, 318], [190, 323], [204, 324], [216, 320], [184, 312], [222, 313], [196, 316], [210, 316]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="1.6"/>`).join('')}</g>
  <!-- má hồng -->
  <ellipse cx="138" cy="262" rx="18" ry="10" fill="#f19b8a" opacity=".35"/>
  <ellipse cx="262" cy="262" rx="18" ry="10" fill="#f19b8a" opacity=".35"/>
  <!-- lông mày -->
  <path d="M130 ${192 - brow} Q152 ${180 - brow} 176 ${188 - brow}" fill="none" stroke="${C.hair}" stroke-width="8" stroke-linecap="round"/>
  <path d="M224 ${188 - brow} Q248 ${180 - brow} 270 ${192 - brow}" fill="none" stroke="${C.hair}" stroke-width="8" stroke-linecap="round"/>
  ${eye(153)}${eye(247)}
  <!-- mũi -->
  <path d="M198 238 Q192 254 200 258 Q206 258 208 254" fill="none" stroke="${C.skinSh}" stroke-width="4" stroke-linecap="round"/>
  ${m}
  <!-- kính: gọng đen chữ nhật bo góc, tròng cam nhạt -->
  <g>
    <path d="M100 214 L92 222" stroke="${C.frame}" stroke-width="5"/><path d="M300 214 L308 222" stroke="${C.frame}" stroke-width="5"/>
    <rect x="110" y="200" width="84" height="50" rx="12" fill="${C.lens}" stroke="${C.frame}" stroke-width="6"/>
    <rect x="206" y="200" width="84" height="50" rx="12" fill="${C.lens}" stroke="${C.frame}" stroke-width="6"/>
    <path d="M194 216 Q200 210 206 216" fill="none" stroke="${C.frame}" stroke-width="5"/>
    <path d="M100 212 L110 210 M290 210 L300 212" stroke="${C.frame}" stroke-width="6" stroke-linecap="round"/>
    <path d="M120 208 L136 208 M216 208 L232 208" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".55"/>
  </g>`;
}

// Cánh tay: xoay quanh vai. ang = góc (độ, 0 = thõng xuống, dương = đưa ra ngoài).
function arm(side, ang, elbow = 0, hand = 'fist', item = '') {
  const sx = side === 'L' ? 134 : 266;
  const dir = side === 'L' ? 1 : -1;
  const a = ang * dir;
  const e = elbow * dir;
  const handSvg = {
    fist: `<circle cx="0" cy="0" r="17" fill="${C.skin}"/>`,
    open: `<g><circle cx="0" cy="0" r="18" fill="${C.skin}"/>${[-14, -5, 4, 13].map(x => `<rect x="${x - 4}" y="-34" width="9" height="22" rx="4.5" fill="${C.skin}"/>`).join('')}<rect x="${side === 'L' ? 12 : -26}" y="-12" width="16" height="8" rx="4" fill="${C.skin}"/></g>`,
    thumb: `<g><rect x="-17" y="-14" width="34" height="30" rx="12" fill="${C.skin}"/><rect x="-6" y="-40" width="12" height="30" rx="6" fill="${C.skin}"/><path d="M-12 -2 H10 M-12 6 H10" stroke="${C.skinSh}" stroke-width="2"/></g>`,
    point: `<g><circle cx="0" cy="0" r="17" fill="${C.skin}"/><rect x="-5" y="-46" width="11" height="36" rx="5.5" fill="${C.skin}"/></g>`,
  }[hand];
  return `
  <g transform="translate(${sx} 378) rotate(${a})">
    <rect x="-17" y="-6" width="34" height="62" rx="16" fill="${C.blazer}"/>
    <g transform="translate(0 50) rotate(${e})">
      <rect x="-15" y="-6" width="30" height="56" rx="14" fill="${C.blazer}"/>
      <rect x="-15" y="40" width="30" height="10" rx="4" fill="${C.shirt}"/>
      <g transform="translate(0 66) rotate(${side === 'L' ? 180 : 180})">${handSvg}</g>
      ${item ? `<g transform="translate(0 66)">${item}</g>` : ''}
    </g>
  </g>`;
}

function body({ vest = false } = {}) {
  return `
  <!-- chân -->
  <rect x="160" y="500" width="34" height="92" rx="10" fill="${C.pants}"/>
  <rect x="206" y="500" width="34" height="92" rx="10" fill="${C.pants}"/>
  <path d="M150 590 Q150 572 176 572 L196 572 L196 610 L156 610 Q146 608 150 590Z" fill="${C.shoe}"/>
  <path d="M250 590 Q250 572 224 572 L204 572 L204 610 L244 610 Q254 608 250 590Z" fill="${C.shoe}"/>
  <!-- thân -->
  <path d="M136 368 Q200 344 264 368 L278 500 Q200 520 122 500Z" fill="${C.blazer}"/>
  <path d="M176 352 L200 430 L224 352 Q200 344 176 352Z" fill="${C.shirt}"/>
  <!-- cổ áo sơ mi + chữ thêu -->
  <path d="M172 344 L198 384 L184 392 L162 356Z" fill="${C.shirtHi}"/>
  <path d="M228 344 L202 384 L216 392 L238 356Z" fill="${C.shirtHi}"/>
  <path d="M206 372 q4 -6 8 -2 q3 -5 7 -1 q2 -4 5 -2" fill="none" stroke="#fff" stroke-width="1.6" opacity=".85"/>
  <!-- ve áo vest -->
  <path d="M170 352 L200 442 L186 448 L152 382 L166 374 L156 364Z" fill="${C.blazerHi}"/>
  <path d="M230 352 L200 442 L214 448 L248 382 L234 374 L244 364Z" fill="${C.blazerHi}"/>
  <circle cx="200" cy="470" r="5" fill="#1b1b1f"/>
  <path d="M226 400 L252 398" stroke="${C.blazerSh}" stroke-width="4"/>
  ${vest ? `
  <path d="M140 372 L176 360 L196 470 L128 496Z" fill="#ff7a1a"/><path d="M260 372 L224 360 L204 470 L272 496Z" fill="#ff7a1a"/>
  <path d="M146 430 L194 424 L195 440 L142 448Z M254 430 L206 424 L205 440 L258 448Z" fill="#e8f0f2" opacity=".9"/>` : ''}
  <!-- cổ -->
  <rect x="182" y="318" width="36" height="34" rx="10" fill="${C.skinSh}"/>`;
}

function hardhat() {
  return `
  <g>
    <path d="M92 176 C92 92 146 52 200 52 C254 52 308 92 308 176Z" fill="#ffc51a"/>
    <path d="M190 54 L210 54 L214 176 L186 176Z" fill="#ffd95a"/>
    <path d="M120 120 C134 86 160 70 182 66" fill="none" stroke="#fff3b0" stroke-width="8" stroke-linecap="round" opacity=".7"/>
    <rect x="70" y="168" width="260" height="24" rx="12" fill="#f0ad00"/>
  </g>`;
}

// Đồ vật cầm tay (đặt tại bàn tay)
const ITEMS = {
  blueprint: `<g transform="rotate(-20)"><rect x="-70" y="-14" width="140" height="28" rx="14" fill="#cfe3f7"/><rect x="-70" y="-14" width="140" height="28" rx="14" fill="none" stroke="#7fa6cf" stroke-width="3"/><ellipse cx="70" cy="0" rx="8" ry="14" fill="#a9c8ea"/><path d="M-40 -14 V14 M10 -14 V14" stroke="#7fa6cf" stroke-width="2"/></g>`,
  clipboard: `<g transform="translate(-6 -4) rotate(-8)"><rect x="-38" y="-52" width="76" height="98" rx="8" fill="#a86b3c"/><rect x="-31" y="-42" width="62" height="82" rx="4" fill="#fff"/><rect x="-14" y="-58" width="28" height="14" rx="4" fill="#8a8a8a"/><path d="M-22 -26 l6 6 l10 -12 M-22 -2 l6 6 l10 -12 M-22 22 l6 6 l10 -12" fill="none" stroke="#1ca34a" stroke-width="4" stroke-linecap="round"/><path d="M0 -24 H22 M0 0 H22 M0 24 H22" stroke="#9aa" stroke-width="4" stroke-linecap="round"/></g>`,
  phone: `<g transform="rotate(10)"><rect x="-22" y="-44" width="44" height="80" rx="9" fill="#111"/><rect x="-17" y="-36" width="34" height="62" rx="4" fill="#3db5ff"/><path d="M-8 -8 q8 -10 16 0 q-8 10 -16 0" fill="#fff"/></g>`,
  pencil: `<g transform="rotate(30)"><rect x="-6" y="-60" width="12" height="70" fill="#ffc51a"/><path d="M-6 10 L0 24 L6 10Z" fill="#f2d2a2"/><rect x="-6" y="-66" width="12" height="8" fill="#e65a5a"/></g>`,
};

function chibi(o = {}) {
  const P = {
    idle: { L: [8, 0, 'fist'], R: [8, 0, 'fist'] },
    point: { L: [8, 0, 'fist'], R: [150, -30, 'point'] },
    thumb: { L: [12, 0, 'fist'], R: [45, 135, 'thumb'] },
    wave: { L: [8, 0, 'fist'], R: [125, 35, 'open'] },
    open: { L: [120, -20, 'open'], R: [120, -20, 'open'] },
    present: { L: [8, 0, 'fist'], R: [95, -10, 'open'] },
    hips: { L: [30, -110, 'fist'], R: [30, -110, 'fist'] },
    clip: { L: [40, -95, 'fist'], R: [45, 135, 'thumb'] },
    phone: { L: [40, -100, 'fist'], R: [125, 35, 'open'] },
  }[o.pose || 'idle'];
  const L = o.armL || P.L, R = o.armR || P.R;
  const itemL = o.itemL ? ITEMS[o.itemL] : '';
  const itemR = o.itemR ? ITEMS[o.itemR] : '';
  const behindL = L[0] < 60, behindR = R[0] < 60;
  const aL = arm('L', L[0], L[1], L[2], itemL), aR = arm('R', R[0], R[1], R[2], itemR);
  return `
  <g>
    <ellipse cx="200" cy="610" rx="110" ry="16" fill="#000" opacity=".18"/>
    ${behindL ? '' : ''}
    ${body(o)}
    ${aL}${aR}
    <g transform="rotate(${o.tilt || 0} 200 330)">
      ${o.hat ? '' : hairBack()}
      ${face(o)}
      ${o.hat ? hardhat() : hairFront()}
    </g>
  </g>`;
}

if (typeof module !== 'undefined') module.exports = { chibi, C };
