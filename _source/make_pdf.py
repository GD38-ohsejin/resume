"""index.html -> resume.pdf (PDF 다운 버튼이 내려받는 파일). 사용: python3 _source/make_pdf.py [index.html] [resume.pdf]"""
import sys, pathlib
from playwright.sync_api import sync_playwright

src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'index.html').resolve()
out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else 'resume.pdf').resolve()
FOOT = ('<div style="width:100%;padding:0 12mm;font-size:8px;color:#6b7078;font-family:Pretendard,sans-serif;'
        'display:flex;justify-content:space-between"><span>오세진 · 전투 시스템 기획자 | 홈페이지</span>'
        '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1123, 'height': 794})
    pg.goto(src.as_uri(), wait_until='networkidle')
    pg.wait_for_timeout(2500)
    pg.evaluate("document.querySelectorAll('[data-rv]').forEach(e=>{e.style.opacity=1;e.style.transform='none'})")
    pg.add_style_tag(content='.nav,.foot{display:none!important}html,body{scroll-snap-type:none!important}.hero,.sec,.big-intro,.proj{min-height:0!important;height:auto!important;scroll-snap-align:none!important;break-inside:avoid;page-break-inside:avoid}.sec,.big-intro,.proj{break-before:page;page-break-before:always}.hero{padding-bottom:24px!important}.sec-in{padding-top:0!important;padding-bottom:0!important}.proj-bg{display:none!important}.ab-long{break-inside:auto;page-break-inside:auto}.hero,.sec,.proj{margin:0!important}')
    pg.emulate_media(media='print')
    pg.pdf(path=str(out), format='A4', landscape=True, print_background=True, display_header_footer=True,
           header_template='<span></span>', footer_template=FOOT,
           margin={'top': '10mm', 'bottom': '14mm', 'left': '12mm', 'right': '12mm'})
    b.close()
print('saved', out)
