
/* ── 열람 기록 ── 기록 주소는 config.js 의 PF_LOG_URL 에서 읽습니다. 비어 있으면 아무것도 기록하지 않습니다. */
var LOG_URL = window.PF_LOG_URL || '';

(function () {
  if (!/^https:\/\/script\.google\.com\/macros\//.test(LOG_URL)) return;
  function store(get, k, v) { try { return get ? localStorage.getItem(k) : localStorage.setItem(k, v); } catch (e) { return null; } }
  if (store(true, 'pf_owner') === '1') return;            // log.html 에서 '내 브라우저 제외'를 켠 경우

  function rand() { return Math.random().toString(36).slice(2, 10) + Date.now().toString(36).slice(-4); }
  var code = (new URLSearchParams(location.search).get('r') || '').slice(0, 40);
  var vid = store(true, 'pf_vid');
  if (!vid) { vid = rand(); store(false, 'pf_vid', vid); }
  var sid = rand();
  var queue = [];

  function send() {
    if (!queue.length) return;
    var body = JSON.stringify({ vid: vid, sid: sid, code: code, events: queue.splice(0, queue.length) });
    try {
      fetch(LOG_URL, { method: 'POST', mode: 'no-cors', keepalive: true, headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: body });
    } catch (e) {
      try { navigator.sendBeacon(LOG_URL, new Blob([body], { type: 'text/plain;charset=utf-8' })); } catch (e2) {}
    }
  }
  function push(t, target, sec, extra) { queue.push({ t: t, target: target || '', sec: sec || 0, extra: extra || '' }); }

  var mobile = matchMedia('(pointer:coarse)').matches || innerWidth < 760;
  var ref = '';
  try { ref = document.referrer ? new URL(document.referrer).hostname : ''; } catch (e) {}
  push('open', mobile ? '모바일' : 'PC', 0, JSON.stringify({ ref: ref, w: innerWidth, h: innerHeight, page: document.documentElement.getAttribute('data-page') || '홈페이지' }));
  send();

  /* 화면에 충분히 드러난 블록(블록의 60% 이상, 또는 화면의 절반 이상을 차지)을 '보는 중'으로 보고,
     실제로 화면을 보고 있을 때만 시간을 더합니다.
     60초 넘게 아무 움직임이 없으면 자리를 비운 것으로 보고 세지 않습니다. */
  var blocks = [].slice.call(document.querySelectorAll('[data-track]'));
  var dwell = {}, reported = {}, total = 0, depth = 0, lastActive = Date.now(), last = Date.now();
  ['scroll', 'mousemove', 'keydown', 'touchstart', 'wheel', 'click'].forEach(function (ev) {
    addEventListener(ev, function () { lastActive = Date.now(); }, { passive: true });
  });
  function visible() {
    var out = [];
    for (var i = 0; i < blocks.length; i++) {
      var r = blocks[i].getBoundingClientRect();
      var seen = Math.min(r.bottom, innerHeight) - Math.max(r.top, 0);
      if (seen > 0 && seen >= Math.min(r.height * 0.6, innerHeight * 0.5)) out.push(blocks[i].getAttribute('data-track'));
    }
    return out;
  }
  function tick() {
    var now = Date.now(), dt = (now - last) / 1000;
    last = now;
    if (document.visibilityState !== 'visible' || now - lastActive > 60000 || dt > 5) return;
    var d = (scrollY + innerHeight) / Math.max(1, document.documentElement.scrollHeight);
    if (d > depth) depth = d;
    var ks = visible();
    if (!ks.length) return;
    total += dt;
    ks.forEach(function (k) {
      dwell[k] = (dwell[k] || 0) + dt;
      if (!reported[k] && dwell[k] >= 1.5) { reported[k] = 1; push('view', k); }
    });
  }
  setInterval(tick, 500);
  setInterval(send, 5000);

  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('[data-click]');
    if (!el) return;
    push('click', el.getAttribute('data-click'));
    send();
  }, true);

  function summary() {
    tick();
    var m = {};
    Object.keys(dwell).forEach(function (k) { m[k] = Math.round(dwell[k]); });
    push('summary', '전체', Math.round(total), JSON.stringify({ dwell: m, depth: Math.round(depth * 100) }));
    send();
  }
  /* 창을 닫을 때 보내는 기록이 브라우저에 따라 빠질 수 있어서, 보는 동안에도 20초마다 누적값을 보냅니다. */
  var sentTotal = 0;
  setInterval(function () { if (total - sentTotal >= 5) { sentTotal = total; summary(); } }, 20000);
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') summary(); });
  addEventListener('pagehide', summary);
})();
