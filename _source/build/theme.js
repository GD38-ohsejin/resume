
/* 글자 입자 배경: # @ x 글자들이 화면에 줄지어 채워졌다가 이름과 둥근 띠를 만듭니다. 다음 화면으로 넘어가면 이름이 입자처럼 퍼지고, 그 화면의 아이콘으로 모입니다. */
(function(){
  var root = document.documentElement, cv = document.querySelector('.glyphs'); if (!cv || !cv.getContext) return;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!still) root.classList.add('fx');
  [].forEach.call(document.querySelectorAll('.pidx,.asecs'), function(l){ [].forEach.call(l.children, function(c, k){ c.style.setProperty('--n', k + 1); }); });
  var g = cv.getContext('2d'), N = 2600, W = 0, H = 0, D = 1, CH = '#@x+·';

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
  var P = []; for (var i = 0; i < N; i++) P.push({ x: 0, y: 0, s: 0, a: 0, c: 0, n: 0, fx: 0, fy: 0, fs: 0, fa: 0, tx: 0, ty: 0, ts: 0, ta: 0, k: i % 3, r: Math.random(), q: Math.random(), X: Math.random(), Y: Math.random() });
  var name = '', t0 = 0, settled = false, OUT = 850;   // OUT = 이름이 글자로 퍼지는 시간 (ms)

  /* ── 시작 화면: 커서가 직무를 타이핑하고, 화면을 가로지르는 선들이 지나가며 이름의 외곽선을 남김 ── */
  /* 이름을 이루는 사각형 [x, y, 너비, 높이]. 글자 하나가 100x100, 글자 사이 34 */
  var BOX = [
    [[34, 0, 32, 11], [20, 7, 18, 13], [62, 7, 18, 13], [11, 16, 13, 26], [76, 16, 13, 26], [20, 38, 18, 13], [62, 38, 18, 13], [34, 47, 32, 11], [43, 62, 14, 24], [0, 84, 100, 14]],
    [[20, 6, 13, 32], [9, 33, 16, 25], [-2, 53, 16, 32], [28, 33, 13, 23], [35, 51, 14, 30], [44, 28, 22, 12], [60, 5, 13, 88], [83, 0, 13, 100]],
    [[2, 4, 60, 13], [26, 12, 13, 20], [13, 27, 17, 16], [2, 38, 16, 17], [35, 27, 15, 16], [46, 38, 16, 17], [78, 0, 13, 62], [16, 63, 13, 26], [16, 84, 78, 13]]
  ], LW = 368;
  var birth = 0, quick = false, done = false, rows = [], seg = [], logo = null, dots = [], mark = null, gone = 0;
  var ROLE = document.querySelector('.cover-r'), PRESS = document.querySelector('.pstart'), role = ROLE ? ROLE.textContent : '';
  var TYPE = 750, KEY = 120, SWEEP = 1000, FORM = 5300, SOLID = 5850, END = 6300;   // 타이핑 시작, 한 글자, 선 시작, PRESS START 가 모이기 시작 / 다 모임, 끝 (ms)
  function off(e){ var x = 0, y = 0; for (; e; e = e.offsetParent) { x += e.offsetLeft; y += e.offsetTop; } return [x, y]; }   // 움직이는 중에도 제자리 기준
  function rnd(n){ var v = Math.sin(n * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); }   // 매번 같은 난수

  function layout(){   // 화면 크기에 맞춰 이름 선과 PRESS START 점의 자리를 계산
    var el = document.querySelector('.cover-n'), o = off(el), u = el.offsetWidth / LW, by = {}; logo = { x: o[0], y: o[1], w: el.offsetWidth, h: el.offsetHeight, u: u }; seg = []; rows = [];
    function put(v, at, a, b){ at = Math.round(at) + .5; var key = (v ? 'v' : 'h') + at; (by[key] = by[key] || { v: v, at: at, s: [] }).s.push([a, b]); seg.push(v ? [at, a, at, b] : [a, at, b, at]); }
    BOX.forEach(function(g, gi){ g.forEach(function(b){ var x = o[0] + (gi * 134 + b[0]) * u, y = o[1] + b[1] * u, X = x + b[2] * u, Y = y + b[3] * u; put(0, y, x, X); put(0, Y, x, X); put(1, x, y, Y); put(1, X, y, Y); }); });
    Object.keys(by).forEach(function(k, i){ var r = by[k]; r.dir = rnd(i) < .5 ? 1 : -1; r.go = SWEEP + rnd(i + 50) * 1700; r.d1 = 450 + rnd(i + 100) * 550; r.hold = 150 + rnd(i + 150) * 650; r.d2 = 450 + rnd(i + 200) * 550; rows.push(r); });
    /* PRESS START 를 점으로 */
    dots = []; var t = PRESS.firstChild, st = getComputedStyle(PRESS), c = document.createElement('canvas'), po = off(PRESS), br = PRESS.getBoundingClientRect(), z = 2, pw = Math.ceil(PRESS.offsetWidth), ph = Math.ceil(PRESS.offsetHeight); c.width = pw * z; c.height = ph * z;
    var x = c.getContext('2d', { willReadFrequently: true }), rg = document.createRange(); x.scale(z, z); x.font = st.fontWeight + ' ' + st.fontSize + ' ' + st.fontFamily; var up = x.measureText('P').fontBoundingBoxAscent, left = pw;
    for (var i = 0; i < t.length; i++) { rg.setStart(t, i); rg.setEnd(t, i + 1); var q = rg.getBoundingClientRect(); left = Math.min(left, q.left - br.left); x.fillText(t.data[i], q.left - br.left, q.top - br.top + up); }
    var d = x.getImageData(0, 0, pw * z, ph * z).data; for (var j = 0; j < ph * z; j += 2) for (var k = 0; k < pw * z; k += 2) if (d[(j * pw * z + k) * 4 + 3] > 110) dots.push([po[0] + k / z, po[1] + j / z, Math.random() - .5 + Math.random() - .5, Math.random() - .5 + Math.random() - .5]);
    var fs = parseFloat(st.fontSize); mark = { x: po[0] + left - fs * 2, y: po[1] + ph / 2, r: fs * .85 };
  }
  /* PRESS START 옆에서 도는 다면체 */
  var ball = (function(){
    var f = (1 + Math.sqrt(5)) / 2, V = [[-1, f, 0], [1, f, 0], [-1, -f, 0], [1, -f, 0], [0, -1, f], [0, 1, f], [0, -1, -f], [0, 1, -f], [f, 0, -1], [f, 0, 1], [-f, 0, -1], [-f, 0, 1]], E = [];
    function len(a, b){ return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }
    for (var i = 0, n = V.length; i < n; i++) for (var j = i + 1; j < n; j++) if (len(V[i], V[j]) < 2.1) V.push([(V[i][0] + V[j][0]) / 2, (V[i][1] + V[j][1]) / 2, (V[i][2] + V[j][2]) / 2]);
    V = V.map(function(v){ var l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; });
    for (i = 0; i < V.length; i++) for (j = i + 1; j < V.length; j++) if (len(V[i], V[j]) < .7) E.push([i, j]);
    return { V: V, E: E };
  })();
  function drawBall(now, grow){   // grow 0..1: 점 → 선
    if (grow <= 0) return; var a = now / 1300, b = .5 + Math.sin(now / 2900) * .4, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), y0 = mark.y - scrollY;
    var Q = ball.V.map(function(v){ var x = v[0] * ca + v[2] * sa, z = v[2] * ca - v[0] * sa; return [mark.x + x * mark.r, y0 + (v[1] * cb - z * sb) * mark.r]; });
    if (grow < 1) { g.beginPath(); Q.forEach(function(q){ var r = mark.r * .16 * Math.sin(Math.PI * Math.min(1, grow * .8 + .2)); g.moveTo(q[0] + r, q[1]); g.arc(q[0], q[1], r, 0, 7); }); g.fill(); }
    if (grow > .4) { g.lineWidth = Math.max(.7, mark.r * .07); g.globalAlpha = Math.min(1, (grow - .4) / .4); g.beginPath(); ball.E.forEach(function(e){ g.moveTo(Q[e[0]][0], Q[e[0]][1]); g.lineTo(Q[e[1]][0], Q[e[1]][1]); }); g.stroke(); g.globalAlpha = 1; }
  }
  function drawDots(open, alpha){   // open 0..1: 글자 모양에서 얼마나 퍼졌는지
    var sx = mark.r * 7, sy = mark.r * 5; g.globalAlpha = alpha; g.beginPath(); dots.forEach(function(d){ g.rect(d[0] + d[2] * sx * open, d[1] - scrollY + d[3] * sy * open, 1.25, 1.25); }); g.fill(); g.globalAlpha = 1;
  }
  function drawTitle(now){
    var T = still ? 1e6 : now - birth; if (quick) T = T < 1500 ? SWEEP + T / 1500 * (FORM - SWEEP) : FORM + T - 1500;
    g.strokeStyle = g.fillStyle = '#fff'; var lw = Math.max(1.4, Math.min(3, logo.w / 300)), all = T >= FORM;
    g.lineWidth = lw; g.lineCap = 'square'; g.beginPath();
    if (all) seg.forEach(function(s){ g.moveTo(s[0], s[1] - scrollY); g.lineTo(s[2], s[3] - scrollY); });
    else rows.forEach(function(r){
      var L = r.v ? H : W, h = L * Math.min(1, Math.max(0, (T - r.go) / r.d1)), e = L * Math.min(1, Math.max(0, (T - r.go - r.d1 - r.hold) / r.d2)); if (h <= 0) return;
      function bar(a, b){ if (b - a < .5) return; if (r.v) { g.moveTo(r.at, a); g.lineTo(r.at, b); } else { g.moveTo(a, r.at); g.lineTo(b, r.at); } }
      if (r.dir > 0) bar(e, h); else bar(L - h, L - e);   // 지나가는 선
      if (e > 0) r.s.forEach(function(s){ if (r.dir > 0) bar(s[0], Math.min(s[1], e)); else bar(Math.max(s[0], L - e), s[1]); });   // 지나간 자리에 남는 외곽선
    });
    g.stroke();
    /* 커서와 타이핑 */
    if (!still && !quick && T < FORM) {
      var n = Math.max(0, Math.min(role.length, Math.floor((T - TYPE) / KEY))), typing = T > TYPE && n < role.length, on = n < role.length ? typing || Math.floor(T / 260) % 2 === 0 : T < TYPE + role.length * KEY + 1100 && Math.floor(T / 260) % 2 === 0;
      if (ROLE.n !== n) { ROLE.n = n; ROLE.textContent = n ? role.slice(0, n) : '\u200b'; } ROLE.classList.toggle('cur', on);
    } else if (ROLE.n !== role.length) { ROLE.n = role.length; ROLE.textContent = role; ROLE.classList.remove('cur'); }
    /* PRESS START */
    var out = gone ? (now - gone) / 420 : 0;
    if (gone) { root.removeAttribute('data-press'); if (out < 1) { drawDots(out * out * .4 + out * .6, 1 - out * out); drawBall(now, 1 - out); } }
    else if (T >= FORM) {
      var f = Math.min(1, (T - FORM) / (SOLID - FORM)); if (f < 1) drawDots(Math.pow(1 - f, 1.6), Math.min(1, f * 2.5)); else if (!root.hasAttribute('data-press')) root.setAttribute('data-press', '');
      drawBall(now, Math.min(1, (T - SOLID) / 450));
    }
    if (!done && T >= END) { done = true; intro = false; root.setAttribute('data-scene', 'cover'); }
  }
  function start(now, fast){ name = 'title'; t0 = birth = now; quick = fast; done = false; gone = 0; settled = scrollY <= 40; root.removeAttribute('data-press'); P.forEach(function(p){ p.fx = p.tx = p.x; p.fy = p.ty = p.y; p.fs = p.ts = p.s; p.fa = p.a; p.ta = 0; }); wake(); }

  function aim(shape, cx, cy, size, n, now){
    name = shape; t0 = now; settled = false; root.removeAttribute('data-press');
    var list = ICON[shape] ? cells(shape, n) : null, m = list ? list.length : 0, seen = -1, sum = 0, si = 0, acc = 0;
    if (shape === 'loose') seg.forEach(function(s){ s.l = Math.abs(s[2] - s[0]) + Math.abs(s[3] - s[1]); sum += s.l; });
    P.forEach(function(p, i){
      if (shape === 'loose') {   // 이름의 선이 글자들로 부서져 바깥으로 퍼짐
        var at = i / N * sum; while (si < seg.length - 1 && at > acc + seg[si].l) acc += seg[si++].l; var s = seg[si], f = s.l ? (at - acc) / s.l : 0;
        p.x = s[0] + (s[2] - s[0]) * f; p.y = s[1] + (s[3] - s[1]) * f - scrollY; p.s = Math.max(6, logo.w / 85); p.a = i % 2 ? .95 : 0; p.c = 0;
        var a = Math.atan2(p.y - logo.y - logo.h / 2, p.x - W / 2) + (p.q - .5) * 1.5, v = (.08 + p.X) * Math.max(W, H) * .6;
        p.fx = p.x; p.fy = p.y; p.fs = p.s; p.fa = p.a; p.tx = p.x + Math.cos(a) * v; p.ty = p.y + Math.sin(a) * v; p.ts = p.s * (p.q < .1 ? 3 : 1 + p.Y); p.ta = p.a * .4; p.n = p.r < .2 ? 1 : 0; return;
      }
      p.fx = p.x; p.fy = p.y; p.fs = p.s; p.fa = p.a;
      if (!list) { var gap = 26; p.tx = Math.floor(p.r * W / gap) * gap; p.ty = Math.floor(p.q * H / gap) * gap; p.ts = 9; p.ta = i % 9 ? 0 : .13; p.n = 0; return; }
      var j = Math.floor(i * m / N), q = list[j]; p.tx = cx + q[0] * size; p.ty = cy + q[1] * size; p.ts = size / n * 1.18;
      p.ta = j === seen ? 0 : .8 + .2 * (.5 - q[1]); seen = j; p.n = 1;
    });
    wake();
  }
  var raf = 0, timer = 0;
  function wake(){ if (!raf) { clearTimeout(timer); timer = 0; raf = requestAnimationFrame(draw); } }
  function draw(now){
    var title = name === 'title', air = name === 'loose', dt = now - t0;
    raf = 0; if (air && dt >= OUT) { name = ''; place(true); return; }
    g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H); g.globalAlpha = 1;
    var moving = false, tick = Math.floor(now / 140);
    if (!title || dt < 1600 && !still) for (var i = 0; i < N; i++) {
      var p = P[i], e = still ? 1 : air ? Math.min(1, dt / OUT) : Math.min(1, Math.max(0, (dt - p.r * 420) / 1150)); if (e < 1) moving = true; if (e > .45) p.c = p.n;
      var w = air ? 1 - Math.pow(1 - e, 3) : e < .5 ? 4 * e * e * e : 1 - Math.pow(-2 * e + 2, 3) / 2, b = air || title ? 0 : Math.sin(Math.PI * w) * 70 * (p.q - .5);
      p.x = p.fx + (p.tx - p.fx) * w + b; p.y = p.fy + (p.ty - p.fy) * w - b * .8; p.s = p.fs + (p.ts - p.fs) * w; p.a = p.fa + (p.ta - p.fa) * w;
      if (!still && (e < 1 ? (i + tick) % 5 === 0 : (i * 7 + tick) % 61 === 0)) p.k = (i * 13 + tick * 5) % 10 < 5 ? 0 : (i + tick) % 4;   // 글자가 조금씩 바뀜
      if (p.a < .02 || p.x < -60 || p.y < -60 || p.x > W + 60 || p.y > H + 60) continue;
      g.globalAlpha = Math.min(1, p.a); g.drawImage(spr[p.c][p.k], p.x - p.s / 2, p.y - p.s / 2, p.s, p.s);
    }
    g.globalAlpha = 1; if (title) drawTitle(now);
    if (still || document.hidden) return;
    if (title || air || moving) raf = requestAnimationFrame(draw);
    else timer = setTimeout(wake, name === 'field' ? 400 : 140);   // 다 모인 뒤에는 가끔만 다시 그림
  }

  /* 화면마다 어떤 아이콘을 어디에 둘지 */
  var spots = [['#cover', 'title'], ['#experience', 'pad'], ['#projects-sec .big-intro', 'swords'], ['#about-sec .big-intro', 'card'], ['#ab01', 'bulb'], ['#ab02', 'aim']].map(function(s){ var el = document.querySelector(s[0]); return { el: el, icon: s[1], t: el && (el.id === 'cover' ? el : el.querySelector('.big,.h2,.side')) }; }).filter(function(s){ return s.t; });
  var cur = null, intro = !still && scrollY < 40 && !location.hash, wait = 0;
  function place(force){
    wait = 0; var y = innerHeight * .55, hit = null, now = performance.now();
    if (intro && scrollY < 40) { if (name !== 'title') { root.setAttribute('data-scene', 'intro'); cur = spots[0]; start(now, false); } return; }
    intro = false;
    if (name === 'loose') return;
    if (name === 'title') { if (scrollY <= 40) settled = true; else if (settled && !still) { aim('loose', 0, 0, 0, 0, now); return; } }   // 첫 화면을 떠나는 순간 이름이 퍼짐
    spots.forEach(function(s){ var r = s.el.getBoundingClientRect(); if (r.top <= y && r.bottom > y) hit = s; });
    if (hit === cur && name && force !== true) return;
    var same = hit === cur; cur = hit; root.setAttribute('data-scene', hit ? (hit.icon === 'title' ? 'cover' : 'side') : 'off');
    if (hit && hit.icon === 'title') { if (same && name === 'title') wake(); else start(now, true); if (still) root.setAttribute('data-press', ''); return; }
    var gs = hit ? parseFloat(getComputedStyle(hit.t).getPropertyValue('--gs-on')) ? parseFloat(getComputedStyle(hit.t).paddingTop) - 30 : 0 : 0;
    if (!gs) { aim('field', 0, 0, 0, 0, now); return; }
    var o = off(hit.t), q = off(hit.el);
    aim(hit.icon, o[0] - scrollX + parseFloat(getComputedStyle(hit.t).paddingLeft) + gs / 2, o[1] - q[1] + 72 + gs / 2, gs, 34, now);
  }
  function fit(){ D = Math.min(2, devicePixelRatio || 1); W = root.clientWidth; H = innerHeight; cv.width = W * D; cv.height = H * D; layout(); place(true); }
  addEventListener('scroll', function(){ if (!wait) wait = requestAnimationFrame(place); }, { passive: true });
  addEventListener('resize', fit);
  document.addEventListener('visibilitychange', function(){ if (document.hidden) return; if (intro) birth = performance.now(); wake(); });
  root.setAttribute('data-glyph', ''); fit();
  /* PRESS START: 누르면 글자가 입자로 퍼지고 다음 화면으로 넘어감. Enter 로도 시작 */
  PRESS.addEventListener('click', function(e){
    if (e.ctrlKey || e.metaKey || e.shiftKey || still) return; e.preventDefault(); if (gone || name !== 'title') return;
    gone = performance.now(); setTimeout(function(){ document.querySelector('#top').scrollIntoView({ behavior: 'smooth' }); }, 430); setTimeout(function(){ if (name === 'title' && scrollY <= 40) gone = 0; }, 2500);
  });
  addEventListener('keydown', function(e){
    if (e.key !== 'Enter' || e.repeat || e.defaultPrevented || e.ctrlKey || e.altKey || e.metaKey || scrollY > 40 || root.getAttribute('data-scene') !== 'cover' || root.style.overflow === 'hidden') return;
    var t = document.activeElement; if (t && t !== document.body) return;
    e.preventDefault(); PRESS.click();
  });
  function skip(e){ if (intro && !done && !(e.ctrlKey || e.metaKey || e.altKey)) birth = Math.min(birth, performance.now() - FORM); }   // 누르면 연출을 건너뜀
  addEventListener('keydown', skip); addEventListener('pointerdown', skip);
  addEventListener('load', function(){ layout(); if (!intro) place(true); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);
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
