
/* 글자 입자 배경: # @ x 글자가 지구를 만들고, 흩어졌다가 사람 아이콘으로 모입니다. 다음 화면으로 넘어가면 그 화면의 아이콘으로 바뀝니다. */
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

  /* 지구: 대륙을 단순하게 옮긴 좌표 [경도, 위도, ...] */
  var LAND = [[-168,66,-156,71,-128,70,-110,73,-95,72,-82,73,-78,62,-94,60,-92,57,-82,55,-79,52,-77,62,-65,60,-56,52,-66,45,-70,42,-76,35,-81,31,-80,25,-83,30,-90,30,-97,27,-97,20,-91,19,-87,21,-88,16,-83,14,-83,9,-78,8,-85,10,-95,16,-105,20,-112,29,-110,24,-117,33,-124,41,-124,48,-133,56,-150,60,-162,55,-158,59,-166,62],
    [-55,60,-43,60,-22,70,-20,80,-35,83,-60,82,-70,77,-54,70],
    [-78,8,-72,12,-62,10,-50,1,-35,-6,-39,-14,-41,-22,-48,-27,-57,-37,-65,-42,-68,-52,-72,-54,-75,-48,-73,-37,-70,-20,-76,-14,-81,-5,-80,1],
    [-6,35,10,37,20,32,32,31,35,27,43,12,51,11,40,-4,40,-16,33,-26,27,-34,18,-34,12,-17,13,-6,9,4,-8,4,-17,14,-16,22,-10,30], [44,-16,50,-15,47,-25,44,-24],
    [-9,43,-9,37,-2,37,3,42,8,44,12,42,16,38,18,40,13,45,19,42,23,36,26,40,36,36,34,30,43,13,52,16,59,22,56,26,50,30,58,25,67,25,73,19,77,8,80,15,88,22,94,16,98,8,103,1,104,10,109,12,106,20,114,22,121,28,122,37,126,34,129,36,128,40,135,44,141,53,137,55,150,59,160,53,163,60,180,65,180,69,160,70,130,73,105,78,80,73,68,69,45,68,40,65,30,70,20,70,10,63,5,60,8,57,12,56,17,60,21,65,22,60,28,60,20,55,10,54,0,50,-4,48,0,45],
    [-5,50,1,51,-2,56,-3,59,-6,56,-3,54], [130,32,136,34,141,36,142,41,145,44,141,45,140,40,135,36], [95,5,99,3,106,-6,103,-5], [109,1,117,6,118,0,114,-4], [105,-6,114,-7,114,-9,106,-8],
    [120,1,125,1,122,-5,120,-4], [120,18,122,18,126,7,122,8], [131,-1,141,-3,150,-10,141,-9], [114,-22,122,-18,130,-12,136,-12,141,-17,142,-11,146,-19,153,-27,150,-37,140,-38,132,-32,118,-35], [173,-35,178,-38,172,-43,167,-46,172,-41], [-180,-70,180,-70,180,-90,-180,-90]];
  var map = (function(){ var c = document.createElement('canvas'); c.width = 360; c.height = 180; var x = c.getContext('2d');
    LAND.forEach(function(p){ x.beginPath(); for (var i = 0; i < p.length; i += 2) x.lineTo(p[i] + 180, 90 - p[i + 1]); x.fill(); });
    return x.getImageData(0, 0, 360, 180).data; })();
  function land(lon, lat){ lon = ((Math.floor(lon) + 180) % 360 + 360) % 360; return map[(Math.min(179, Math.max(0, Math.floor(90 - lat))) * 360 + lon) * 4 + 3] > 120; }

  /* 아이콘: 100x100 안에 그린 뒤 칸마다 채워졌는지 읽음 */
  function cut(x, f){ x.globalCompositeOperation = 'destination-out'; f(); x.globalCompositeOperation = 'source-over'; }
  function dot(x, a, b, r){ x.beginPath(); x.arc(a, b, r, 0, 7); x.fill(); }
  function line(x, a, w){ x.lineWidth = w; x.beginPath(); for (var i = 0; i < a.length; i += 2) x.lineTo(a[i], a[i + 1]); x.stroke(); }
  var ICON = {
    globe: function(x){ dot(x, 50, 50, 50); },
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
    for (var j = 0; j < n; j++) for (var i = 0; i < n; i++) { var s = 0; for (var k = 0; k < z * z; k++) s += d[((j * z + (k >> 2)) * n * z + i * z + (k & 3)) * 4 + 3]; if (s > 255 * z * z * .5) out.push([(i + .5) / n - .5, (j + .5) / n - .5]); }
    return memo[key] = out;
  }

  /* 입자 하나 = 글자 하나. from 에서 to 로 움직임 */
  var P = []; for (var i = 0; i < N; i++) P.push({ x: 0, y: 0, s: 0, a: 0, c: 0, fx: 0, fy: 0, fs: 0, fa: 0, tx: 0, ty: 0, ts: 0, ta: 0, u: 0, v: 0, k: 0, r: Math.random(), q: Math.random() });
  var name = '', t0 = 0, busy = false, birth = 0, geo = null, GN = 58, last = 0;
  function aim(shape, cx, cy, size, n, now){
    name = shape; t0 = now; busy = true; geo = { x: cx, y: cy, r: size };
    var list = shape === 'field' ? null : cells(shape, n), m = list ? list.length : 0, seen = -1;
    P.forEach(function(p, i){
      p.fx = p.x; p.fy = p.y; p.fs = p.s; p.fa = p.a;
      if (!list) { var gap = 26; p.tx = Math.floor(p.r * W / gap) * gap; p.ty = Math.floor(p.q * H / gap) * gap; p.ts = 9; p.ta = i % 9 ? 0 : .13; p.n = 0; return; }
      var j = Math.floor(i * m / N), q = list[j]; p.u = q[0]; p.v = q[1];
      p.tx = cx + q[0] * size; p.ty = cy + q[1] * size; p.ts = size / n * 1.18;
      p.ta = j === seen ? 0 : shape === 'globe' ? .9 : .8 + .2 * (.5 - q[1]) * 2; seen = j; p.n = shape === 'globe' ? 0 : 1;
    });
    wake();
  }
  var raf = 0, timer = 0;
  function wake(){ if (!raf) { clearTimeout(timer); timer = 0; raf = requestAnimationFrame(draw); } }
  function draw(now){
    raf = 0; g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, H);
    var moving = false, dt = now - t0, globe = name === 'globe', zoom = 1, spin = 0, tick = Math.floor(now / 140), show = 1;
    if (globe) { var z = Math.min(1, (now - birth) / 1700); zoom = 1 + 6 * Math.pow(1 - z, 3); spin = 78 + (now - birth) * .011; show = Math.min(1, (now - birth) / 350); }
    for (var i = 0; i < N; i++) {
      var p = P[i];
      if (globe) {
        p.x = geo.x + p.u * geo.r * zoom; p.y = geo.y + p.v * geo.r * zoom; p.s = p.ts * zoom;
        var X = p.u * 2, Y = -p.v * 2, Z = Math.sqrt(Math.max(0, 1 - X * X - Y * Y)), cy = .94, sy = .34;   // 북쪽으로 20도 기울여 봄
        var y2 = Y * cy + Z * sy, z2 = Z * cy - Y * sy, on = land(Math.atan2(X, z2) * 57.3 + spin, Math.asin(Math.max(-1, Math.min(1, y2))) * 57.3);
        p.k = on ? (p.r < .45 ? 1 : 0) : 2; p.c = on && p.q < .1 ? 1 : 0; p.a = p.ta ? (on ? .95 : .2 + .16 * Z) * show : 0;
      } else {
        var e = still ? 1 : Math.min(1, Math.max(0, (dt - p.r * 420) / 1150)); if (e < 1) moving = true; if (e > .45) p.c = p.n;
        var w = e < .5 ? 4 * e * e * e : 1 - Math.pow(-2 * e + 2, 3) / 2, b = Math.sin(Math.PI * w) * 70 * (p.q - .5);
        p.x = p.fx + (p.tx - p.fx) * w + b; p.y = p.fy + (p.ty - p.fy) * w - b * .8; p.s = p.fs + (p.ts - p.fs) * w; p.a = p.fa + (p.ta - p.fa) * w;
        if (!still && (e < 1 ? (i + tick) % 5 === 0 : (i * 7 + tick) % 61 === 0) || !p.k && p.k !== 0) p.k = (i * 13 + tick * 5) % 10 < 5 ? 0 : (i + tick) % 4;   // 글자가 조금씩 바뀜
      }
      if (p.a < .02 || p.x < -60 || p.y < -60 || p.x > W + 60 || p.y > H + 60) continue;
      g.globalAlpha = p.a; g.drawImage(spr[p.c][p.k], p.x - p.s / 2, p.y - p.s / 2, p.s, p.s);
    }
    if (still || document.hidden) return;
    if (globe || moving) raf = requestAnimationFrame(draw);
    else timer = setTimeout(wake, name === 'field' ? 400 : 140);   // 다 모인 뒤에는 가끔만 다시 그림
  }

  /* 화면마다 어떤 아이콘을 어디에 둘지 */
  var spots = [['#cover', 'person'], ['#experience', 'pad'], ['#projects-sec .big-intro', 'swords'], ['#about-sec .big-intro', 'card'], ['#ab01', 'bulb'], ['#ab02', 'aim']].map(function(s){ var el = document.querySelector(s[0]); return { el: el, icon: s[1], t: el && (el.id === 'cover' ? el : el.querySelector('.big,.h2,.side')) }; }).filter(function(s){ return s.t; });
  function off(e){ var x = 0, y = 0; for (; e; e = e.offsetParent) { x += e.offsetLeft; y += e.offsetTop; } return [x, y]; }   // 움직이는 중에도 제자리 기준
  var cur = null, intro = !still && scrollY < 40 && !location.hash, wait = 0;
  function place(force){
    wait = 0; var y = innerHeight * .55, hit = null, now = performance.now();
    if (intro && scrollY < 40) { root.setAttribute('data-scene', 'intro'); if (name !== 'globe') { birth = now; aim('globe', W / 2, H / 2, Math.min(W * .86, H * .68), GN, now); } else if (force === true) aim('globe', W / 2, H / 2, Math.min(W * .86, H * .68), GN, now); return; }
    intro = false;
    spots.forEach(function(s){ var r = s.el.getBoundingClientRect(); if (r.top <= y && r.bottom > y) hit = s; });
    if (hit === cur && name && name !== 'globe' && force !== true) return;
    cur = hit; root.setAttribute('data-scene', hit ? (hit.icon === 'person' ? 'cover' : 'side') : 'off');
    if (hit && hit.icon === 'person') { var sub = document.querySelector('.cover-r'), h = Math.max(120, Math.min(H * .42, W * .74, H - 126 - (off(sub)[1] - off(hit.el)[1] + 72 + sub.offsetHeight) - 26)); /* 직무 글자에 닿지 않게 */ aim('person', W / 2, H - 126 - h / 2, h, 42, now); return; }
    var gs = hit ? parseFloat(getComputedStyle(hit.t).getPropertyValue('--gs-on')) ? parseFloat(getComputedStyle(hit.t).paddingTop) - 30 : 0 : 0;
    if (!gs) { aim('field', 0, 0, 0, 0, now); return; }
    var o = off(hit.t), q = off(hit.el);
    aim(hit.icon, o[0] - scrollX + parseFloat(getComputedStyle(hit.t).paddingLeft) + gs / 2, o[1] - q[1] + 72 + gs / 2, gs, 34, now);
  }
  function fit(){ D = Math.min(2, devicePixelRatio || 1); W = root.clientWidth; H = innerHeight; cv.width = W * D; cv.height = H * D; place(true); }
  addEventListener('scroll', function(){ if (!wait) wait = requestAnimationFrame(place); }, { passive: true });
  addEventListener('resize', fit);
  document.addEventListener('visibilitychange', function(){ if (!document.hidden) wake(); });
  fit();
  if (intro) setTimeout(function(){ intro = false; place(); }, 3000);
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
