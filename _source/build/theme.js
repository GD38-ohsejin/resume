
/* 글자 입자 배경: # @ x 글자로 된 게임패드가 터지고, 흩어진 글자들이 이름과 사람 아이콘을 만든 뒤, 화면 전체로 흩날렸다가 아래쪽에 둥글게 선 판 모양으로 정리됩니다. 다음 화면으로 넘어가면 그 화면의 아이콘으로 바뀝니다. */
(function(){
  var root = document.documentElement, cv = document.querySelector('.glyphs'); if (!cv || !cv.getContext) return;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!still) root.classList.add('fx');
  [].forEach.call(document.querySelectorAll('.pidx,.asecs'), function(l){ [].forEach.call(l.children, function(c, k){ c.style.setProperty('--n', k + 1); }); });
  var g = cv.getContext('2d'), PN = 22, PC = 9, PR = 16, N = PN * PC * PR,   /* 판 수, 판 하나의 가로·세로 글자 수 */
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
    start: function(x){   // 첫 화면 게임패드. 검정 = 몸통, 빨강 = 테두리, 파랑 = 버튼
      var b = new Path2D('M24 21C32 18 37 22 42 23H58C63 22 68 18 76 21C90 25 99 52 98 70C97 84 86 85 79 76L70 64H30L21 76C14 85 3 84 2 70C1 52 10 25 24 21Z');
      x.fill(b); x.strokeStyle = '#f00'; x.lineWidth = 3.4; x.stroke(b);
      cut(x, function(){ dot(x, 24, 40, 11); dot(x, 76, 40, 11.5); dot(x, 38, 54, 9.4); dot(x, 62, 54, 9.4); x.fillRect(43, 32, 14, 7); });
      x.fillStyle = x.strokeStyle = '#00f'; x.fillRect(15.5, 37.5, 17, 5); x.fillRect(21.5, 31.5, 5, 17);
      dot(x, 76, 32.8, 3); dot(x, 76, 47.2, 3); dot(x, 68.8, 40, 3); dot(x, 83.2, 40, 3); x.fillRect(45, 34, 10, 3);
      [38, 62].forEach(function(a){ x.lineWidth = 2.2; x.beginPath(); x.arc(a, 54, 6.6, 0, 7); x.stroke(); dot(x, a, 54, 2.6); }); },
    person: function(x){ dot(x, 50, 26, 22); x.fill(new Path2D('M8 98C8 68 26 55 50 55S92 68 92 98Z')); },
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
  var P = []; for (var i = 0; i < N; i++) P.push({ x: 0, y: 0, s: 0, a: 0, c: 0, fx: 0, fy: 0, fs: 0, fa: 0, tx: 0, ty: 0, ts: 0, ta: 0, tw: 1, wd: 1, u: 0, v: 0, k: 0, r: Math.random(), q: Math.random(), X: Math.random(), Y: Math.random() });
  var name = '', t0 = 0, busy = false, birth = 0, geo = null, burst = false, OUT = 2100, END = 2900;   // OUT = 터지는 때, END = 다시 모이기 시작하는 때 (ms)
  function nameCells(){   // 화면에 놓일 이름 글자를 작은 칸으로 나눈 좌표
    var el = document.querySelector('.cover-n'), t = el && el.firstChild; if (!t || t.nodeType !== 3) return null;
    var st = getComputedStyle(el), c = document.createElement('canvas'), x, d, gap = parseFloat(st.fontSize) / 21, out = [], rg = document.createRange();
    c.width = W; c.height = H; x = c.getContext('2d', { willReadFrequently: true }); x.font = st.fontWeight + ' ' + st.fontSize + ' ' + st.fontFamily;
    var up = x.measureText('오').fontBoundingBoxAscent;
    for (var i = 0; i < t.length; i++) { rg.setStart(t, i); rg.setEnd(t, i + 1); var b = rg.getBoundingClientRect(); x.fillText(t.data[i], b.left, b.top + up); }
    var bx = el.getBoundingClientRect(), y0 = Math.max(0, bx.top); d = x.getImageData(0, 0, W, H).data;
    for (var y = y0; y < Math.min(H, bx.bottom + 10); y += gap) for (var k = gap / 2; k < W; k += gap) if (d[(Math.floor(y) * W + Math.floor(k)) * 4 + 3] > 120) out.push([k, y, gap * 1.35]);
    return out.length ? out : null;
  }
  function aim(shape, cx, cy, size, n, now, word){
    name = shape; burst = false; t0 = now; busy = true; geo = { x: cx, y: cy, r: size };
    var list = shape === 'field' || shape === 'loose' || shape === 'ring' ? null : cells(shape, n), m = list ? list.length : 0, seen = -1, last = -1;
    P.forEach(function(p, i){
      p.fx = p.x; p.fy = p.y; p.fs = p.s; p.fa = p.a; p.w = 0;
      if (shape === 'ring') { var pn = Math.floor(i / (PC * PR)), at = i % (PC * PR); p.f = pn; p.u = (at % PC + .5) / PC - .5; p.v = 1 - (Math.floor(at / PC) + .5) / PR; p.n = pn % 5 === 2 ? 1 : 0; p.ta = 0; return; }
      if (shape === 'loose') { p.tx = p.X * W; p.ty = p.Y * H; p.ts = p.q < .07 ? 26 + p.r * 16 : 9 + p.q * 9; p.n = p.r < .5 ? 1 : 0; p.ta = i % 3 ? 0 : .35 + .5 * p.r; return; }   // 화면 전체에 흩날림
      if (!list) { var gap = 26; p.tx = Math.floor(p.r * W / gap) * gap; p.ty = Math.floor(p.q * H / gap) * gap; p.ts = 9; p.ta = i % 9 ? 0 : .13; p.n = 0; return; }
      if (word && i % 2) { var l = Math.floor(i * word.length / N), o = word[l]; p.w = 1; p.tx = o[0]; p.ty = o[1]; p.ts = o[2]; p.ta = l === last ? 0 : 1; last = l; p.n = 0; return; }
      var j = Math.floor(i * m / N), q = list[j]; p.u = q[0]; p.v = q[1];
      p.tx = cx + q[0] * size; p.ty = cy + q[1] * size; p.ts = size / n * 1.18;
      p.ta = j === seen ? 0 : .8 + .2 * (.5 - q[1]); seen = j; p.n = 1; p.z = q[2];
    });
    wake();
  }
  var raf = 0, timer = 0;
  function wake(){ if (!raf) { clearTimeout(timer); timer = 0; raf = requestAnimationFrame(draw); } }
  /* 둥글게 선 판들. 천천히 돌고, 글자마다 화면 위 자리(tx, ty)·크기·밝기를 매번 계산함 */
  function ring(now){
    var small = W < 720, R = Math.min(W * (small ? .56 : .4), 860), ph = Math.min(H * .3, R * (small ? .9 : .5)), pw = R * .27, cy = H * (small ? .87 : .97), D3 = R * 2.7, sp = .2, cp = .98, turn = still ? .2 : now / 21000, gap = Math.min(pw / PC, ph / PR) * 1.05;
    for (var f = 0, i = 0; f < PN; f++) {
      var t = f / PN * Math.PI * 2 + turn, ct = Math.cos(t), st = Math.sin(t), d = t + Math.PI / 2 + .85, dx = Math.cos(d), dz = Math.sin(d), dim = f % 5 === 2 ? .95 : .4 + .5 * ((f * 7) % 10) / 10;
      for (var q = 0; q < PC * PR; q++, i++) {
        var p = P[i], X = R * ct + p.u * pw * dx, Z = R * st + p.u * pw * dz, Y = p.v * ph, k = D3 / (D3 - Z * cp - Y * sp);
        p.tx = W / 2 + X * k; p.ty = cy - (Y * cp - Z * sp) * k; p.ts = gap * k;
        p.tw = Math.max(.22, Math.min(1, Math.abs(dx + dz * cp * X * k / D3) * 1.25));   // 옆으로 선 판은 글자도 얇게
        var near = Math.min(1, Math.max(0, (k - .7) / .85)), col = q % PC, row = Math.floor(q / PC), rim = !col || col === PC - 1 || !row || row === PR - 1;
        p.ta = dim * (.35 + .65 * p.tw) * (.3 + .7 * near) * (rim ? 1 : .55);
        if (Math.abs(p.tx - W / 2) < 34 && p.ty > H - (small ? 160 : 125)) p.ta *= .15;   // Scroll 글자 자리
        if (p.ty > H - 76) p.ta *= Math.max(0, (H - 30 - p.ty) / 46);
      }
    }
  }
  function draw(now){
    if (name === 'person' && now - t0 > 2300) aim('loose', 0, 0, 0, 0, now); else if (name === 'loose' && now - t0 > 1250) aim('ring', 0, 0, 0, 0, now);
    var pad = name === 'start', T = now - birth, air = name === 'loose', round = name === 'ring'; if (round) ring(now);
    raf = 0; if (pad && T >= END) { intro = false; place(); return; }
    if (pad && T >= OUT && !burst) {   // 터짐: 가운데에서 바깥으로 튀어 나감
      burst = true; P.forEach(function(p){ var a = Math.atan2(p.y - geo.y, p.x - geo.x) + (p.q - .5) * 1.1, v = (.12 + .88 * p.r) * Math.max(W, H) * .62; p.fx = p.x; p.fy = p.y; p.fs = p.s; p.vx = Math.cos(a) * v; p.vy = Math.sin(a) * v; if (!p.ta) p.a = .7; p.fa = p.a; p.g = p.q < .12 ? 3.2 : p.q; p.c = p.r < .3 ? 1 : 0; });
    } g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H);
    var moving = false, dt = now - t0, tick = Math.floor(now / 140), zoom = 1, show = 1, hit = 0, co = 1, si = 0, bw = 0;
    if (pad && !burst) {
      var z = Math.min(1, T / 1300); hit = Math.min(1, Math.max(0, (T - 1750) / 350)); show = Math.min(1, T / 300);
      zoom = (1 + 6 * Math.pow(1 - z, 3)) * (1 - .12 * hit * hit); var yaw = Math.sin(T / 420) * .32 * (1 - hit); co = Math.cos(yaw); si = Math.sin(yaw);
    }
    if (burst) {
      var bt = (T - OUT) / (END - OUT); bw = 1 - Math.pow(1 - bt, 3);
      if (bt < .45) { var fl = 1 - bt / .45, R = geo.r * (.35 + bw * .9), gr = g.createRadialGradient(geo.x, geo.y, 0, geo.x, geo.y, R); gr.addColorStop(0, 'rgba(255,140,110,' + .5 * fl * fl + ')'); gr.addColorStop(1, 'rgba(255,98,66,0)'); g.globalAlpha = 1; g.fillStyle = gr; g.fillRect(geo.x - R, geo.y - R, R * 2, R * 2); }
    }
    for (var i = 0; i < N; i++) {
      var p = P[i];
      if (burst) {
        p.x = p.fx + p.vx * bw; p.y = p.fy + p.vy * bw; p.s = p.fs * (1 + p.g * bw); p.a = p.fa + (.85 - p.fa) * bw; if ((i + tick) % 4 === 0) p.k = (i * 13 + tick * 5) % 3;
      } else if (pad) {
        var far = zoom / (1 - p.u * si * .4), sh = hit * hit * 9;   // 좌우로 살짝 돌아 보이게, 터지기 직전에는 떨림
        p.x = geo.x + p.u * co * geo.r * far + (Math.random() - .5) * sh; p.y = geo.y + p.v * geo.r * far + (Math.random() - .5) * sh; p.s = p.ts * far;
        p.k = p.z ? (p.r < .45 ? 1 : 0) : 2; p.c = p.z === 2 || hit > p.q + .15 ? 1 : 0; p.a = p.ta ? (p.z ? .95 : .34 + .5 * hit) * show : 0;
      } else {
        var e = still ? 1 : Math.min(1, Math.max(0, (dt - p.r * 420) / 1150)); if (e < 1) moving = true; if (e > .45) p.c = p.n;
        var w = air ? 1 - Math.pow(1 - e, 3) : e < .5 ? 4 * e * e * e : 1 - Math.pow(-2 * e + 2, 3) / 2, b = Math.sin(Math.PI * w) * 70 * (p.q - .5);
        p.x = p.fx + (p.tx - p.fx) * w + b; p.y = p.fy + (p.ty - p.fy) * w - b * .8; if (air) { p.x += Math.sin(now / 1900 + p.X * 40) * 14 * w; p.y += Math.cos(now / 2300 + p.Y * 40) * 14 * w; } p.s = p.fs + (p.ts - p.fs) * w; p.a = p.fa + (p.ta - p.fa) * w;
        if (p.w) { if (dt < 1950) moving = true; if (dt > 1600) p.a = Math.max(0, 1 - (dt - 1600) / 350) * p.ta; }   // 이름은 다 모이면 진짜 글자로 바뀜
        if (!still && (e < 1 ? (i + tick) % 5 === 0 : (i * 7 + tick) % 61 === 0) || !p.k && p.k !== 0) p.k = (i * 13 + tick * 5) % 10 < 5 ? 0 : (i + tick) % (round ? 3 : 4);   // 글자가 조금씩 바뀜
      }
      if (p.a < .02 || p.x < -60 || p.y < -60 || p.x > W + 60 || p.y > H + 60) continue;
      p.wd += ((round ? p.tw : 1) - p.wd) * (still ? 1 : .08); var pwid = p.s * p.wd;
      g.globalAlpha = Math.min(1, p.a); g.drawImage(spr[p.c][p.k], p.x - pwid / 2, p.y - p.s / 2, pwid, p.s);
    }
    if (still || document.hidden) return;
    if (pad || moving || air || round) raf = requestAnimationFrame(draw);
    else timer = setTimeout(wake, name === 'field' ? 400 : 140);   // 다 모인 뒤에는 가끔만 다시 그림
  }

  /* 화면마다 어떤 아이콘을 어디에 둘지 */
  var spots = [['#cover', 'person'], ['#experience', 'pad'], ['#projects-sec .big-intro', 'swords'], ['#about-sec .big-intro', 'card'], ['#ab01', 'bulb'], ['#ab02', 'aim']].map(function(s){ var el = document.querySelector(s[0]); return { el: el, icon: s[1], t: el && (el.id === 'cover' ? el : el.querySelector('.big,.h2,.side')) }; }).filter(function(s){ return s.t; });
  function off(e){ var x = 0, y = 0; for (; e; e = e.offsetParent) { x += e.offsetLeft; y += e.offsetTop; } return [x, y]; }   // 움직이는 중에도 제자리 기준
  var cur = null, intro = !still && scrollY < 40 && !location.hash, wait = 0;
  function place(force){
    wait = 0; var y = innerHeight * .55, hit = null, now = performance.now();
    if (intro && scrollY < 40) {
      root.setAttribute('data-scene', 'intro');
      if (name !== 'start') birth = now; else if (force !== true || burst) return;
      aim('start', W / 2, H / 2, Math.min(W * .9, H * .95, 900), 62, now); return;
    }
    var first = intro === false && name === 'start' && scrollY < 40;
    intro = false;
    spots.forEach(function(s){ var r = s.el.getBoundingClientRect(); if (r.top <= y && r.bottom > y) hit = s; });
    if (hit === cur && name && name !== 'start' && force !== true) return;
    cur = hit; root.setAttribute('data-scene', hit ? (hit.icon === 'person' ? 'cover' : 'side') : 'off');
    if (hit && hit.icon === 'person' && !first) { aim('ring', 0, 0, 0, 0, now); return; }
    if (hit && hit.icon === 'person') { var sub = document.querySelector('.cover-r'), h = Math.max(120, Math.min(H * .42, W * .74, H - 126 - (off(sub)[1] - off(hit.el)[1] + 72 + sub.offsetHeight) - 26)); /* 직무 글자에 닿지 않게 */ aim('person', W / 2, H - 126 - h / 2, h, 42, now, nameCells()); return; }
    var gs = hit ? parseFloat(getComputedStyle(hit.t).getPropertyValue('--gs-on')) ? parseFloat(getComputedStyle(hit.t).paddingTop) - 30 : 0 : 0;
    if (!gs) { aim('field', 0, 0, 0, 0, now); return; }
    var o = off(hit.t), q = off(hit.el);
    aim(hit.icon, o[0] - scrollX + parseFloat(getComputedStyle(hit.t).paddingLeft) + gs / 2, o[1] - q[1] + 72 + gs / 2, gs, 34, now);
  }
  function fit(){ D = Math.min(2, devicePixelRatio || 1); W = root.clientWidth; H = innerHeight; cv.width = W * D; cv.height = H * D; place(true); }
  addEventListener('scroll', function(){ if (!wait) wait = requestAnimationFrame(place); }, { passive: true });
  addEventListener('resize', fit);
  document.addEventListener('visibilitychange', function(){ if (document.hidden) return; if (intro && !burst) birth = performance.now(); wake(); });
  fit();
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
