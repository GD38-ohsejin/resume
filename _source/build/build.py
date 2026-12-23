import base64, io, html, json, os, re, sys, urllib.parse
from PIL import Image
from fontTools import subset
from fontTools.ttLib import TTFont

SRC = sys.argv[1]  # .../project
OUT = sys.argv[2]

def esc(s): return html.escape(s, quote=True)

def img_uri(path, maxdim, fmt=None, q=85):
    im = Image.open(f"{SRC}/{path}")
    im.thumbnail((maxdim, maxdim), Image.LANCZOS)
    buf = io.BytesIO()
    if fmt == 'JPEG' or (fmt is None and im.mode == 'RGB' and path.endswith('.jpg')):
        im.convert('RGB').save(buf, 'JPEG', quality=q, optimize=True); mime = 'image/jpeg'
    else:
        im.save(buf, 'PNG', optimize=True); mime = 'image/png'
    return f"data:{mime};base64," + base64.b64encode(buf.getvalue()).decode()

# icons
icons_js = open(f"{SRC}/icons-inline.js", encoding='utf-8').read()
ICONS = json.loads(icons_js[icons_js.index('{'):icons_js.rindex('}') + 1])
# 기본 아이콘 세트에 없는 두 개(일반 아이콘, 상표 로고 아님)
_LU = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{}</svg>'
ICONS['git-branch'] = 'data:image/svg+xml,' + urllib.parse.quote(_LU.format('<line x1="6" x2="6" y1="3" y2="15"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>'))
ICONS['audio-waveform'] = 'data:image/svg+xml,' + urllib.parse.quote(_LU.format('<path d="M2 13a2 2 0 0 0 2-2V7a2 2 0 0 1 4 0v13a2 2 0 0 0 4 0V4a2 2 0 0 1 4 0v13a2 2 0 0 0 4 0v-4a2 2 0 0 1 2-2"/>'))
def SV(n, color):
    raw = ICONS[n]
    svg = urllib.parse.unquote(raw[len('data:image/svg+xml,'):]).replace('currentColor', color)
    svg = re.sub(r'\s+', ' ', svg)
    u = 'data:image/svg+xml,' + urllib.parse.quote(svg)
    return f"url('{u}') center / contain no-repeat"

ACC = '#1f6b4e'
profile = dict(name='오세진', role='전투 시스템 기획자', phone='010-5703-5406', email='gccx1903@naver.com', portfolio='포트폴리오')
mailto = f"mailto:{profile['email']}"
DRIVE = 'https://drive.google.com/drive/folders/1CHsS_aN1KsW5pksvAhXzX_cLN66UHsDw?usp=drive_link'
nav = [('경험', '#experience'), ('플레이 내역', '#play'), ('프로젝트', '#projects-sec'), ('자기소개', '#about-sec')]
C = {
  'scenario': dict(label='시나리오', icon='pen-line'),
  'combat': dict(label='전투 시스템', icon='swords'),
  'milestone': dict(label='마일스톤', icon='flag'),
  'produce': dict(label='프로듀싱', icon='clapperboard'),
  'dev': dict(label='기획 및 개발 총괄', icon='compass'),
  'sound': dict(label='사운드 리소스', icon='music'),
  'ue': dict(label='Unreal Engine', img='assets/logo-unreal-v2.png', fit='contain'),
  'unity': dict(label='Unity', img='assets/logo-unity.jpg', fit='contain'),
  'word': dict(label='MS Word', img='assets/logo-word.png'),
  'ppt': dict(label='MS PowerPoint', img='assets/logo-ppt.png', fit='contain'),
  'excel': dict(label='MS Excel', img='assets/logo-excel.png', fit='contain'),
  'claude': dict(label='Claude', img='assets/logo-claude.png', fit='contain'),
  'claudecode': dict(label='Claude Code', img='assets/logo-claude.png', fit='contain'),
  'gpt': dict(label='ChatGPT', img='assets/logo-chatgpt.png', fit='contain'),
  'codex': dict(label='Codex', img='assets/logo-chatgpt.png', fit='contain'),
  'eleven': dict(label='ElevenLabs', icon='audio-waveform'),
  'github': dict(label='GitHub', icon='git-branch'),
  'jira': dict(label='Jira', img='assets/logo-jira.jpg', fit='contain'),
  'confluence': dict(label='Confluence', img='assets/logo-confluence.jpg', fit='contain'),
}
plan_group = ('기획 업무', ['scenario', 'combat', 'milestone', 'produce', 'dev', 'sound'])
skill_groups = [('게임 엔진', ['ue', 'unity']),
                ('문서 작성 도구', ['word', 'ppt', 'excel']),
                ('협업 도구', ['jira', 'confluence', 'github']),
                ('AI 도구', ['claude', 'claudecode', 'gpt', 'codex', 'eleven'])]
projects = [
  dict(no='01', team='TEAM 5', game='Aftermath', period='2026.09.22 – 2026.12.03', days='73일', detail='프로젝트 게임의 전체 스토리, 설정 구성',
       bg='aftermath-bg.mp4', demo='aftermath-demo-web.mp4',
       shots=[('aftermath-shot-title.jpg', '타이틀 화면'), ('aftermath-shot-roles.jpg', '국왕 · 귀족 · 기사 역할 선택'), ('aftermath-shot-battle.jpg', '밤 웨이브 방어')],
       intro=['3인 온라인 협동 실시간 디펜스 · PC · Unity 6.3',
              '멸망 직전의 마지막 저항국에서 국왕·귀족·기사가 역할을 나눠, 엘프군의 침공으로부터 본성을 지켜 내는 게임'],
       work=['세계관·시나리오 — 마나 고갈로 시작된 엘프 왕국의 침공과, 수백 년 전 인간 왕국이 은폐한 변이 마나 사고로 이어지는 전체 스토리와 설정 구성',
             '사운드 — 사운드 컨셉 기준을 세우고 ElevenLabs로 효과음·BGM을 생성·청음·채택해 사운드 큐 78개(효과음 60 · BGM 8 · UI 8 · 환경음 2)를 게임에 연결'],
       intent=["시나리오 — '지킨다'는 방어 플레이가 곧 이야기의 주제가 되도록, 현실 앞에서 악을 택한 엘프 왕국과 끝까지 선함을 지키는 인간 국가의 대립을 세움. 12웨이브에 걸쳐 진실을 나눠 공개해, 다음 웨이브를 버틸 이유를 이야기 안에서도 만듦",
               '사운드 — 수백 유닛이 동시에 싸우는 화면에서도 중요한 소리가 묻히지 않도록, 자주 듣는 소리는 짧고 가볍게 두고 우두머리 등장 · 본성 피격 · 웨이브 시작만 길고 넓게 해 대비로 무게를 만듦']),
  dict(no='02', team='언리얼 개인 프로젝트', game='CYBER KNIGHT', period='2026.07 – 현재', days='36일 · 갱신 중', detail='CYBER KNIGHT 컨셉에 맞는 전투 시스템 구현', bg='cyberknight-bg.mp4', demo='cyberknight-demo.mp4',
       shots=[('cyberknight-shot-ground.jpg', '지상 공격'), ('cyberknight-shot-air.jpg', '공중 공격'), ('cyberknight-shot-dive.jpg', '공중 강하 공격')],
       intent=['전투 — 입력이 부담스러운 플레이어도 기술 연계에 입문하도록, 커맨드 입력을 요구하는 부분과 짧은 시간 안에 커맨드를 입력해야 하는 부분을 원버튼으로 완화하고, 스킬에 긴 후딜을 두어 다음 기술로 캔슬하며 이어 갈 이유를 구조로 만듦',
               '전리품·진행 — 전리품이 전투 행동을 바꾸도록 수치형 대신 스킬 아이템을 주고, 추가 교전과 우회 중 어디까지 싸울지가 빌드와 보스 강화를 함께 바꾸게 함']),
  dict(no='03', team='흑막님 팀', game='흑막님 돌맞을 시간입니다', period='2026.05 – 2026.06', days='14일', detail='뱀서라이크 장르에 맞는 전투 요소 구현에 필요한 시스템 문서 작성',
       shots=[('heukmak-fig-target.png', '기획 그림 · 타겟팅 방식'), ('heukmak-fig-shapes.png', '기획 그림 · 무기별 공격 모양'), ('heukmak-fig-dash.png', '기획 그림 · 이동속도별 대시')], figs=True,   # _source/make_heukmak_figs.py 로 그린 설명 그림
       intent=['전투 — 공격은 자동으로 나가게 하고 조작은 이동·대시·궁극기로 줄임. 근거리는 바라보는 방향, 원거리는 가까운 적을 노리게 해, 어디에 서서 어디를 볼지가 플레이어의 판단이 되도록 함',
               '성장 — 무기마다 근거리 · 일직선 · 범위형으로 공격 모양을 달리하고, 이동속도를 올리면 대시가 최대 3회까지 늘게 해, 성장이 화면과 조작에서 바로 느껴지도록 함']),
  dict(no='04', team='화이트로그 팀', game='화이트 로그', period='2026.04 – 2026.04', days='10일', detail='시나리오 원안을 작성하고, PM님이 잡은 스토리 진행 흐름에 맞춰 대화 흐름을 구성',
       intent=["시나리오 — 의사의 규칙과 진심 사이에서 흔들리는 주인공의 갈등을 플레이어가 직접 고르도록, 모든 선택지를 '진심으로 대하기 / 의사로서 자리 지키기 / 솔직하지 못한 대답' 세 갈래로 통일하고 선택의 누적에 따라 엔딩 3종으로 나눔",
               '연출 — 과거 회상 꿈을 실루엣과 노이즈로 가렸다가 주차마다 조금씩 걷어 내, 플레이어가 상담 대상보다 한발 먼저 진실에 다가가게 함']),
]
letter = [
  dict(no='01', title='지원동기', headline='퀄리티 높은 전투를 위해 끊임없이 고찰하는 전투 시스템 지망생',
       flow=[('꿈', '공상을 일로 만들 수 있음을 알고 게임 기획자를 꿈꾸며, 물류업을 하면서도 독학을 이어 옴'),
             ('고민', '어떤 업무에 열정이 있는 기획자인지에 대한 답을 찾지 못함'),
             ('답', '데빌 메이 크라이를 다시 하며, 쌓아 온 분석 속에서 전투에 대한 열정을 깨닫고 전투 시스템 기획에 지원')],
       secs=[('게임 기획자를 꿈꾸다', [0, 1, 2]), ('한 게임에서 찾은 답', [3, 4, 5, 6]), ('전투 시스템 기획에 지원', [7])], paras=[
    '어릴 때부터 공상에 빠지는 것을 좋아했습니다. 좋아하는 애니메이션에서 누군가 죽거나 잘못되는 전개가 나오면, 어떻게 바꾸면 아무도 잘못되지 않을지 혼자 이야기를 다시 짜 보곤 했습니다. 하지만 공상으로는 돈을 벌 수 없다고 생각했습니다.',
    '20살 때 우연히 전문대 학생들에게 게임 개발 이야기를 듣고, 이 상상이 게임 기획이라는 일이 될 수 있다는 것을 알게 되면서 게임 기획자가 되고 싶었습니다. 2013년부터는 게임이 어떻게 돌아가고 장르의 재미가 무엇인지 파악하기 위해, 플레이한 게임을 분석해 남기기 시작했습니다. 처음에는 재미와 구성을 키워드로 적는 정도였지만, 점차 시스템 구성과 게임이 흘러가는 방식, 전투의 구성과 흐름까지 파악하게 되었습니다.',
    '26살부터 집안 상황이 안 좋아져, 게임 기획자로 취업하는 대신 물류업을 시작하게 되었습니다. 일을 하면서도 독학을 꾸준히 이어 가며, 상황이 괜찮아질 시기를 기다렸습니다. 그동안 분석력과 업무 이해도는 높아졌지만, 정작 제가 어떤 업무에 열정이 있는지에 대한 답은 찾지 못했습니다.',
    '그러다 E3 2018에서 데빌 메이 크라이 5가 발표되었고, 시리즈의 팬으로서 10년 만의 후속작을 맞이하기 위해 전작인 3, 4를 다시 플레이하게 되었습니다.',
    '평소처럼 분석하며 플레이하던 중 한 가지를 깨달았습니다. 장르를 가리지 않고 여러 플레이 요소를 분석해 왔지만, 유독 전투 부분은 분석한 내용도, 그 안에서 얻은 통찰의 수준도 다른 부분보다 높았고, 전투에 특화된 게임들을 주로 즐겨 왔다는 것이었습니다. 그렇게 저만의 방향성을 찾게 되었습니다.',
    '이유는 분명했습니다. 전투에 집중한 게임은 잘하려면 전투 시스템을 알고 있어야 했기에, 자연스럽게 전투를 시스템으로 이해하며 플레이하는 습관이 들어 있었던 것입니다. 다만 이를 당연한 취향으로만 여겨, 답이 바로 앞에 있었는데도 알아차리지 못했습니다.',
    '제가 가진 기획 역량은 좋아하는 게임 그 자체가 아니라, 그 게임들을 즐기며 쌓아 온 분석 데이터와 통찰력, 그리고 이 습관입니다.',
    '이후 전투 시스템 업무를 목표로 삼아, 전투가 구현과 흐름 면에서 어떻게 작동하는지 고찰해 왔습니다. 2022년 10월부터는 이를 제 전투로 만들어 보기 위해 CYBER KNIGHT를 구상하기 시작했고, 2026년 7월부터는 언리얼 엔진으로 직접 구현하고 있습니다. 전투에서만큼은 그동안 다져 온 고찰로 저만의 대답을 낼 수 있다고 생각했기에, 전투 시스템 기획에 지원하게 되었습니다.',
  ]),
  dict(no='02', title='직무 역량', headline='같은 장르, 다른 방식의 전투를 추구하여 새로운 플레이 경험을 설계하는 기획자',
       flow=[('답', '장르의 재미는 지키되, 그 재미를 다른 방식으로 경험하게 하는 전투'),
             ('문제', '전리품이 스킬 강화에 그쳐 전투에 로그라이트가 담기지 않았고, 실력만으로도 깰 수 있어 두 장르가 따로 놂'),
             ('해결', '갓 핸드에서 착안해 전리품을 스킬 아이템으로 바꿔, 판마다 다른 콤보를 짜는 전투로')],
       secs=[('고찰 끝에 내린 답', [0, 1]), ('따로 노는 두 장르', [2, 3]), ('다른 방식의 전투를 찾다', [4, 5])], paras=[
    '제가 생각하는 이상적인 전투의 시작점은 데빌 메이 크라이 시리즈, 베요네타 시리즈, 닌자 가이덴 2처럼 유기적인 공격 흐름을 가진 전투입니다. 몬스터를 공략하면 다음 행동으로 이어지고, 지상과 공중 어디서든 공격을 이어 갈 수 있고, 몬스터와 싸우며 생기는 상호작용이 또 다른 흐름을 만드는 전투로, 이 게임들을 고찰하며 정리한 이 생각은 지금도 제가 전투를 바라보는 기준이 되고 있습니다. 이렇게 장르의 재미는 이해하게 되었지만, 정작 그 고찰이 제가 구상하는 전투의 방향성이나 결과물로는 이어지지 못하고 있었습니다.',
    '그래서 이 고찰을 어떻게 제 전투로 만들어 낼 수 있을지 고민한 끝에, 장르가 추구하는 전투 방향성은 따라가되 새로운 접근 방법으로 기존과 다른 전투 흐름을 만드는 것이 가장 이상적인 전투라는 답을 내리게 되었습니다. 장르가 주는 재미를 그대로 지키는 부분과 그 재미를 다른 방식으로 경험하게 하는 부분이 함께 있어야, 장르의 방향성을 지키면서도 새로운 플레이 경험을 줄 수 있다고 생각했기 때문입니다.',
    '이 답을 바탕으로 2022년 10월부터 스타일리시 액션에 로그라이트를 더한 CYBER KNIGHT를 구상하기 시작했습니다. 처음에는 스킬을 포인트로 얻고, 전리품으로 스킬을 강화하거나 패시브 효과를 붙이는 방식이었습니다. 그런데 구상이 구체화될수록 전투와 전리품이 따로 노는 느낌이 들어, 전투 상황을 상상하며 둘의 시너지를 따져 보았습니다. 전리품은 이미 가진 스킬을 조금 더 강하게 해 줄 뿐이라 플레이 자체에 로그라이트의 재미를 담지 못했고, 전리품 없이 실력만으로도 충분히 깰 수 있을 정도였습니다. 두 컨셉이 나란히 붙어 있을 뿐 서로 분리되어 있었던 것입니다. 답은 얻었지만 이를 결과물에 적용하는 데 어려움을 겪으며, 결국 전투 구상이 막히게 되었습니다.',
    '지인들에게 이 구상을 이야기했을 때도 두 장르가 따로 노는 것 같다는 같은 대답이 돌아왔고, 로그라이트라는 방향성을 조금 더 염두에 두면 어떻겠냐는 조언도 들었습니다. 다시 살펴보니 원인은 전리품이 스킬의 수치만 바꿀 뿐, 전투에서 하는 행동 자체는 바꾸지 못한다는 데 있었습니다. 그래서 로그라이트 요소를 전투 안에 직접 담아, 스타일리시 액션과 로그라이트가 함께 드러나는 전투를 만들기로 했습니다.',
    '지인들과 헤어지고 집으로 가는 길에 스타일리시 액션의 전투에서 로그라이트를 느낄 수 있는 부분이 무엇일지 계속 고민했습니다. 그러다 떠오른 게 PS2 시절의 갓 핸드였습니다. 갓 핸드는 모든 전투 행동을 직접 커스텀할 수 있었고, 기술을 아이템처럼 얻거나 사서 쓰는 방식이었습니다. 그때 갓 핸드의 전투 행동에 로그라이트 요소를 합쳐 보면 어떨까 하는 생각이 들었고, 머릿속으로 시뮬레이션을 돌려 보니 예상했던 것보다 훨씬 잘 어울리는 전투가 그려졌습니다. 지하철 안에서 크게 흥분했던 그때, 반드시 이 구상을 전투 방향성으로 잡아야겠다고 결심했습니다.',
    '그래서 캐릭터 스킬을 계속 유지되는 클래스 스킬과, 한 판이 끝나면 사라지는 스킬 아이템으로 나눴습니다. 모든 스킬을 랜덤으로 얻으면 원하는 콤보를 짜는 의미가 흐려지기에, 콤보의 기반이 되면서 클래스의 개성도 살려 줄 고정 스킬이 필요했습니다. 스킬을 강화하던 전리품도 특정 스킬을 쓸 때 효과가 붙는 패시브 스킬 아이템으로 바꿨습니다. 클래스 스킬로 시작해 스킬 아이템을 모으고, 상점에서 사고 바꾸며 자기만의 빌드를 완성해 가는 것이 CYBER KNIGHT의 핵심 흐름입니다. 클래스 스킬로는 콤보의 재미를 지키고, 스킬 아이템으로는 그 재미를 판마다 다르게 경험하게 하여 처음에 내린 답을 전투에 담았습니다.',
  ]),
]
# 플레이한 게임 목록 — 장르별로 묶어 보여줍니다. 게임을 더할 때는 해당 장르 줄에 이름만 추가하세요.
# 플레이한 게임 — 게임마다 장르, 엔딩을 봤는지, 10시간 이상 했는지 적으면 목록과 게이지가 함께 바뀝니다.
games = [
  dict(name='갓 핸드', genre='액션', ending=True, h10=False, plat=['PS2']),
  dict(name='귀무자 3', genre='액션', ending=True, h10=False, plat=['PS2']),
  dict(name='베요네타', genre='액션', ending=True, h10=False, steam=[460790], m=3688),
  dict(name='데빌 메이 크라이 3', genre='액션', ending=True, h10=False, steam=[631510], m=1972),
  dict(name='데빌 메이 크라이 4', genre='액션', ending=True, h10=False, steam=[329050, 45700], m=2255),
  dict(name='데빌 메이 크라이 5', genre='액션', ending=True, h10=False, steam=[601150], m=12909),
  dict(name='바이오하자드 4 리메이크', genre='서바이벌', ending=True, h10=False, steam=[2050650], m=22009),
  dict(name='로그 레거시 2', genre='로그라이트', ending=False, h10=True, steam=[1253920], m=313),
  dict(name='리스크 오브 레인 2', genre='로그라이트', ending=True, h10=False, steam=[632360], m=1765),
  dict(name='GTA VI', genre='오픈월드', ending=False, h10=True, plat=['Xbox Series X'], ext={'Xbox Series X': 88}),   # 스팀 없음, 플레이 중
  dict(name='닌자 가이덴 2', genre='액션', ending=True, h10=False, plat=['Xbox 360'], ext={'Xbox 360': '최소 100'}, note='무사 · 현자 · 마스터 닌자 난이도로 엔딩 (Xbox 360)'),
  dict(name='갓 오브 워', genre='액션', genres2=['오픈월드'], ending=False, h10=False, plat=['PS4']),
  # ── 스팀 라이브러리에서 옮겨 온 게임 (5시간 이상, 2026-11-30 기준 분 단위 플레이 시간 m) ──
  dict(name='폴아웃 4', genre='RPG', ending=True, h10=False, steam=[377160], m=44656),
  dict(name='사이버펑크 2077', genre='RPG', ending=True, h10=False, steam=[1091500], m=33207),
  dict(name='S.T.A.L.K.E.R. 2: 하트 오브 초르노빌', genre='슈팅', ending=True, h10=False, steam=[1643320], m=30266),
  dict(name='몬스터 헌터: 월드', genre='헌팅 액션', ending=True, h10=False, steam=[582010], m=22159),
  dict(name='드래곤즈 도그마 2', genre='액션 RPG', ending=True, h10=False, steam=[2054970], m=21969),
  dict(name='파이널 판타지 VII 리버스', genre='액션 RPG', ending=True, h10=False, steam=[2909400], m=20409),
  dict(name='폴아웃: 뉴 베가스', genre='RPG', ending=False, h10=False, steam=[22380], m=20218),
  dict(name='다크 소울 III', genre='소울라이크', ending=True, h10=False, steam=[374320], m=13452),
  dict(name='엘든 링', genre='소울라이크', ending=True, h10=False, steam=[1245620], m=12340),
  dict(name='발더스 게이트 3', genre='턴제', ending=False, h10=False, steam=[1086940], m=11935),
  dict(name='명조: 워더링 웨이브', genre='액션 RPG', ending=False, h10=False, steam=[3513350], m=11525, noend=True),
  dict(name='붉은사막', genre='액션', ending=False, h10=False, steam=[3321460], m=11506, genres2=['오픈월드']),
  dict(name='보더랜드 2', genre='슈팅', ending=True, h10=False, steam=[49520], m=9245),
  dict(name='몬스터 헌터 와일즈', genre='헌팅 액션', ending=True, h10=False, steam=[2246340], m=8246),
  dict(name='헬다이버즈 2', genre='슈팅', ending=False, h10=False, steam=[553850], m=6845, noend=True),
  dict(name='스트리트 파이터 6', genre='대전 격투', ending=False, h10=False, steam=[1364780], m=6233),
  dict(name='바이오하자드 5', genre='슈팅', ending=True, h10=False, steam=[21690], m=6030),
  dict(name='보더랜드 4', genre='슈팅', ending=False, h10=False, steam=[1285190], m=5842),
  dict(name='진·여신전생 V 벤전스', genre='턴제', ending=True, h10=False, steam=[1875830], m=5801),
  dict(name='팀 포트리스 2', genre='슈팅', ending=False, h10=False, steam=[440], m=5689),
  dict(name='드래곤볼 파이터즈', genre='대전 격투', ending=False, h10=False, steam=[678950], m=4739),
  dict(name='맥스 페인 3', genre='슈팅', ending=True, h10=False, steam=[204100], m=4529),
  dict(name='바이오하자드 RE:2', genre='서바이벌', ending=True, h10=False, steam=[883710], m=4223),
  dict(name='바이오하자드 6', genre='슈팅', ending=True, h10=False, steam=[221040], m=4107),
  dict(name='데스 스트랜딩', genre='어드벤처', ending=True, h10=False, steam=[1850570, 1190460], m=4158, plat=['PS4'], note='PS4로 엔딩', ext={'PS4': 62}, hide_steam=True),
  dict(name='보더랜드 3', genre='슈팅', ending=False, h10=False, steam=[397540], m=3744),
  dict(name='메트로 엑소더스', genre='슈팅', ending=True, h10=False, steam=[1449560], m=3714, plat=['PS5'], hide_steam=True),
  dict(name='엘더 스크롤 V: 스카이림', genre='RPG', ending=False, h10=False, steam=[72850, 489830], m=3435),
  dict(name='파이널 판타지 VII 리메이크', genre='액션 RPG', ending=True, h10=False, steam=[1462040], m=3331),
  dict(name='메탈기어 솔리드 V: 팬텀 페인', genre='잠입', ending=True, h10=False, steam=[287700], m=3162),
  dict(name='카운터 스트라이크 2', genre='슈팅', ending=False, h10=False, steam=[730], m=3137, noend=True),
  dict(name='바이오하자드 RE:3', genre='서바이벌', ending=True, h10=False, steam=[952060], m=3051),
  dict(name='데드 라이징 3', genre='액션', ending=False, h10=False, steam=[265550], m=3007),
  dict(name='데드 스페이스 2', genre='서바이벌', ending=True, h10=False, steam=[47780], m=2997),
  dict(name='용과 같이 6 생명의 시', genre='액션', ending=True, h10=False, steam=[1388590], m=2798),
  dict(name='귀무자 2', genre='액션', ending=True, h10=False, steam=[3046600], m=2787),
  dict(name='EZ2ON REBOOT : R', genre='리듬', ending=False, h10=False, steam=[1477590], m=2672, noend=True),
  dict(name='세키로: 섀도우 다이 트와이스', genre='소울라이크', ending=True, h10=False, steam=[814380], m=2598),
  dict(name='포스탈 2', genre='슈팅', ending=False, h10=False, steam=[223470], m=2580),
  dict(name='바이오하자드 4 (2005)', genre='서바이벌', ending=True, h10=False, steam=[254700], m=2511),
  dict(name='파 크라이 3', genre='슈팅', ending=False, h10=False, steam=[220240], m=2308),
  dict(name='배트맨: 아캄 나이트', genre='액션', ending=True, h10=False, steam=[208650], m=2262),
  dict(name='바이오하자드 레퀴엠', genre='서바이벌', ending=True, h10=False, steam=[3764200], m=2225),
  dict(name='DJMAX RESPECT V', genre='리듬', ending=False, h10=False, steam=[960170], m=2135),
  dict(name='데드 라이징 2: 오프 더 레코드', genre='액션', ending=True, h10=False, steam=[45770], m=2071, plat=['Xbox 360'], hide_steam=True),
  dict(name='배틀필드 6', genre='슈팅', ending=False, h10=False, steam=[2807960], m=1890),
  dict(name='배트맨: 아캄 시티', genre='액션', ending=False, h10=False, steam=[200260], m=1835),
  dict(name='스텔라 블레이드', genre='액션', ending=True, h10=False, steam=[3489700], m=1821),
  dict(name='데드 바이 데이라이트', genre='서바이벌', ending=False, h10=False, steam=[381210], m=1820, noend=True),
  dict(name='메탈기어 솔리드 Δ: 스네이크 이터', genre='잠입', ending=True, h10=False, steam=[2417610], m=1802),
  dict(name='귀무자', genre='액션', ending=True, h10=False, steam=[761600], m=1746),
  dict(name='프로젝트 좀보이드', genre='서바이벌', ending=False, h10=False, steam=[108600], m=1659),
  dict(name='GTA: 산 안드레아스', genre='오픈월드', ending=True, h10=False, steam=[12120], m=1607, plat=['PC', 'PS2']),
  dict(name='위쳐 2: 왕의 암살자', genre='RPG', ending=False, h10=False, steam=[20920], m=1528),
  dict(name='메트로: 라스트 라이트 리덕스', genre='슈팅', ending=False, h10=False, steam=[287390], m=1424),
  dict(name='히트맨: 월드 오브 어새신에이션', genre='잠입', ending=False, h10=False, steam=[1659040], m=1397),
  dict(name='바이오하자드 7 레지던트 이블', genre='서바이벌', ending=True, h10=False, steam=[418370], m=1307),
  dict(name='둠 이터널', genre='슈팅', ending=False, h10=False, steam=[782330], m=1290),
  dict(name='레드 데드 온라인', genre='오픈월드', ending=False, h10=False, steam=[1404210], m=1262),
  dict(name='퍼스트 디센던트', genre='슈팅', ending=False, h10=False, steam=[2074920], m=1220),
  dict(name='몬스터 헌터 라이즈', genre='헌팅 액션', ending=False, h10=False, steam=[1446780], m=1130),
  dict(name='블러드스테인드: 리추얼 오브 더 나이트', genre='메트로배니아', ending=False, h10=False, steam=[692850], m=1108),
  dict(name='젠레스 존 제로', genre='액션', ending=False, h10=False, steam=[4162040], m=1086, noend=True),
  dict(name='토치라이트 II', genre='액션 RPG', ending=False, h10=False, steam=[200710], m=1077),
  dict(name='killer7', genre='슈팅', ending=False, h10=False, steam=[868520], m=1066),
  dict(name='둠', genre='슈팅', ending=False, h10=False, steam=[379720], m=1046),
  dict(name='메탈기어 라이징: 리벤전스', genre='액션', ending=True, h10=False, steam=[235460], m=1028),
  dict(name='킬러 이즈 데드', genre='액션', ending=False, h10=False, steam=[261110], m=974),
  dict(name='귀무자: 검의 길', genre='액션', ending=False, h10=False, steam=[2638890], m=951),
  dict(name='언레일드!', genre='멀티플레이', ending=False, h10=False, steam=[1016920], m=861),
  dict(name='모탈 컴뱃 11', genre='대전 격투', ending=False, h10=False, steam=[976310], m=801),
  dict(name='위쳐 3: 와일드 헌트', genre='RPG', ending=True, h10=False, steam=[292030], m=784, plat=['PS4'], note='시리 생존 · 위쳐 엔딩 (PS4)', hide_steam=True),
  dict(name='인왕 2', genre='소울라이크', ending=True, h10=False, steam=[1325200], m=773, plat=['PS4'], note='PS4로 엔딩', ext={'PS4': '약 110'}, hide_steam=True),
  dict(name='로켓 리그', genre='레이싱·스포츠', ending=False, h10=False, steam=[252950], m=752, noend=True),
  dict(name='인왕 3', genre='소울라이크', ending=False, h10=False, steam=[3681010], m=750),
  dict(name='하프라이프 2', genre='슈팅', ending=False, h10=False, steam=[220], m=738),
  dict(name='뱀파이어 서바이버즈', genre='로그라이트', ending=False, h10=False, steam=[1794680], m=738),
  dict(name='페르소나 5 더 로열', genre='턴제', ending=True, h10=False, steam=[1687950], m=690, plat=['PS4'], note='PS4로 엔딩', hide_steam=True),
  dict(name='로스트 저지먼트: 심판받지 않은 기억', genre='액션', ending=False, h10=False, steam=[2058190], m=633),
  dict(name='얼티밋 마블 vs. 캡콤 3', genre='대전 격투', ending=False, h10=False, steam=[357190], m=624),
  dict(name='스트리트 파이터 V', genre='대전 격투', ending=False, h10=False, steam=[310950], m=571),
  dict(name='포르자 호라이즌 4', genre='레이싱·스포츠', ending=False, h10=False, steam=[1293830], m=520),
  dict(name='섀도우 오브 더 댐드: 헬라 리마스터드', genre='액션', ending=True, h10=False, steam=[2535440], m=518),
  dict(name='문명 V', genre='전략·시뮬레이션', ending=False, h10=False, steam=[8930], m=502),
  dict(name='소울칼리버 VI', genre='대전 격투', ending=False, h10=False, steam=[544750], m=467),
  dict(name='명말: 공허의 깃털', genre='소울라이크', ending=False, h10=False, steam=[2277560], m=398),
  dict(name='오버워치', genre='슈팅', ending=False, h10=False, steam=[2357570], m=395, noend=True),
  dict(name='마블 vs. 캡콤 파이팅 컬렉션', genre='대전 격투', ending=False, h10=False, steam=[2634890], m=382),
  dict(name='팬텀 브레이커: 배틀 그라운드', genre='액션', ending=False, h10=False, steam=[329490], m=375),
  dict(name='이스케이피스트 2', genre='전략·시뮬레이션', ending=False, h10=False, steam=[641990], m=375, noend=True),
  dict(name='고스트 오브 쓰시마 디렉터스 컷', genre='액션', ending=False, h10=False, steam=[2215430], m=365),
  dict(name='철권 7', genre='대전 격투', ending=False, h10=False, steam=[389730], m=348),
  dict(name='길티기어 Xrd REV 2', genre='대전 격투', ending=False, h10=False, steam=[520440], m=344),
  dict(name='데이 아 빌리언즈', genre='전략·시뮬레이션', ending=False, h10=False, steam=[644930], m=324),
  dict(name='용과 같이 극 2', genre='액션', ending=False, h10=False, steam=[927380], m=324),
  dict(name='존 오브 디 엔더스: 더 세컨드 러너', genre='액션', ending=True, h10=False, steam=[650510], m=28, plat=['PS3'], note='PS3 HD 리마스터로 엔딩', hide_steam=True),
  dict(name='바이오하자드 빌리지', genre='서바이벌', ending=True, h10=False, steam=[1196590], m=68, plat=['PS5'], note='PS5로 엔딩', hide_steam=True),
  dict(name='데스트로이 올 휴먼즈! 2 - 리프로브드', genre='액션', ending=True, h10=False, steam=[1266700], m=11, plat=['PS5'], note='PS5로 엔딩', hide_steam=True),
  dict(name='테일즈 오브 어라이즈', genre='액션 RPG', ending=True, h10=False, steam=[740130], m=41, plat=['PS5'], note='PS5로 엔딩', hide_steam=True),
  dict(name='용과 같이 0 맹세의 장소', genre='액션', ending=True, h10=False, steam=[2988580], m=30, plat=['PS4'], note='PS4로 엔딩', hide_steam=True),
  dict(name='바이오하자드 2 (1998)', genre='서바이벌', ending=True, h10=False, steam=[4249110], m=7, plat=['PS1'], note='클레어 A · 레온 B 엔딩 (PS1)', hide_steam=True),
  dict(name='GTA IV', genre='오픈월드', ending=True, h10=False, steam=[12210], m=102, plat=['Xbox 360'], note='본편 · 복수 엔딩 (Xbox 360)', hide_steam=True),
  dict(name='메탈슬러그 X', genre='슈팅', ending=True, h10=False, steam=[312610], m=77, note='짧은 분량, 엔딩까지 완료'),
  dict(name='데어 이즈 노 게임: 롱 디멘션', genre='퍼즐', ending=True, h10=False, steam=[1240210], m=235, note='짧은 분량, 엔딩까지 완료'),
]
for g in games:
    if g.get('m', 0) >= 600: g['h10'] = True   # 스팀 기준 10시간 이상이면 자동 표시
    if g['ending']: g['h10'] = False            # '10시간 이상'은 엔딩을 안 본 게임만 셉니다
    g.setdefault('plat', ['PC'] if g.get('steam') else [])   # plat=[...] 이 없으면 스팀 게임은 PC
# CYBER KNIGHT 레퍼런스 게임 — 통계 아래 'CYBER KNIGHT 레퍼런스' 목록에 무엇을 참고했는지와 함께 따로 보여 주고,
# 아래 게임 목록에서도 맨 앞에 둡니다(적은 순서대로).
REFS = {
  '갓 핸드': '스킬 시스템 · 스킬 장착 슬롯 · 커스텀 요소',
  '데빌 메이 크라이 3': '클래스 스킬 구성 · 크레이지 콤보 등 전반적인 전투 구성',
  '리스크 오브 레인 2': '맵 구조와 진행 흐름 · 로그라이트 규칙',
}
# 전투 방향성에 도움이 된 게임(자기소개 '고찰 끝에 내린 답') — 레퍼런스 카드의 '전투 기획에 영감을 준 게임' 묶음과 목록 앞쪽에 보여 줍니다.
# 값은 게임별 참고 내용(없으면 묶음 설명만). DIRECTION_DESC 는 묶음 전체 설명.
DIRECTION = {
  '데빌 메이 크라이 4': '신규 캐릭터 네로 · 숙련이 어려운 단테와 달리 조작과 스킬을 쉽고 단순하게 구성해도 스타일리시 액션의 재미를 지킬 수 있음을 깨달음',
  '데빌 메이 크라이 5': '판정 프레임이 아닌 흐름 요소 조정과 UI 정보 전달로 입문 난이도를 낮춤 · 다른 구성 요소로 설득력을 주면 어려운 시스템도 납득된다는, 장르를 넘어 모든 게임에 적용할 기준',
  '베요네타': '적의 공격에 맞춘 저스트 회피로 위치 타임을 발동해 공략 방식을 하나로 단순화 · 커맨드 부담을 줄여 전투에 집중하게 하고, 높은 적 난이도와 균형을 맞춤',
  '닌자 가이덴 2': '스타일리시 액션에 서바이벌 장르 같은 구성을 합쳐도 어색하지 않고, 오히려 독창성으로 승화할 수 있음을 보여 줌 · 개인 프로젝트의 방향성이 됨',
  '바이오하자드 4 리메이크': '캐릭터 액션, 적의 공략 요소, 맵 오브젝트를 상황에 맞게 활용하며 만들어 가는 전투 흐름 · 스킬 수나 화려한 연출 없이도 몰입감 있는 전투가 가능함을 보여 준 예시',
  '스텔라 블레이드': '전투의 간편화, 전투의 난이도 완화를 통해 완전하지는 않더라도 고난도 전투의 경험을 전할 수 있음을 깨달음',
  '갓 핸드': '전투 모션과 순서를 장비 아이템처럼 바꿔 끼우며 유저가 전투 흐름과 경험을 직접 만들어 감 · 전투 자체를 하나의 빌드로 보는 방향성',            # 레퍼런스에도 있음
  '데빌 메이 크라이 3': '스타일리시 액션 입문작 · 제자리에서 공격하던 기존 전투와 달리 지상과 공중을 오가며 유기적인 흐름을 만들어 가는 전투로, 전투를 고찰하는 기준이 됨',  # 레퍼런스에도 있음
}
DIRECTION_DESC = '전투 시스템에 관한 나만의 방향성을 구축하게 해 준 게임'
_PRIO = list(dict.fromkeys(list(REFS) + list(DIRECTION)))
for g in games:
    if g['name'] in REFS: g['ref'] = REFS[g['name']]
    if g['name'] in DIRECTION: g['dir'] = True
assert all(n in [g['name'] for g in games] for n in _PRIO), '레퍼런스·방향성 게임 이름이 목록에 없어요'
games.sort(key=lambda g: _PRIO.index(g['name']) if g['name'] in _PRIO else len(_PRIO))   # 나머지는 원래 순서 그대로
# 플랫폼 필터에 보여 줄 기기 (게임이 없는 기기는 흐리게 표시)
PLATFORMS = ['PC', 'Xbox 360', 'Xbox Series X', 'PS1', 'PS2', 'PS3', 'PS4', 'PS5']
# 플랫폼 필터 버튼은 기기 계열로 묶습니다(게임마다 적힌 기기 이름은 그대로)
PLAT_GROUP = {'PC': 'PC', 'Xbox 360': 'Xbox', 'Xbox Series X': 'Xbox', 'PS1': 'PS', 'PS2': 'PS', 'PS3': 'PS', 'PS4': 'PS', 'PS5': 'PS'}
_pgrps = lambda g: list(dict.fromkeys(PLAT_GROUP.get(x, x) for x in g['plat']))
# 홈페이지에 아예 보이지 않게 할 스팀 앱 — 툴·유틸리티 / 데모·베타·테스트판 / 선정적 콘텐츠
STEAM_SKIP = [431960, 363890, 837510, 993090, 1812620, 2674810, 3065170, 3081410, 2738000, 2074930, 1952120, 4003800, 1836450, 961440, 2062120, 2814870, 1034140, 1129540, 2651410, 958260, 557180, 1239020]
# steam=[앱 번호] — 스팀 라이브러리와 짝을 맞출 때 씁니다(store.steampowered.com/app/번호).
# 짝이 맞은 게임은 스팀 플레이 시간이 함께 보이고, 10시간이 넘으면 '10시간 이상'에 자동으로 들어갑니다.
# 짝이 없는 스팀 게임은 '보류' 칸에 임시로 모입니다. 분류하려면 이 목록에 옮겨 적으세요.
# 따로 보여 줄(어필할) 장르와 색. 나머지 장르는 모두 '그 외 장르'로 묶입니다.
FOCUS = [('액션', '#c8553d')]   # 로그라이트는 게임 수가 적어 '그 외 장르'로 합침
OTHER = ('그 외 장르', '#6b7079')   # 짙은 회색
# '그 외 장르' 안에서 비중이 큰 장르는 따로 색을 줍니다 (막대·범례·게임 점에 표시)
OTHER_SUB = {'슈팅': '#3f72af', '서바이벌': '#8a63b0', '대전 격투': '#d4912a'}
OTHER_GENRES = ['서바이벌', '턴제', 'SRPG', '소울라이크', '스토리 내러티브']  # '그 외 장르'에 꼭 보여 줄 장르(게임이 없어도 표시)
FOCUS_GENRES = [f for f, _ in FOCUS]
# 강조 장르 안에 묶어서 보여 줄 세부 장르 (같은 색으로 표시되고, 강조 장르 수에 함께 셉니다)
FOCUS_SUB = {'액션': ['액션', '액션 RPG']}
_grp = {sub: f for f, subs in FOCUS_SUB.items() for sub in subs}
_top = lambda genre: _grp.get(genre, genre)          # 세부 장르 → 강조 장르
FOCUS_ORDER = [x for f in FOCUS_GENRES for x in dict.fromkeys([f] + FOCUS_SUB.get(f, []))]
plays = []   # 장르 필터용: 함께 속하는 장르(genres2)도 포함
for g in games:
    for gn in [g['genre']] + g.get('genres2', []):
        for row in plays:
            if row[0] == gn: row[1].append(g['name']); break
        else: plays.append((gn, [g['name']]))
_n = len(games)
_cnt = lambda genre: sum(g['genre'] == genre for g in games)
_fcnt = lambda f: sum(_top(g['genre']) == f for g in games)
_other_set = [x for x in OTHER_GENRES if x not in FOCUS_ORDER] + [x for x in dict.fromkeys(g['genre'] for g in games) if x not in FOCUS_ORDER and x not in OTHER_GENRES]
_other_list = sorted(_other_set, key=lambda x: -_cnt(x))   # 게임 수가 많은 장르부터
_other_n = sum(g['genre'] not in FOCUS_ORDER for g in games)
_other_desc = ' · '.join(f'{x} {_cnt(x)}' if _cnt(x) else x for x in _other_list)
_other_html = ' · '.join('<span class="nw">' + esc(f'{x} {_cnt(x)}' if _cnt(x) else x) + '</span>' for x in _other_list)
pie = [(f, c, _fcnt(f)) for f, c in FOCUS] + [(OTHER[0], OTHER[1], _other_n)]
gcol = lambda genre: dict(FOCUS).get(_top(genre)) or OTHER_SUB.get(genre, OTHER[1])
TINT = {'#c8553d': '#f6e3dd', '#3f72af': '#e1e9f4', '#e0a526': '#fbf3dc', '#8a63b0': '#ece5f4', '#d4912a': '#f8ecd6', '#6b7079': '#eceef1'}
# 막대는 '그 외 장르'를 색이 있는 장르와 나머지(회색)로 나눠 그립니다
_bar = [(f, c, _fcnt(f)) for f, c in FOCUS] + [(x, c, _cnt(x)) for x, c in OTHER_SUB.items()] + [(OTHER[0] + ' · 기타', OTHER[1], _other_n - sum(_cnt(x) for x in OTHER_SUB))]
# 장르별 수치는 '플레이한 게임' 카드의 막대·범례에 이미 있으므로, 게이지는 엔딩·플레이 시간 두 개만 그 카드 안에 둡니다.
gauges = [
  dict(label='엔딩 본 게임', value=sum(g['ending'] for g in games), total=sum(not g.get('noend') for g in games), base='엔딩이 있는 게임', color='#1f6b4e'),   # 온라인 게임(noend)은 빼고 셉니다
  dict(label='10시간 이상 플레이', value=sum(g['h10'] for g in games), total=sum(not g['ending'] for g in games), base='엔딩을 안 본 게임', color='#b2dfca', key='h10'),
]
def gauge_bar(v, t, color, ring=None):
    pct = 0 if not t else v / t * 100
    fill = f'<span class="gfill" style="width:{pct:.1f}%;background:{color}' + (f';box-shadow:{ring}' if ring else '') + '"></span>'
    return f'<span class="gtrack" aria-hidden="true">{fill}</span>'
def stack_bar(parts, total):
    live = [x for x in parts if x[2]]
    segs = ''.join(f'<span class="sseg" style="flex:{v} 1 0;background:{color}" title="{esc(name)} {v}개 ({int(v / total * 100 + 0.5)}%)"></span>' for name, color, v in live)
    return f'<span class="stack" aria-hidden="true">{segs}</span>'
aboutSteps = [dict(no=s['no'], title=s['title'], headline=s['headline'] if i == 0 else '', para=p)
              for s in letter for i, p in enumerate(s['paras'])]
info = [('생년월일', ['1992. 01. 28 (만 34세)']), ('주소', ['서울 관악구']),
        ('학력', ['2017 연성대학교 졸업 · 컴퓨터소프트웨어과', '2010 영락고등학교 졸업 · 문과']), ('병역', ['군필']),
        ('경력', ['물류현장직 (2017 ~ 2022, 2024 ~ 2026)'])]

P = []
w = P.append
n = esc(profile['name'])

# 배경 장식과 시작 화면: 화면에서만 보이고 PDF에는 나오지 않습니다 (theme.css)
w('<div class="bgfx fx-only" aria-hidden="true"><i></i><i></i><i></i></div><canvas class="glyphs fx-only" aria-hidden="true"></canvas>')
w(f'''<nav class="nav">
  <div class="wrap nav-in">
    <div class="nav-l">
      <a href="#cover" class="brand">{n}</a>
      <div class="nav-links">''')
for label, href in nav:
    w(f'<a href="{href}" class="nl" data-t="{esc(label)}">{esc(label)}</a>')
w(f'''</div>
    </div>
    <div class="nav-actions">
      <a href="resume.pdf" download="오세진_입사지원서.pdf" class="btn-mint">PDF 다운</a>
      <a href="{mailto}" class="btn-mint">이메일 보내기</a>
    </div>
  </div>
</nav>
<section id="cover" class="cover fx-only" data-track="시작 화면">
  <p class="cover-n">{n}</p>
  <p class="cover-r">{esc(profile['role'])}</p>
  <div class="tmenu" role="navigation" aria-label="시작 메뉴">
    <a href="#top" class="on" data-click="시작 메뉴 · 시작하기">시작하기</a>
    <a href="#projects-sec" data-click="시작 메뉴 · 프로젝트">프로젝트</a>
    <a href="#about-sec" data-click="시작 메뉴 · 자기소개">자기소개</a>
  </div>
  <a href="#top" class="cue" tabindex="-1" aria-hidden="true"><span class="cue-k">PRESS ENTER</span><span class="cue-t">TAP TO START</span></a>
</section>
<header id="top" class="hero">
  <div class="hero-l">
    <div data-rv style="font-size:12px;font-weight:600;letter-spacing:0.1em;text-transform:uppercase;color:#1f6b4e">{esc(profile['role'])} 지원</div>
    <h1 data-rv data-delay="0.15" class="htag">장르의 재미를 파악하고 새로운 플레이 경험 구성을 추구하려는 기획자 <strong>{n}</strong>입니다</h1>
    <div data-rv data-delay="0.3" style="display:flex;flex-wrap:wrap;gap:12px;margin-top:8px">
      <a href="{mailto}" class="pill pill-mint"><span class="ico" style="background:{SV('mail', '#181d26')}"></span>{esc(profile['email'])}</a>
      <div class="pill pill-line"><span class="ico" style="background:{SV('phone', '#181d26')}"></span>{esc(profile['phone'])}</div>
      <a href="{DRIVE}" target="_blank" rel="noopener" class="pill pill-line pill-hover"><img src="{img_uri('assets/logo-gdrive.png', 64)}" alt="" style="display:block;width:16px;height:16px;object-fit:contain">{esc(profile['portfolio'])}</a>
    </div>
    <dl data-rv data-delay="0.4" class="hinfo">{''.join(f'<div class="hrow"{" style=\"grid-column:1/-1\"" if k == "경력" else ""}><dt>{esc(k)}</dt><dd>' + ''.join(f'<span>{esc(t)}</span>' for t in lines) + '</dd></div>' for k, lines in info)}</dl>
  </div>
  <div data-rv data-delay="0.2" class="photo"><img src="{img_uri('assets/photo.jpg', 1000, 'JPEG')}" alt="{n} 증명사진"></div>
</header>
<section id="experience" class="sec">
  <div class="wrap sec-in">
    <h2 data-rv class="h2">경험 한눈에 보기</h2>
    <div class="exp">''')
def tiles(ids):
    out = ''
    for i in ids:
        c = C[i]
        if 'icon' in c:
            ic = f'<span class="tile-svg" style="background:{SV(c["icon"], ACC)}"></span>'
        else:
            ic = f'<img src="{img_uri(c["img"], 120)}" alt="">'
        out += f'<div class="tile"><span class="tile-ico" aria-hidden="true">{ic}</span><span class="tile-name">{esc(c["label"])}</span></div>'
    return out
w(f'<div data-rv class="grp"><h3 class="grp-t">{esc(plan_group[0])}</h3><div class="desk">{tiles(plan_group[1])}</div></div>')
w('<div data-rv class="grp"><h3 class="grp-t">숙련 기술</h3><div class="skills">')
for gname, ids in skill_groups:
    w(f'<div class="sub"><h4 class="sub-t">{esc(gname)}</h4><div class="desk">{tiles(ids)}</div></div>')
w('</div></div>')
w('''</div>
  </div>
</section>''')
w(f'''<section id="play" class="sec" data-track="플레이 내역">
  <div class="wrap sec-in">
    <div class="play-a">
    <h2 data-rv class="h2">게임 플레이 내역</h2>
    <div class="gstats">''')
_aria = f'플레이한 게임 {_n}개: ' + ', '.join(f'{nm} {v}개' for nm, _, v in pie)
w(f'<figure data-rv class="pie-card"><figcaption class="pie-t">플레이한 게임</figcaption>'
  f'<div class="pie-num"><span class="gnum">{_n}</span><span class="gunit">개</span></div><div class="pie-body"><div role="img" aria-label="{esc(_aria)}">{stack_bar(_bar, _n)}</div><ul class="pie-leg">')
for nm, color, v in pie:
    pct = int(v / _n * 100 + 0.5) if _n else 0
    inc = ('<span class="leg-incv">' + ''.join(f'<span style="background:{TINT[OTHER_SUB.get(x, OTHER[1])]}">' + (f'<i class="gdot" aria-hidden="true" style="--gc:{OTHER_SUB[x]}"></i>' if x in OTHER_SUB else '') + esc(f'{x} {_cnt(x)}' if _cnt(x) else x) + '</span>' for x in _other_list) + '</span>') if nm == OTHER[0] else ''
    if nm in FOCUS_SUB:   # 강조 장르의 세부 장르
        inc = '<span class="leg-incv">' + ''.join(f'<span style="background:{TINT[color]}">' + esc(f'{x} {_cnt(x)}') + '</span>' for x in FOCUS_SUB[nm] if _cnt(x)) + '</span>'
    w(f'<li{" class=\"other\"" if nm == OTHER[0] else ""}><span class="sw" style="background:{color}"></span><span class="leg-n">{esc(nm)}{inc}</span><span class="leg-v">{v}<small> · {pct}%</small></span></li>')
w('</ul></div><div class="gauges">')
for gg in gauges:
    pct = int(gg['value'] / gg['total'] * 100 + 0.5) if gg['total'] else 0
    sub = f'{gg.get("base", "전체")} {gg["total"]}개 중 {pct}%'
    inc = ''
    aria = f"{gg['label']} {gg['value']}개, {gg.get('base', '전체')} {gg['total']}개 중 {pct}%"
    w(f'''<figure class="gauge"{f' data-gauge="{gg["key"]}"' if gg.get('key') else ''}{f' data-base="{esc(gg["base"])}"' if gg.get('base') else ''} role="img" aria-label="{esc(aria)}" title="{esc(aria)}">
      <figcaption><span class="glab">{esc(gg['label'])}</span><span class="gsub">{sub}</span>{inc}</figcaption>
      {gauge_bar(gg['value'], gg['total'], gg['color'], gg.get('ring'))}
      <div class="gval"><span class="gnum">{gg['value']}</span><span class="gunit"> / {gg['total']}</span></div>
    </figure>''')
w('</div></figure>')
_byname = {g['name']: g for g in games}
_refs = [_byname[n] for n in REFS]
_dirs = [_byname[n] for n in DIRECTION]
_rmeta = lambda g: f'<i class="gdot" aria-hidden="true" style="--gc:{gcol(g["genre"])}"></i>{esc(g["genre"])}' + ('<span class="gtag end">엔딩</span>' if g['ending'] else '') + ('<span class="gplat">' + esc(' · '.join(g['plat'])) + '</span>' if g['plat'] else '')
w(f'<section data-rv class="pie-card refs" aria-label="CYBER KNIGHT 레퍼런스 게임 {len(_PRIO)}개"><div class="refs-h"><h3 class="pie-t">CYBER KNIGHT 레퍼런스</h3><span class="refs-sub">전투 시스템 구상에 참고한 게임 {len(_PRIO)}개</span></div>')
w(f'<div class="refs-g" id="refs-ref"><h4 class="refs-gt"><span class="gbadge ref">레퍼런스</span>직접 참고한 시스템 · {len(_refs)}개<button type="button" class="refs-tg" aria-expanded="false" aria-controls="refs-ref" data-click="플레이 내역 · 레퍼런스 펼치기"><span class="refs-tg-o">내용 보기</span><span class="refs-tg-c">접기</span><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button></h4><ol class="refs-list">')
for i, g in enumerate(_refs, 1):
    w(f'<li><span class="refs-no">{i:02d}</span><div class="refs-b"><span class="refs-n">{esc(g["name"])}</span><span class="gmeta">{_rmeta(g)}</span><p class="refs-p">{esc(g["ref"])}</p></div></li>')
w(f'</ol></div><div class="refs-g" id="refs-dir"><h4 class="refs-gt"><span class="gbadge dir">전투 기획에 영감을 준 게임</span>{esc(DIRECTION_DESC)} · {len(_dirs)}개<button type="button" class="refs-tg" aria-expanded="false" aria-controls="refs-dir" data-click="플레이 내역 · 기획 영감 펼치기"><span class="refs-tg-o">내용 보기</span><span class="refs-tg-c">접기</span><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button></h4><ul class="refs-list refs-dir">')
for g in _dirs:
    _p = f'<p class="refs-p">{esc(DIRECTION[g["name"]])}</p>' if DIRECTION[g['name']] else ''
    w(f'<li><div class="refs-b"><span class="refs-n">{esc(g["name"])}</span><span class="gmeta">{_rmeta(g)}</span>{_p}</div></li>')
w('</ul></div></section>')
w('''</div>
    </div>
    <div class="play-b">
    <div data-rv class="glib">
      <div class="gfilters">
      <div class="gfrow"><span class="gflab">장르</span><div class="gtabs" role="toolbar" aria-label="장르별로 보기">''')
w(f'<button type="button" class="gtab" aria-pressed="true" data-genre="" data-click="플레이 내역 · 장르: 전체">전체<span>{len(games)}</span></button>')
# 장르 버튼은 큰 묶음(강조 장르 + 그 외 장르)으로만 보여 줍니다. 게임마다 적힌 세부 장르는 그대로.
_grps = lambda g: list(dict.fromkeys(_top(x) if _top(x) in FOCUS_GENRES else '__other__' for x in [g['genre']] + g.get('genres2', [])))
for gk, gc in FOCUS + [('__other__', OTHER[1])]:
    _lab = OTHER[0] if gk == '__other__' else gk
    w(f'<button type="button" class="gtab" aria-pressed="false" data-genre="{esc(gk)}" data-click="플레이 내역 · 장르: {esc(_lab)}" style="--gc:{gc};--gt:{TINT[gc]}"><i class="gdot" aria-hidden="true"></i>{esc(_lab)}<span>{sum(gk in _grps(g) for g in games)}</span></button>')
w('</div></div><div class="gfrow"><span class="gflab">플랫폼</span><div class="gtabs" role="toolbar" aria-label="플랫폼별로 보기">')
w(f'<button type="button" class="gtab" aria-pressed="true" data-plat="" data-click="플레이 내역 · 플랫폼: 전체">전체<span>{len(games)}</span></button>')
for pf in dict.fromkeys(PLAT_GROUP[x] for x in PLATFORMS):
    _pc = sum(pf in _pgrps(g) for g in games)
    w(f'<button type="button" class="gtab" aria-pressed="false" data-plat="{esc(pf)}" data-click="플레이 내역 · 플랫폼: {esc(pf)}"{"" if _pc else " disabled"}>{esc(pf)}<span>{_pc}</span></button>')
w('</div></div></div><ul class="glist" id="glist">')
for g in games:
    tags = ((f'<span class="gtag end" title="{esc(g["note"])}">엔딩</span>' if g.get('note') else '<span class="gtag end">엔딩</span>') if g['ending'] else '') + ('<span class="gtag h10">10시간+</span>' if g['h10'] else '')
    _sa = f' data-steam="{",".join(map(str, g["steam"]))}"' if g.get('steam') and not g.get('hide_steam') else ''
    if g.get('m') and not g.get('hide_steam'):   # 엔딩을 다른 기기에서 본 게임은 스팀 시간 숨김   # 스팀 플레이 시간(빌드 시점 값). 페이지가 열리면 스팀에서 받은 최신 값으로 바뀝니다.
        _h = g['m'] / 60
        _ht = '1시간 미만' if _h < 1 else (f'{_h:.1f}'.rstrip('0').rstrip('.') if _h < 10 else str(int(_h + 0.5))) + '시간'
        tags += f'<span class="gtag st">스팀 {_ht}</span>'
    for _pf, _hr in g.get('ext', {}).items():   # 다른 기기 플레이 시간
        tags += f'<span class="gtag ext">{esc(_pf)} {_hr}시간</span>'
    if g.get('noend'):
        tags += '<span class="gtag on" title="온라인 게임이라 엔딩이 없어요">온라인</span>'
    _pl = '<span class="gplat">' + esc(' · '.join(g['plat'])) + '</span>' if g['plat'] else ''
    _cls = 'gitem'
    # 목록에서는 짧게: 레퍼런스 / 기획 영감 (전체 이름은 위 레퍼런스 카드에)
    _badge = ('<span class="gbadge ref" title="CYBER KNIGHT 레퍼런스">레퍼런스</span>' if g.get('ref') else '') + ('<span class="gbadge dir" title="전투 기획에 영감을 준 게임">기획 영감</span>' if g.get('dir') else '')
    if _badge: _badge = f'<span class="gbadges">{_badge}</span>'   # 레퍼런스이면서 영감을 준 게임이면 두 표시를 나란히
    w(f'<li class="{_cls}" data-grp="{esc("|".join(_grps(g)))}" data-genre="{esc("|".join([g["genre"]] + g.get("genres2", [])))}" data-plat="{esc("|".join(_pgrps(g)))}" data-h10="{1 if g["h10"] else 0}"{' data-end="1"' if g['ending'] else ''}{_sa}>{_badge}<span class="gname">{esc(g["name"])}</span><span class="gmeta"><i class="gdot" aria-hidden="true" style="--gc:{gcol(g["genre"])}"></i>{esc(" · ".join([g["genre"]] + g.get("genres2", [])))}{tags}{_pl}</span></li>')
w('''</ul>
      <p class="gempty" id="gempty" hidden>이 조건에 맞는 게임이 없어요.</p>
      <button type="button" class="gmore" id="gmore" hidden data-click="플레이 내역 · 더 보기">더 보기</button>
    </div>
    </div>
  </div>
</section>'''.replace('__SKIP__', ','.join(map(str, STEAM_SKIP))))
w('''<section id="projects-sec" style="border-top:1px solid #dddddd">
  <div class="wrap">
    <div data-rv class="big-intro">
      <h2 class="big">프로젝트 경험</h2>
      <ol class="pidx">''' + ''.join(f'''<li><a href="#pr{p['no']}" class="pidx-a" data-click="프로젝트 전체 목록 · {esc(p['game'])}"><span class="pidx-no">{p['no']}</span><span class="pidx-g">{esc(p['game'])}</span><span class="pidx-t">{esc(p['team'])}</span><span class="pidx-p">{esc(p['period'])} · {esc(p['days'])}</span><span class="pidx-go" aria-hidden="true">→</span></a></li>''' for p in projects) + '''</ol>
    </div>''')
def drows(p):
    rows = ([('게임 소개', p['intro'])] if p.get('intro') else []) + [('작업 기간', [f"{p['period']} · {p['days']}"])] + ([('기획 의도', p['intent'])] if p.get('intent') else []) + [('작업 내용', p.get('work') or [p['detail']])]
    out = ''
    for i, (k, lines) in enumerate(rows):
        last = ' style="border-bottom:1px solid #dddddd"' if i == len(rows) - 1 else ''
        out += f'<div class="drow"{last}><span class="drow-k">{esc(k)}</span><div class="drow-v">' + ''.join(f'<div>{esc(t)}</div>' for t in lines) + '</div></div>'
    return out
def pvbtn(p):
    if not p.get('demo'): return ''
    return f'<button type="button" class="pvbtn" data-video="{p["demo"]}" data-title="{esc(p["game"])}" data-click="프로젝트 영상 · {esc(p["game"])}"><span class="pvico" aria-hidden="true"></span>프로젝트 영상</button>'
def pshots(p):
    # 프로젝트 영상에서 캡처한 장면 (shots=[(파일, 설명)]). 누르면 원본 크기로 새 탭에서 열립니다.
    if not p.get('shots'): return ''
    return '<ul class="pshots">' + ''.join(f'<li><a href="{f}" target="_blank" rel="noopener" data-click="프로젝트 스크린샷 · {esc(p["game"])} · {esc(t)}"><img src="{f}" width="960" height="480" alt="{esc(p["game"])} {esc(t)}"><span>{esc(t)}</span></a></li>' for f, t in p['shots']) + '</ul>'
for p in projects:
    bg = (f'''<div class="proj-bg" aria-hidden="true"><video class="proj-vid" muted loop playsinline preload="none"><source src="{p['bg']}" type="video/mp4"></video><div class="proj-fade"></div></div>
      ''' if p.get('bg') else '')
    w(f'''<article data-rv id="pr{p['no']}" class="proj{' has-bg' if p.get('bg') else ''}">
      {bg}<div class="pcard"><div class="phead">
        <div class="eyebrow pno">{p['no']}</div>
        <div class="pht">
          <div class="eyebrow pteam">{esc(p['team'])}</div>
          <h3 class="ptitle">{esc(p['game'])}</h3>
        </div>
      </div>
      <div class="pdet{" with-shots" if p.get("shots") else ""}{" with-figs" if p.get("figs") else ""}">{pshots(p)}{drows(p)}{pvbtn(p)}</div></div>
    </article>''')
w('''</div>
</section>''')
w('''<section id="about-sec" style="border-top:1px solid #dddddd">
  <div class="wrap">
    <div data-rv class="big-intro"><h2 class="big">자기소개</h2>
      <ol class="pidx pidx-cover">''' + ''.join(f'''<li><a href="#ab{L['no']}" class="pidx-a pidx-ab" data-click="자기소개 전체 목록 · {esc(L['title'])}"><span class="pidx-no">{L['no']}</span><span class="pidx-g">{esc(L['title'])}</span><span class="pidx-h">{esc(L['headline'])}</span><span class="pidx-go" aria-hidden="true">→</span>''' + (('<ol class="aflow aflow-cover" aria-label="' + esc(L['title']) + ' 3줄 요약">' + ''.join(f'<li><div class="af-head"><span class="af-no">{i+1:02d}</span>{esc(k)}</div><p class="af-text">{esc(v)}</p></li>' for i, (k, v) in enumerate(L['flow'])) + '</ol>') if L.get('flow') else '') + '</a></li>' for L in letter) + '''</ol>
    </div>''')
def guide(L):
    # 제목 아래 3줄 요약 (화면 전용. PDF에는 자기소개 표지에 같은 내용이 있음)
    if not L.get('flow'): return ''
    ico = '<svg viewBox="0 0 56 56" fill="none" aria-hidden="true"><defs><linearGradient id="gi%s" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#6c63ff"/><stop offset=".55" stop-color="#2db6e6"/><stop offset="1" stop-color="#b9e33a"/></linearGradient></defs><g stroke="url(#gi%s)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M10 8l25 25M8 8h7M8 8v7M46 8L21 33M48 8h-7M48 8v7M29 39l10-10M17 29l10 10M37 35l9 9M19 35l-9 9"/><circle cx="47" cy="47" r="3"/><circle cx="9" cy="47" r="3"/></g></svg>' % (L['no'], L['no'])
    return '<ul class="guide fx-only">' + ''.join(f'<li><b>{esc(k)}</b>{esc(v)}</li>' for k, v in L['flow']).replace('<li>', '<li>' + ico, 1) + '</ul>'
for L in letter:
    w(f'''<article data-rv id="ab{L['no']}" class="proj{' ab-long' if L.get('secs') else ''}">
      {f'<div class="side fx-only"><span>자기소개</span><b>{esc(L["title"])}</b></div>' if L.get('secs') else ''}<div class="phead">
        <div class="eyebrow pno">{L['no']}</div>
        <div class="pht">
          <div class="eyebrow pteam">{esc(L['title'])}</div>
          <h3 class="ptitle atitle">{esc(L['headline'])}</h3>
        </div>
      </div>
      {guide(L)}<div class="pdet adet">''' + (('<div class="asecs" tabindex="0" role="region" aria-label="' + esc(L['title']) + ' 본문">' + ''.join(f'<section class="asec"><h4><span>{i+1:02d}</span>{esc(t)}</h4>' + ''.join(f'<p>{esc(L["paras"][k])}</p>' for k in ks) + '</section>' for i, (t, ks) in enumerate(L['secs'])) + '</div>') if L.get('secs') else ('<div class="abody">' + ''.join(f'<p>{esc(t)}</p>' for t in L['paras']) + '</div>')) + '''</div>
    </article>''')
w(f'''</div>
</section>
<div id="vdlg" hidden>
  <div class="dlg-bg" data-vclose></div>
  <div role="dialog" aria-modal="true" aria-labelledby="vdlg-t" class="vdlg">
    <div class="vdlg-h">
      <span id="vdlg-t" class="eyebrow" style="text-transform:uppercase;color:#1f6b4e">프로젝트 영상</span>
      <button type="button" data-vclose class="btn-close">닫기</button>
    </div>
    <video id="vdlg-v" controls playsinline preload="none"></video>
  </div>
</div>
<div id="dlg" hidden>
  <div class="dlg-bg" data-close></div>
  <div role="dialog" aria-modal="true" aria-labelledby="dlg-t" class="dlg">
    <div style="display:flex;justify-content:space-between;align-items:center">
      <span id="dlg-t" class="eyebrow" style="text-transform:uppercase;color:#1f6b4e">전화 번호</span>
      <button type="button" data-close class="btn-close">닫기</button>
    </div>
    <div style="font-size:24px;font-weight:600;color:#181d26">{n}</div>
    <a href="tel:{profile['phone']}" class="tel">{profile['phone']}</a>
  </div>
</div>
<footer class="foot">
  <div class="wrap foot-in">
    <span>© 2026 {n}</span>
    <div style="display:flex;flex-wrap:wrap;gap:12px 32px">
      <button type="button" id="open-phone" class="foot-btn">전화 번호</button>
      <a href="{DRIVE}" target="_blank" rel="noopener" class="foot-a">포트폴리오</a>
    </div>
  </div>
</footer>''')
body = '\n'.join(P)

# fonts: subset to the characters on the page
text = re.sub(r'<[^>]+>', ' ', body)
chars = set(html.unescape(text)) | set(chr(c) for c in range(0x20, 0x7f)) | set('→←·–©')
font_css = []
for wname, wt in [('Light', 300), ('Regular', 400), ('Medium', 500), ('SemiBold', 600)]:
    f = TTFont(f"{SRC}/fonts/Pretendard-{wname}.otf")
    opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = ['*']
    s = subset.Subsetter(opts); s.populate(text=''.join(chars)); s.subset(f)
    buf = io.BytesIO(); f.flavor = 'woff2'; f.save(buf)
    font_css.append(f"@font-face{{font-family:'Pretendard';src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff2');font-weight:{wt};font-display:swap}}")

CSS = '\n'.join(font_css) + '''
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-snap-type:y mandatory;scroll-padding-top:72px}
body{margin:0;background:#ffffff;font-family:'Pretendard',-apple-system,BlinkMacSystemFont,system-ui,sans-serif;color:#333840;word-break:keep-all}
h1,h2,h3,p{margin:0}
a{color:#1b61c9;text-decoration:none}
a:hover,a:active{color:#1a3866}
:focus-visible{outline:2px solid #458fff;outline-offset:2px}
@keyframes dlgFade{from{opacity:0}to{opacity:1}}
@keyframes dlgRise{from{opacity:0;transform:translate(-50%,-44%)}to{opacity:1;transform:translate(-50%,-50%)}}
.wrap{max-width:1440px;margin:0 auto;padding:0 64px}
.nav{position:sticky;top:0;z-index:10;background:#ffffff}
.nav-in{min-height:72px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 24px}
.nav-actions{display:flex;align-items:center;gap:8px;flex-shrink:0;margin-left:auto}
.nav-l{display:flex;flex-wrap:wrap;align-items:center;gap:12px 56px}
.brand{font-size:17px;font-weight:600;color:#181d26;letter-spacing:-0.02em}
.nav-links{display:flex;flex-wrap:nowrap;white-space:nowrap;gap:8px 32px;font-size:13px;font-weight:500;letter-spacing:0.08em}
.nl{display:inline-grid;justify-items:center;color:#41454d;padding:6px 12px;margin:-6px -12px;border-radius:8px;transition:background-color .2s,color .2s}
.nl::after{content:attr(data-t);font-weight:700;height:0;visibility:hidden;overflow:hidden}
.nl:hover{color:#181d26;background:#f1f3f5}
.nl.is-cur{color:#1f6b4e;font-weight:700;background:#e1f1e8}
.nl.is-cur:hover{color:#1f6b4e;background:#d3eadd}
.btn-mint{display:flex;align-items:center;height:40px;padding:0 20px;background:#d6efe3;color:#181d26;border-radius:8px;font-size:13px;font-weight:600;letter-spacing:0.04em}
.btn-mint:hover{background:#c4e6d6;color:#181d26}
.hero{min-height:calc(100vh - 72px);max-width:1440px;margin:0 auto;padding:clamp(24px,7vh,96px) 64px calc(46px + clamp(16px,5vh,72px));display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:24px;align-items:end;scroll-snap-align:start}
.htag{margin:0;font-size:clamp(32px,3.6vw,56px);font-weight:500;line-height:1.22;letter-spacing:-0.03em;color:#181d26;word-break:keep-all;text-wrap:balance}.htag strong{font-weight:700;color:#1f6b4e}
.hero-l{grid-column:span 8;display:flex;flex-direction:column;gap:24px;min-width:0;margin-bottom:clamp(20px,6vh,72px)}
.pill{display:flex;align-items:center;gap:8px;height:44px;padding:0 20px;color:#181d26;border-radius:8px;font-size:14px;font-weight:500}
.pill-mint{background:#d6efe3}
.pill-mint:hover{color:#181d26}
.pill-line{background:#ffffff;border:1px solid #dddddd}
.pill-hover:hover{border-color:#9297a0;color:#181d26}
.ico{display:block;width:15px;height:15px}
.photo{grid-column:span 4;aspect-ratio:4/5;max-height:calc(100vh - 72px - clamp(24px,7vh,96px) - 46px - clamp(16px,5vh,72px));background:#f8fafc;border-radius:8px;overflow:hidden}
.photo img{display:block;width:100%;height:100%;object-fit:cover;object-position:center top}
@media (min-width:721px){.hero{align-content:end}.photo{position:relative;aspect-ratio:auto;max-height:none;align-self:stretch;margin-bottom:clamp(20px,6vh,72px)}.photo img{position:absolute;inset:0}}
.hinfo{margin:8px 0 0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:40px;max-width:680px}
.hrow{display:grid;grid-template-columns:72px minmax(0,1fr);gap:12px;padding:12px 0;border-top:1px solid #dddddd;font-size:15px;line-height:1.5}
.hrow dt{font-size:13px;color:#41454d;padding-top:1px}
.hrow dd{margin:0;display:flex;flex-direction:column;gap:2px;color:#181d26}
@media (max-width:720px){.htag{font-size:28px}.hinfo{grid-template-columns:minmax(0,1fr)}.hero{grid-template-columns:minmax(0,1fr);align-items:start}.hero-l{grid-column:1 / -1;margin-bottom:0}.photo{grid-column:1 / -1;width:min(100%,260px);max-height:none}}
.sec{border-top:1px solid #dddddd;min-height:calc(100vh - 72px);scroll-snap-align:start}
.sec-in{padding-top:128px;padding-bottom:128px;display:flex;flex-direction:column;gap:64px}
#experience .sec-in{min-height:calc(100vh - 73px);justify-content:center;padding-top:clamp(28px,6vh,88px);padding-bottom:calc(48px + clamp(20px,5vh,72px));gap:clamp(24px,4.5vh,56px)}
#experience .exp{gap:clamp(24px,4.5vh,56px)}
#experience .grp{gap:clamp(12px,2.4vh,28px)}
#experience .skills{row-gap:clamp(16px,3vh,40px)}
@media (max-height:900px) and (min-width:721px){#experience .tile-ico{width:52px;height:52px;border-radius:12px}#experience .tile-ico img{width:32px;height:32px}#experience .tile-svg{width:26px;height:26px}#experience .tile{gap:6px;padding:6px 4px}#experience .h2{font-size:34px}}
@media (max-height:800px) and (min-width:721px){#experience .tile-ico{width:40px;height:40px;border-radius:10px}#experience .tile-ico img{width:26px;height:26px}#experience .tile-svg{width:20px;height:20px}#experience .tile{gap:4px;padding:4px}#experience .tile-name{font-size:12px}#experience .grp-t{font-size:19px}#experience .sub{gap:8px}#experience .sub-t{padding-bottom:5px;font-size:12px}#experience .h2{font-size:30px}#experience .desk{row-gap:6px}}
.h2{font-size:40px;font-weight:500;line-height:1.2;letter-spacing:-0.02em;color:#181d26}
.card{background:#d6efe3;border-radius:8px;padding:32px;display:flex;flex-direction:column;gap:24px}
.exp{display:flex;flex-direction:column;gap:64px}
.grp{display:flex;flex-direction:column;gap:28px}
.grp-t{margin:0;font-size:24px;font-weight:600;letter-spacing:-0.02em;color:#181d26}
.skills{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:40px 48px;align-items:start}
@media (max-width:860px){.skills{grid-template-columns:minmax(0,1fr)}}
.sub{display:flex;flex-direction:column;gap:16px}
.sub-t{margin:0;padding-bottom:10px;border-bottom:1px solid #c9cdd3;font-size:13px;font-weight:600;letter-spacing:0.08em;color:#1f6b4e}
.desk{display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:12px 8px}
.tile{display:flex;flex-direction:column;align-items:center;gap:10px;padding:10px 4px 8px;border-radius:8px;text-align:center}
.tile-ico{display:flex;align-items:center;justify-content:center;width:64px;height:64px;border-radius:14px;background:#ffffff;box-shadow:0 1px 2px rgba(24,29,38,0.12),0 4px 12px rgba(24,29,38,0.08)}
.tile-svg{display:block;width:32px;height:32px}
.tile-ico img{display:block;width:40px;height:40px;object-fit:contain}
.tile-name{font-size:13px;font-weight:500;line-height:1.35;color:#181d26}
.row{display:grid;grid-template-columns:96px minmax(0,1fr);gap:12px;font-size:16px;line-height:1.55;padding:18px 0;border-bottom:1px solid #dddddd}
.row-k{font-size:14px;color:#41454d;padding-top:2px}
.big-intro{display:flex;flex-direction:column;gap:20px;min-height:calc(100vh - 72px);justify-content:center;scroll-snap-align:start}
.big{font-size:clamp(56px,9vw,128px);font-weight:500;line-height:1;letter-spacing:-0.04em;color:#181d26}
.btn-ghost{align-self:flex-start;display:inline-flex;align-items:center;height:56px;padding:0 32px;background:#f8fafc;border:1px solid #dddddd;border-radius:8px;color:#181d26;font-size:12px;font-weight:600;letter-spacing:0.1em;text-transform:uppercase}
.btn-ghost:hover{border-color:#1f6b4e;color:#1f6b4e}
.pidx{list-style:none;margin:12px 0 0;padding:0;max-width:1040px;border-top:1px solid #181d26}
.pidx-a{display:grid;grid-template-columns:40px minmax(0,1.5fr) minmax(0,1fr) minmax(0,1.3fr) 24px;align-items:baseline;gap:16px;padding:clamp(12px,2vh,20px) 8px;border-bottom:1px solid #dddddd;color:#181d26;transition:background-color .2s}
.pidx-a:hover{color:#181d26;background:#f3f7f5}
.pidx-no{font-size:12px;font-weight:600;letter-spacing:0.1em;color:#41454d;font-variant-numeric:tabular-nums}
.pidx-g{font-size:clamp(18px,2.4vh,24px);font-weight:500;letter-spacing:-0.02em}
.pidx-t{font-size:12px;font-weight:600;letter-spacing:0.08em;text-transform:uppercase;color:#41454d}
.pidx-p{font-size:14px;color:#41454d;font-variant-numeric:tabular-nums}
.pidx-go{color:#1f6b4e;font-weight:600;opacity:0;transform:translateX(-4px);transition:opacity .2s,transform .2s}
.pidx-a:hover .pidx-go{opacity:1;transform:none}
.pidx-ab{grid-template-columns:40px minmax(0,0.8fr) minmax(0,2.7fr) 24px}
.pidx-h{font-size:14px;line-height:1.5;color:#41454d;text-wrap:pretty}
.atitle{font-size:clamp(22px,3.4vh,36px);line-height:1.3;text-wrap:balance;max-width:1120px}
.adet{max-width:1120px}
.abody{border-top:1px solid #dddddd;border-bottom:1px solid #dddddd;padding:clamp(10px,1.8vh,20px) 0;display:flex;flex-direction:column;gap:clamp(6px,1.1vh,12px);font-size:clamp(13px,1.6vh,16px);line-height:1.65;color:#333840;text-wrap:pretty;word-break:keep-all}
.abody p{margin:0}
.asecs{border-top:1px solid #dddddd;border-bottom:1px solid #dddddd;padding:clamp(12px,2vh,24px) 0;column-count:2;column-gap:48px;font-size:clamp(13px,1.6vh,16px);line-height:1.65;color:#333840;text-wrap:pretty;word-break:keep-all}
.asec{display:flex;flex-direction:column;gap:clamp(4px,0.8vh,8px);min-width:0;break-inside:avoid;margin-bottom:clamp(12px,2.2vh,26px)}
.asec:last-child{margin-bottom:0}
.asec h4{margin:0 0 2px;display:flex;align-items:baseline;gap:10px;font-size:clamp(14px,1.75vh,17px);font-weight:700;letter-spacing:-0.01em;color:#181d26}
.asec h4 span{font-size:12px;font-weight:600;letter-spacing:0.08em;color:#1f6b4e;font-variant-numeric:tabular-nums}
.asec p{margin:0}
.ab-long .pdet{max-width:none}
.proj.ab-long{gap:clamp(10px,1.8vh,22px);padding-top:clamp(6px,1.4vh,20px)}.ab-long .aflow{margin-bottom:clamp(8px,1.4vh,16px)}.ab-long .aflow li{padding:clamp(6px,1.1vh,12px) clamp(12px,1.2vw,18px)}
.aflow{list-style:none;margin:0 0 clamp(10px,1.8vh,20px);padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:40px}.aflow li{position:relative;display:flex;flex-direction:column;gap:clamp(3px,0.6vh,6px);padding:clamp(8px,1.4vh,14px) clamp(12px,1.2vw,18px);border-radius:12px;background:#f4f8f6;border:1px solid #d7e7de}.aflow li:last-child{background:#e1f1e8;border-color:#b9dcc8}.aflow li:not(:last-child)::after{content:'→';position:absolute;right:-31px;top:50%;transform:translateY(-50%);font-size:20px;font-weight:700;color:#1f6b4e;line-height:1}.af-head{display:flex;align-items:center;gap:8px;font-size:clamp(12px,1.4vh,14px);font-weight:700;color:#1f6b4e;letter-spacing:-0.01em}.af-no{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:50%;background:#1f6b4e;color:#ffffff;font-size:10.5px;font-weight:700}.af-text{margin:0;font-size:clamp(12.5px,1.5vh,15px);line-height:1.45;font-weight:500;color:#181d26;word-break:keep-all;text-wrap:pretty}
.pidx-cover{max-width:none}.pidx-cover .pidx-a{padding-bottom:clamp(14px,2.4vh,24px)}.pidx-cover .pidx-ab{grid-template-columns:40px minmax(0,1fr) 24px;row-gap:clamp(2px,0.6vh,6px)}.pidx-cover .pidx-h{grid-column:2;grid-row:2;font-size:clamp(14px,1.8vh,17px);line-height:1.45;color:#181d26}.pidx-cover .pidx-go{grid-column:3;grid-row:1}.aflow-cover{grid-column:2 / 4;grid-row:3;margin:clamp(6px,1vh,10px) 0 0}.aflow-cover .af-text{font-size:clamp(13px,1.6vh,15px)}
@media (max-width:720px){.aflow-cover{grid-column:1 / -1}.aflow{grid-template-columns:1fr;gap:24px}.aflow li:not(:last-child)::after{content:'↓';right:auto;left:50%;top:auto;bottom:-21px;transform:translateX(-50%);font-size:16px}}
@media (min-width:1200px){.ab-long .asecs{column-count:3;column-gap:40px;font-size:clamp(12.5px,1.5vh,15px);line-height:1.56}.ab-long .asec{display:block;break-inside:avoid}.ab-long .asec h4{break-after:avoid;margin-bottom:clamp(4px,0.8vh,8px)}.ab-long .asec p{orphans:3;widows:3}.ab-long .asec p+p{margin-top:clamp(4px,0.8vh,8px)}}
@media (min-width:1200px) and (max-height:820px){.ab-long .asecs{font-size:12px;line-height:1.5;padding:8px 0}.proj.ab-long{padding-bottom:50px}.ab-long .af-text{font-size:12.5px}}
@media (min-width:1200px) and (max-height:760px){.ab-long .aflow li{flex-direction:row;align-items:baseline;gap:10px}.ab-long .af-head{flex-shrink:0}.ab-long .asec h4{margin-bottom:2px}.proj.ab-long{padding-bottom:42px}}
@media (max-width:720px){.asecs{column-count:1;font-size:14px;line-height:1.6}}
@media (max-width:720px){.pidx-ab{grid-template-columns:28px minmax(0,1fr) 16px}.pidx-ab .pidx-h{grid-column:2;font-size:13px}.abody{font-size:14px;line-height:1.6}}
@media (max-width:720px){.pidx-a{grid-template-columns:28px minmax(0,1fr) 16px;row-gap:2px;padding:10px 4px}.pidx-g{font-size:18px}.pidx-p{font-size:13px}.pidx-t,.pidx-p{grid-column:2}.pidx-go{grid-column:3;grid-row:1;opacity:1;transform:none}}
.proj{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 32px;align-content:center;min-height:calc(100vh - 72px);scroll-snap-align:start;color:#181d26}
.proj:hover{color:#181d26}
#projects-sec{overflow-x:clip}
.proj.has-bg{position:relative;isolation:isolate}
.proj-bg{position:absolute;top:0;bottom:0;left:calc(50% - 50vw);width:100vw;z-index:-1;overflow:hidden;background:#141a16}
.proj-vid{display:block;width:100%;height:100%;object-fit:cover}
.proj-fade{position:absolute;inset:0;z-index:2;background:#ffffff;opacity:1}
.proj.has-bg.is-on .proj-fade{opacity:0;transition:opacity 1.4s ease}
.proj-bg::after{content:'';position:absolute;inset:0;z-index:1;background:rgba(10,14,12,.86)}
.proj.has-bg.is-on *{transition:color 1.4s ease,border-color 1.4s ease}
.proj.has-bg.is-on .eyebrow,.proj.has-bg.is-on .drow-k{color:rgba(255,255,255,.72)!important}
.proj.has-bg.is-on .ptitle,.proj.has-bg.is-on .drow-v{color:#ffffff!important}
.proj.has-bg.is-on .drow{border-color:transparent!important}
.proj{flex-direction:column;flex-wrap:nowrap;align-items:stretch;justify-content:center;gap:clamp(14px,3vh,36px);padding:clamp(16px,3vh,40px) 0 calc(46px + clamp(12px,3vh,32px))}
.phead{display:flex;align-items:baseline;gap:32px;min-width:0}
.pcard{display:flex;flex-direction:column;gap:inherit;min-width:0}
.proj.has-bg .pcard{position:relative;align-self:flex-start;max-width:1064px;margin:0 -32px;padding:clamp(18px,3vh,32px) 32px}
@media (max-width:720px){.proj.has-bg .pcard{margin:0 -16px;padding:16px}}
.pno{color:#41454d;min-width:32px}
.pht{display:flex;flex-direction:column;gap:8px}
.pteam{text-transform:uppercase;color:#41454d}
.ptitle{margin:0;font-size:clamp(30px,4.6vh,48px);font-weight:500;line-height:1.15;letter-spacing:-0.03em;color:#181d26}
.pdet{max-width:900px;margin-left:64px;display:flex;flex-direction:column}
.pdet .drow{font-size:clamp(13px,1.65vh,15px);line-height:1.55;padding:clamp(7px,1.3vh,14px) 0;grid-template-columns:88px minmax(0,1fr)}
.pdet .drow-k{font-size:13px;padding-top:2px}
.drow-v{display:flex;flex-direction:column;gap:6px;color:#181d26;text-wrap:pretty}
@media (max-width:720px){.pdet{margin-left:0}.phead{gap:16px}.pdet .drow{grid-template-columns:minmax(0,1fr);gap:2px;padding:7px 0;font-size:14px}.proj{gap:12px}.pvbtn{margin-top:10px;height:40px}}
.eyebrow{font-size:12px;font-weight:600;letter-spacing:0.1em}
.back{font-size:14px;font-weight:500;color:#41454d}
.back:hover{color:#181d26}
.drow{display:grid;grid-template-columns:96px minmax(0,1fr);gap:12px;font-size:20px;line-height:1.6;padding:24px 0;border-top:1px solid #dddddd}
.drow-k{font-size:14px;color:#41454d;padding-top:4px}
.gstats{display:flex;flex-direction:column;gap:20px}
.play-a,.play-b{display:flex;flex-direction:column;gap:inherit}
@media (min-width:721px){
#play .sec-in{min-height:calc(100vh - 73px);justify-content:center;padding-top:clamp(12px,3vh,48px);padding-bottom:calc(48px + clamp(10px,2.5vh,36px));gap:clamp(10px,2vh,24px)}
#play .h2{font-size:clamp(24px,3.3vh,36px)}
#play .pie-card{padding:12px 20px;gap:8px}
#play .pie-t{font-size:14px}
#play .pie-num .gnum{font-size:26px}
#play .pie-body{gap:6px}
#play .stack{height:10px}
#play .pie-leg li{padding:6px 0;font-size:13px;gap:8px}
#play .sw{width:10px;height:10px;margin-top:4px}
#play .leg-incv{gap:4px;margin-top:4px;font-size:11.5px;line-height:1.35}
#play .leg-incv span{padding:1px 6px}
#play .gauge{padding:6px 0;gap:2px 16px;grid-template-columns:minmax(0,170px) minmax(0,1fr) 64px}
#play .glab{font-size:13px}
#play .gsub{font-size:11px}
#play .gtrack{height:10px}
#play .gauge .gnum{font-size:20px}
#play .glib{gap:10px;margin-top:0}
#play .gfilters{gap:6px}
#play .gtab{height:30px;padding:0 12px;font-size:13px}
#play .gflab{padding-top:7px}
#play .glist{grid-template-columns:repeat(auto-fill,minmax(168px,1fr));column-gap:20px}
#play .gitem{padding:8px 0;gap:4px}
#play .gname{font-size:15px}
#play .gtag{height:18px;padding:0 6px;font-size:10.5px}
#play .gmeta{gap:5px;font-size:11.5px}
#play .gmore{height:32px;padding:0 16px;font-size:13px}
}
@media (min-width:1100px){#play .gauges{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:40px}#play .gauge{border-bottom:0}}
@media (min-width:1200px){#play .glist{grid-template-columns:repeat(6,minmax(0,1fr))}}
@media (min-width:721px) and (max-height:740px){#play .sec-in{gap:8px;padding-top:6px}#play .h2{font-size:22px}#play .pie-leg li{padding:4px 0}#play .gtab{height:28px}#play .pie-card{padding:10px 18px}}
@media (min-width:721px) and (max-height:800px){#play .pie-num{display:none}#play .leg-incv{font-size:11px}#play .gauge{padding:4px 0}#play .gitem{padding:6px 0;gap:3px}#play .gname{font-size:14px}}
.pie-card{margin:0;display:flex;flex-direction:column;gap:18px;border:1px solid #dddddd;border-radius:8px;padding:24px 28px;background:#ffffff}
.pie-t{font-size:16px;font-weight:600;color:#181d26}
.pie-num{display:flex;align-items:baseline;gap:2px}
.pie-num .gnum{font-size:40px}
.pie-body{flex:1;display:flex;flex-direction:column;gap:16px}
.stack{display:flex;flex-direction:row;gap:2px;width:100%;height:12px;border-radius:6px;overflow:hidden;background:#ffffff}
.sseg{display:block;min-width:6px}
.pie-leg{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;column-gap:32px}
.pie-leg li{flex:1 1 220px}
.pie-leg li.other{flex:2 1 320px}
.pie-leg li{display:grid;grid-template-columns:12px minmax(0,1fr) auto;gap:10px;align-items:start;padding:10px 0;border-top:1px solid #eceef1;font-size:14px;color:#181d26}
.sw{width:12px;height:12px;border-radius:3px;margin-top:4px}
.leg-n{display:flex;flex-direction:column;gap:2px;font-weight:500}
.leg-incv{display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;margin-top:6px;font-size:13px;font-weight:400;color:#41454d;line-height:1.4}
.leg-incv span{white-space:nowrap;padding:2px 8px;border-radius:4px;background:#fbf3dc}
.leg-incv .gdot{width:7px;height:7px;margin-right:5px;vertical-align:1px}
.leg-inc{font-size:12px;font-weight:400;color:#5b616b;line-height:1.5}
.nw{white-space:nowrap}
.leg-v{font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap}
.leg-v small{font-size:12px;font-weight:500;color:#5b616b}
.gauges{display:flex;flex-direction:column;border-top:1px solid #eceef1}
.gauge{margin:0;display:grid;grid-template-columns:minmax(0,200px) minmax(0,1fr) 60px;align-items:center;gap:8px 24px;padding:12px 0;border-bottom:1px solid #eceef1}
.gauge:last-child{border-bottom:0}
.gauge figcaption{display:flex;flex-direction:column;gap:1px}
.glab{font-size:14px;font-weight:600;color:#181d26}
.gsub{font-size:12px;color:#41454d}
.gtrack{position:relative;display:block;height:12px;border-radius:6px;background:#e3ebe7;overflow:hidden}
.gfill{position:absolute;top:0;bottom:0;left:0;display:block;border-radius:0 4px 4px 0}
.gval{display:flex;justify-content:flex-end;align-items:baseline;gap:2px}
.gnum{font-size:32px;font-weight:600;letter-spacing:-0.03em;color:#181d26;line-height:1;font-variant-numeric:tabular-nums}
.gunit{font-size:14px;font-weight:500;color:#41454d}
.gauge .gnum{font-size:24px}
.gauge .gunit{font-size:12px}
@media (max-width:720px){.gauge{grid-template-columns:minmax(0,1fr) auto}.gauge .gtrack{grid-column:1 / -1;grid-row:2}}
.glib{display:flex;flex-direction:column;gap:20px;margin-top:8px}
.gfilters{display:flex;flex-direction:column;gap:12px}
.gfrow{display:flex;align-items:flex-start;gap:12px}
.gflab{flex:none;width:44px;padding-top:9px;font-size:12px;font-weight:600;color:#5b616b}
.gtabs{display:flex;flex-wrap:wrap;gap:8px}
.gtab:disabled{opacity:.4;cursor:default}
.gtab:disabled:hover{border-color:#c9cdd3}
.gplat{margin-left:2px;font-size:11px;color:#5b616b}
.gbadges{display:flex;flex-wrap:wrap;gap:4px}
.gbadge{align-self:flex-start;display:inline-flex;align-items:center;height:18px;padding:0 7px;border-radius:4px;font-size:10.5px;font-weight:700;letter-spacing:.02em}
.gbadge.ref{border:1px solid #3fbf92;color:#0b7a58}
.gbadge.dir{border:1px solid #c8553d;color:#a8432e}
.refs{grid-column:1/-1;gap:10px}
.refs-h{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px}
.refs-h .pie-t{margin:0}
.refs-sub{font-size:13px;color:#5b616b}
.refs-list{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr;column-gap:32px}
.refs-list li{display:grid;grid-template-columns:auto minmax(0,1fr);gap:12px;padding:10px 0;border-top:1px solid #eceef1}
.refs-no{font-size:12px;font-weight:700;color:#5b616b;font-variant-numeric:tabular-nums;padding-top:3px}
.refs-b{display:flex;flex-direction:column;gap:5px;min-width:0}
.refs-n{font-size:16px;font-weight:600;color:#181d26}
.refs-p{margin:0;font-size:13px;line-height:1.5;color:#333840}
.refs-g{display:flex;flex-direction:column;gap:6px}
.refs-g+.refs-g{margin-top:6px}
.refs-gt{margin:0;display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;font-size:12.5px;font-weight:500;color:#41454d}
.refs-dir li{grid-template-columns:minmax(0,1fr)}
@media (min-width:721px){.refs-list{grid-template-columns:1fr}.refs-b{display:grid;grid-template-columns:minmax(160px,220px) minmax(0,1fr);grid-template-areas:'n p' 'm p';column-gap:28px;row-gap:5px;align-items:start}.refs-n{grid-area:n}.refs-b .gmeta{grid-area:m}.refs-p{grid-area:p;padding-top:2px}.refs-list:not(.refs-dir) .refs-b{grid-template-columns:minmax(132px,192px) minmax(0,1fr)}}
#play .refs{padding:12px 20px}
.refs-tg{margin-left:auto;display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:6px;border:1px solid #c9cdd3;background:#ffffff;font:inherit;font-size:12.5px;font-weight:600;color:#181d26;cursor:pointer}
.refs-tg:hover{border-color:#181d26}
.refs-tg svg{width:12px;height:12px;transition:transform .2s}
.refs-g.open .refs-tg svg{transform:rotate(180deg)}
.refs-tg-c,.refs-g.open .refs-tg-o{display:none}
.refs-g.open .refs-tg-c{display:inline}
/* 접힌 상태: 게임 이름 3개만 보이고, 4~6번째 게임 이름은 아래에 흐리게 살짝 보여 더 있다는 걸 알림 (게임이 3개 이하면 미리보기 없음) */
#play .refs-g:not(.open) .refs-p{display:none}
#play .refs-g:not(.open) .refs-list li:nth-child(n+7){display:none}
#play .refs-g:not(.open) .refs-list li:nth-child(n+4){max-height:26px;padding-bottom:0;overflow:hidden;-webkit-mask-image:linear-gradient(rgba(0,0,0,.4) 30%,transparent 95%);mask-image:linear-gradient(rgba(0,0,0,.4) 30%,transparent 95%)}
#play .refs-g:not(.open) .refs-list li:nth-child(n+4) .gmeta{display:none}
#play .refs-g:not(.open) .refs-list{cursor:pointer}
#play .refs-g:not(.open) .refs-list{grid-template-columns:repeat(2,minmax(0,1fr))}
#play .refs-g:not(.open) .refs-b{display:flex;flex-direction:column;gap:3px}
@media (min-width:721px){#play .refs-g:not(.open) .refs-list{grid-template-columns:repeat(3,minmax(0,1fr))}}
#play .refs-list li{padding:8px 0}
#play .refs-n{font-size:15px}
.gempty{margin:0;padding:24px 0;font-size:14px;color:#5b616b}
.gempty[hidden]{display:none}
@media (max-width:720px){.gfrow{flex-direction:column;gap:6px}.gflab{padding-top:0}}
.gtab{display:inline-flex;align-items:center;gap:6px;height:36px;padding:0 14px;border-radius:999px;border:1px solid #c9cdd3;background:#ffffff;color:#333840;font:inherit;font-size:14px;font-weight:500;cursor:pointer}
.gtab span{color:#5b616b;font-variant-numeric:tabular-nums}
.gtab:hover{border-color:#181d26}
.gtab[aria-pressed="true"]{background:#181d26;border-color:#181d26;color:#ffffff}
.gtab[aria-pressed="true"] span{color:#d2d5da}
.gdot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--gc,#181d26)}
.gtab[style*="--gc"]:hover{border-color:var(--gc)}
.gtab[style*="--gc"][aria-pressed="true"]{background:var(--gt);border-color:var(--gc);color:#181d26}
.gtab[style*="--gc"][aria-pressed="true"] span{color:#41454d}
.glist{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));column-gap:32px;border-top:1px solid #181d26}
.gitem{display:flex;flex-direction:column;gap:6px;padding:14px 0;border-bottom:1px solid #dddddd}
.gitem[hidden]{display:none}
.gname{font-size:17px;font-weight:500;letter-spacing:-0.01em;color:#181d26}
.gmeta{display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:12px;color:#5b616b}
.gtag{display:inline-flex;align-items:center;height:20px;padding:0 7px;border-radius:4px;font-size:11px;font-weight:600}
.gtag.end{background:#d6efe3;color:#1f4d3a}
.gtag.h10{border:1px solid #c9cdd3;color:#41454d}
.gmore{align-self:flex-start;height:40px;padding:0 20px;border-radius:8px;border:1px solid #c9cdd3;background:#ffffff;font:inherit;font-size:14px;font-weight:600;color:#181d26;cursor:pointer}
.gmore:hover{border-color:#181d26}
.gmore[hidden]{display:none}
.gtag.st,.gtag.ext{background:#eef1f5;color:#333840;font-variant-numeric:tabular-nums}
.gtag.on{border:1px dashed #c9cdd3;color:#5b616b}
.about{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:24px;align-items:center;min-height:calc(100vh - 72px);padding:48px 0;scroll-snap-align:start}
.dlg-bg{position:fixed;inset:0;z-index:40;background:rgba(0,0,0,0.5);animation:dlgFade .35s ease both}
.dlg{animation:dlgRise .45s cubic-bezier(.2,.7,.2,1) both;position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:41;width:min(420px,calc(100vw - 48px));display:flex;flex-direction:column;gap:20px;padding:32px;background:#ffffff;border:1px solid #dddddd;border-radius:8px;box-shadow:0 16px 48px rgba(24,29,38,0.24)}
.btn-close{height:36px;padding:0 16px;background:#f8fafc;border:1px solid #dddddd;border-radius:8px;font:inherit;font-size:13px;font-weight:600;color:#181d26;cursor:pointer}
.btn-close:hover{border-color:#1f6b4e;color:#1f6b4e}
.vdlg{animation:dlgRise .45s cubic-bezier(.2,.7,.2,1) both;position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:41;width:min(1120px,calc(100vw - 32px));display:flex;flex-direction:column;gap:14px;padding:18px;background:#ffffff;border:1px solid #dddddd;border-radius:10px;box-shadow:0 16px 48px rgba(24,29,38,0.3)}
.vdlg-h{display:flex;justify-content:space-between;align-items:center;gap:16px}
#vdlg-v{display:block;width:100%;max-height:calc(100vh - 140px);background:#000000;border-radius:6px}
.pvbtn{align-self:flex-start;margin-top:clamp(12px,2.2vh,24px);display:inline-flex;align-items:center;gap:10px;height:44px;padding:0 20px;border-radius:8px;border:1px solid #c9cdd3;background:#ffffff;color:#181d26;font:inherit;font-size:14px;font-weight:600;cursor:pointer;transition:background-color .2s,border-color .2s,color .2s}
.pvbtn:hover{border-color:#1f6b4e;color:#1f6b4e}
.pshots{list-style:none;margin:0 0 clamp(6px,1.2vh,14px);padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.pshots a{display:block;color:#5b616b;text-decoration:none}
.pshots img{display:block;width:100%;height:auto;aspect-ratio:2/1;object-fit:cover;border-radius:8px}
.pshots span{display:block;margin-top:5px;font-size:12.5px;line-height:1.4}
.proj.has-bg.is-on .pshots a{color:rgba(255,255,255,.72)}
@media screen and (min-width:1200px){
.proj.has-bg .pcard:has(.with-shots){max-width:none;align-self:stretch}
.proj:not(.has-bg) .pcard:has(.with-shots){position:relative}
.pdet.with-shots{--sw:min(calc(170px + 6.5vh),230px);max-width:none;padding-right:calc(var(--sw) + 36px)}
.pdet.with-shots .drow{font-size:clamp(12px,1.45vh,13.5px);padding:clamp(5px,1vh,10px) 0;grid-template-columns:76px minmax(0,1fr)}
.pdet.with-shots .drow-k{font-size:12px}
.with-shots .pvbtn{height:38px;padding:0 16px;font-size:13px}
.with-shots .pshots li,.with-shots .pshots a{display:flex;flex-direction:column;min-height:0;flex:1}
.with-shots .pshots img{flex:1;min-height:0;height:0;aspect-ratio:auto}
.with-shots .pshots{position:absolute;top:clamp(18px,3vh,32px);bottom:clamp(18px,3vh,32px);right:32px;grid-template-rows:repeat(3,minmax(0,1fr));width:var(--sw);margin:0;grid-template-columns:minmax(0,1fr);gap:clamp(6px,1.2vh,12px)}
.proj:not(.has-bg) .with-shots .pshots{top:0;bottom:0;right:0}
.pdet.with-figs{--sw:min(calc(180px + 12vh),300px)}
.with-figs .pshots span{display:none}
}
@media (max-width:720px){.pshots{gap:8px;grid-template-columns:repeat(2,minmax(0,1fr))}.pshots li:first-child{grid-column:1/-1}.pshots img{border-radius:6px}.pshots span{font-size:11px}}
.pvico{width:0;height:0;border-left:9px solid currentColor;border-top:6px solid transparent;border-bottom:6px solid transparent}
.proj.has-bg.is-on .pvbtn{background:rgba(255,255,255,.12);border-color:rgba(255,255,255,.55);color:#ffffff}
.proj.has-bg.is-on .pvbtn:hover{background:#ffffff;border-color:#ffffff;color:#181d26}
.tel{font-size:32px;font-weight:500;letter-spacing:-0.02em;color:#181d26}
.tel:hover{color:#1f6b4e}
.foot{position:fixed;left:0;right:0;bottom:0;z-index:10;background:#ffffff;border-top:1px solid #dddddd}
.foot-in{padding-top:14px;padding-bottom:14px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px 24px;font-size:12px;font-weight:500;letter-spacing:0.1em;text-transform:uppercase;color:#41454d}
.foot-btn{background:none;border:0;padding:0;cursor:pointer;font:inherit;letter-spacing:inherit;text-transform:inherit;color:#41454d}
.foot-btn:hover,.foot-a:hover{color:#181d26}
.foot-a{color:#41454d}
'''

JS = r'''
(function(){
  [].forEach.call(document.querySelectorAll('.refs-tg'), function(b){
    var c = document.getElementById(b.getAttribute('aria-controls'));
    b.addEventListener('click', function(){ var o = c.classList.toggle('open'); b.setAttribute('aria-expanded', o ? 'true' : 'false'); });
    c.querySelector('.refs-list').addEventListener('click', function(){ if (!c.classList.contains('open')) b.click(); });   // 흐린 미리보기를 눌러도 펼침
  });
})();
(function(){
  var list = document.getElementById('glist'); if (!list) return;
  var items = [].slice.call(list.children), more = document.getElementById('gmore');
  var tabs = [].slice.call(document.querySelectorAll('.gtab[data-genre]'));
  var ptabs = [].slice.call(document.querySelectorAll('.gtab[data-plat]'));
  var empty = document.getElementById('gempty');
  var LIMIT = 12, genre = '', plat = '', all = false;
  function render(){
    var match = 0;
    items.forEach(function(li){
      var ok = (!genre || ('|' + li.getAttribute('data-grp') + '|').indexOf('|' + genre + '|') >= 0) && (!plat || ('|' + li.getAttribute('data-plat') + '|').indexOf('|' + plat + '|') >= 0);
      if (ok) match++; li.hidden = !(ok && (all || match <= LIMIT));
    });
    empty.hidden = match > 0;
    var rest = match - LIMIT;
    more.hidden = all || rest <= 0;
    if (!more.hidden) more.textContent = '더 보기 (+' + rest + ')';
  }
  tabs.forEach(function(t){ t.addEventListener('click', function(){ genre = t.getAttribute('data-genre'); all = false; tabs.forEach(function(x){ x.setAttribute('aria-pressed', x === t ? 'true' : 'false'); }); render(); }); });
  ptabs.forEach(function(t){ t.addEventListener('click', function(){ plat = t.getAttribute('data-plat'); all = false; ptabs.forEach(function(x){ x.setAttribute('aria-pressed', x === t ? 'true' : 'false'); }); render(); }); });
  more.addEventListener('click', function(){ all = true; render(); });
  render();

  /* 스팀 연동 — config.js 의 PF_LOG_URL(Apps Script)이 있을 때만 동작합니다. */
  var U = window.PF_LOG_URL || '';
  if (!/^https:\/\/script\.google\.com\/macros\//.test(U) || !window.fetch) return;
  function hrs(m){ var h = m / 60; return h < 1 ? '1시간 미만' : (h < 10 ? h.toFixed(1).replace(/\.0$/, '') : Math.round(h)) + '시간'; }
  fetch(U + (U.indexOf('?') < 0 ? '?' : '&') + 'steam=1').then(function(r){ return r.json(); }).then(function(d){
    if (!d || !d.ok || !d.games) return;
    var by = {}; d.games.forEach(function(g){ by[g.appid] = g; });
    var used = {}, h10 = 0;
    items.forEach(function(li){
      var ids = (li.getAttribute('data-steam') || '').split(',').filter(Boolean), m = 0;
      ids.forEach(function(id){ if (by[id]) { m += by[id].minutes; used[id] = 1; } });
      var meta = li.querySelector('.gmeta');
      if (m > 0) {
        var t = meta.querySelector('.gtag.st');
        if (!t) { t = document.createElement('span'); t.className = 'gtag st'; meta.insertBefore(t, meta.querySelector('.gplat')); }
        t.textContent = '스팀 ' + hrs(m);
        if (m >= 600 && li.getAttribute('data-h10') !== '1' && li.getAttribute('data-end') !== '1') {
          li.setAttribute('data-h10', '1');
          var h = document.createElement('span'); h.className = 'gtag h10'; h.textContent = '10시간+'; meta.insertBefore(h, t);
        }
      }
      if (li.getAttribute('data-h10') === '1') h10++;
    });
    var gf = document.querySelector('[data-gauge="h10"]');
    if (gf) {
      var tot = items.filter(function(li){ return li.getAttribute('data-end') !== '1'; }).length, base = gf.getAttribute('data-base') || '전체', pct = tot ? Math.round(h10 / tot * 100) : 0, lab = gf.querySelector('.glab').textContent;
      gf.querySelector('.gfill').style.width = (tot ? h10 / tot * 100 : 0) + '%';
      gf.querySelector('.gval .gnum').textContent = h10;
      gf.querySelector('.gsub').textContent = base + ' ' + tot + '개 중 ' + pct + '%';
      var a = lab + ' ' + h10 + '개, ' + base + ' ' + tot + '개 중 ' + pct + '%'; gf.setAttribute('aria-label', a); gf.setAttribute('title', a);
    }
  }).catch(function(){});
})();
(function(){
  var dlg = document.getElementById('dlg');
  function open(){ dlg.hidden = false; document.documentElement.style.overflow = 'hidden'; dlg.querySelector('.btn-close').focus(); }
  function close(){ dlg.hidden = true; document.documentElement.style.overflow = ''; document.getElementById('open-phone').focus(); }
  document.getElementById('open-phone').addEventListener('click', open);
  dlg.querySelectorAll('[data-close]').forEach(function(el){ el.addEventListener('click', close); });
  addEventListener('keydown', function(e){ if (e.key === 'Escape' && !dlg.hidden) close(); });

  var els = [].slice.call(document.querySelectorAll('[data-rv]'));
  var E = 'cubic-bezier(.2,.7,.2,1)';
  els.forEach(function(el){ el.style.opacity = '0'; el.style.transform = el.matches('.big-intro,.ab-long') ? 'none' : 'translateY(32px)'; });   // 이 둘은 안쪽 요소가 따로 움직임 (theme.css)
  function set(el, on, d){ el.dataset.on = on ? '1' : ''; el.style.transition = 'opacity .65s ' + E + ' ' + d + 's, transform .65s ' + E + ' ' + d + 's'; el.style.opacity = on ? '1' : '0'; if (on) el.style.transform = 'none'; }
  function inv(el){ var r = el.getBoundingClientRect(); return r.top < innerHeight - 8 && r.bottom > 8; }
  var raf = 0;
  function sync(){
    raf = 0;
    var enter = els.filter(function(el){ return !el.dataset.on && inv(el); });
    enter.forEach(function(el, k){ set(el, true, k * 0.06 + Number(el.dataset.delay || 0)); });
    els.forEach(function(el){ if (el.dataset.on && !inv(el)) set(el, false, 0); });
  }
  addEventListener('scroll', function(){ if (!raf) raf = requestAnimationFrame(sync); }, { passive: true });
  addEventListener('resize', function(){ if (!raf) raf = requestAnimationFrame(sync); });
  var inner = 0;   // 자기소개 본문 안을 스크롤하는 동안에는 맨 위로 돌아가지 않음
  [].forEach.call(document.querySelectorAll('.asecs'), function(b){ b.addEventListener('scroll', function(){ inner = Date.now(); }, { passive: true }); });
  addEventListener('wheel', function(e){
    var b = e.target.closest && e.target.closest('.asecs');
    if (b && b.scrollTop + b.clientHeight < b.scrollHeight - 2) return;
    if (Date.now() - inner < 700) { inner = Date.now(); return; }
    if (scrollY + innerHeight >= document.documentElement.scrollHeight - 4 && e.deltaY > 0) { e.preventDefault(); scrollTo({ top: 0, behavior: 'smooth' }); } }, { passive: false });
  setTimeout(sync, 60);
  setTimeout(sync, 700);
})();
(function(){
  var box = document.getElementById('vdlg'); if (!box) return;
  var v = document.getElementById('vdlg-v'), t = document.getElementById('vdlg-t'), last = null, held = [];
  function open(btn){
    last = btn;
    t.textContent = btn.getAttribute('data-title') + ' · 프로젝트 영상';
    held = [].slice.call(document.querySelectorAll('.proj-vid')).filter(function(x){ return !x.paused; });
    held.forEach(function(x){ x.pause(); });
    v.src = btn.getAttribute('data-video');
    box.hidden = false; document.documentElement.style.overflow = 'hidden';
    v.play().catch(function(){});
    box.querySelector('.btn-close').focus();
  }
  function close(){
    if (box.hidden) return;
    v.pause(); v.removeAttribute('src'); v.load();
    box.hidden = true; document.documentElement.style.overflow = '';
    held.forEach(function(x){ if (x.closest('.proj').classList.contains('is-on')) x.play().catch(function(){}); });
    held = [];
    if (last) last.focus();
  }
  [].slice.call(document.querySelectorAll('.pvbtn')).forEach(function(b){ b.addEventListener('click', function(){ open(b); }); });
  [].slice.call(box.querySelectorAll('[data-vclose]')).forEach(function(el){ el.addEventListener('click', close); });
  addEventListener('keydown', function(e){ if (e.key === 'Escape') close(); });
})();
(function(){
  var links = [].slice.call(document.querySelectorAll('.nl'));
  var map = { experience: '#experience', play: '#play', 'projects-sec': '#projects-sec', 'about-sec': '#about-sec' };
  var secs = Object.keys(map).map(function(id){ return document.getElementById(id); }).filter(Boolean);
  var cur = null, raf = 0;
  function spy(){
    raf = 0;
    var y = 72 + (innerHeight - 72) * 0.4, hit = null;
    secs.forEach(function(el){ var r = el.getBoundingClientRect(); if (r.top <= y && r.bottom > y) hit = map[el.id]; });
    if (hit === cur) return;
    cur = hit;
    links.forEach(function(a){ var on = a.getAttribute('href') === hit; a.classList.toggle('is-cur', on); if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  }
  addEventListener('scroll', function(){ if (!raf) raf = requestAnimationFrame(spy); }, { passive: true });
  addEventListener('resize', function(){ if (!raf) raf = requestAnimationFrame(spy); });
  spy(); setTimeout(spy, 400);
})();
(function(){
  var vids = [].slice.call(document.querySelectorAll('.proj-vid'));
  if (!vids.length) return;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  vids.forEach(function(v){
    var src = v.querySelector('source');
    if (src) src.addEventListener('error', function(){ v.style.display = 'none'; });
    var proj = v.closest('.proj') || v;
    if (still || !('IntersectionObserver' in window)) { proj.classList.add('is-on'); v.preload = 'auto'; if (!still) v.play().catch(function(){}); return; }
    var loaded = false, shown = false;
    new IntersectionObserver(function(es){ es.forEach(function(e){ if (e.isIntersecting && !loaded && !shown) { loaded = true; v.preload = 'auto'; v.load(); } }); }, { rootMargin: '100% 0px' }).observe(v);
    new IntersectionObserver(function(es){ es.forEach(function(e){
      var on = e.intersectionRatio >= 0.6;
      if (on && !shown) { shown = true; if (!loaded) { loaded = true; v.preload = 'auto'; } try { v.currentTime = 0; } catch (x) {} v.play().catch(function(){}); proj.classList.add('is-on'); }
      else if (!on && shown) { shown = false; v.pause(); proj.classList.remove('is-on'); }
    }); }, { threshold: [0, 0.6] }).observe(proj);
  });
})();
'''

_here = os.path.dirname(os.path.abspath(__file__))
CSS += open(os.path.join(_here, 'theme.css'), encoding='utf-8').read()   # 화면 전용 테마
JS += open(os.path.join(_here, 'theme.js'), encoding='utf-8').read()
doc = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{n} · {esc(profile['role'])}</title>
<style>
{CSS}
</style>
</head>
<body>
{body}
<script>{JS}</script>
</body>
</html>
'''
open(OUT, 'w', encoding='utf-8').write(doc)
print(len(doc.encode()) // 1024, 'KB')
