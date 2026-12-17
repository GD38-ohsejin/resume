"""index.html -> resume.pdf (PDF 다운 버튼이 내려받는 파일). 사용: python3 _source/make_pdf.py [index.html] [resume.pdf]

PDF에서만 하는 일 (main 에 index.html 이 올라갈 때마다 워크플로가 이 스크립트로 다시 만듭니다):
- 1페이지 이메일 버튼 옆에 홈페이지 버튼을 넣습니다.
- 게임 목록은 필터·더 보기 없이 전체를 별도 페이지에 펼칩니다.
- 한 페이지에 들어가야 하는 블록(표지, 경험, 플레이 요약, 프로젝트, 자기소개 글)이
  페이지보다 길면 그 블록만 비율대로 줄여 한 페이지에 맞춥니다.
"""
import sys, pathlib
from playwright.sync_api import sync_playwright

src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'index.html').resolve()
out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else 'resume.pdf').resolve()

HOME = 'https://gd38-ohsejin.github.io/resume/'
# A4 가로 297×210mm, 여백 좌우 12 · 위 10 · 아래 14mm → 내용 영역 273×186mm (96dpi 기준 px)
PAGE_W = round(273 / 25.4 * 96)   # 1032
PAGE_H = round(186 / 25.4 * 96)   # 703
FIT_H = PAGE_H - 12               # 반올림·테두리 여유

FOOT = ('<div style="width:100%;padding:0 12mm;font-size:8px;color:#6b7078;font-family:Pretendard,sans-serif;'
        'display:flex;justify-content:space-between"><span>오세진 · 전투 시스템 기획자 | 홈페이지 ' + HOME + '</span>'
        '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')

CSS = '''
.nav,.foot{display:none!important}
html,body{scroll-snap-type:none!important}
.hero,.sec,.big-intro,.proj{min-height:0!important;height:auto!important;scroll-snap-align:none!important;break-inside:avoid;page-break-inside:avoid}
.sec,.big-intro,.proj{break-before:page;page-break-before:always}
.hero{padding-bottom:24px!important}
.sec-in,#play .sec-in{padding-top:0!important;padding-bottom:0!important;min-height:0!important}
.proj-bg{display:none!important}
.hero,.sec,.proj{margin:0!important}
#play{break-inside:auto;page-break-inside:auto}
#play .play-b{break-before:page;page-break-before:always}
#play .gfilters,#gmore,#gempty{display:none!important}
#play .glist{grid-template-columns:repeat(7,minmax(0,1fr))!important;column-gap:16px!important}
#play .gitem{break-inside:avoid;page-break-inside:avoid;padding:6px 0!important}
.hero .pill{white-space:nowrap;padding:0 14px!important;height:40px!important;font-size:13px!important;gap:6px!important}
.hero [data-delay="0.3"]{gap:8px!important;flex-wrap:wrap!important}
#play .refs .gmeta,.refs-tg{display:none!important}
#play .refs-g .refs-p,#play .refs-g .refs-list li:nth-child(n+4){display:none!important}
#play .refs-list li{padding:6px 0!important}
#play .refs-b{grid-template-areas:'n p'!important;align-items:baseline!important}
#play .refs-p{padding-top:0!important}
.ab-long .asecs{column-count:3!important;column-gap:32px!important;font-size:13px!important;line-height:1.6!important}
.ab-long .asec{display:block!important;break-inside:auto!important}
.ab-long .asec h4{break-after:avoid;margin-bottom:6px!important}
.ab-long .asec p{orphans:3;widows:3}
.ab-long .asec p+p{margin-top:6px}
.pdf-lt{margin:0 0 4px;font-size:18px;font-weight:700;color:#181d26}
.pdf-lt span{margin-left:8px;font-size:13px;font-weight:500;color:#5b616b}
.pdf-home svg{display:block;width:16px;height:16px}
'''

HOME_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="#181d26" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
             '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M10 21v-6h4v6"/></svg>')

PREP = '''([home, icon]) => {
  document.querySelectorAll('[data-rv]').forEach(e => { e.style.opacity = 1; e.style.transform = 'none'; });
  // 1페이지: 이메일 버튼 바로 옆에 홈페이지 버튼
  const mail = document.querySelector('.hero a.pill-mint');
  if (mail && !document.querySelector('.pdf-home')) {
    mail.insertAdjacentHTML('afterend',
      '<a href="' + home + '" class="pill pill-line pdf-home">' + icon + '홈페이지</a>');
  }
  // 게임 목록: 숨겨진 항목까지 모두 펼치고 제목을 붙임
  const list = document.getElementById('glist');
  if (list) {
    [].forEach.call(list.children, li => { li.hidden = false; });
    const lib = list.closest('.glib');
    if (lib && !document.querySelector('.pdf-lt')) {
      lib.insertAdjacentHTML('afterbegin',
        '<h3 class="pdf-lt">게임 플레이 내역 · 전체 목록<span>' + list.children.length + '개</span></h3>');
    }
  }
}'''

FIT = '''(limit) => {
  const sel = ['.hero', '#experience', '#play .play-a', '.big-intro', '.proj'];
  const done = [];
  document.querySelectorAll(sel.join(',')).forEach(el => {
    el.style.zoom = '';
    const h = el.getBoundingClientRect().height;
    if (h > limit) {
      const z = Math.floor(limit / h * 100) / 100;
      el.style.zoom = z;
      done.push((el.id || el.className.split(' ')[0]) + ' ' + Math.round(h) + 'px → ' + z);
    }
  });
  return done;
}'''

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': PAGE_W, 'height': PAGE_H})
    pg.goto(src.as_uri(), wait_until='networkidle')
    pg.wait_for_timeout(2500)
    pg.evaluate(PREP, [HOME, HOME_ICON])
    pg.add_style_tag(content=CSS)
    pg.emulate_media(media='print')
    pg.wait_for_timeout(300)
    for line in pg.evaluate(FIT, FIT_H):
        print('fit', line)
    pg.pdf(path=str(out), format='A4', landscape=True, print_background=True, display_header_footer=True,
           header_template='<span></span>', footer_template=FOOT,
           margin={'top': '10mm', 'bottom': '14mm', 'left': '12mm', 'right': '12mm'})
    b.close()
print('saved', out)
