
/* 유리판 링: 지금 보이는 화면에 맞춰 자리를 옮깁니다 (아래 / 왼쪽 / 오른쪽 / 숨김) */
(function(){
  var root = document.documentElement, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ring = document.querySelector('.ring-b'); if (!ring) return;
  for (var i = 0; i < 28; i++) { var f = document.createElement('i'); f.className = 'fin'; f.style.setProperty('--i', i); ring.appendChild(f); }
  if (!still) root.classList.add('fx');
  [].forEach.call(document.querySelectorAll('.pidx,.asecs'), function(l){ [].forEach.call(l.children, function(c, k){ c.style.setProperty('--n', k + 1); }); });
  var spots = [['#cover', 'bottom'], ['#top', 'right'], ['#experience', 'left'], ['.big-intro', 'left'], ['.ab-long', 'left']], list = [];
  spots.forEach(function(s){ [].forEach.call(document.querySelectorAll(s[0]), function(el){ list.push([el, s[1]]); }); });
  var raf = 0, intro = !still && scrollY < 40 && !location.hash;
  function place(){
    raf = 0;
    if (intro && scrollY < 40) { root.setAttribute('data-ring', 'intro'); return; }
    var y = innerHeight * 0.55, hit = 'off';
    list.forEach(function(p){ var r = p[0].getBoundingClientRect(); if (r.top <= y && r.bottom > y) hit = p[1]; });
    if (root.getAttribute('data-ring') !== hit) root.setAttribute('data-ring', hit);
  }
  addEventListener('scroll', function(){ if (!raf) raf = requestAnimationFrame(place); }, { passive: true });
  addEventListener('resize', function(){ if (!raf) raf = requestAnimationFrame(place); });
  place();
  if (intro) setTimeout(function(){ intro = false; place(); }, 1300);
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
