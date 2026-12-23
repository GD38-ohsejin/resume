
/* 글자 입자 배경: # @ x 글자들이 화면에 줄지어 채워졌다가 이름과 둥근 띠를 만듭니다. 다음 화면으로 넘어가면 이름이 입자처럼 퍼지고, 그 화면의 아이콘으로 모입니다. */
(function(){
  var root = document.documentElement, cv = document.querySelector('.glyphs'); if (!cv || !cv.getContext) return;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!still) root.classList.add('fx');
  [].forEach.call(document.querySelectorAll('.pidx,.asecs'), function(l){ [].forEach.call(l.children, function(c, k){ c.style.setProperty('--n', k + 1); }); });
  var g = cv.getContext('2d'), ROW = 10, COL = 280, NN = 1200, N = ROW * COL + NN,   /* 띠의 줄 수, 한 줄의 글자 수, 이름에 쓰는 글자 수 */
     W = 0, H = 0, D = 1, CH = '#@x+·';

  /* 글자 그림을 색깔별로 미리 그려 둠 */
  var INK = ['#f5f5f6', '#ff6242'], spr = INK.map(function(col){ return CH.split('').map(function(c){
    var s = document.createElement('canvas'); s.width = s.height = 40; var x = s.getContext('2d');
    x.fillStyle = col; x.font = '700 38px Consolas,Menlo,monospace'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(c, 20, 21); return s; }); });

  /* 아이콘: 100x100 안에 그린 뒤 칸마다 채워졌는지 읽음 */
  function cut(x, f){ x.globalCompositeOperation = 'destination-out'; f(); x.globalCompositeOperation = 'source-over'; }
  function dot(x, a, b, r){ x.beginPath(); x.arc(a, b, r, 0, 7); x.fill(); }
  function line(x, a, w){ x.lineWidth = w; x.beginPath(); for (var i = 0; i < a.length; i += 2) x.lineTo(a[i], a[i + 1]); x.stroke(); }
  var ICON = {
    pad: function(x){ x.fill(new Path2D('M27 24H73C91 24 99 50 98 68C97 84 83 86 75 74L68 63H32L25 74C17 86 3 84 2 68C1 50 9 24 27 24Z')); cut(x, function(){ x.fillRect(19, 40, 20, 6); x.fillRect(26, 33, 6, 20); dot(x, 67, 48, 4); dot(x, 76, 39, 4); }); },
    swords: function(x){ [0, 1].forEach(function(m){ x.save(); if (m) { x.translate(100, 0); x.scale(-1, 1); } if (m) cut(x, function(){ line(x, [10, 10, 72, 72], 15); }); x.fill(new Path2D('M4 4L18 8L72 62L62 72L8 18Z')); line(x, [54, 80, 80, 54], 7); line(x, [68, 68, 90, 90], 8); dot(x, 92, 92, 6); x.restore(); }); },
    card: function(x){ x.fill(new Path2D('M4 18H96V82H4Z')); cut(x, function(){ dot(x, 28, 40, 9); x.fill(new Path2D('M12 70C12 56 19 52 28 52S44 56 44 70Z')); x.fillRect(54, 33, 32, 6); x.fillRect(54, 47, 32, 6); x.fillRect(54, 61, 20, 6); }); },
    bulb: function(x){ dot(x, 50, 36, 33); x.fill(new Path2D('M32 60H68L63 78H37Z')); x.fillRect(38, 83, 24, 5); x.fillRect(42, 92, 16, 5); cut(x, function(){ line(x, [38, 40, 46, 48, 46, 78], 4); line(x, [62, 40, 54, 48, 54, 78], 4); }); },
    aim: function(x){ dot(x, 50, 50, 40); cut(x, function(){ dot(x, 50, 50, 30); }); dot(x, 50, 50, 10); line(x, [50, 0, 50, 28], 7); line(x, [50, 72, 50, 100], 7); line(x, [0, 50, 28, 50], 7); line(x, [72, 50, 100, 50], 7); }
  };
  var memo = {};
  function cells(name, n){   // 켜진 칸의 가운데 좌표 (-.5 ~ .5)
    var key = name + n; if (memo[key]) return memo[key];
    var c = document.createElement('canvas'), z = 4; c.width = c.height = n * z; var x = c.getContext('2d', { willReadFrequently: true });
    x.scale(n * z / 100, n * z / 100); ICON[name](x);
    var d = x.getImageData(0, 0, n * z, n * z).data, out = [];
    for (var j = 0; j < n; j++) for (var i = 0; i < n; i++) { var s = 0; for (var k = 0; k < z * z; k++) s += d[((j * z + (k >> 2)) * n * z + i * z + (k & 3)) * 4 + 3]; if (s > 255 * z * z * .5) { var o = ((j * z + 2) * n * z + i * z + 2) * 4; out.push([(i + .5) / n - .5, (j + .5) / n - .5, d[o + 2] > 128 ? 2 : d[o] > 128 ? 1 : 0]); } }
    return memo[key] = out;
  }

  /* 입자 하나 = 글자 하나. from 에서 to 로 움직임 */
  var P = []; for (var i = 0; i < N; i++) P.push({ x: 0, y: 0, s: 0, a: 0, c: 0, fx: 0, fy: 0, fs: 0, fa: 0, tx: 0, ty: 0, ts: 0, ta: 0, u: 0, v: 0, k: 0, r: Math.random(), q: Math.random(), X: Math.random(), Y: Math.random() });
  (function(){ var a = 0, b = 0; P.forEach(function(p, i){ if (Math.floor((i + 1) * NN / N) > Math.floor(i * NN / N)) { p.id = a++; p.nm = 1; } else { p.id = b++; p.nm = 0; } }); })();   // nm: 이름을 만드는 글자
  var name = '', t0 = 0, birth = 0, settled = false, LINES = 1750, OUT = 850;   // LINES = 줄이 채워지는 시간, OUT = 이름이 퍼지는 시간 (ms)
  function nameCells(){   // 화면에 놓일 이름 글자를 작은 칸으로 나눈 좌표
    var el = document.querySelector('.cover-n'), t = el && el.firstChild; if (!t || t.nodeType !== 3) return null;
    var st = getComputedStyle(el), c = document.createElement('canvas'), x, d, gap = Math.max(3.6, parseFloat(st.fontSize) / 24), out = [], rg = document.createRange();
    c.width = W; c.height = H; x = c.getContext('2d', { willReadFrequently: true }); x.font = st.fontWeight + ' ' + st.fontSize + ' ' + st.fontFamily;
    var up = x.measureText('오').fontBoundingBoxAscent;
    for (var i = 0; i < t.length; i++) { rg.setStart(t, i); rg.setEnd(t, i + 1); var b = rg.getBoundingClientRect(); x.fillText(t.data[i], b.left, b.top + scrollY + up); }
    var bx = el.getBoundingClientRect(), y0 = Math.max(0, bx.top + scrollY), y1 = Math.min(H, bx.bottom + scrollY + 10); d = x.getImageData(0, 0, W, H).data;
    for (var y = y0; y < y1; y += gap) for (var k = 0; k < W; k += gap) {   // 칸마다 획이 덮은 만큼 진하게
      var sum = 0; for (var q = 0; q < 16; q++) sum += d[(Math.min(H - 1, Math.floor(y + ((q >> 2) + .5) * gap / 4)) * W + Math.min(W - 1, Math.floor(k + ((q & 3) + .5) * gap / 4))) * 4 + 3];
      sum /= 16 * 255; if (sum > .3) out.push([k + gap / 2, y + gap / 2, gap * 1.45, Math.min(1, .25 + sum)]);
    }
    return out.length ? out : null;
  }
  function aim(shape, cx, cy, size, n, now){
    name = shape; t0 = now; settled = false;
    var list = ICON[shape] ? cells(shape, n) : null, m = list ? list.length : 0, seen = -1, word = shape === 'title' ? nameCells() : null, last = -1;
    var cell = Math.sqrt(W * H / N), cols = Math.ceil(W / cell), rows = Math.ceil(H / cell); if (cols * rows > N) { cell *= 1.02; cols = Math.floor(W / cell) + 1; }
    P.forEach(function(p, i){
      p.fx = p.x; p.fy = p.y; p.fs = p.s; p.fa = p.a;
      if (shape === 'lines') {   // 화면을 채우는 줄. 줄마다 번갈아 왼쪽·오른쪽에서 나옴
        var row = Math.floor(i / cols), col = i % cols, back = row % 2; p.tx = (col + .5) * cell; p.ty = (row + .5) * cell; p.ts = cell * .92; p.d = 60 * row % 420 + (back ? cols - col : col) / cols * 750; p.b = back ? 1 : -1;
        p.n = p.r < .07 ? 1 : 0; p.ta = p.ty > H + cell ? 0 : .16 + .6 * p.q * p.q; return;
      }
      if (shape === 'title') {
        if (!p.nm) { p.n = p.q < .24 ? 1 : 0; p.ta = 0; return; }
        if (!word) { p.ta = 0; return; }
        var l = Math.floor(p.id * word.length / NN), o = word[l]; p.tx = o[0]; p.ty = o[1]; p.ts = o[2]; p.ta = l === last ? 0 : o[3]; last = l; p.n = 0; return;
      }
      if (shape === 'loose') {   // 이름과 띠가 바깥으로 터지듯 퍼짐
        var a = Math.atan2(p.y - H * .3, p.x - W / 2) + (p.q - .5) * 1.2, v = (.1 + p.X) * Math.max(W, H) * (p.nm ? .55 : .22); p.tx = p.x + Math.cos(a) * v; p.ty = p.y + Math.sin(a) * v; p.ts = p.s * (p.q < .12 ? 3 : 1 + p.Y); p.ta = p.a * .42; p.n = p.r < .25 ? 1 : 0; return;
      }
      if (!list) { var gap = 26; p.tx = Math.floor(p.r * W / gap) * gap; p.ty = Math.floor(p.q * H / gap) * gap; p.ts = 9; p.ta = i % 13 ? 0 : .13; p.n = 0; return; }
      var j = Math.floor(i * m / N), q = list[j]; p.tx = cx + q[0] * size; p.ty = cy + q[1] * size; p.ts = size / n * 1.18;
      p.ta = j === seen ? 0 : .8 + .2 * (.5 - q[1]); seen = j; p.n = 1;
    });
    wake();
  }
  var raf = 0, timer = 0;
  function wake(){ if (!raf) { clearTimeout(timer); timer = 0; raf = requestAnimationFrame(draw); } }
  /* 둥근 띠: 글자들이 줄을 맞춰 돌지만 저마다 조금씩 어긋나 있음. 글자마다 화면 위 자리(tx, ty)·크기·밝기를 매번 계산함 */
  function ring(now){
    var small = W < 720, R = Math.min(W * (small ? .56 : .4), 860), ph = Math.min(H * .13, R * .3), D3 = R * 2.7, sp = Math.max(.1, Math.min(.34, H * .09 / R)), cp = Math.sqrt(1 - sp * sp), cy = H * (small ? .86 : .945) - 1.59 * R * sp, tm = still ? 0 : now;
    for (var j = 0; j < N; j++) {
      var p = P[j]; if (p.nm) continue; var i = p.id, row = i % ROW, lane = (row + .5) / ROW - .5, stray = p.r > .9 ? 1 : 0, wide = .35 + Math.abs(lane) * 1.3;   // 가장자리 줄일수록 더 흐트러짐
      var t = (Math.floor(i / ROW) + (p.X - .5) * .7) / COL * Math.PI * 2 + tm / 26000 * (1 + (row % 3 - 1) * .12);
      var rad = R * (1 + (p.Y - .5) * (stray ? .42 : .1 * wide)), X = rad * Math.cos(t), Z = rad * Math.sin(t);
      var Y = ph * (.5 + lane + (p.q - .5) * (stray ? 1.3 : .2 * wide) + .13 * Math.sin(t * 3 + tm / 1900) + .03 * Math.sin(tm / 900 + p.X * 40)), k = D3 / (D3 - Z * cp - Y * sp), near = Math.min(1, Math.max(0, (k - .7) / .8));
      p.tx = W / 2 + X * k; p.ty = cy - (Y * cp - Z * sp) * k; p.ts = Math.max(R * .0205, 8.5) * k * (.75 + p.Y * .6);
      p.ta = (small && i % 20 >= 10 ? 0 : 1) * (.3 + .7 * Math.abs(Math.sin(t))) * (.24 + .76 * near) * (.35 + .65 * p.X) * (stray ? .55 : 1.05 - Math.abs(lane) * 1.1);
      var cx = (p.tx - W / 2) / 110, cv2 = (p.ty - (H - (small ? 126 : 92))) / 52, c = cx * cx + cv2 * cv2; if (c < 1) p.ta *= .1 + .9 * c * c;   // PRESS ENTER 자리
      if (box && p.ty < box[1] + 10) { var bx = Math.abs(p.tx - W / 2) / (box[0] / 2 + 30); if (bx < 1.3) p.ta *= bx < 1 ? .1 : .1 + .9 * (bx - 1) / .3; }   // 시작 메뉴 자리
      if (p.ty > H - 76) p.ta *= Math.max(0, (H - 30 - p.ty) / 46);
    }
  }
  function draw(now){
    var lines = name === 'lines', title = name === 'title', air = name === 'loose', dt = now - t0;
    raf = 0; if (lines && dt >= LINES) { intro = false; place(); return; }
    if (air && dt >= OUT) { name = ''; place(true); return; }
    if (title) ring(now);
    g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H);
    var moving = false, tick = Math.floor(now / 140), sweep = title && !still ? (now % 5200) / 1100 * W * 1.4 - W * .2 : -999;
    for (var i = 0; i < N; i++) {
      var p = P[i], e, w;
      if (lines) {
        e = Math.min(1, Math.max(0, (dt - p.d) / 320)); w = 1 - Math.pow(1 - e, 3); p.x = p.tx + p.b * 90 * (1 - w); p.y = p.ty; p.s = p.ts; p.a = p.ta * w * (e > 0 && e < 1 ? 2.2 : 1) * (1 + .35 * Math.sin(p.tx / 130 + p.ty / 90 - now / 260)); p.c = p.n; p.k = (i * 13 + Math.floor(tick * (.4 + p.r))) % 3;
      } else {
        e = still ? 1 : air ? Math.min(1, dt / OUT) : Math.min(1, Math.max(0, (dt - p.r * 420) / 1150)); if (e < 1) moving = true; if (e > .45) p.c = p.n;
        w = air ? 1 - Math.pow(1 - e, 3) : e < .5 ? 4 * e * e * e : 1 - Math.pow(-2 * e + 2, 3) / 2; var b = air ? 0 : Math.sin(Math.PI * w) * 70 * (p.q - .5);
        p.x = p.fx + (p.tx - p.fx) * w + b; p.y = p.fy + (p.ty - p.fy) * w - b * .8; p.s = p.fs + (p.ts - p.fs) * w; p.a = p.fa + (p.ta - p.fa) * w;
        if (title && p.nm) { p.k = (i * 13 + Math.floor(tick * (.12 + .25 * p.r))) % 3; if (e === 1) p.c = Math.abs(p.x + (p.y - H * .25) * .5 - sweep) < 34 ? 1 : 0; }   // 이름 위로 주황빛이 지나감
        else if (!still && (e < 1 ? (i + tick) % 5 === 0 : (i * 7 + tick) % 61 === 0) || !p.k && p.k !== 0) p.k = (i * 13 + tick * 5) % 10 < 5 ? 0 : (i + tick) % (title ? 3 : 4);   // 글자가 조금씩 바뀜
      }
      if (p.a < .02 || p.x < -60 || p.y < -60 || p.x > W + 60 || p.y > H + 60) continue;
      g.globalAlpha = Math.min(1, p.a); g.drawImage(spr[p.c][p.k], p.x - p.s / 2, p.y - p.s / 2, p.s, p.s);
    }
    if (still || document.hidden) return;
    if (lines || title || air || moving) raf = requestAnimationFrame(draw);
    else timer = setTimeout(wake, name === 'field' ? 400 : 140);   // 다 모인 뒤에는 가끔만 다시 그림
  }

  /* 화면마다 어떤 아이콘을 어디에 둘지 */
  var spots = [['#cover', 'title'], ['#experience', 'pad'], ['#projects-sec .big-intro', 'swords'], ['#about-sec .big-intro', 'card'], ['#ab01', 'bulb'], ['#ab02', 'aim']].map(function(s){ var el = document.querySelector(s[0]); return { el: el, icon: s[1], t: el && (el.id === 'cover' ? el : el.querySelector('.big,.h2,.side')) }; }).filter(function(s){ return s.t; });
  function off(e){ var x = 0, y = 0; for (; e; e = e.offsetParent) { x += e.offsetLeft; y += e.offsetTop; } return [x, y]; }   // 움직이는 중에도 제자리 기준
  var box = null, cur = null, intro = !still && scrollY < 40 && !location.hash, wait = 0;
  function place(force){
    wait = 0; var y = innerHeight * .55, hit = null, now = performance.now();
    if (intro && scrollY < 40) { root.setAttribute('data-scene', 'intro'); if (name !== 'lines' || force === true) aim('lines', 0, 0, 0, 0, now); return; }
    intro = false;
    if (name === 'loose') return;
    if (name === 'title') { if (scrollY <= 40) settled = true; else if (settled && !still) { aim('loose', 0, 0, 0, 0, now); return; } }   // 첫 화면을 떠나는 순간 이름이 퍼짐
    spots.forEach(function(s){ var r = s.el.getBoundingClientRect(); if (r.top <= y && r.bottom > y) hit = s; });
    if (hit === cur && name && name !== 'lines' && force !== true) return;
    cur = hit; root.setAttribute('data-scene', hit ? (hit.icon === 'title' ? 'cover' : 'side') : 'off');
    if (hit && hit.icon === 'title') { var mn = document.querySelector('.tmenu'); box = [mn.offsetWidth, off(mn)[1] + mn.offsetHeight]; aim('title', 0, 0, 0, 0, now); if (scrollY <= 40) settled = true; return; }
    var gs = hit ? parseFloat(getComputedStyle(hit.t).getPropertyValue('--gs-on')) ? parseFloat(getComputedStyle(hit.t).paddingTop) - 30 : 0 : 0;
    if (!gs) { aim('field', 0, 0, 0, 0, now); return; }
    var o = off(hit.t), q = off(hit.el);
    aim(hit.icon, o[0] - scrollX + parseFloat(getComputedStyle(hit.t).paddingLeft) + gs / 2, o[1] - q[1] + 72 + gs / 2, gs, 34, now);
  }
  function fit(){ D = Math.min(2, devicePixelRatio || 1); W = root.clientWidth; H = innerHeight; cv.width = W * D; cv.height = H * D; place(true); }
  addEventListener('scroll', function(){ if (!wait) wait = requestAnimationFrame(place); }, { passive: true });
  addEventListener('resize', fit);
  document.addEventListener('visibilitychange', function(){ if (document.hidden) return; if (intro) place(true); wake(); });
  root.setAttribute('data-glyph', ''); fit();
  /* 시작 메뉴: 게임처럼 위아래 키로 고르고 Enter 로 시작 */
  var items = [].slice.call(document.querySelectorAll('.tmenu a')), sel = 0;
  function pick(k){ sel = (k + items.length) % items.length; items.forEach(function(a, i){ a.classList.toggle('on', i === sel); }); }
  items.forEach(function(a, i){ a.addEventListener('mouseenter', function(){ pick(i); }); a.addEventListener('focus', function(){ pick(i); }); });
  addEventListener('keydown', function(e){
    if (e.defaultPrevented || e.ctrlKey || e.altKey || e.metaKey || scrollY > 40 || root.getAttribute('data-scene') !== 'cover' || root.style.overflow === 'hidden') return;
    var t = document.activeElement; if (t && t !== document.body && items.indexOf(t) < 0) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); pick(sel + (e.key === 'ArrowDown' ? 1 : -1)); if (items.indexOf(t) >= 0) items[sel].focus({ preventScroll: true }); }
    else if (e.key === 'Enter' && items.indexOf(t) < 0) { e.preventDefault(); items[sel].click(); }
  });
  addEventListener('load', function(){ if (!intro) place(true); });
})();

/* 넓은 화면: 휠 한 번에 한 화면씩 넘깁니다. 화면보다 긴 곳(플레이 내역)과 자기소개 본문 안은 평소처럼 스크롤됩니다. */
(function(){
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var pages = [].slice.call(document.querySelectorAll('#cover,#top,#experience,#play,.big-intro,.proj'));
  var from = 0, last = 0, inner = 0, busy = false;
  [].forEach.call(document.querySelectorAll('.asecs'), function(b){ b.addEventListener('scroll', function(){ inner = Date.now(); }, { passive: true }); });
  addEventListener('wheel', function(e){
    if (e.defaultPrevented || e.ctrlKey || e.shiftKey || !e.deltaY || innerWidth < 1100 || document.documentElement.style.overflow === 'hidden') return;
    var now = Date.now(), dir = e.deltaY > 0 ? 1 : -1, box = e.target.closest && e.target.closest('.asecs');
    if (busy && (now - from < 800 || (now - last < 90 && now - from < 1500))) { last = now; e.preventDefault(); return; }   // 넘어가는 중, 트랙패드 관성
    busy = false;
    if (box && (dir > 0 ? box.scrollTop + box.clientHeight < box.scrollHeight - 2 : box.scrollTop > 2)) return;
    if (box && now - inner < 350) { inner = now; e.preventDefault(); return; }   // 본문 끝에 닿자마자 넘어가지 않게
    var i = 0;
    pages.forEach(function(p, k){ if (p.getBoundingClientRect().top <= 80) i = k; });
    var r = pages[i].getBoundingClientRect();
    if (dir > 0 ? r.bottom > innerHeight + 6 : r.top < 64) return;
    var t = pages[i + dir]; if (!t) return;
    e.preventDefault(); busy = true; from = last = now;
    scrollTo({ top: t.getBoundingClientRect().top + scrollY - 72, behavior: 'smooth' });
  }, { passive: false });
})();
