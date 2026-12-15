// 오픈플레이 모집판 신청 화면 (openplay/<id>.html, en/openplay/<id>.html)
// Supabase 함수(op_week, op_signup, op_cancel)만 부른다. 신청자 목록(가운데 가린 이름)과 계좌는 함수 응답으로 받아 화면에서만 그린다.
// localStorage에는 기기 토큰과 내가 쓴 이름/성별/레벨/DUPR만 둔다 (다음 신청 때 자동으로 채움) (계좌는 저장하지 않음).
(function () {
  'use strict';
  var C = window.OPCFG || {}, ko = C.lang !== 'en';
  var T = ko ? {
    wd: ['월', '화', '수', '목', '금', '토', '일'], ppl: '명', male: '남', female: '여', f: '여', m: '남',
    full: '마감', wait: '대기', closed: '신청 받지 않음', cancelled: '취소(코트 사정)', started: '시작함', paused: '지금은 신청을 잠시 받지 않아요.',
    waitOpen: function (n, m) { return '정원 마감, 대기 ' + n + '/' + m; },
    minNeed: function (m, k) { return '최소 ' + m + '명, ' + k + '명 더 모이면 진행'; }, minOk: function (m) { return '최소 ' + m + '명 모임'; },
    confirmed: '확정', order: function (n) { return n + '번째'; }, waitNo: function (n) { return '대기 ' + n + '번'; },
    late: function (w) { return '늦은 취소 (늦은 취소비 ' + w + ')'; }, courtCancel: '코트 사정으로 취소된 칸이에요',
    cancel: '취소', mine: '내 신청', names: function (n) { return '신청자 ' + n + '명 보기'; },
    rule: function (h, w) { return '시작 ' + h + '시간 전까지 무료 취소, 그 뒤 취소는 늦은 취소비 ' + w + '이에요. 대기 중일 때는 언제 취소해도 무료예요.'; },
    ruleFree: function (h) { return '시작 ' + h + '시간 전까지 무료 취소예요.'; },
    won: function (n) { return n.toLocaleString('ko-KR') + '원'; },
    pick: '칸을 골라 주세요', apply: function (n) { return '신청하기 (' + n + '칸)'; }, update: '내 정보 고치기',
    askCancel: '이 칸 신청을 취소할까요?',
    askLate: function (h, w) { return '시작 ' + h + '시간 안이라 늦은 취소로 기록돼요. 늦은 취소비 ' + w + '은 코트에 직접 내 주세요. 취소할까요?'; },
    r: { confirmed: '확정', waiting: '대기', updated: '정보 고침', full: '마감되어 신청 못 함', closed: '신청 받지 않는 칸', started: '이미 시작한 칸', limit: '하루 10칸까지만 신청할 수 있어요' },
    err: { nickname: '이름은 2~12자로, 링크나 전화번호 없이 써 주세요.', gender: '성별을 골라 주세요.', level: '레벨을 골라 주세요.', dupr: 'DUPR은 비우거나 숫자(예: 3.25)로 써 주세요.',
      consent: '안내에 동의해 주세요.', device: '이 브라우저에서는 신청할 수 없어요.', sessions: '칸을 다시 골라 주세요.', not_yours: '이 기기에서 한 신청만 취소할 수 있어요.',
      not_active: '이미 취소된 신청이에요.', started: '이미 시작한 칸은 취소할 수 없어요.', no_court: '지금 신청을 받지 않는 코트예요.', net: '연결이 안 돼요. 잠시 뒤 다시 해 주세요.' },
    payTitle: '참가비 입금 안내', confFor: '확정된 칸', lateFor: '늦은 취소한 칸', payLate: '늦은 취소비 입금 안내', bank: '은행', acct: '계좌번호', holder: '예금주', fee: '참가비', lateFee: '늦은 취소비',
    copy: '복사', copied: '복사됨', payWait: '확정되면 입금 계좌가 보여요.', done: '신청 결과', share: '신청 내용 복사 (카톡에 붙여넣기)',
    shareTxt: function (s) { return s + ' 신청했어요'; }, empty: '아직 올라온 일정이 없어요.', mineEmpty: ''
  } : {
    wd: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], ppl: '', male: 'M', female: 'F', f: 'F', m: 'M',
    full: 'Full', wait: 'Waitlist', closed: 'Not taking sign-ups', cancelled: 'Cancelled (court)', started: 'Started', paused: 'Sign-ups are paused for now.',
    waitOpen: function (n, m) { return 'Full, waitlist ' + n + '/' + m; },
    minNeed: function (m, k) { return 'Min ' + m + ' players, ' + k + ' more needed'; }, minOk: function (m) { return 'Min ' + m + ' players reached'; },
    confirmed: 'Confirmed', order: function (n) { return 'No. ' + n; }, waitNo: function (n) { return 'Waitlist ' + n; },
    late: function (w) { return 'Late cancellation (fee ' + w + ')'; }, courtCancel: 'This slot was cancelled by the court',
    cancel: 'Cancel', mine: 'My sign-ups', names: function (n) { return 'See ' + n + ' signed up'; },
    rule: function (h, w) { return 'Free cancellation until ' + h + ' hours before the start. Later cancellations carry a ' + w + ' late fee. Leaving the waitlist is always free.'; },
    ruleFree: function (h) { return 'Free cancellation until ' + h + ' hours before the start.'; },
    won: function (n) { return n.toLocaleString('en-US') + ' won'; },
    pick: 'Pick a time slot', apply: function (n) { return 'Sign up (' + n + ')'; }, update: 'Update my details',
    askCancel: 'Cancel this sign-up?',
    askLate: function (h, w) { return 'It is less than ' + h + ' hours before the start, so this counts as a late cancellation. Please pay the ' + w + ' late fee to the court directly. Cancel?'; },
    r: { confirmed: 'Confirmed', waiting: 'Waitlist', updated: 'Details updated', full: 'Full, not signed up', closed: 'Not taking sign-ups', started: 'Already started', limit: 'You can sign up for up to 10 slots a day' },
    err: { nickname: 'Enter a name of 2 to 12 characters, without links or phone numbers.', gender: 'Choose your gender.', level: 'Choose your level.', dupr: 'Leave DUPR empty or enter a number such as 3.25.',
      consent: 'Please agree to the notice.', device: 'Sign-ups do not work in this browser.', sessions: 'Please pick the slots again.', not_yours: 'You can only cancel sign-ups made on this device.',
      not_active: 'This sign-up is already cancelled.', started: 'A slot that has started cannot be cancelled.', no_court: 'This court is not taking sign-ups.', net: 'Could not connect. Please try again shortly.' },
    payTitle: 'Paying the fee', confFor: 'Confirmed', lateFor: 'Late cancellation', payLate: 'Paying the late fee', bank: 'Bank', acct: 'Account', holder: 'Account holder', fee: 'Fee', lateFee: 'Late fee',
    copy: 'Copy', copied: 'Copied', payWait: 'The account for the fee appears once you are confirmed.', done: 'Result', share: 'Copy my sign-up (to paste in KakaoTalk)',
    shareTxt: function (s) { return 'Signed up: ' + s; }, empty: 'No sessions posted yet.', mineEmpty: ''
  };
  var LV_DUPR = { '초급': '2.0~2.5', '초중급': '2.5~3.0', '중급': '3.0~3.5', '중상급': '3.5~4.0', '상급': '4.0~' };
  function lvOpt(x) { return lv(x) + (LV_DUPR[x] ? ' (' + LV_DUPR[x] + ')' : ''); }
  var LV_EN = { '초급': 'Beginner', '초중급': 'Advanced beginner', '중급': 'Intermediate', '중상급': 'Upper intermediate', '상급': 'Advanced', '올레벨': 'All levels', '전체': 'All levels' };
  function lv(x) { return ko ? x : (LV_EN[x] ? LV_EN[x] + ' (' + x + ')' : x); }
  var $ = function (id) { return document.getElementById(id); };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ls(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function device() {
    var t = ls('op_device');
    if (!t || !/^[A-Za-z0-9_-]{20,100}$/.test(t)) {
      var a = new Uint8Array(24); (window.crypto || window.msCrypto).getRandomValues(a);
      t = btoa(String.fromCharCode.apply(null, a)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
      ls('op_device', t);
    }
    return t;
  }
  function rpc(fn, body) {
    var h = { 'Content-Type': 'application/json', apikey: C.key };
    if (/^eyJ/.test(C.key)) h.Authorization = 'Bearer ' + C.key;   // 예전 anon 키(JWT)일 때만
    var ctl = window.AbortController ? new AbortController() : null, tm = ctl && setTimeout(function () { ctl.abort(); }, 10000);
    return fetch(C.url + '/rest/v1/rpc/' + fn, { method: 'POST', headers: h, body: JSON.stringify(body), signal: ctl && ctl.signal })
      .then(function (r) { if (tm) clearTimeout(tm); return r.json().catch(function () { return null; }).then(function (j) {
        if (!r.ok) { var e = new Error((j && j.message) || 'net'); e.code = (j && j.message) || 'net'; e.http = r.status; throw e; } return j; }); });
  }

  // ---------- 예시 화면 (sample): 서버에 아무것도 보내지 않고 이 탭 안에서만 신청/취소를 흉내 낸다 ----------
  var DM = null;
  var SAMPLE_NAMES = ko ? ['김민준', '이서연', '박지훈', '최수아', '정도윤', '강하은', '조현우', '윤지민', '장서준', '임예린', '한승민', '오유진']
    : ['Minjun Kim', 'Seoyeon Lee', 'Jihoon Park', 'Sua Choi', 'Doyun Jung', 'Haeun Kang', 'Hyunwoo Cho', 'Jimin Yoon', 'Seojun Jang', 'Yerin Lim', 'Seungmin Han', 'Yujin Oh'];
  function mask(n) { n = String(n); var c = Array.from(n); return c.length <= 1 ? n : c.length === 2 ? c[0] + '*' : c[0] + new Array(c.length - 1).join('*') + c[c.length - 1]; }
  function demoState() {
    if (DM) return DM;
    var smp = C.sample, today = new Date(Date.now() + 9 * 3600000).toISOString().slice(0, 10);
    var t0 = new Date(today + 'T00:00:00Z'), dow = (t0.getUTCDay() + 6) % 7, sess = [], base = {}, id = 1000;
    for (var k = 0; k <= 13 - dow; k++) {
      var d = new Date(t0.getTime() + k * 86400000), wd = (d.getUTCDay() + 6) % 7 + 1, ds = d.toISOString().slice(0, 10);
      smp.slots.forEach(function (x) {
        if (x.wd !== wd) return;
        var s = { session_id: ++id, play_date: ds, start_time: x.start + ':00', end_time: x.end + ':00', level: x.level, capacity: x.cap, fee_won: x.fee, status: 'open',
          wait_max: Math.ceil(x.cap / 2), starts_at: ds + 'T' + x.start + ':00+09:00' };
        var n = k + dow < 7 ? x.n : Math.floor(x.n / 2);
        base[s.session_id] = []; for (var j = 0; j < n; j++) base[s.session_id].push({ nickname: SAMPLE_NAMES[(j * 7 + x.wd * 3 + +x.start.slice(0, 2)) % SAMPLE_NAMES.length], gender: j < (x.f || 0) * n / Math.max(x.n, 1) ? 'F' : 'M', seq: j });
        sess.push(s);
      });
    }
    var saved = []; try { saved = JSON.parse(sessionStorage.getItem('op_demo_' + C.court) || '[]'); } catch (e) {}
    DM = { today: today, sess: sess, base: base, mine: saved.filter(function (m) { return base[m.session_id]; }), seq: 100 };
    DM.mine.forEach(function (m) { DM.seq = Math.max(DM.seq, m.seq + 1); });
    return DM;
  }
  function demoSave() { try { sessionStorage.setItem('op_demo_' + C.court, JSON.stringify(DM.mine)); } catch (e) {} }
  function demoLive(st) { return /^(confirmed|waiting)$/.test(st); }
  function demoList(sid) {   // 확정과 대기를 이어서 센 순서
    var L = DM.base[sid].map(function (x) { return { nickname: x.nickname, gender: x.gender, seq: x.seq }; })
      .concat(DM.mine.filter(function (m) { return m.session_id === sid && demoLive(m.status); }));
    return L.sort(function (a, b) { return a.seq - b.seq; });
  }
  function demoWeek() {
    var st = demoState(), names = [], mine = [], conf = [], late = [];
    var sessions = st.sess.map(function (s) {
      var L = demoList(s.session_id), cap = s.capacity, c = L.slice(0, cap), m = c.filter(function (x) { return x.gender === 'M'; }).length;
      L.forEach(function (x, k) { names.push({ session_id: s.session_id, ord: k + 1, nickname: mask(x.nickname), gender: x.gender, waiting: k >= cap });
        if (x.signup_id) { x.status = k < cap ? 'confirmed' : 'waiting'; } });
      return Object.assign({}, s, { confirmed: c.length, waiting: Math.max(0, L.length - cap), male: m, female: c.length - m });
    });
    st.mine.forEach(function (x) {
      var s = st.sess.filter(function (y) { return y.session_id === x.session_id; })[0], L = demoList(x.session_id), o = L.indexOf(x) + 1;
      mine.push({ signup_id: x.signup_id, session_id: x.session_id, status: x.status, nickname: x.nickname, gender: x.gender, session_status: 'open', cancel_by: null, order: o || null, wait_no: x.status === 'waiting' ? o - s.capacity : null });
      if (x.status === 'confirmed') conf.push(x.session_id); if (x.status === 'late_cancel') late.push(x.session_id);
    });
    demoSave();
    var p = C.sample.pay;
    return { court: { court_id: C.court, name: C.name, notice: C.sample.notice || '', paused: false, cancel_hours: 3, late_fee_won: 5000, min_players: C.sample.min == null ? 4 : C.sample.min, show_names: true,
        levels: ['초급', '초중급', '중급', '중상급', '상급'], pay_set: true },
      today: st.today, sessions: sessions, names: names, mine: mine,
      pay: conf.length || late.length ? { bank: p.bank, account: p.account, holder: p.holder, fee_won: p.fee_won, note: '입금자명은 신청한 이름으로 해 주세요', late_fee_won: 5000, confirmed_sessions: conf, late_sessions: late } : null };
  }
  function demo(fn, b) {
    var st = demoState();
    if (fn === 'op_week') return demoWeek();
    if (fn === 'op_signup') {
      if (!/^\S.{0,10}\S$/.test(b.p_nickname) || /https?:|www\.|\d{7}/.test(b.p_nickname)) { var e = new Error('nickname'); e.code = 'nickname'; throw e; }
      var res = b.p_sessions.map(function (sid) {
        var s = st.sess.filter(function (y) { return y.session_id === sid; })[0];
        var cur = st.mine.filter(function (m) { return m.session_id === sid && demoLive(m.status); })[0];
        if (cur) { cur.nickname = b.p_nickname; cur.gender = b.p_gender; return { session_id: sid, result: 'updated' }; }
        if (Date.now() >= new Date(s.starts_at).getTime()) return { session_id: sid, result: 'started' };
        var L = demoList(sid);
        if (L.length >= s.capacity + s.wait_max) return { session_id: sid, result: 'full' };
        var x = { signup_id: st.seq + 5000, session_id: sid, seq: st.seq++, nickname: b.p_nickname, gender: b.p_gender, status: L.length < s.capacity ? 'confirmed' : 'waiting' };
        st.mine.push(x);
        return { session_id: sid, result: x.status, signup_id: x.signup_id, order: L.length + 1, wait_no: x.status === 'waiting' ? L.length + 1 - s.capacity : null };
      });
      var w = demoWeek(); return { results: res, pay: w.pay, mine: w.mine };
    }
    if (fn === 'op_cancel') {
      var x = st.mine.filter(function (m) { return m.signup_id === b.p_signup; })[0];
      var s2 = st.sess.filter(function (y) { return y.session_id === x.session_id; })[0];
      var lt = x.status === 'confirmed' && Date.now() > new Date(s2.starts_at).getTime() - 3 * 3600000;
      x.status = lt ? 'late_cancel' : 'cancelled';
      var w2 = demoWeek(); return { status: x.status, late_fee_won: lt ? 5000 : null, pay: w2.pay, mine: w2.mine };
    }
  }
  function api(fn, body) {
    if (C.sample) { try { return Promise.resolve(demo(fn, body)); } catch (e) { return Promise.reject(e); } }
    return rpc(fn, body);
  }
  function ga(name, p) { try { if (window.gtag) window.gtag('event', name, p); } catch (e) {} }

  var D = null, sel = {}, gender = null, dev = null;
  function startOf(s) { return new Date(s.starts_at).getTime(); }
  function slotName(s) {
    var d = new Date(s.play_date + 'T00:00:00'), wd = T.wd[(d.getDay() + 6) % 7];
    return wd + ' ' + (d.getMonth() + 1) + '/' + d.getDate() + ' ' + lv(s.level) + ' ' + s.start_time.slice(0, 5) + '-' + s.end_time.slice(0, 5);
  }
  function mineFor(sid) {
    var out = null;
    (D.mine || []).forEach(function (m) {
      if (m.session_id !== sid) return;
      var live = /^(confirmed|waiting|attended|noshow)$/.test(m.status);
      if (!out || live || (m.status === 'late_cancel' && !/^(confirmed|waiting|attended|noshow)$/.test(out.status))) out = m;
    });
    return out;
  }
  function live(m) { return m && /^(confirmed|waiting|attended|noshow)$/.test(m.status); }
  function state(s) {
    if (s.status === 'cancelled') return 'cancelled';
    if (Date.now() >= startOf(s)) return 'started';
    if (s.status === 'closed' || D.court.paused) return 'closed';
    if (s.confirmed >= s.capacity && s.waiting >= s.wait_max) return 'full';
    if (s.confirmed >= s.capacity) return 'wait';
    return 'open';
  }
  function mineLabel(m, s) {
    if (!m) return '';
    if (s.status === 'cancelled' && m.cancel_by === 'court') return '<p class="op-me cx">' + T.courtCancel + '</p>';
    if (m.status === 'late_cancel') return '<p class="op-me late">' + esc(T.late(T.won(D.court.late_fee_won))) + '</p>';
    if (!live(m)) return '';
    var lab = m.status === 'waiting' ? T.waitNo(m.wait_no) + ' (' + T.order(m.order) + ')' : T.confirmed + ' ' + T.order(m.order);
    var btn = /^(confirmed|waiting)$/.test(m.status) && Date.now() < startOf(s) ? ' <button type="button" class="op-cx" data-cancel="' + m.signup_id + '">' + T.cancel + '</button>' : '';
    return '<p class="op-me ' + (m.status === 'waiting' ? 'w' : 'ok') + '">' + T.mine + ': ' + esc(lab) + btn + '</p>';
  }
  function minLine(s, st) {   // 최소 인원 안내 (확정 인원 기준, 자동 취소 없음)
    var mn = D.court.min_players || 0;
    if (!mn || mn > s.capacity || st === 'cancelled' || st === 'started') return '';
    return s.confirmed < mn ? '<span class="op-min need">' + esc(T.minNeed(mn, mn - s.confirmed)) + '</span>' : '<span class="op-min ok">' + esc(T.minOk(mn)) + '</span>';
  }
  function slotHtml(s) {
    var st = state(s), m = mineFor(s.session_id), mine = live(m);
    var pct = Math.min(100, Math.round(100 * s.confirmed / s.capacity));
    var badge = { full: T.full + (s.waiting ? ', ' + T.wait + ' ' + s.waiting + T.ppl : ''), wait: T.waitOpen(s.waiting, s.wait_max), closed: T.closed, cancelled: T.cancelled, started: T.started }[st] || '';
    var can = !mine && (st === 'open' || st === 'wait');
    var names = (D.names || []).filter(function (n) { return n.session_id === s.session_id; });
    var list = D.court.show_names && names.length && st !== 'cancelled' ? '<details class="op-nl"><summary>' + esc(T.names(names.length)) + '</summary><div data-nosnippet>' +
      names.map(function (n) { return '<p' + (n.waiting ? ' class="w"' : '') + '>' + n.ord + '. ' + esc(m && live(m) && m.order === n.ord ? m.nickname + (ko ? ' (나)' : ' (me)') : n.nickname) + ' (' + (n.gender === 'F' ? T.f : T.m) + ')' + (n.waiting ? ' <small>' + T.wait + '</small>' : '') + '</p>'; }).join('') + '</div></details>' : '';
    return '<div class="op-slot ' + st + (sel[s.session_id] ? ' on' : '') + (mine ? ' mine' : '') + '">' +
      '<label' + (can ? '' : ' class="dis"') + '><input type="checkbox" data-sid="' + s.session_id + '"' + (sel[s.session_id] ? ' checked' : '') + (can ? '' : ' disabled') + '>' +
      '<span class="op-t"><b>' + esc(slotName(s)) + '</b>' + (s.fee_won != null ? ' <small>' + esc(T.won(s.fee_won)) + '</small>' : '') + '</span>' +
      '<span class="op-c"><b>' + s.confirmed + '/' + s.capacity + T.ppl + '</b> <small>' + T.male + ' ' + s.male + ' ' + T.female + ' ' + s.female + '</small>' + (badge ? ' <em>' + esc(badge) + '</em>' : '') + '</span>' +
      '<span class="op-bar-g"><i style="width:' + pct + '%"></i></span>' + minLine(s, st) + '</label>' + mineLabel(m, s) + list + '</div>';
  }
  function weekIdx(s) {   // 0 이번 주, 1 다음 주 (월요일 시작, 한국 날짜 기준)
    var t = new Date(D.today + 'T00:00:00'), mon = new Date(t); mon.setDate(t.getDate() - ((t.getDay() + 6) % 7));
    return (new Date(s.play_date + 'T00:00:00') - mon) / 86400000 >= 7 ? 1 : 0;
  }
  function render() {
    var c = D.court;
    var nt = (c.paused ? T.paused + ' ' : '') + (c.notice || '');
    $('op-notice').textContent = nt.trim(); $('op-notice').hidden = !nt.trim();
    $('op-rule').textContent = c.late_fee_won > 0 ? T.rule(c.cancel_hours, T.won(c.late_fee_won)) : T.ruleFree(c.cancel_hours);
    $('op-names-note').hidden = !c.show_names;
    var w = [[], []];
    D.sessions.forEach(function (s) { if (Date.now() < startOf(s) + 3 * 3600000) w[weekIdx(s)].push(s); });
    $('op-slots0').innerHTML = w[0].length ? w[0].map(slotHtml).join('') : '<p class="small">' + T.empty + '</p>';
    $('op-slots1').innerHTML = w[1].map(slotHtml).join('');
    $('op-week').hidden = false; $('op-next').hidden = !w[1].length;
    var lvSel = $('op-level'), cur = lvSel.value || (prof().level || '');
    lvSel.innerHTML = '<option value="">' + (ko ? '골라 주세요' : 'Choose') + '</option>' + c.levels.map(function (x) { return '<option value="' + esc(x) + '">' + esc(lvOpt(x)) + '</option>'; }).join('');
    lvSel.value = c.levels.indexOf(cur) >= 0 ? cur : '';
    renderPay(); $('op-form').hidden = false; button();
  }
  function renderPay() {
    var p = D.pay, box = $('op-pay');
    var waiting = (D.mine || []).some(function (m) { return m.status === 'waiting'; });
    if (!p) {
      if (waiting && D.court.pay_set) { box.innerHTML = '<p class="small">' + T.payWait + '</p>'; box.hidden = false; } else { box.hidden = true; box.innerHTML = ''; }
      return;
    }
    var conf = p.confirmed_sessions.length > 0, late = p.late_sessions.length > 0;
    var nm = function (ids) { return D.sessions.filter(function (s) { return ids.indexOf(s.session_id) >= 0; }).map(slotName).join(', '); };
    var h = '<h2>' + (conf ? T.payTitle : T.payLate) + '</h2>' + (conf ? '<p class="small">' + T.confFor + ': ' + esc(nm(p.confirmed_sessions)) + '</p>' : '') +
      (late ? '<p class="small">' + T.lateFor + ': ' + esc(nm(p.late_sessions)) + '</p>' : '') + '<dl>';
    if (p.bank) h += '<dt>' + T.bank + '</dt><dd>' + esc(p.bank) + '</dd>';
    h += '<dt>' + T.acct + '</dt><dd><span class="op-acct">' + esc(p.account) + '</span> <button type="button" class="cpy" data-copy="' + esc(p.account) + '" data-done="' + T.copied + '">' + T.copy + '</button></dd>';
    if (p.holder) h += '<dt>' + T.holder + '</dt><dd>' + esc(p.holder) + '</dd>';
    if (conf && p.fee_won != null) h += '<dt>' + T.fee + '</dt><dd>' + esc(T.won(p.fee_won)) + '</dd>';
    if (late) h += '<dt>' + T.lateFee + '</dt><dd>' + esc(T.won(p.late_fee_won)) + ' x ' + p.late_sessions.length + '</dd>';
    h += '</dl>' + (p.note ? '<p class="small">' + esc(p.note) + '</p>' : '');
    box.innerHTML = h; box.hidden = false;
  }
  function prof() { try { return JSON.parse(ls('op_profile') || '{}') || {}; } catch (e) { return {}; } }
  function myLive() { return (D.mine || []).filter(function (m) { return /^(confirmed|waiting)$/.test(m.status) && m.session_status !== 'cancelled'; }).map(function (m) { return m.session_id; }); }
  function button() {
    var n = Object.keys(sel).length, b = $('op-submit');
    b.textContent = n ? T.apply(n) : (myLive().length ? T.update : T.pick);
    b.disabled = !n && !myLive().length;
  }
  function msg(t, bad) { var m = $('op-msg'); m.textContent = t; m.className = 'op-msg' + (bad ? ' bad' : ''); }
  function load() {
    return api('op_week', { p_court: C.court, p_device: dev }).then(function (j) { D = j; $('op-loading').hidden = true; render(); });
  }
  function down() { $('op-loading').hidden = true; $('op-down').hidden = false; }

  function init() {
    if (!C.sample && (!C.url || !/^https?:\/\//.test(C.url) || !C.key)) { down(); return; }
    try { dev = device(); } catch (e) { dev = null; }
    var p = prof();
    if (p.nickname) $('op-nick').value = p.nickname;
    if (p.dupr) $('op-dupr').value = p.dupr;
    if (p.gender) setG(p.gender);
    load().catch(function (e) { if (e && e.code === 'no_court') { down(); } else down(); });
    document.addEventListener('change', function (ev) {
      var t = ev.target;
      if (t.dataset && t.dataset.sid) { if (t.checked) sel[t.dataset.sid] = 1; else delete sel[t.dataset.sid]; t.closest('.op-slot').classList.toggle('on', t.checked); button(); }
    });
    document.addEventListener('click', function (ev) {
      var t = ev.target;
      if (t.dataset && t.dataset.g) { setG(t.dataset.g); }
      if (t.dataset && t.dataset.cancel) cancel(+t.dataset.cancel);
      if (t.dataset && t.dataset.share) { copy(t.dataset.share, t); }
      if (t.dataset && t.dataset.copy && t.closest('#op-pay')) { copy(t.dataset.copy, t); }
    });
    $('op-form').addEventListener('submit', submit);
  }
  function setG(g) { gender = g; document.querySelectorAll('.op-g button').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.g === g ? 'true' : 'false'); }); }
  function copy(text, btn) {
    var ok = function () { var o = btn.textContent; btn.textContent = T.copied; setTimeout(function () { btn.textContent = o; }, 1500); };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(ok, function () {}); else { var a = document.createElement('textarea'); a.value = text; document.body.appendChild(a); a.select(); try { document.execCommand('copy'); ok(); } catch (e) {} a.remove(); }
  }
  function submit(ev) {
    ev.preventDefault();
    var nick = $('op-nick').value.trim(), level = $('op-level').value, du = $('op-dupr').value.trim();
    if (nick.length < 2 || nick.length > 12) { msg(T.err.nickname, 1); $('op-nick').focus(); return; }
    if (!gender) { msg(T.err.gender, 1); return; }
    if (!level) { msg(T.err.level, 1); $('op-level').focus(); return; }
    if (du && !/^\d(\.\d{1,3})?$/.test(du)) { msg(T.err.dupr, 1); $('op-dupr').focus(); return; }
    if (!$('op-agree').checked) { msg(T.err.consent, 1); $('op-agree').focus(); return; }
    if (!dev) { msg(T.err.device, 1); return; }
    var ids = Object.keys(sel).map(Number), n = ids.length;
    myLive().forEach(function (x) { if (ids.indexOf(x) < 0) ids.push(x); });   // 내 신청 칸도 같이 보내 이름/레벨만 고침 (순서 유지)
    if (!ids.length) return;
    $('op-submit').disabled = true; msg('...');
    api('op_signup', { p_sessions: ids, p_nickname: nick, p_gender: gender, p_level: level, p_dupr: du ? Number(du) : null, p_device: dev, p_consent: true }).then(function (j) {
      ls('op_profile', JSON.stringify({ nickname: nick, gender: gender, level: level, dupr: du }));
      var byId = {}; D.sessions.forEach(function (s) { byId[s.session_id] = s; });
      var lines = [], okNames = [];
      j.results.forEach(function (r) {
        var s = byId[r.session_id], nm = s ? slotName(s) : '#' + r.session_id;
        if (r.result === 'updated' && !sel[r.session_id]) return;
        var t = T.r[r.result] || r.result;
        if (r.result === 'confirmed') { t += ' (' + T.order(r.order) + ')'; okNames.push(nm); }
        if (r.result === 'waiting') { t = T.waitNo(r.wait_no) + ' (' + T.order(r.order) + ')'; okNames.push(nm); }
        lines.push(nm + ': ' + t);
      });
      if (n && !C.sample) ga('openplay_signup', { court_id: C.court, slots: n, confirmed: j.results.filter(function (r) { return r.result === 'confirmed'; }).length, waiting: j.results.filter(function (r) { return r.result === 'waiting'; }).length });
      sel = {};
      var m = $('op-msg'); m.className = 'op-msg';
      m.innerHTML = '<b>' + T.done + '</b><br>' + (lines.length ? lines.map(esc).join('<br>') : esc(T.r.updated)) +
        (okNames.length ? '<br><button type="button" class="op-share" data-share="' + esc(T.shareTxt(okNames.join(', '))) + '">' + T.share + '</button>' : '');
      return load();
    }).catch(function (e) { msg(T.err[e.code] || T.err.net, 1); button(); });
  }
  function cancel(id) {
    var m = (D.mine || []).filter(function (x) { return x.signup_id === id; })[0]; if (!m) return;
    var s = D.sessions.filter(function (x) { return x.session_id === m.session_id; })[0];
    var late = s && m.status === 'confirmed' && Date.now() > startOf(s) - D.court.cancel_hours * 3600000 && D.court.late_fee_won > 0;   // 대기자는 무료
    if (!window.confirm(late ? T.askLate(D.court.cancel_hours, T.won(D.court.late_fee_won)) : T.askCancel)) return;
    api('op_cancel', { p_signup: id, p_device: dev }).then(function (j) {
      if (!C.sample) ga('openplay_cancel', { court_id: C.court, late: j.status === 'late_cancel' });
      msg(j.status === 'late_cancel' ? T.late(T.won(j.late_fee_won)) : (ko ? '취소했어요.' : 'Cancelled.'));
      return load();
    }).catch(function (e) { msg(T.err[e.code] || T.err.net, 1); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
