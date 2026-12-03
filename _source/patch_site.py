s = open('build/build.py', encoding='utf-8').read()
R = [
 ('<a href="resume.pdf" download="오세진_입사지원서.pdf" class="btn-mint">', '<a href="resume.pdf" download="오세진_입사지원서.pdf" class="btn-mint" data-click="PDF 다운로드 (상단 메뉴)">'),
 ('<a href="{mailto}" class="btn-mint">', '<a href="{mailto}" class="btn-mint" data-click="이메일 보내기 (상단 메뉴)">'),
 ('<header id="top" class="hero">', '<header id="top" class="hero" data-track="첫 화면">'),
 ('<a href="{mailto}" class="pill pill-mint">', '<a href="{mailto}" class="pill pill-mint" data-click="이메일 주소 (첫 화면)">'),
 ('<a href="{DRIVE}" target="_blank" rel="noopener" class="pill pill-line pill-hover">', '<a href="{DRIVE}" target="_blank" rel="noopener" class="pill pill-line pill-hover" data-click="포트폴리오 폴더 (첫 화면)">'),
 ('<section id="experience" class="sec">', '<section id="experience" class="sec" data-track="경험 한눈에 보기">'),
 ('''<div data-rv class="big-intro">
      <h2 class="big">프로젝트 경험</h2>''', '''<div data-rv class="big-intro" data-track="프로젝트 경험 (표지)">
      <h2 class="big">프로젝트 경험</h2>'''),
 ('''<article data-rv id="pr{p['no']}" class="proj{' has-bg' if p.get('bg') else ''}">''', '''<article data-rv id="pr{p['no']}" class="proj{' has-bg' if p.get('bg') else ''}" data-track="프로젝트 {p['no']} · {esc(p['game'])}">'''),
 ('<div data-rv class="big-intro"><h2 class="big">자기소개</h2>', '<div data-rv class="big-intro" data-track="자기소개 (표지)"><h2 class="big">자기소개</h2>'),
 ('''<article data-rv id="ab{L['no']}" class="proj{' ab-long' if sum(len(x) for x in L['paras'])>1500 else ''}">''', '''<article data-rv id="ab{L['no']}" class="proj{' ab-long' if sum(len(x) for x in L['paras'])>1500 else ''}" data-track="자기소개 {L['no']} · {esc(L['title'])}">'''),
 ('<a href="tel:{profile[\'phone\']}" class="tel">', '<a href="tel:{profile[\'phone\']}" class="tel" data-click="전화 걸기">'),
 ('<button type="button" id="open-phone" class="foot-btn">', '<button type="button" id="open-phone" class="foot-btn" data-click="전화 번호 보기">'),
 ('class="foot-a">포트폴리오</a>', 'class="foot-a" data-click="포트폴리오 폴더 (하단)">포트폴리오</a>'),
 ('''    <span>© 2026 {n}</span>''', '''    <span>© 2026 {n}<span class="notice"> · 이 페이지는 열람 통계(본 화면·머문 시간)를 기록합니다</span></span>'''),
 ('.foot-a{color:#41454d}', '.foot-a{color:#41454d}\n.notice{text-transform:none;letter-spacing:0}'),
 ('<script>{JS}</script>', '<script src="config.js"></script>\n<script>{JS}</script>\n<script>{TRACK}</script>'),
 ("doc = f'''<!DOCTYPE html>", "TRACK = open(sys.argv[3], encoding='utf-8').read()\ndoc = f'''<!DOCTYPE html>"),
 ("CSS = '\\n'.join(font_css) + '''", "CSS = '''"),
 ('<head>\n', '<head>\n<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">\n'),
]
for a, b in R:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open('build/build_site.py', 'w', encoding='utf-8').write(s)
print('ok')
