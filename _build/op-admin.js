// 오픈플레이 모집판 관리 화면 (openplay/admin.html, openplay/site-admin.html). 한국어만.
// 키는 주소의 # 뒤에서 읽는다 (# 뒤는 서버로 가지 않음). 이 화면에는 GA4와 외부 스크립트를 넣지 않는다.
(function () {
  'use strict';
  var C = window.OPCFG || {}, KEY = '';
  try { KEY = decodeURIComponent(location.hash.slice(1)).trim(); } catch (e) { KEY = ''; }
  var M = document.getElementById('opa');
  var WD = ['월', '화', '수', '목', '금', '토', '일'];
  var ERR = { bad_key: '링크가 맞지 않거나 회수된 링크예요. 대표 관리자(또는 SY)에게 새 링크를 받아 주세요.', forbidden: '대표 관리자만 할 수 있어요.',
    invalid: '입력값을 확인해 주세요.', date_range: '오늘부터 6개월 안의 날짜만 넣을 수 있어요.', not_found: '찾을 수 없어요. 새로고침해 주세요.', full: '정원과 대기가 모두 찼어요.', closed: '취소된 모임이에요.',
    nickname: '이름은 1~12자로 써 주세요.', phone: '전화번호를 확인해 주세요 (예: 010-1234-5678). 모르면 비워 두세요.', gender: '성별을 골라 주세요.', level: '레벨을 골라 주세요.', dupr: 'DUPR은 비우거나 1~8 사이 숫자로 써 주세요.',
    contact_phone: '전화번호를 확인해 주세요 (예: 0507-1234-5678).', contact_kakao: '카카오톡 주소는 open.kakao.com/o/... 이나 pf.kakao.com/... 으로 써 주세요.', contact_insta: '인스타그램 아이디는 영문, 숫자, 밑줄(_), 점(.)만 써 주세요.',
    exists: '이미 등록된 코트예요.', net: '연결이 안 돼요. 잠시 뒤 다시 해 주세요.' };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function rpc(fn, body) {
    if (C.kind === 'sample' && window.OPMOCK) return window.OPMOCK(fn, body);   // 예시 관리 화면: 서버 대신 브라우저 안의 예시 데이터
    var h = { 'Content-Type': 'application/json', apikey: C.key };
    if (/^eyJ/.test(C.key)) h.Authorization = 'Bearer ' + C.key;
    return fetch(C.url + '/rest/v1/rpc/' + fn, { method: 'POST', headers: h, body: JSON.stringify(body) })
      .then(function (r) { return r.json().catch(function () { return null; }).then(function (j) {
        if (!r.ok) { var e = new Error((j && j.message) || 'net'); e.code = (j && j.message) || 'net'; throw e; } return j; }); });
  }
  function fail(e) { alert(ERR[e && e.code] || ('오류: ' + (e && e.code || e))); }
  // 전화번호 표시 (01012345678 -> 010-1234-5678). 명단 복사 글에는 넣지 않음 (오픈채팅에 올라갈 수 있어서)
  function ph(d) { if (!d) return ''; var m = String(d).match(/^(\d{3})(\d{3,4})(\d{4})$/); var t = m ? m[1] + '-' + m[2] + '-' + m[3] : d; return '<a href="tel:' + esc(d) + '">' + esc(t) + '</a>'; }
  function won(n) { return n == null ? '' : Number(n).toLocaleString('ko-KR') + '원'; }
  function kst(ts) { return ts ? new Date(ts).toLocaleString('ko-KR', { timeZone: 'Asia/Seoul', month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit', hour12: false }) : ''; }
  function addDays(d, n) { var x = new Date(d + 'T00:00:00Z'); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); }
  function plus6m(d) {   // 오늘 + 6개월 (DB와 같이 달 끝은 그 달 마지막 날로)
    var y = +d.slice(0, 4), m = +d.slice(5, 7) + 6, day = +d.slice(8, 10); if (m > 12) { m -= 12; y++; }
    day = Math.min(day, new Date(Date.UTC(y, m, 0)).getUTCDate());
    return y + '-' + (m < 10 ? '0' : '') + m + '-' + (day < 10 ? '0' : '') + day;
  }
  function monday(d) { var x = new Date(d + 'T00:00:00Z'); return addDays(d, -((x.getUTCDay() + 6) % 7)); }
  function wd(d) { return WD[(new Date(d + 'T00:00:00Z').getUTCDay() + 6) % 7]; }
  function md(d) { return +d.slice(5, 7) + '/' + +d.slice(8, 10); }
  function hm(t) { return String(t || '').slice(0, 5); }
  function slot(s) { return wd(s.play_date) + ' ' + md(s.play_date) + ' ' + s.level + ' ' + hm(s.start_time) + '-' + hm(s.end_time); }
  function g(x) { return x === 'F' ? '여' : '남'; }
  function copyText(text, btn) {
    var ok = function () { var o = btn.textContent; btn.textContent = '복사됨'; setTimeout(function () { btn.textContent = o; }, 1500); };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(ok, function () { prompt('복사해 주세요', text); });
    else prompt('복사해 주세요', text);
  }
  function val(form, n) { var el = form.elements[n]; return el ? (el.type === 'checkbox' ? el.checked : el.value.trim()) : null; }
  function num(v) { return v === '' || v == null ? null : Number(v); }
  function linkFor(key, page) { if (C.kind === 'sample') page = 'admin-sample.html'; return location.origin + location.pathname.replace(/[^/]*$/, '') + page + '#' + key; }
  function oneTimeLink(title, key, page) {
    var u = linkFor(key, page);
    return '<div class="opa-once"><b>' + esc(title) + '</b><p class="small">이 링크는 지금 한 번만 보여요. 복사해서 그 사람에게만 전해 주세요.</p>' +
      '<p><code>' + esc(u) + '</code></p><button type="button" class="btn sm" data-copytext="' + esc(u) + '">링크 복사</button></div>';
  }
  document.addEventListener('click', function (ev) { var t = ev.target; if (t.dataset && t.dataset.copytext != null) copyText(t.dataset.copytext, t); });

  if (C.kind === 'sample') KEY = KEY || 'sample';
  else if (!C.url || !/^https?:\/\//.test(C.url) || !C.key) { M.innerHTML = '<p class="warn">Supabase 설정(주소와 publishable 키)이 아직 없어요. _build/openplay.json을 채우고 다시 빌드해 주세요.</p>'; return; }
  if (!KEY) { M.innerHTML = '<p class="warn">관리 링크가 아니에요. 받은 링크 전체(# 뒤까지)로 들어와 주세요.</p>'; return; }

  // ================= 코트 관리 화면 =================
  var ME, week, tab = 'week', SESS = [], cancelNote = {};
  var ST = { hold: '결제 대기', confirmed: '확정', attended: '참석', noshow: '노쇼', late_cancel: '늦은 취소', cancelled: '취소' };
  var CB = { self: '본인', admin: '관리자', court: '코트 사정', expired: '결제 시간 지남' };
  // 결제 대기를 쓰는 코트: link(결제 링크), account_hold(계좌 + 결제 대기), link_account(결제 링크와 계좌 둘 다). PW는 화면에 쓰는 말(결제/입금)
  function isLink() { return ME && ME.court && /^(link|account_hold|link_account)$/.test(ME.court.pay_mode); }
  function PW() { return ME && ME.court && ME.court.pay_mode === 'account_hold' ? '입금' : '결제'; }
  var SS = { open: '열림', closed: '닫힘(신청 막음)', cancelled: '취소(코트 사정)' };

  function adminInit() {
    rpc('op_admin_me', { p_key: KEY }).then(function (j) { ME = j; week = monday(j.today); draw(); }).catch(function (e) {
      M.innerHTML = (C.kind === 'sample' && window.OPMOCK ? window.OPMOCK.bar() : '') + '<p class="warn">' + esc(ERR[e.code] || ERR.net) + '</p>'; });
  }
  function owner() { return ME.admin.role === 'owner'; }
  function draw() {
    var tabs = [['week', '모임과 명단'], ['tpl', '반복 일정'], ['stats', '통계']];
    if (owner()) tabs.push(['set', '설정'], ['admins', '관리자'], ['audit', '수정 기록']);
    M.innerHTML = (C.kind === 'sample' && window.OPMOCK ? window.OPMOCK.bar() : '') + ((C.demo || []).indexOf(ME.court.court_id) >= 0 ? '<p class="op-demo"><b>예시 화면</b> 코트 주인 허락 전 시험용이에요. 실제 신청을 받지 않아요.</p>' : '') + '<div class="opa-who"><b>' + esc(ME.court.name) + '</b> 관리 | 접속: <b>' + esc(ME.admin.name) + '</b> (' + (owner() ? '대표 관리자' : '관리자') + ')' +
      ' <a href="' + esc((ME.court.court_id ? './' + ME.court.court_id + '.html' : '#')) + '" target="_blank" rel="noopener">신청 화면 보기</a></div>' +
      '<nav class="opa-tabs">' + tabs.map(function (t) { return '<button type="button" data-tab="' + t[0] + '"' + (t[0] === tab ? ' aria-current="page"' : '') + '>' + t[1] + '</button>'; }).join('') + '</nav><div id="opa-body"></div>';
    M.querySelectorAll('[data-tab]').forEach(function (b) { b.onclick = function () { tab = b.dataset.tab; draw(); }; });
    var cur = M.querySelector('.opa-tabs [aria-current]'), nav = M.querySelector('.opa-tabs'); if (cur && nav.scrollWidth > nav.clientWidth) nav.scrollLeft = Math.max(0, cur.offsetLeft - nav.offsetLeft - 12);
    ({ week: drawWeek, tpl: drawTpl, stats: drawStats, set: drawSet, admins: drawAdmins, audit: drawAudit })[tab]();
  }
  function body() { return document.getElementById('opa-body'); }

  // ----- 모임과 명단 -----
  function drawWeek() {
    body().innerHTML = '<p class="small">불러오는 중...</p>';
    rpc('op_admin_sessions', { p_key: KEY, p_from: week, p_days: 7 }).then(function (a) { SESS = a; renderWeek(); }).catch(fail);
  }
  function rosterText(s, cancelled) {
    var L = s.signups.filter(function (x) { return cancelled ? (x.status === 'cancelled' && x.cancel_by === 'court') : /^(hold|confirmed|attended|noshow|waiting)$/.test(x.status); });
    if (cancelled) return slot(s) + ' 코트 사정으로 취소 (' + L.length + '명): ' + L.map(function (x, k) { return (k + 1) + '. ' + x.nickname + '(' + g(x.gender) + ')'; }).join(', ');
    var c = L.filter(function (x) { return x.status !== 'waiting'; }), w = L.filter(function (x) { return x.status === 'waiting'; });
    var m = c.filter(function (x) { return x.gender === 'M'; }).length;
    return slot(s) + ' 확정 ' + c.length + '명(남 ' + m + ', 여 ' + (c.length - m) + '): ' + c.map(function (x) { return x.order + '. ' + x.nickname + '(' + g(x.gender) + ')' + (x.status === 'hold' ? '[결제 대기]' : ''); }).join(', ') +
      (w.length ? ' / 대기 ' + w.length + '명: ' + w.map(function (x) { return x.order + '. ' + x.nickname + '(' + g(x.gender) + ')'; }).join(', ') : '');
  }
  function stLabel(x, s) {
    if (x.status === 'waiting') return '대기 ' + (x.order - s.confirmed) + '번';
    if (x.status === 'cancelled') return '취소(' + (CB[x.cancel_by] || '') + ')';
    if (x.status === 'hold') return '결제 대기 (' + kst(x.hold_until) + '까지)';
    if (x.status === 'confirmed' && isLink() && x.reported_at) return '확정 (' + PW() + '했어요 ' + kst(x.reported_at) + ')';
    return ST[x.status] || x.status;
  }
  function sessionCard(s) {
    var rows = s.signups.map(function (x) {
      var liveC = /^(confirmed|attended|noshow)$/.test(x.status), live = liveC || x.status === 'waiting' || x.status === 'hold';
      var badges = (x.reapply ? '<span class="tg">다시 신청</span>' : '') + (x.direct ? '<span class="tg">직접 추가</span>' : '') + (x.noshows ? '<span class="tg warn">노쇼 ' + x.noshows + '회</span>' : '') + (x.status === 'late_cancel' ? '<span class="tg late">늦은 취소</span>' : '') +
        (isLink() && liveC && !x.paid ? '<span class="tg warn">' + PW() + ' 확인 필요</span>' : '');
      var chk = function (f, label, on, dis) { return '<label class="ck"><input type="checkbox" data-mark="' + f + '" data-id="' + x.id + '"' + (on ? ' checked' : '') + (dis ? ' disabled' : '') + '> ' + label + '</label>'; };
      var checks = (liveC ? chk('attended', '참석', x.status === 'attended') + chk('noshow', '노쇼', x.status === 'noshow') : '') +
        (isLink() ? (liveC ? chk('paid', PW() + ' 확인', x.paid) : '') : (live || x.status === 'late_cancel' ? chk('paid', '입금', x.paid) : '')) + (x.status === 'late_cancel' ? chk('late_fee_paid', '취소비 받음', x.late_fee_paid) : '') +
        (live ? ' <button type="button" class="lnk" data-remove="' + x.id + '">지우기</button>' : '');
      return '<tr class="' + (live ? '' : 'off') + '"><td class="o">' + (x.order || '') + '</td><td class="nm">' + esc(x.nickname) + ' ' + badges + '</td><td class="sub">' + g(x.gender) + '</td><td class="sub">' + esc(x.level) + '</td><td class="sub" data-l="DUPR">' + (x.dupr == null ? '' : esc(x.dupr)) +
        '</td><td class="sub ph">' + ph(x.phone) + '</td><td class="sub" data-l="신청">' + kst(x.created_at) + '</td><td class="stc"><span class="sc sc-' + x.status + '">' + esc(stLabel(x, s)) + '</span>' + (x.cancelled_at ? '<br><small>' + kst(x.cancelled_at) + '</small>' : '') + '</td><td class="cks">' + checks + '</td></tr>';
    }).join('');
    var cx = s.status === 'cancelled';
    var note = cx ? '<div class="warn"><b>신청자에게 직접 알려 주세요.</b> 사이트는 알림을 보내지 못해요. 명단의 전화번호로 연락하거나, 아래 명단을 복사해 오픈채팅에 올려 주세요 (복사한 명단에는 전화번호가 들어가지 않아요).<br>' +
      '<button type="button" class="btn sm" data-copytext="' + esc(rosterText(s, true)) + '">취소된 모임 명단 복사</button></div>' : '';
    return '<section class="opa-s ' + s.status + '" data-sid="' + s.session_id + '"><h3>' + esc(slot(s)) + ' <span class="sst sst-' + s.status + '">' + SS[s.status] + '</span>' + (s.edited ? ' <span class="tg">한 주 수정</span>' : '') + '</h3>' +
      (isLink() && !cx ? '<p class="small">결제 대기 ' + s.holding + '명, ' + PW() + ' 확인 필요 ' + s.signups.filter(function (x) { return /^(confirmed|attended|noshow)$/.test(x.status) && !x.paid; }).length + '명' +
        (s.signups.some(function (x) { return /^(confirmed|attended|noshow)$/.test(x.status) && !x.paid; }) ? ' (' + PW() + ' 내역과 이름을 맞춰 보고 "' + PW() + ' 확인"을 체크해 주세요)' : '') + '</p>' : '') +
      '<p>' + (isLink() ? '자리' : '확정') + ' <b>' + s.confirmed + '/' + s.capacity + '</b> (남 ' + s.male + ' 여 ' + s.female + '), 대기 ' + s.waiting + '/' + s.wait_max + (s.fee_won != null ? ', 참가비 ' + won(s.fee_won) : '') +
        (ME.court.min_players && s.status !== 'cancelled' && s.confirmed < ME.court.min_players ? ' <span class="tg warn">최소 ' + ME.court.min_players + '명 미달 (' + (ME.court.min_players - s.confirmed) + '명 부족)</span>' : '') + '</p>' + note +
      '<p class="opa-btns"><button type="button" data-edit="' + s.session_id + '">시간, 레벨, 정원 바꾸기</button>' +
      (s.status === 'open' ? '<button type="button" data-status="closed">신청 막기</button>' : '<button type="button" data-status="open">다시 열기</button>') +
      '<button type="button" data-copytext="' + esc(rosterText(s)) + '">명단 복사</button>' +
      (cx ? '' : '<button type="button" data-status="cancelled" class="danger">코트 사정으로 취소</button>') + '</p>' +
      '<form class="opa-f" data-editform hidden>' + sessionFields(s) + '<button class="btn sm">저장</button></form>' +
      (rows ? '<div class="opa-tw"><table class="opa-t opa-r"><thead><tr><th>순서</th><th>이름</th><th>성별</th><th>레벨</th><th>DUPR</th><th>전화</th><th>신청 시각</th><th>상태</th><th>체크</th></tr></thead><tbody>' + rows + '</tbody></table></div>' : '<p class="small">신청 없음</p>') +
      (cx ? '' : '<details class="opa-dt"><summary>직접 추가 <small>(네이버, 인스타, 카톡, 전화 등으로 받은 사람)</small></summary><form class="opa-f" data-addform><label>이름 <input name="nick" maxlength="12" required></label>' +
      '<label>성별 <select name="g"><option value="M">남</option><option value="F">여</option></select></label><label>레벨 <select name="lv">' + ME.court.levels.map(function (l) { return '<option>' + esc(l) + '</option>'; }).join('') + '</select></label>' +
      '<label>DUPR <input name="dupr" inputmode="decimal" maxlength="5"></label><label>전화 (선택) <input name="phone" type="tel" inputmode="numeric" maxlength="13" placeholder="010-1234-5678"></label><button class="btn sm">추가</button>' +
      '<p class="small">전화번호를 넣으면 노쇼 기록이 이어져요. 14세 미만은 보호자 동의 후 추가.</p></form></details>') + '</section>';
  }
  function sessionFields(s) {
    s = s || {};
    return '<label>날짜 <input type="date" name="date" value="' + esc(s.play_date || ME.today) + '"' + (s.session_id && s.play_date < ME.today ? '' : ' min="' + ME.today + '"') + ' max="' + plus6m(ME.today) + '" required></label>' +
      '<label>시작 <input type="time" name="start" value="' + esc(hm(s.start_time) || '09:00') + '" required></label>' +
      '<label>끝 <input type="time" name="end" value="' + esc(hm(s.end_time) || '11:00') + '" required></label>' +
      '<label>모임 레벨 <input name="level" maxlength="20" value="' + esc(s.level || '올레벨') + '" required></label>' +
      '<label>정원 <input type="number" name="cap" min="1" max="100" value="' + esc(s.capacity || ME.court.default_capacity) + '" required></label>' +
      '<label>참가비(원) <input type="number" name="fee" min="0" step="1000" value="' + esc(s.fee_won == null ? '' : s.fee_won) + '"></label>';
  }
  // 코트 연락처: 운영자가 고친 값(null이 아니면), 아니면 사이트 기본값(data.json)
  function ctVal(k, col) { var v = ME.court[col]; return v === null || v === undefined ? (((C.contacts || {})[ME.court.court_id] || {})[k] || '') : v; }
  function contactBox() {
    var dflt = ME.court.contact_phone == null && ME.court.contact_kakao == null && ME.court.contact_insta == null;
    return '<details class="opa-dt"><summary>코트 연락처 <small>(신청 화면과 코트 페이지의 문의 버튼)</small></summary><form class="opa-f col" id="f-ct">' +
      '<label>전화번호 <input name="phone" maxlength="14" inputmode="tel" placeholder="예: 0507-1234-5678" value="' + esc(ctVal('phone', 'contact_phone')) + '"></label>' +
      '<label>카카오톡 오픈채팅이나 채널 주소 <input name="kakao" maxlength="80" placeholder="예: https://open.kakao.com/o/abcd123" value="' + esc(ctVal('kakao', 'contact_kakao')) + '"></label>' +
      '<label>인스타그램 아이디 <input name="insta" maxlength="60" placeholder="예: pickle.lab.korea" value="' + esc(ctVal('instagram', 'contact_insta')) + '"></label>' +
      '<p class="small">비워 둔 항목은 버튼을 숨겨요. 누구나 볼 수 있는 곳이니 공개해도 되는 연락처만 넣어 주세요.' + (dflt ? ' 지금은 사이트에 처음 적힌 연락처를 보여 주고 있어요.' : '') + '</p>' +
      '<p><button class="btn sm">저장</button> <button type="button" class="btn sm ghost" id="ct-reset"' + (dflt ? ' hidden' : '') + '>처음 값으로 되돌리기</button></p></form></details>';
  }
  function renderWeek() {
    var b = body();
    var c = ME.court;
    b.innerHTML = '<details class="opa-dt"' + (c.paused ? ' open' : '') + '><summary>공지와 신청 잠시 막기' + (c.paused ? ' <span class="tg warn">신청 막힘</span>' : '') + (c.notice ? '' : ' <small>(공지 없음)</small>') + '</summary>' +
      '<form class="opa-f col" id="f-note"><label>공지 한 줄 (신청 화면 위, 200자까지) <input name="notice" maxlength="200" value="' + esc(c.notice) + '"></label>' +
      '<label class="ck"><input type="checkbox" name="paused"' + (c.paused ? ' checked' : '') + '> 신청 잠시 막기 (모든 모임에 새 신청을 받지 않음. 이미 한 신청과 취소는 그대로)</label>' +
      '<button class="btn sm">저장</button></form></details>' + contactBox() +
      '<div class="opa-wk"><button type="button" data-wk="-7">지난 주</button><b>' + md(week) + '(월) ~ ' + md(addDays(week, 6)) + '(일)</b><button type="button" data-wk="7">다음 주</button></div>' +
      '<details class="opa-add" id="opa-new"><summary><span class="pl" aria-hidden="true">+</span>이 주에 모임 추가</summary><form class="opa-f" data-newsession>' + sessionFields({ play_date: week < ME.today ? ME.today : week }) + '<button class="btn sm">모임 추가</button></form></details>' +
      (SESS.length ? SESS.map(sessionCard).join('') + '<button type="button" class="opa-addbtm" data-addtop><span aria-hidden="true">+</span> 이 주에 모임 추가</button>' : '<p class="small">이 주에는 모임이 없어요. 반복 일정을 등록하거나 위의 "이 주에 모임 추가"로 만들어 주세요.</p>') +
      '<details class="opa-help"><summary>노쇼 기록은 어떻게 세나요?</summary>' +
      '<p class="small">명단의 "노쇼 n회"는 이 코트에서 최근 1년 동안 노쇼로 체크된 횟수예요. 이름이 아니라 <b>전화번호</b>나 <b>신청한 기기</b>(휴대폰 브라우저)가 같으면 같은 사람으로 셉니다.</p><ul class="small">' +
      '<li>이름이나 DUPR을 바꿔 신청: 전화번호나 기기가 같으면 기록이 이어져요.</li>' +
      '<li>다른 폰이나 다른 브라우저, 카톡 안에서 열기와 사파리/크롬을 번갈아 씀: 전화번호가 같으면 이어져요.</li>' +
      '<li>전화번호를 다르게(가족 번호 등) 넣고 다른 기기로 신청: 끊겨요.</li>' +
      '<li>직접 추가한 사람: 전화번호를 넣었을 때만 이어져요.</li>' +
      '<li>전화번호를 받기 전(2026-12-16 전)의 신청: 기기로만 셉니다.</li></ul>' +
      '<p class="small">노쇼 기록은 노쇼로 체크된 신청만 남고, 모임 날짜로부터 1년이 지나면 지워져요. 노쇼 체크를 풀면 기록에서도 빠져요. 전화번호는 문자 인증을 하지 않아서 틀린 번호일 수도 있어요.</p></details>';
    b.querySelector('#f-note').onsubmit = function (ev) { ev.preventDefault(); var f = ev.target;
      rpc('op_admin_notice', { p_key: KEY, p_notice: val(f, 'notice'), p_paused: val(f, 'paused') })
        .then(function (r) { ME.court.notice = r.notice; ME.court.paused = r.paused; renderWeek(); alert('저장했어요.'); }).catch(fail); };
    var fct = b.querySelector('#f-ct'), ctSave = function (reset) {
      var f = fct, kk = val(f, 'kakao').replace(/\/+$/, ''), ig = val(f, 'insta').replace(/^https?:\/\/(www\.)?instagram\.com\//i, '').replace(/[/?#].*$/, '').replace(/^@/, '');
      if (kk && /^(open|pf)\.kakao\.com\//i.test(kk)) kk = 'https://' + kk;
      rpc('op_admin_contact', { p_key: KEY, p_phone: val(f, 'phone'), p_kakao: kk, p_insta: ig, p_reset: !!reset })
        .then(function (r) { ME.court.contact_phone = r.contact_phone; ME.court.contact_kakao = r.contact_kakao; ME.court.contact_insta = r.contact_insta; renderWeek(); alert('저장했어요.'); }).catch(fail); };
    fct.onsubmit = function (ev) { ev.preventDefault(); ctSave(false); };
    b.querySelector('#ct-reset').onclick = function () { if (confirm('사이트에 처음 적힌 연락처로 되돌릴까요?')) ctSave(true); };
    var at = b.querySelector('[data-addtop]');
    if (at) at.onclick = function () { var d = document.getElementById('opa-new'); d.open = true; d.scrollIntoView({ block: 'start', behavior: 'smooth' }); };
    b.querySelectorAll('[data-wk]').forEach(function (x) { x.onclick = function () { week = addDays(week, +x.dataset.wk); drawWeek(); }; });
    b.querySelector('[data-newsession]').onsubmit = function (ev) { ev.preventDefault(); var f = ev.target;
      rpc('op_admin_session_save', { p_key: KEY, p_id: null, p_date: val(f, 'date'), p_start: val(f, 'start'), p_end: val(f, 'end'), p_level: val(f, 'level'), p_capacity: num(val(f, 'cap')), p_fee: num(val(f, 'fee')) }).then(function (r) { week = monday(r.play_date); drawWeek(); }).catch(fail); };
    b.querySelectorAll('.opa-s').forEach(function (card) {
      var sid = +card.dataset.sid, s = SESS.filter(function (x) { return x.session_id === sid; })[0];
      card.querySelector('[data-edit]').onclick = function () { var f = card.querySelector('[data-editform]'); f.hidden = !f.hidden; };
      card.querySelector('[data-editform]').onsubmit = function (ev) { ev.preventDefault(); var f = ev.target, cap = num(val(f, 'cap'));
        if (cap < s.confirmed && !confirm('정원을 ' + cap + '명으로 줄이면 뒤 순서 확정자 ' + (s.confirmed - cap) + '명이 대기로 내려가요. 계속할까요?')) return;
        rpc('op_admin_session_save', { p_key: KEY, p_id: sid, p_date: val(f, 'date'), p_start: val(f, 'start'), p_end: val(f, 'end'), p_level: val(f, 'level'), p_capacity: cap, p_fee: num(val(f, 'fee')) }).then(function (r) { week = monday(r.play_date); drawWeek(); }).catch(fail); };
      card.querySelectorAll('[data-status]').forEach(function (x) { x.onclick = function () {
        var to = x.dataset.status, n = s.confirmed + s.waiting;
        if (to === 'cancelled' && !confirm('이 모임을 취소할까요? (신청 ' + n + '명) 신청자에게는 직접 알려 주세요.')) return;
        if (to === 'closed' && !confirm('이 모임의 새 신청을 막을까요? (기존 신청은 그대로)')) return;
        rpc('op_admin_session_status', { p_key: KEY, p_id: sid, p_status: to }).then(drawWeek).catch(fail); }; });
      card.querySelectorAll('[data-mark]').forEach(function (x) { x.onchange = function () {
        rpc('op_admin_signup_mark', { p_key: KEY, p_signup: +x.dataset.id, p_field: x.dataset.mark, p_value: x.checked }).then(drawWeek).catch(function (e) { fail(e); drawWeek(); }); }; });
      card.querySelectorAll('[data-remove]').forEach(function (x) { x.onclick = function () {
        if (!confirm('이 신청을 지울까요? (늦은 취소비 없이 취소로 바뀌고, 대기 1번이 확정돼요)')) return;
        rpc('op_admin_signup_mark', { p_key: KEY, p_signup: +x.dataset.remove, p_field: 'remove', p_value: true }).then(drawWeek).catch(fail); }; });
      var af = card.querySelector('[data-addform]');
      if (af) af.onsubmit = function (ev) { ev.preventDefault(); var f = ev.target;
        rpc('op_admin_signup_add', { p_key: KEY, p_session: sid, p_nickname: val(f, 'nick'), p_gender: val(f, 'g'), p_level: val(f, 'lv'), p_dupr: num(val(f, 'dupr')), p_phone: val(f, 'phone') || null }).then(drawWeek).catch(fail); };
    });
  }

  // ----- 반복 일정 -----
  function tplFields(t) {
    t = t || {};
    return '<label>요일 <select name="wd">' + WD.map(function (w, k) { return '<option value="' + (k + 1) + '"' + ((t.weekday || 6) === k + 1 ? ' selected' : '') + '>' + w + '</option>'; }).join('') + '</select></label>' +
      '<label>시작 <input type="time" name="start" value="' + esc(hm(t.start_time) || '09:00') + '" required></label><label>끝 <input type="time" name="end" value="' + esc(hm(t.end_time) || '11:00') + '" required></label>' +
      '<label>모임 레벨 <input name="level" maxlength="20" value="' + esc(t.level || '올레벨') + '" required></label>' +
      '<label>정원 <input type="number" name="cap" min="1" max="100" value="' + esc(t.capacity || ME.court.default_capacity) + '" required></label>' +
      '<label>참가비(원) <input type="number" name="fee" min="0" step="1000" value="' + esc(t.fee_won == null ? '' : t.fee_won) + '"></label>' +
      '<label class="ck"><input type="checkbox" name="active"' + (t.active === false ? '' : ' checked') + '> 사용</label>';
  }
  function drawTpl() {
    var T = ME.templates;
    body().innerHTML = '<p class="small">매주 자동으로 모임이 생겨요. 한 주만 바꾸려면 "모임과 명단"에서 고치세요.</p>' +
      (T.length ? T.map(function (t) { return '<form class="opa-f opa-tpl" data-tid="' + t.id + '"><b>' + WD[t.weekday - 1] + ' ' + hm(t.start_time) + '-' + hm(t.end_time) + ' ' + esc(t.level) + ' 정원 ' + t.capacity + (t.active ? '' : ' (안 씀)') + '</b>' + tplFields(t) + '<button class="btn sm">저장</button></form>'; }).join('') : '<p class="small">등록된 반복 일정이 없어요.</p>') +
      '<h3>반복 일정 추가</h3><form class="opa-f" data-tid="">' + tplFields() + '<button class="btn sm">추가</button></form>';
    body().querySelectorAll('form[data-tid]').forEach(function (f) { f.onsubmit = function (ev) { ev.preventDefault();
      rpc('op_admin_template_save', { p_key: KEY, p_id: f.dataset.tid ? +f.dataset.tid : null, p_weekday: +val(f, 'wd'), p_start: val(f, 'start'), p_end: val(f, 'end'), p_level: val(f, 'level'), p_capacity: num(val(f, 'cap')), p_fee: num(val(f, 'fee')), p_active: val(f, 'active') })
        .then(function () { return rpc('op_admin_me', { p_key: KEY }); }).then(function (j) { ME = j; drawTpl(); }).catch(fail); }; });
  }

  // ----- 통계 (최근 4주) -----
  function drawStats() {
    var from = addDays(monday(ME.today), -28);
    rpc('op_admin_sessions', { p_key: KEY, p_from: from, p_days: 28 }).then(function (a) {
      var G = {}, tot = { n: 0, full: 0, empty: 0, ppl: 0 };
      a.filter(function (s) { return s.status !== 'cancelled'; }).forEach(function (s) {
        var k = wd(s.play_date) + ' ' + hm(s.start_time) + '-' + hm(s.end_time) + ' ' + s.level;
        var o = G[k] = G[k] || { n: 0, ppl: 0, full: 0, empty: 0, cap: 0 };
        o.n++; o.ppl += s.confirmed; o.cap += s.capacity; if (s.confirmed >= s.capacity) o.full++; if (!s.confirmed) o.empty++;
        tot.n++; tot.ppl += s.confirmed; if (s.confirmed >= s.capacity) tot.full++; if (!s.confirmed) tot.empty++;
      });
      body().innerHTML = '<p>' + md(from) + ' ~ ' + md(addDays(from, 27)) + ': 모임 ' + tot.n + '개, 평균 ' + (tot.n ? (tot.ppl / tot.n).toFixed(1) : 0) + '명, 마감 ' + tot.full + '개, 신청 없던 모임 ' + tot.empty + '개 (코트 사정으로 취소한 모임 제외)</p>' +
        '<div class="opa-tw"><table class="opa-t"><thead><tr><th>모임</th><th>횟수</th><th>평균 인원</th><th>평균 정원</th><th>마감</th><th>신청 없음</th></tr></thead><tbody>' +
        Object.keys(G).sort().map(function (k) { var o = G[k]; return '<tr><td class="k">' + esc(k) + '</td><td data-l="횟수">' + o.n + '</td><td data-l="평균 인원">' + (o.ppl / o.n).toFixed(1) + '</td><td data-l="평균 정원">' + (o.cap / o.n).toFixed(0) + '</td><td data-l="마감">' + o.full + '</td><td data-l="신청 없음">' + o.empty + '</td></tr>'; }).join('') + '</tbody></table></div>';
    }).catch(fail);
  }

  // ----- 설정 (대표만) -----
  function drawSet() {
    var c = ME.court, p = ME.pay || {}, hold = /^(link|account_hold|link_account)$/.test(c.pay_mode);
    body().innerHTML = '<h3>모집 설정</h3><form class="opa-f col" id="f-set">' +
      '<fieldset class="opa-fs"><legend>결제 방식</legend>' +
      '<label class="ck"><input type="radio" name="pconf" value="hold"' + (hold ? ' checked' : '') + '> 결제 대기: 신청하면 자리를 잡아 두고, 결제 후 "결제했어요" 누른 순으로 확정</label>' +
      '<p class="small">결제 대기로 받을 방법 (여러 개 골라도 돼요. 둘 다 고르면 신청자 화면에 결제 링크 버튼이 먼저, 계좌가 그 아래 보여요)</p>' +
      '<label class="ck"><input type="checkbox" name="pm_link"' + (/^link/.test(c.pay_mode) ? ' checked' : '') + '> 결제 링크 (네이버 예약 등)</label>' +
      '<label>결제 링크 (https://로 시작) <input name="plink" maxlength="300" inputmode="url" value="' + esc(c.pay_link) + '"></label>' +
      '<label class="ck"><input type="checkbox" name="pm_acct"' + (/account_hold|link_account/.test(c.pay_mode) ? ' checked' : '') + '> 계좌 입금 (아래 참가비 계좌)</label>' +
      '<label>결제 대기 시간(분), 신청 직후 <input type="number" name="hold" min="5" max="1440" value="' + c.hold_minutes + '"></label>' +
      '<label>결제 대기 시간(분), 대기에서 올라온 사람 <input type="number" name="promote" min="5" max="1440" value="' + c.promote_minutes + '"></label>' +
      '<label class="ck"><input type="radio" name="pconf" value="now"' + (!hold ? ' checked' : '') + '> 계좌 안내만: 신청하면 바로 확정</label></fieldset>' +
      '<fieldset class="opa-fs"><legend>취소 규칙</legend>' +
      '<label class="ck"><input type="radio" name="cmode" value="day_before"' + (c.cancel_mode === 'day_before' ? ' checked' : '') + '> 이용 전날 23:59까지 무료, 이용 당일 취소 불가</label>' +
      '<label class="ck"><input type="radio" name="cmode" value="hours"' + (c.cancel_mode !== 'day_before' ? ' checked' : '') + '> 시작 몇 시간 전까지 무료, 그 뒤는 늦은 취소비</label>' +
      '<label>무료 취소 마감 (시작 몇 시간 전) <input type="number" name="hours" min="0" max="72" value="' + c.cancel_hours + '"></label>' +
      '<label>늦은 취소비(원) <input type="number" name="late" min="0" max="100000" step="1000" value="' + c.late_fee_won + '"></label></fieldset>' +
      '<label>새 모임 기본 정원 <input type="number" name="cap" min="1" max="100" value="' + c.default_capacity + '"></label>' +
      '<label>최소 인원 (0이면 표시 안 함) <input type="number" name="min" min="0" max="100" value="' + c.min_players + '"></label>' +
      '<label class="ck"><input type="checkbox" name="names"' + (c.show_names ? ' checked' : '') + '> 이름 공개 (홍*동처럼 가려서)</label>' +
      '<button class="btn sm">저장</button></form>' +
      '<h3>참가비 계좌</h3><p class="small">확정된 사람(결제 대기에서 계좌 입금을 받으면 결제 대기 중인 사람도)에게만 보여요. 결제 대기 방법이 결제 링크뿐이면 보이지 않아요. 비우고 저장하면 안내가 사라져요.</p>' +
      '<form class="opa-f col" id="f-pay"><label>은행 <input name="bank" maxlength="30" value="' + esc(p.bank) + '"></label>' +
      '<label>계좌번호 (숫자와 -) <input name="acct" maxlength="40" inputmode="numeric" value="' + esc(p.account) + '"></label>' +
      '<label>예금주 <input name="holder" maxlength="30" value="' + esc(p.holder) + '"></label>' +
      '<label>참가비(원) <input type="number" name="fee" min="0" step="1000" value="' + esc(p.fee_won == null ? '' : p.fee_won) + '"></label>' +
      '<label>안내 한 줄 <input name="note" maxlength="100" value="' + esc(p.note || '입금자명은 신청한 이름으로 해 주세요') + '"></label>' +
      '<button class="btn sm">계좌 저장</button></form>';
    document.getElementById('f-set').onsubmit = function (ev) { ev.preventDefault(); var f = ev.target;
      var ph = (f.querySelector('[name=pconf]:checked') || {}).value === 'hold', pl = val(f, 'pm_link'), pa = val(f, 'pm_acct');
      if (ph && !pl && !pa) { alert('결제 대기로 받을 방법을 하나 이상 골라 주세요.'); return; }
      if (ph && pl && !/^https:\/\/\S+$/.test(val(f, 'plink'))) { alert('결제 링크 주소를 https://로 시작하게 넣어 주세요.'); return; }
      var pmode = !ph ? 'account' : pl && pa ? 'link_account' : pl ? 'link' : 'account_hold';
      rpc('op_admin_settings', { p_key: KEY, p_cancel_hours: num(val(f, 'hours')), p_late_fee: num(val(f, 'late')), p_default_capacity: num(val(f, 'cap')), p_min_players: num(val(f, 'min')), p_show_names: val(f, 'names'),
        p_cancel_mode: (f.querySelector('[name=cmode]:checked') || {}).value, p_pay_mode: pmode, p_pay_link: val(f, 'plink'),
        p_hold_minutes: num(val(f, 'hold')), p_promote_minutes: num(val(f, 'promote')) })
        .then(function () { return rpc('op_admin_me', { p_key: KEY }); }).then(function (j) { ME = j; drawSet(); alert('저장했어요.'); }).catch(fail); };
    document.getElementById('f-pay').onsubmit = function (ev) { ev.preventDefault(); var f = ev.target;
      rpc('op_admin_pay_save', { p_key: KEY, p_bank: val(f, 'bank'), p_account: val(f, 'acct'), p_holder: val(f, 'holder'), p_fee: num(val(f, 'fee')), p_note: val(f, 'note') })
        .then(function () { return rpc('op_admin_me', { p_key: KEY }); }).then(function (j) { ME = j; drawSet(); alert('저장했어요.'); }).catch(fail); };
  }

  // ----- 관리자 (대표만) -----
  function drawAdmins(once) {
    rpc('op_admin_admins', { p_key: KEY }).then(function (a) {
      body().innerHTML = (once || '') + '<p class="small">관리자는 모임과 명단만, 설정은 대표만 바꿀 수 있어요. 회수한 링크는 바로 막혀요.</p>' +
        '<div class="opa-tw"><table class="opa-t"><thead><tr><th>이름</th><th>역할</th><th>만든 사람</th><th>만든 날</th><th>상태</th><th></th></tr></thead><tbody>' +
        a.map(function (x) { return '<tr class="' + (x.revoked_at ? 'off' : '') + '"><td class="k">' + esc(x.name) + (x.me ? ' (나)' : '') + '</td><td>' + (x.role === 'owner' ? '대표' : '관리자') + '</td><td data-l="만든 사람">' + esc(x.created_by) + '</td><td data-l="만든 날">' + kst(x.created_at) + '</td><td>' + (x.revoked_at ? '회수 ' + kst(x.revoked_at) : '사용 중') + '</td><td class="act">' +
          (!x.revoked_at && x.role === 'staff' ? '<button type="button" data-rv="' + x.id + '">회수</button> <button type="button" data-tf="' + x.id + '">대표 넘기기</button>' : '') + '</td></tr>'; }).join('') + '</tbody></table></div>' +
        '<h3>관리자 추가</h3><form class="opa-f" id="f-add"><label>이름 (예: 방장 민수) <input name="name" maxlength="30" required></label><button class="btn sm">추가하고 링크 만들기</button></form>';
      document.getElementById('f-add').onsubmit = function (ev) { ev.preventDefault();
        rpc('op_admin_admin_add', { p_key: KEY, p_name: val(ev.target, 'name') }).then(function (r) { drawAdmins(oneTimeLink(r.name + '님 관리 링크', r.key, 'admin.html')); }).catch(fail); };
      body().querySelectorAll('[data-rv]').forEach(function (b) { b.onclick = function () { if (!confirm('이 관리자의 링크를 회수할까요? 바로 막혀요.')) return;
        rpc('op_admin_admin_revoke', { p_key: KEY, p_admin: +b.dataset.rv }).then(function () { drawAdmins(); }).catch(fail); }; });
      body().querySelectorAll('[data-tf]').forEach(function (b) { b.onclick = function () { if (!confirm('대표 관리자를 이 사람에게 넘길까요? 나는 관리자 역할이 되고, 설정, 관리자, 수정 기록 탭을 못 봐요.')) return;
        rpc('op_admin_owner_transfer', { p_key: KEY, p_admin: +b.dataset.tf }).then(function () { tab = 'week'; adminInit(); }).catch(fail); }; });
    }).catch(fail);
  }

  // ----- 수정 기록 -----
  // 수정 기록의 이전 값/새 값을 한국어로 (내부 이름 대신)
  var AK = { contact_phone: '연락처 전화', contact_kakao: '연락처 카카오톡', contact_insta: '연락처 인스타그램', date: '날짜', play_date: '날짜', weekday: '요일', start: '시작', start_time: '시작', end: '끝', end_time: '끝', level: '레벨', capacity: '정원', fee_won: '참가비',
    active: '사용', status: '상태', paid: '입금/결제 확인', late_fee_paid: '취소비 받음', bank: '은행', account: '계좌', holder: '예금주', note: '안내', notice: '공지', paused: '신청 막기',
    name: '이름', role: '역할', owner: '대표', court_id: '코트', cancel_hours: '무료 취소 (시간 전)', late_fee_won: '늦은 취소비', default_capacity: '기본 정원', min_players: '최소 인원',
    show_names: '이름 공개', cancel_mode: '취소 규칙', pay_mode: '결제 방식', pay_link: '결제 링크', hold_minutes: '결제 대기(분)', promote_minutes: '대기자 결제 시간(분)', cleared_signups: '정리된 신청' };
  var AV = { status: { open: '열림', closed: '신청 막힘', cancelled: '취소', hold: '결제 대기', confirmed: '확정', waiting: '대기', attended: '참석', noshow: '노쇼', late_cancel: '늦은 취소' },
    role: { owner: '대표', staff: '관리자' }, cancel_mode: { hours: '시간 기준', day_before: '전날 23:59까지' }, pay_mode: { account: '계좌 안내', link: '결제 링크', account_hold: '계좌 + 결제 대기', link_account: '결제 링크 + 계좌' } };
  var AHIDE = { id: 1, created_at: 1, updated_at: 1, template_id: 1, purged: 1, edited: 1 };
  function fmtOne(k, x) {
    if (x == null || x === '') return '없음';
    if (typeof x === 'boolean') return /^(active|show_names|paused)$/.test(k) ? (x ? '켬' : '끔') : (x ? '예' : '아니오');
    if (AV[k] && AV[k][x]) return AV[k][x];
    if (k === 'weekday') return WD[x - 1] || x;
    if (/^(start|end)(_time)?$/.test(k)) return String(x).slice(0, 5);
    if (/fee_won$/.test(k)) return won(x);
    return typeof x === 'object' ? JSON.stringify(x) : x;
  }
  function fmtVal(v) {
    if (v == null) return '';
    if (typeof v !== 'object') return esc(v);
    return Object.keys(v).filter(function (k) { return !AHIDE[k] && !/^final_/.test(k); }).map(function (k) { return esc(AK[k] || k) + ': ' + esc(fmtOne(k, v[k])); }).join(', ');
  }
  function mo(t) { return String(t == null ? '' : t).replace(/칸/g, '모임'); }   // DB 기록 이름의 옛 말(칸)을 화면에서만 모임으로
  function auditTable(a, withCourt) {
    return '<div class="opa-tw"><table class="opa-t"><thead><tr><th>시각</th>' + (withCourt ? '<th>코트</th>' : '') + '<th>누가</th><th>무엇을</th><th>대상</th><th>이전 값</th><th>새 값</th></tr></thead><tbody>' +
      a.map(function (x) { return '<tr><td class="k">' + kst(x.at) + '</td>' + (withCourt ? '<td>' + esc(x.court_id) + '</td>' : '') + '<td>' + esc(x.actor) + '</td><td>' + esc(mo(x.action)) + '</td><td>' + esc(mo(x.target)) + '</td><td data-l="이전">' + fmtVal(x.old_value) + '</td><td data-l="새 값">' + fmtVal(x.new_value) + '</td></tr>'; }).join('') +
      '</tbody></table></div>';
  }
  function drawAudit(filter) {
    Promise.all([rpc('op_admin_admins', { p_key: KEY }), rpc('op_admin_audit', { p_key: KEY, p_admin: filter || null, p_limit: 300 })]).then(function (r) {
      body().innerHTML = '<p class="small">최근 것부터. 1년 지나면 지워져요. 명단 기록에는 신청자 이름 없이 모임과 순서 번호만 남아요.</p><label>관리자별 <select id="f-aud"><option value="">모두</option>' +
        r[0].map(function (x) { return '<option value="' + x.id + '"' + (x.id === filter ? ' selected' : '') + '>' + esc(x.name) + '</option>'; }).join('') + '</select></label>' + auditTable(r[1], false);
      document.getElementById('f-aud').onchange = function (ev) { drawAudit(ev.target.value ? +ev.target.value : null); };
    }).catch(fail);
  }

  // ================= SY 전용 화면 =================
  function siteInit(once) {
    rpc('op_site_courts', { p_site: KEY }).then(function (cs) {
      var have = {}; cs.forEach(function (c) { have[c.court_id] = 1; });
      var opts = (C.choices || []).filter(function (x) { return !have[x.id]; }).map(function (x) { return '<option value="' + esc(x.id) + '" data-name="' + esc(x.name) + '">' + esc(x.name) + ' (' + esc(x.region) + ', ' + esc(x.id) + ')</option>'; }).join('');
      M.innerHTML = '<div class="opa-who">SY 전용 화면 | 이 주소를 다른 사람에게 보내지 마세요.</div>' + (once || '') +
        '<h2>코트 추가</h2><form class="opa-f" id="f-court"><label>코트 <select name="court" required>' + opts + '</select></label><label>대표 관리자 이름 <input name="owner" maxlength="30" required></label><button class="btn sm">추가하고 대표 링크 만들기</button></form>' +
        '<p class="small">신청 화면(openplay/코트id.html)은 _build/openplay.json의 courts에 넣고 빌드해야 생겨요. 새 코트는 이름 공개(가운데 가림)가 켜진 상태로 시작해요.</p>' +
        '<h2>코트별 관리자</h2>' + (cs.length ? cs.map(function (c) {
          return '<section class="opa-s"><h3>' + esc(c.name) + ' <small>(' + esc(c.court_id) + ')</small> <span class="st">' + (c.active ? '사용 중' : '꺼짐') + '</span></h3>' +
            '<div class="opa-tw"><table class="opa-t"><tbody>' + c.admins.map(function (x) { return '<tr class="' + (x.revoked_at ? 'off' : '') + '"><td>' + esc(x.name) + '</td><td>' + (x.role === 'owner' ? '대표' : '관리자') + '</td><td>' + kst(x.created_at) + '</td><td>' + (x.revoked_at ? '회수 ' + kst(x.revoked_at) : '<button type="button" data-srv="' + x.id + '">회수</button>') + '</td></tr>'; }).join('') + '</tbody></table></div>' +
            '<form class="opa-f" data-owner="' + esc(c.court_id) + '"><label>대표 새로 지정 (지금 대표는 관리자로 바뀜) <input name="owner" maxlength="30" required></label><button class="btn sm">새 대표 링크 만들기</button></form>' +
            '<p><button type="button" data-act="' + esc(c.court_id) + '" data-on="' + (c.active ? '0' : '1') + '">' + (c.active ? '모집판 끄기 (계좌 정보 삭제)' : '모집판 다시 켜기') + '</button></p></section>';
        }).join('') : '<p class="small">등록된 코트가 없어요.</p>') +
        '<h2>전체 수정 기록</h2><label>코트 <select id="f-sa"><option value="">모두</option>' + cs.map(function (c) { return '<option value="' + esc(c.court_id) + '">' + esc(c.name) + '</option>'; }).join('') + '</select></label><div id="sa"></div>';
      document.getElementById('f-court').onsubmit = function (ev) { ev.preventDefault(); var f = ev.target, o = f.elements.court.selectedOptions[0];
        if (!o) return;
        rpc('op_site_court_add', { p_site: KEY, p_court: o.value, p_name: o.dataset.name, p_owner: val(f, 'owner') }).then(function (r) { siteInit(oneTimeLink(o.dataset.name + ' 대표 관리 링크', r.key, 'admin.html')); }).catch(fail); };
      M.querySelectorAll('[data-owner]').forEach(function (f) { f.onsubmit = function (ev) { ev.preventDefault();
        rpc('op_site_owner_new', { p_site: KEY, p_court: f.dataset.owner, p_owner: val(f, 'owner') }).then(function (r) { siteInit(oneTimeLink(f.dataset.owner + ' 새 대표 관리 링크', r.key, 'admin.html')); }).catch(fail); }; });
      M.querySelectorAll('[data-srv]').forEach(function (b) { b.onclick = function () { if (!confirm('이 링크를 회수할까요? 바로 막혀요.')) return;
        rpc('op_site_admin_revoke', { p_site: KEY, p_admin: +b.dataset.srv }).then(function () { siteInit(); }).catch(fail); }; });
      M.querySelectorAll('[data-act]').forEach(function (b) { b.onclick = function () { var on = b.dataset.on === '1';
        if (!on && !confirm('이 코트의 모집판을 끌까요? 신청 화면이 "지금 신청을 받을 수 없어요"로 바뀌고 계좌 정보가 지워져요.')) return;
        rpc('op_site_court_active', { p_site: KEY, p_court: b.dataset.act, p_active: on }).then(function () { siteInit(); }).catch(fail); }; });
      var sa = function (cid) { rpc('op_site_audit', { p_site: KEY, p_court: cid || null, p_limit: 300 }).then(function (a) { document.getElementById('sa').innerHTML = auditTable(a, true); }).catch(fail); };
      document.getElementById('f-sa').onchange = function (ev) { sa(ev.target.value); }; sa('');
    }).catch(function (e) { M.innerHTML = '<p class="warn">' + esc(ERR[e.code] || ERR.net) + '</p>'; });
  }
  if (C.kind === 'site') siteInit(); else adminInit();
})();
