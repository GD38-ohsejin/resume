"""index.html -> resume.pdf (PDF 다운 버튼이 내려받는 파일). 사용: python3 _source/make_pdf.py [index.html] [resume.pdf]"""
import sys, pathlib
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link

SITE = 'https://gd38-ohsejin.github.io/resume/'

src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'index.html').resolve()
out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else 'resume.pdf').resolve()
FOOT = ('<div style="width:100%;padding:0 12mm;font-size:8px;color:#6b7078;font-family:Pretendard,sans-serif;'
        'display:flex;justify-content:space-between"><span>오세진 · 전투 시스템 기획자 | 홈페이지</span>'
        '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1440, 'height': 900})
    pg.goto(src.as_uri(), wait_until='networkidle')
    pg.wait_for_timeout(2500)
    pg.evaluate("document.querySelectorAll('[data-rv]').forEach(e=>{e.style.opacity=1;e.style.transform='none'})")
    pg.add_style_tag(content='.nav,.foot{display:none!important}html,body{scroll-snap-type:none!important}.hero,.sec,.big-intro,.proj{min-height:0!important;height:auto!important;scroll-snap-align:none!important;break-inside:avoid;page-break-inside:avoid}.sec,.big-intro,.proj{break-before:page;page-break-before:always}.hero{padding-bottom:24px!important}.sec-in{padding-top:0!important;padding-bottom:0!important}.proj-bg{display:none!important}.ab-long{break-inside:auto;page-break-inside:auto}.hero,.sec,.proj{margin:0!important}')
    # '프로젝트 영상' 버튼은 PDF에서 눌러도 동작하지 않으므로 영상 주소 링크로 감싼다
    pg.evaluate("""(site)=>document.querySelectorAll('.pvbtn[data-video]').forEach(b=>{const a=document.createElement('a');a.href=site+b.dataset.video;a.target='_blank';b.parentNode.insertBefore(a,b);a.appendChild(b)})""", SITE)
    # PDF 첫 화면: '포트폴리오' 오른쪽에 홈페이지 이동 버튼 추가
    pg.evaluate("""(site)=>{const t=[...document.querySelectorAll('.hero .pill')].find(e=>e.textContent.includes('포트폴리오'));if(!t)return;const a=t.cloneNode(true);a.href=site;a.removeAttribute('data-click');a.className='pill pill-mint';a.querySelectorAll('img,.ico').forEach(e=>e.remove());const sp=[...a.childNodes].find(n=>n.nodeType==3&&n.textContent.trim())||a.lastChild;a.textContent='홈페이지';t.parentNode.insertBefore(a,t.parentNode.firstElementChild)}""", SITE)
    pg.emulate_media(media='print')
    pg.pdf(path=str(out), format='A4', landscape=True, scale=0.71, print_background=True, display_header_footer=True,
           header_template='<span></span>', footer_template=FOOT,
           margin={'top': '10mm', 'bottom': '14mm', 'left': '12mm', 'right': '12mm'})
    b.close()
# 쪽 아래 '홈페이지' 문구에 사이트 링크를 건다(머리글·바닥글 영역은 링크를 지원하지 않아 후처리)
r = PdfReader(str(out)); w = PdfWriter()
for pgx in r.pages:
    w.add_page(pgx)
    w.add_annotation(page_number=len(w.pages) - 1, annotation=Link(rect=(30, 11, 135, 29), url=SITE))
w.write(str(out))
print('saved', out)
