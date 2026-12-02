import base64, io, html, json, re, sys, urllib.parse
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont

SRC, OUT, TRACK = sys.argv[1], sys.argv[2], sys.argv[3]

def esc(s): return html.escape(str(s), quote=True)

def img_uri(path, maxdim, fmt=None, q=88):
    im = Image.open(f"{SRC}/{path}")
    im.thumbnail((maxdim, maxdim), Image.LANCZOS)
    buf = io.BytesIO()
    if fmt == 'JPEG' or (fmt is None and path.endswith('.jpg')):
        im.convert('RGB').save(buf, 'JPEG', quality=q, optimize=True); mime = 'image/jpeg'
    else:
        im.save(buf, 'PNG', optimize=True); mime = 'image/png'
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()

icons_js = open(f"{SRC}/icons-inline.js", encoding='utf-8').read()
ICONS = json.loads(icons_js[icons_js.index('{'):icons_js.rindex('}') + 1])
def SV(n, color):
    svg = urllib.parse.unquote(ICONS[n][len('data:image/svg+xml,'):]).replace('currentColor', color)
    return "url('data:image/svg+xml," + urllib.parse.quote(re.sub(r'\s+', ' ', svg)) + "') center / contain no-repeat"

ACC = '#1f6b4e'
DRIVE = 'https://drive.google.com/drive/folders/1CHsS_aN1KsW5pksvAhXzX_cLN66UHsDw?usp=drive_link'
profile = dict(name='오세진', role='전투 시스템 기획자', phone='010-5703-5406', email='gccx1903@naver.com',
               birth='1992. 01. 28 (만 34세)', address='서울 관악구', portfolio='포트폴리오')
facts = [('생년월일', [profile['birth']]), ('주소', [profile['address']]),
         ('학력', ['2017 연성대학교 졸업 · 컴퓨터소프트웨어과', '2010 영락고등학교 졸업 · 문과']), ('병역', ['군필'])]
C = {
  'roleScn1': ('시나리오', 'pen-line', None, None), 'roleCombat': ('전투 시스템', 'swords', None, None),
  'roleMile': ('마일스톤', 'flag', None, None), 'roleProd': ('프로듀싱', 'clapperboard', None, None),
  'roleDev': ('기획 및 개발 총괄', 'compass', None, None), 'roleSound': ('사운드 리소스', 'music', None, None),
  'ue': ('Unreal Engine', None, 'assets/logo-unreal-v2.png', 'contain'), 'unity': ('Unity', None, 'assets/logo-unity.jpg', 'contain'),
  'word': ('MS Word', None, 'assets/logo-word.png', 'cover'), 'ppt': ('MS PowerPoint', None, 'assets/logo-ppt.png', 'contain'),
  'excel': ('MS Excel', None, 'assets/logo-excel.png', 'contain'), 'claude': ('Claude · AI', None, 'assets/logo-claude.png', 'contain'),
  'gpt': ('ChatGPT · AI', None, 'assets/logo-chatgpt.png', 'contain'), 'jira': ('Jira', None, 'assets/logo-jira.jpg', 'contain'),
  'confluence': ('Confluence', None, 'assets/logo-confluence.jpg', 'contain'),
}
groups = [('기획 업무', ['roleScn1', 'roleCombat', 'roleMile', 'roleProd', 'roleDev', 'roleSound']),
          ('숙련 기술', ['ue', 'unity', 'word', 'ppt', 'excel', 'claude', 'gpt', 'jira', 'confluence'])]
# 최신 프로젝트가 위로 (원본과 같은 순서)
projects = [
  dict(name='Aftermath', team='TEAM 5 · 장기 팀 프로젝트', period='2026.09.22 – 2026.12.03', days='73일',
       detail='3인 협동 실시간 디펜스 게임의 세계관·시나리오 등 전체 스토리와 설정 구성, 사운드 큐 78개(효과음·BGM·UI·환경음) 제작·연결'),
  dict(name='CYBER KNIGHT 데모', team='언리얼 개인 프로젝트', period='2026.07 – 현재', days='36일 · 갱신 중',
       detail='CYBER KNIGHT 컨셉에 맞는 전투 시스템 구현'),
  dict(name='게임 기획서 팀 프로젝트', team='흑막님 팀', period='2026.05 – 2026.06', days='14일',
       detail='뱀서라이크 장르 게임에 맞는 전투 요소 구현에 필요한 시스템 문서 작성'),
  dict(name='비주얼노벨 팀 프로젝트', team='화이트로그 팀', period='2026.04 – 2026.04', days='10일',
       detail='시나리오 원안을 작성하고, PM님이 잡은 스토리 진행 흐름에 맞춰 대화 흐름을 구성'),
]
letter = [
  dict(no='01', title='지원동기', headline='퀄리티 높은 전투를 위해 끊임없이 고찰하는 전투 시스템 지망생', paras=[
    '20대 시절부터 게임 기획자가 되고 싶었고 독학과 타 직종을 병행하면서 준비하고 있었습니다 하지만 정작 게임 기획자가 되고 싶어 했지만 어떤 업무와 적성에 맞는지 방향성을 찾지 못해 준비 과정에서 난항을 겪게 됩니다',
    '그러다 이전부터 데빌 메이 크라이 시리즈(이후 데메크로 줄임) 의 팬이였고 10년만에 나오는 후속작을 준비 하기 위해 전작들인 데메크 3, 4를 즐기기 시작했습니다 그러다 큰 깨달음을 얻었는데 예전부터 게임 구성 중 전투 부분에 관심이 많았고 전투에 특화된 게임들을 주로 즐겨 왔다는거였습니다',
    '제가 그동안 알지 못했던건 어떻게 보면 취향과 맞는 게임 위주로 즐겨왔기에 당연한 내용이라고 생각했었기에 난항을 겪었을 당시에도 알아차리지 못한 이유가 되기도 했습니다',
    '그렇게 전투 시스템 업무를 목표 삼아 전투에 특화된 게임들을 즐기면서 플레이에서 전투라는 부분이 구현적으로 혹은 흐름적으로 어떻게 작동하는지 고찰을 하게 되면서 저만의 방향성을 찾게 되었고 전투 부분에서만큼은 그동안 다져진 고찰들로 저만의 대답을 낼수있다고 생각했기에 전투 시스템에 지원하게 되었습니다',
  ]),
  dict(no='02', title='직무 역량', headline='(내가 생각하는 좋은 전투 시스템을 한 문장으로 적습니다)', paras=[
    '(전투 시스템을 설계할 때 중요하게 보는 기준과, 이를 프로젝트에서 어떻게 적용했는지 적습니다.)',
  ]),
]
n = esc(profile['name'])

def nav(active, badge):
    links = [('경험', '#exp'), ('프로젝트', '#proj'), ('자기소개서', '#p2')]
    a = ''.join(f'<a href="{h}" class="{"on" if l == active else ""}">{l}</a>' for l, h in links)
    return f'''<div class="pnav"><div class="pnav-l"><span class="pname">{n}</span><nav class="plinks" aria-label="지원서 목차">{a}</nav></div><div class="pbadge">{badge}</div></div>'''

P = []; w = P.append
w(f'''<div class="toolbar no-print"><span class="tb-title">{n} · 입사지원서</span><div class="tb-r"><a class="tb-btn" href="./" data-click="지원서 → 홈페이지">홈페이지</a><button type="button" class="tb-btn pri" id="printBtn" data-click="지원서 PDF 저장">PDF로 저장</button></div></div>
<main class="pages">
<section class="page" id="p1" aria-label="이력서">
{nav('경험', '이력서 · 01 / 02')}
<div class="pbody">
  <div class="head" data-track="지원서 · 인적사항">
    <div class="head-l">
      <h1 class="h-name">{n}</h1>
      <dl class="facts">''')
for k, lines in facts:
    w(f'<div class="fact"><dt>{esc(k)}</dt><dd>' + ''.join(f'<div>{esc(t)}</div>' for t in lines) + '</dd></div>')
w(f'''</dl>
      <div class="pills">
        <a href="mailto:{profile['email']}" class="pill mint" data-click="지원서 · 이메일"><span class="ico" style="background:{SV('mail', '#181d26')}"></span>{esc(profile['email'])}</a>
        <div class="pill line"><span class="ico" style="background:{SV('phone', '#181d26')}"></span>{esc(profile['phone'])}</div>
        <a href="{DRIVE}" target="_blank" rel="noopener" class="pill line hov" data-click="지원서 · 포트폴리오 폴더"><img src="{img_uri('assets/logo-gdrive.png', 64)}" alt="" class="gd">{esc(profile['portfolio'])}</a>
      </div>
    </div>
    <div class="photo"><img src="{img_uri('assets/photo.jpg', 600, 'JPEG')}" alt="{n} 증명사진"></div>
  </div>
  <div id="exp" class="blk" data-track="지원서 · 경험 한눈에 보기">
    <h2 class="h2">경험 한눈에 보기</h2>
    <div class="groups">''')
for gname, ids in groups:
    w(f'<div class="group"><div class="g-name">{esc(gname)}</div><div class="chips">')
    for i in ids:
        label, icon, img, fit = C[i]
        ic = (f'<span class="c-ico" style="background:{SV(icon, ACC)}"></span>' if icon
              else f'<span class="c-ico" style="border-radius:3px;background:url({img_uri(img, 52)}) center / {fit} no-repeat"></span>')
        w(f'<div class="chip">{ic}<span>{esc(label)}</span></div>')
    w('</div></div>')
w('''</div>
  </div>
  <div id="proj" class="blk" data-track="지원서 · 프로젝트 경험">
    <h2 class="h2">프로젝트 경험</h2>
    <div class="ptable" role="table" aria-label="프로젝트 경험">
      <div class="pt-row pt-h" role="row"><span role="columnheader">프로젝트 · 팀</span><span role="columnheader">작업 기간</span><span role="columnheader">작업 내용</span></div>''')
for p in projects:
    w(f'''<div class="pt-row" role="row"><div role="cell"><div class="pt-name">{esc(p['name'])}</div><div class="pt-sub">{esc(p['team'])}</div></div><div role="cell" class="pt-per"><div>{esc(p['period'])}</div><div class="pt-sub">{esc(p['days'])}</div></div><div role="cell" class="pt-det">{esc(p['detail'])}</div></div>''')
w(f'''</div>
  </div>
</div>
</section>
<section class="page" id="p2" aria-label="자기소개서">
{nav('자기소개서', '자기소개서 · 02 / 02')}
<div class="pbody">''')
for s in letter:
    w(f'''<div class="lt" data-track="지원서 · 자기소개서 {s['no']} {esc(s['title'])}">
    <div class="lt-l"><div class="lt-no">{s['no']}</div><div class="lt-title">{esc(s['title'])}</div></div>
    <div class="lt-r"><h3 class="lt-head">{esc(s['headline'])}</h3>''' + ''.join(f'<p>{esc(t)}</p>' for t in s['paras']) + '</div></div>')
w('''</div>
</section>
<p class="notice no-print">이 페이지는 열람 통계(본 화면·머문 시간)를 기록합니다</p>
</main>''')
body = '\n'.join(P)

text = re.sub(r'<[^>]+>', ' ', body)
chars = set(html.unescape(text)) | set(chr(c) for c in range(0x20, 0x7f)) | set('→←·–©')
font_css = []
for wname, wt in [('Regular', 400), ('Medium', 500), ('SemiBold', 600)]:
    f = TTFont(f"{SRC}/fonts/Pretendard-{wname}.otf")
    opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = ['*']
    s = subset.Subsetter(opts); s.populate(text=''.join(chars)); s.subset(f)
    buf = io.BytesIO(); f.flavor = 'woff2'; f.save(buf)
    font_css.append(f"@font-face{{font-family:'Pretendard';src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2');font-weight:{wt};font-display:swap}}")

CSS = '\n'.join(font_css) + '''
*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
html{scroll-behavior:smooth;scroll-padding-top:64px}
body{margin:0;background:#eceef1;font-family:'Pretendard',-apple-system,BlinkMacSystemFont,system-ui,sans-serif;color:#333840;word-break:keep-all}
h1,h2,h3,p,dl,dd{margin:0}
a{color:#1b61c9;text-decoration:none}
:focus-visible{outline:2px solid #458fff;outline-offset:2px}
.toolbar{position:sticky;top:0;z-index:5;display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 16px;background:rgba(236,238,241,.92);backdrop-filter:blur(6px)}
.tb-title{font-size:14px;font-weight:600;color:#181d26}
.tb-r{display:flex;gap:8px}
.tb-btn{display:inline-flex;align-items:center;height:36px;padding:0 14px;border-radius:8px;border:1px solid #c9cdd3;background:#fff;color:#181d26;font:inherit;font-size:13px;font-weight:600;cursor:pointer}
.tb-btn:hover{border-color:#9297a0;color:#181d26}
.tb-btn.pri{background:#1f6b4e;border-color:#1f6b4e;color:#fff}
.pages{display:flex;flex-direction:column;align-items:center;gap:24px;padding:8px 16px 48px}
.page{width:210mm;height:297mm;background:#fff;box-shadow:0 2px 12px rgba(24,29,38,.12);display:flex;flex-direction:column;overflow:hidden;zoom:var(--z,1)}
.notice{font-size:12px;color:#5b616b;margin:0}
.pnav{height:56px;flex:none;padding:0 36px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #dddddd}
.pnav-l{display:flex;align-items:center;gap:32px}
.pname{font-size:17px;font-weight:500;color:#181d26;letter-spacing:-0.01em}
.plinks{display:flex;gap:20px;font-size:13px}
.plinks a{color:#333840}
.plinks a.on{color:#181d26;font-weight:500}
.pbadge{display:flex;align-items:center;height:32px;padding:0 14px;background:#d6efe3;color:#181d26;border-radius:8px;font-size:13px;font-weight:500}
.pbody{flex:1;display:flex;flex-direction:column;gap:18px;padding:26px 36px 24px}
.head{display:flex;justify-content:space-between;align-items:flex-end;gap:32px}
.head-l{display:flex;flex-direction:column;gap:16px;min-width:0}
.h-name{font-size:32px;font-weight:500;line-height:1.2;letter-spacing:-0.035em;color:#181d26}
.facts{display:flex;flex-direction:column;gap:8px;font-size:12px;line-height:1.5;color:#181d26}
.fact{display:flex;align-items:flex-start;gap:16px}
.fact dt{flex:none;width:56px;font-weight:500}
.fact dd{display:flex;flex-direction:column;gap:2px;min-width:0}
.pills{display:flex;flex-wrap:wrap;gap:10px;margin-top:4px}
.pill{display:flex;align-items:center;gap:8px;height:42px;padding:0 18px;color:#181d26;border-radius:8px;font-size:14px;font-weight:500}
.pill.mint{background:#d6efe3}
.pill.line{background:#fff;border:1px solid #dddddd}
.pill.hov:hover,.pill.mint:hover{border-color:#9297a0;color:#181d26}
.ico{display:block;width:15px;height:15px}
.gd{display:block;width:16px;height:16px;object-fit:contain}
.photo{width:136px;height:176px;flex:none;border-radius:8px;overflow:hidden;background:#f8fafc}
.photo img{display:block;width:100%;height:100%;object-fit:cover}
.blk{display:flex;flex-direction:column;gap:12px;padding-top:20px;border-top:1px solid #dddddd}
.h2{font-size:28px;font-weight:500;line-height:1.25;letter-spacing:-0.02em;color:#181d26}
.groups{display:flex;flex-direction:column;gap:12px}
.group{background:#d6efe3;border-radius:8px;padding:16px;display:flex;flex-direction:column;gap:12px}
.g-name{font-size:14px;font-weight:500;color:#181d26}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{display:flex;align-items:center;gap:6px;height:28px;padding:0 11px 0 9px;background:#fff;border:1px solid rgba(24,29,38,.18);border-radius:6px;box-shadow:0 1px 3px rgba(24,29,38,.10);font-size:12px;font-weight:600;color:#575b62;line-height:1}
.c-ico{display:block;flex:none;width:13px;height:13px}
.ptable{display:grid;grid-template-columns:minmax(0,136fr) minmax(0,160fr) minmax(0,348fr);column-gap:14px;background:#f8fafc;border:1px solid #dddddd;border-radius:8px;padding:4px 16px;font-size:12px;line-height:1.45}
.pt-row{grid-column:1 / -1;display:grid;grid-template-columns:subgrid;padding:12px 0;border-bottom:1px solid #dddddd;align-items:baseline}
.pt-row:last-child{border-bottom:0}
.pt-h{padding:10px 0 8px;border-bottom:1px solid #181d26;font-size:11px;font-weight:500;color:#41454d}
.pt-name{font-size:14px;font-weight:500;color:#181d26;line-height:20px}
.pt-sub{color:#41454d;line-height:20px}
.pt-per{white-space:nowrap;color:#181d26;line-height:20px}
.pt-det{color:#333840;text-wrap:pretty}
.lt{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));column-gap:12px;padding-top:20px;border-top:1px solid #dddddd}
.lt-l{display:flex;flex-direction:column;gap:6px;padding:0 17px}
.lt-no{font-size:12px;font-weight:500;line-height:1.45;color:#41454d}
.lt-title,.lt-head{font-size:22px;font-weight:500;line-height:1.3;letter-spacing:-0.02em;color:#181d26}
.lt-r{grid-column:span 3;padding:23.4px 17px 0 0}
.lt-head{margin-bottom:10px;text-wrap:balance}
.lt-r p{font-size:15px;line-height:1.8;margin:0 0 10px;text-wrap:pretty}
@page{size:A4;margin:0}
@media print{
  body{background:#fff}
  .no-print{display:none!important}
  .pages{padding:0;gap:0}
  .page{box-shadow:none;zoom:1!important;break-after:page}
  .page:last-of-type{break-after:auto}
}
'''

JS = r'''
(function(){
  var A4 = 794;
  function fit(){ var z = Math.min(1, (document.documentElement.clientWidth - 32) / A4); document.documentElement.style.setProperty('--z', z.toFixed(4)); }
  fit(); addEventListener('resize', fit);
  document.getElementById('printBtn').addEventListener('click', function(){ window.print(); });
})();
'''

doc = f'''<!DOCTYPE html>
<html lang="ko" data-page="입사지원서">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{n} · 입사지원서</title>
<style>
{CSS}
</style>
</head>
<body>
{body}
<script>{JS}</script>
<script src="config.js"></script>
<script>{open(TRACK, encoding='utf-8').read()}</script>
</body>
</html>
'''
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc.encode()) // 1024, 'KB')
