"""흑막님 기획 그림 3장(heukmak-fig-*.png)을 그립니다. 사용: python _source/make_heukmak_figs.py [저장 폴더]
내용은 오세진이 쓴 전투 기획서의 타겟팅 · 투사체 구성 · 대시 규칙입니다. 실제 게임 화면이 아닙니다.
PC 화면에서는 위아래가 잘려 보일 수 있어, 핵심은 세로 가운데 55%(y 110~372) 안에 둡니다."""
import sys, math, pathlib
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
ME, HIT, FOE, OFF, TX = '#7fd6b0', '#ffd166', '#ef6f6c', '#6d7a74', '#f3f6f4'

def text(x, y, s, size=34, fill=TX, w=700):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="{w}" fill="{fill}">{s}</text>'
def me(x, y, deg=0, r=24):   # 위에서 본 캐릭터, 삼각형이 바라보는 방향
    return f'<g transform="translate({x} {y}) rotate({deg})"><circle r="{r}" fill="{ME}"/><path d="M{r+5} -11 L{r+20} 0 L{r+5} 11Z" fill="{ME}"/></g>'
def foe(x, y, on=True, r=20):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{FOE if on else OFF}"/>'
def wedge(x, y, r, a=50):
    dx, dy = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
    return f'<path d="M{x} {y} L{x+dx:.0f} {y-dy:.0f} A{r} {r} 0 0 1 {x+dx:.0f} {y+dy:.0f}Z" fill="{HIT}" fill-opacity=".34" stroke="{HIT}" stroke-width="4"/>'
def lock(x, y, r=34):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{HIT}" stroke-width="5" stroke-dasharray="26 27.4" stroke-dashoffset="13"/>'
def shot(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{HIT}" stroke-width="5" stroke-dasharray="5 13" stroke-linecap="round"/><circle cx="{x2}" cy="{y2}" r="11" fill="{HIT}"/>'
def split(*xs):
    return ''.join(f'<line x1="{x}" y1="105" x2="{x}" y2="375" stroke="#fff" stroke-opacity=".2" stroke-width="2"/>' for x in xs)

target = (split(480)
  + text(240, 147, '근거리 : 바라보는 방향') + wedge(190, 266, 122) + me(190, 266) + foe(274, 250) + foe(80, 215, False) + foe(100, 325, False)
  + text(720, 147, '원거리 : 가장 가까운 적') + shot(660, 270, 742, 240) + me(660, 270, 180) + foe(790, 222) + lock(790, 222) + foe(890, 320, False) + foe(520, 345, False))

shapes = (split(240, 480, 720)
  + wedge(80, 215, 112) + me(80, 215) + text(120, 358, '근거리')
  + shot(330, 215, 430, 215) + me(300, 215) + text(360, 358, '일직선')
  + shot(585, 160, 635, 160) + shot(600, 215, 675, 215) + shot(585, 270, 635, 270) + me(535, 215) + text(600, 358, '양방향')
  + f'<circle cx="872" cy="215" r="64" fill="{HIT}" fill-opacity=".34" stroke="{HIT}" stroke-width="4"/>' + foe(852, 195, r=16) + foe(892, 236, r=16) + me(765, 215) + text(840, 358, '범위형'))

def dash(x0, n):
    s, x = '', x0 + 68
    for i in range(3):
        s += f'<path d="M{x+58+i*52} 212 l28 30 l-28 30" fill="none" stroke="{HIT if i < n else OFF}" stroke-opacity="{1 if i < n else .55}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>'
    return s + me(x, 242)
speed = split(320, 640) + ''.join(
    text(160 + 320*i, 148, t, 32) + dash(320*i, i + 1) + text(160 + 320*i, 356, f'대시 {i+1}회', 42, HIT)
    for i, t in enumerate(['이동속도 기본', '8.0 이상', '10.0 이상']))

GRID = '<defs><pattern id="g" width="60" height="60" patternUnits="userSpaceOnUse"><path d="M60 0H0V60" fill="none" stroke="#fff" stroke-opacity=".06" stroke-width="2"/></pattern></defs><rect width="960" height="480" fill="#1c2722"/><rect width="960" height="480" fill="url(#g)"/>'
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 960, 'height': 480}, device_scale_factor=1.5)
    for name, body in (('target', target), ('shapes', shapes), ('dash', speed)):
        pg.set_content('<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css"><style>body{margin:0}svg{display:block;font-family:Pretendard,sans-serif}</style>'
                       f'<svg width="960" height="480" viewBox="0 0 960 480">{GRID}{body}</svg>', wait_until='networkidle')
        pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)
        pg.screenshot(path=str(OUT / f'heukmak-fig-{name}.png'))
    b.close()
