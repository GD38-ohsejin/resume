/**
 * 포트폴리오 열람 기록 — Google Apps Script
 *
 * 1) 열람 기록을 쌓을 구글 시트를 하나 만들고  확장 프로그램 → Apps Script 를 엽니다.
 * 2) 이 파일 내용을 통째로 붙여넣고, 아래 DASHBOARD_KEY 를 나만 아는 문구로 바꿉니다.
 * 3) 배포 → 새 배포 → 유형: 웹 앱 / 다음 사용자로 실행: 나 / 액세스 권한: 모든 사용자 → 배포
 * 4) 나온 웹 앱 URL(https://script.google.com/macros/s/.../exec)을
 *    index.html 의 LOG_URL 과 log.html 설정 칸에 넣습니다.
 *
 * 5) (선택) 스팀 연동: 아래 '스팀 라이브러리' 설명대로 스크립트 속성 두 개를 넣고 steamTest 를 한 번 실행합니다.
 *
 * 코드를 고친 뒤에는 배포 → 배포 관리 → 수정(연필) → 버전: 새 버전 → 배포 를 해야 반영됩니다.
 */

const DASHBOARD_KEY = '여기에-나만-아는-비밀번호';   // log.html 에서 기록을 볼 때 입력하는 값

const LOG_SHEET = '열람기록';
const LINK_SHEET = '회사링크';
const LOG_HEADERS = ['시각', '방문자', '세션', '링크코드', '이벤트', '대상', '초', '기타'];
const LINK_HEADERS = ['링크코드', '회사', '메모', '만든 시각'];

function sheet_(name, headers) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name);
    sh.appendRow(headers);
    sh.setFrozenRows(1);
  }
  return sh;
}

function clip_(v, n) {
  return String(v == null ? '' : v).replace(/^[=+\-@]/, "'$&").slice(0, n);
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

/** 홈페이지가 보내는 열람 이벤트, log.html 이 보내는 회사 링크 등록을 받습니다. */
function doPost(e) {
  let body;
  try { body = JSON.parse(e.postData.contents); } catch (err) { return json_({ ok: false }); }

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    if (body.action === 'register' || body.action === 'remove') {
      if (body.key !== DASHBOARD_KEY) return json_({ ok: false, error: 'unauthorized' });
      const sh = sheet_(LINK_SHEET, LINK_HEADERS);
      const code = clip_(body.code, 40);
      if (body.action === 'register') {
        sh.appendRow([code, clip_(body.company, 80), clip_(body.memo, 200), new Date()]);
      } else {
        const rows = sh.getDataRange().getValues();
        for (let i = rows.length - 1; i >= 1; i--) if (String(rows[i][0]) === code) sh.deleteRow(i + 1);
      }
      return json_({ ok: true });
    }

    const events = Array.isArray(body.events) ? body.events.slice(0, 60) : [];
    if (!events.length) return json_({ ok: true });
    const now = new Date();
    const rows = events.map(ev => [
      now,
      clip_(body.vid, 40),
      clip_(body.sid, 40),
      clip_(body.code, 40),
      clip_(ev.t, 20),
      clip_(ev.target, 120),
      Number(ev.sec) > 0 ? Math.min(Math.round(Number(ev.sec)), 86400) : '',
      clip_(ev.extra, 2000),
    ]);
    const sh = sheet_(LOG_SHEET, LOG_HEADERS);
    sh.getRange(sh.getLastRow() + 1, 1, rows.length, LOG_HEADERS.length).setValues(rows);
    return json_({ ok: true });
  } finally {
    lock.releaseLock();
  }
}

/* ── 스팀 라이브러리 ──────────────────────────────────────────────
 * 홈페이지 '게임 플레이 경험'이 ?steam=1 로 불러 갑니다. 키는 이 파일에 적지 않고
 * 프로젝트 설정(톱니바퀴) → 스크립트 속성 에 넣습니다.
 *   STEAM_API_KEY : https://steamcommunity.com/dev/apikey 에서 받은 키
 *   STEAM_ID      : 17자리 스팀 ID(7656…) 또는 프로필 주소의 사용자 지정 이름
 * 스팀 프로필 → 개인정보 설정에서 '게임 세부 정보'가 '공개'여야 목록이 내려옵니다.
 * 결과는 1시간 동안 저장해 두고 다시 씁니다. 바로 새로 받고 싶으면 steamRefresh 를 실행하세요.
 */
function steam_(fresh) {
  const props = PropertiesService.getScriptProperties();
  const key = props.getProperty('STEAM_API_KEY');
  const idRaw = props.getProperty('STEAM_ID');
  if (!key || !idRaw) return { ok: false, error: 'steam_not_configured' };

  const cache = CacheService.getScriptCache();
  if (!fresh) {
    const hit = cache.get('steam_v1');
    if (hit) return JSON.parse(hit);
  }

  let id = String(idRaw).trim();
  if (!/^\d{17}$/.test(id)) {
    const r = UrlFetchApp.fetch('https://api.steampowered.com/ISteamUser/ResolveVanityURL/v1/?key=' +
      encodeURIComponent(key) + '&vanityurl=' + encodeURIComponent(id), { muteHttpExceptions: true });
    const v = r.getResponseCode() === 200 ? JSON.parse(r.getContentText()).response : null;
    if (!v || v.success !== 1) return { ok: false, error: 'steam_id_not_found' };
    id = v.steamid;
  }

  const res = UrlFetchApp.fetch('https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/?key=' +
    encodeURIComponent(key) + '&steamid=' + id + '&include_appinfo=1&include_played_free_games=1&format=json',
    { muteHttpExceptions: true });
  if (res.getResponseCode() !== 200) return { ok: false, error: 'steam_http_' + res.getResponseCode() };
  const resp = JSON.parse(res.getContentText()).response || {};
  // 게임 세부 정보가 비공개면 games 없이 빈 응답이 옵니다.
  if (!resp.games) return { ok: false, error: 'steam_private' };

  const games = resp.games
    .filter(g => g.playtime_forever > 0)
    .map(g => ({ appid: g.appid, name: String(g.name || '').slice(0, 120), minutes: g.playtime_forever, last: g.rtime_last_played || 0 }))
    .sort((a, b) => b.minutes - a.minutes);
  const out = { ok: true, updated: new Date().toISOString(), games: games };
  const text = JSON.stringify(out);
  if (text.length < 95000) cache.put('steam_v1', text, 3600);
  return out;
}

/** 처음 한 번 실행해서 외부 접속 권한을 승인하고, 결과가 잘 나오는지 로그로 확인합니다. */
function steamTest() {
  const r = steam_(true);
  Logger.log(r.ok ? '게임 ' + r.games.length + '개: ' + r.games.slice(0, 10).map(g => g.name + ' ' + Math.round(g.minutes / 60) + 'h').join(', ') : r.error);
}

/** 캐시를 비우고 지금 바로 다시 받아 옵니다. */
function steamRefresh() { steamTest(); }

/** 5시간 이상 한 게임의 도전과제 중 엔딩·클리어와 관련된 것만 골라 '도전과제' 시트에 적습니다.
 *  편집기에서 직접 실행하는 용도이고, 홈페이지에는 영향이 없습니다. */
function achScan() {
  const key = PropertiesService.getScriptProperties().getProperty('STEAM_API_KEY');
  const lib = steam_(true);
  if (!lib.ok) { Logger.log(lib.error); return; }
  const KW = /클리어|엔딩|결말|완료|완수|최종|마지막|에필로그|스토리|캠페인|메인|끝|complete|finish|beat|ending|story|campaign|final|epilogue|credits|the end/i;
  const sid = steamId_(key);
  const rows = [['appid', '게임', '달성', '도전과제', '설명']];
  lib.games.filter(g => g.minutes >= 300).forEach(g => {
    const res = UrlFetchApp.fetch('https://api.steampowered.com/ISteamUserStats/GetPlayerAchievements/v1/?key=' +
      encodeURIComponent(key) + '&steamid=' + sid + '&appid=' + g.appid + '&l=koreana', { muteHttpExceptions: true });
    let list = [];
    try { list = (JSON.parse(res.getContentText()).playerstats || {}).achievements || []; } catch (e) {}
    const done = list.filter(a => a.achieved).length;
    rows.push([g.appid, g.name, done + '/' + list.length, '(전체)', '']);
    list.filter(a => KW.test((a.name || '') + ' ' + (a.description || ''))).forEach(a =>
      rows.push([g.appid, g.name, a.achieved ? 'Y' : 'N', clip_(a.name, 120), clip_(a.description, 300)]));
  });
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sh = ss.getSheetByName('도전과제') || ss.insertSheet('도전과제');
  sh.clear();
  sh.getRange(1, 1, rows.length, 5).setValues(rows);
  Logger.log('도전과제 시트에 ' + (rows.length - 1) + '줄 기록');
}

function steamId_(key) {
  const id = String(PropertiesService.getScriptProperties().getProperty('STEAM_ID') || '').trim();
  if (/^\d{17}$/.test(id)) return id;
  const r = UrlFetchApp.fetch('https://api.steampowered.com/ISteamUser/ResolveVanityURL/v1/?key=' +
    encodeURIComponent(key) + '&vanityurl=' + encodeURIComponent(id), { muteHttpExceptions: true });
  return JSON.parse(r.getContentText()).response.steamid;
}

/** log.html 이 기록을 읽어 갈 때 씁니다. 비밀번호가 맞아야 내려줍니다. */
function doGet(e) {
  if (e.parameter && e.parameter.steam) return json_(steam_(false));
  if (!e.parameter || e.parameter.key !== DASHBOARD_KEY) return json_({ ok: false, error: 'unauthorized' });
  const read = (name, headers) => {
    const values = sheet_(name, headers).getDataRange().getValues();
    return values.slice(1).map(r => {
      const o = {};
      headers.forEach((h, i) => { o[h] = r[i] instanceof Date ? r[i].toISOString() : r[i]; });
      return o;
    });
  };
  return json_({ ok: true, links: read(LINK_SHEET, LINK_HEADERS), log: read(LOG_SHEET, LOG_HEADERS) });
}
