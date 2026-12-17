// 오픈플레이 관리 화면 예시 (openplay/admin-sample.html). 코트 운영자에게 보여 주고 소유자가 눌러 보는 용도.
// op-admin.js의 서버 호출(rpc)을 이 파일의 OPMOCK이 대신 받는다. Supabase에 연결하지 않고, 바뀐 값은 이 창에만 있다가
// 새로고침하면 처음으로 돌아간다. 이름, 전화번호(010-0000-xxxx), 인원은 모두 예시 값.
(function () {
  'use strict';
  var C = window.OPCFG || {}, SAMPLES = C.samples || {};
  var ROLE_NAME = { picklezone: '피클존 코치', p316: '316 대표 (예시)' };
  var VIEWS = [];
  Object.keys(SAMPLES).forEach(function (i) {
    var n = SAMPLES[i].name || i;
    VIEWS.push([i, n + ' 대표'], [i + '-staff', n + ' 관리자(방장)']);
  });
  var raw = ''; try { raw = decodeURIComponent(location.hash.slice(1)).trim(); } catch (e) { raw = ''; }
  if (!raw && VIEWS.length) raw = VIEWS[0][0];
  var m = raw.match(/^([a-z0-9_]+?)(-staff)?$/) || [], CID = m[1], STAFF = !!m[2], SM = SAMPLES[CID];
  window.addEventListener('hashchange', function () { location.reload(); });

  var seed = 7, NS = 0;   // NS: 예시 노쇼 수 (3번까지만)
  function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
  function ri(a, b) { return a + Math.floor(rnd() * (b - a + 1)); }
  function today() { return new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10); }
  function addDays(d, n) { var x = new Date(d + 'T00:00:00Z'); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); }
  function plus6m(d) { var y = +d.slice(0, 4), mo = +d.slice(5, 7) + 6, day = +d.slice(8, 10); if (mo > 12) { mo -= 12; y++; }
    day = Math.min(day, new Date(Date.UTC(y, mo, 0)).getUTCDate()); return y + '-' + (mo < 10 ? '0' : '') + mo + '-' + (day < 10 ? '0' : '') + day; }
  function isodow(d) { return (new Date(d + 'T00:00:00Z').getUTCDay() + 6) % 7 + 1; }
  function monday(d) { return addDays(d, -(isodow(d) - 1)); }
  function t8(t) { t = String(t || ''); return t.length === 5 ? t + ':00' : t; }
  function starts(s) { return Date.parse(s.play_date + 'T' + t8(s.start_time) + '+09:00'); }
  function iso(ms) { return new Date(ms).toISOString(); }
  function clone(x) { return x == null ? x : JSON.parse(JSON.stringify(x)); }
  function err(code) { var e = new Error(code); e.code = code; throw e; }
  var WD = ['월', '화', '수', '목', '금', '토', '일'];

  // ---------- 예시 상태 ----------
  var TODAY = today(), court, pay, admins, me, templates = [], sessions = [], audit = [], nid = 1;
  var PEOPLE = [['김민준', 'M', '중급', 3.4], ['이서연', 'F', '초중급', null], ['박지호', 'M', '중상급', 3.9], ['최수아', 'F', '중급', 3.2], ['정도윤', 'M', '초급', null],
    ['강하은', 'F', '초급', null], ['조예준', 'M', '상급', 4.4], ['윤지우', 'F', '중급', 3.5], ['장서준', 'M', '초중급', 2.9], ['임하린', 'F', '중상급', 3.8],
    ['한시우', 'M', '중급', null], ['오유나', 'F', '초중급', 2.7], ['서현우', 'M', '중급', 3.3], ['신채원', 'F', '초급', null], ['권도현', 'M', '중상급', 4.0], ['황지민', 'F', '중급', 3.1]];
  function person(k) { var p = PEOPLE[k % PEOPLE.length]; return { nickname: p[0], gender: p[1], level: p[2], dupr: p[3], phone: '0100000' + String(1001 + k).slice(-4), dev: 'd' + k }; }
  function holdMode() { return /^(link|account_hold|link_account)$/.test(court.pay_mode); }
  function live(g) { return /^(hold|confirmed|waiting|attended|noshow)$/.test(g.status); }
  function seat(g) { return /^(hold|confirmed|attended|noshow)$/.test(g.status); }
  function slotName(s) { return WD[isodow(s.play_date) - 1] + ' ' + +s.play_date.slice(5, 7) + '/' + +s.play_date.slice(8, 10) + ' ' + s.level + ' ' + t8(s.start_time).slice(0, 5) + '-' + t8(s.end_time).slice(0, 5); }
  function log(action, target, oldv, newv) { audit.unshift({ id: nid++, at: iso(Date.now()), court_id: CID, actor: me.name, actor_id: me.id, action: action, target: target, old_value: oldv, new_value: newv }); }

  function sorted(s) {   // DB op__sort와 같은 순서
    var hm = holdMode();
    function grp(g) { return !live(g) ? 9 : !hm ? 0 : g.status === 'hold' ? 1 : g.status === 'waiting' ? 2 : 0; }
    function at(g) { return live(g) && hm && /^(confirmed|attended|noshow)$/.test(g.status) ? (g.reported_at || g.created_at) : g.created_at; }
    return s.signups.slice().sort(function (a, b) { return grp(a) - grp(b) || (at(a) < at(b) ? -1 : at(a) > at(b) ? 1 : a.id - b.id); });
  }
  function rebalance(s) {
    var L = sorted(s).filter(live), cap = s.capacity;
    if (!holdMode()) { L.forEach(function (g, k) { if (k < cap && /^(waiting|hold)$/.test(g.status)) g.status = 'confirmed'; else if (k >= cap && g.status === 'confirmed') g.status = 'waiting'; }); return; }
    var seats = L.filter(seat).length;
    if (seats > cap) {
      L.filter(function (g) { return /^(hold|confirmed)$/.test(g.status); }).reverse().slice(0, seats - cap).forEach(function (g) { g.status = 'waiting'; g.hold_until = null; });
    } else if (seats < cap && Date.now() < starts(s) && s.status !== 'cancelled') {
      L.filter(function (g) { return g.status === 'waiting'; }).sort(function (a, b) { return a.created_at < b.created_at ? -1 : 1; }).slice(0, cap - seats).forEach(function (g) {
        if (g.reported_at) g.status = 'confirmed'; else { g.status = 'hold'; g.hold_until = iso(Date.now() + court.promote_minutes * 60e3); } });
    }
  }
  function expire() {
    sessions.forEach(function (s) { var ch = false;
      s.signups.forEach(function (g) { if (g.status === 'hold' && g.hold_until && Date.parse(g.hold_until) < Date.now()) { g.status = 'cancelled'; g.cancel_by = 'expired'; g.cancelled_at = g.hold_until; g.hold_until = null; ch = true; } });
      if (ch) rebalance(s); });
  }
  function addSignup(s, k, o) {
    var p = person(k), g = { id: nid++, nickname: p.nickname, gender: p.gender, level: p.level, dupr: p.dupr, phone: p.phone, dev: p.dev, status: 'confirmed',
      paid: false, late_fee_paid: false, cancel_by: null, cancelled_at: null, hold_until: null, reported_at: null, direct: false, created_at: null };
    for (var x in o) g[x] = o[x];
    s.signups.push(g); return g;
  }
  function newSession(t, date, o) {
    var s = { session_id: nid++, court_id: CID, template_id: t ? t.id : null, play_date: date, start_time: t ? t.start_time : o.start_time, end_time: t ? t.end_time : o.end_time,
      level: t ? t.level : o.level, capacity: t ? t.capacity : o.capacity, fee_won: t ? t.fee_won : o.fee_won, status: 'open', edited: !t, purged: false, signups: [] };
    sessions.push(s); return s;
  }
  function gen() {   // 반복 일정으로 오늘부터 15일치 모임 만들기 (DB op__gen)
    for (var d = 0; d < 15; d++) { var date = addDays(TODAY, d);
      templates.forEach(function (t) { if (t.active && t.weekday === isodow(date) && !sessions.some(function (s) { return s.template_id === t.id && s.play_date === date; })) newSession(t, date); }); }
  }
  // 예시 신청자 채우기: 지난 모임은 참석/노쇼 체크까지, 앞으로의 모임은 결제 대기, 대기, 직접 추가, 다시 신청 등을 섞어서
  function fill(s, first) {
    var st = starts(s), past = st < Date.now(), cap = s.capacity, hm = holdMode();
    var n = past ? ri(Math.ceil(cap / 3), cap) : first ? cap + Math.min(2, Math.ceil(cap / 4)) : ri(0, Math.ceil(cap * 0.7));
    var used = {}, base = past ? st - 4 * 86400e3 : Math.min(Date.now() - 2 * 3600e3, st - 86400e3);
    for (var k = 0; k < n; k++) {
      var pk; do { pk = ri(0, PEOPLE.length - 1); } while (used[pk]); used[pk] = 1;
      var cr = base - (n - k) * ri(20, 90) * 60e3, o = { created_at: iso(cr) };
      if (k < cap) { o.status = past ? (rnd() < 0.06 && NS < 3 ? (NS++, 'noshow') : 'attended') : 'confirmed'; o.paid = past || rnd() < 0.6; if (hm) o.reported_at = iso(cr + ri(3, 25) * 60e3); }
      else o.status = 'waiting';
      var g = addSignup(s, pk, o);
      if (!past && k === 1 && n > 2) { g.direct = true; g.dev = 'admin' + g.id; if (hm) g.paid = true; }
    }
    if (!past && first && n) {   // 다시 신청 1명, 본인 취소 1명, 결제 대기 1명
      var a = s.signups[n - 1 - Math.min(2, Math.ceil(cap / 4))];
      if (a) { var c = addSignup(s, PEOPLE.indexOf(PEOPLE.filter(function (p) { return p[0] === a.nickname; })[0]), { status: 'cancelled', cancel_by: 'self', created_at: iso(Date.parse(a.created_at) - 600e3), cancelled_at: iso(Date.parse(a.created_at) - 300e3) }); c.dev = a.dev; }
      if (hm) { var h = s.signups.filter(function (g) { return g.status === 'confirmed' && !g.direct; }).pop();
        if (h) { h.status = 'hold'; h.reported_at = null; h.paid = false; h.created_at = iso(Date.now() - 8 * 60e3); h.hold_until = iso(Date.now() + (court.hold_minutes - 8) * 60e3); } }
    }
  }
  function init() {
    var smp = SM || {}, p = smp.pay || {};
    var slots = smp.slots || [], cap0 = (slots[0] && slots[0].cap) || 12;
    court = { court_id: CID, name: smp.name || CID, active: true, paused: false, notice: smp.notice || '', cancel_hours: 3, late_fee_won: smp.pay_mode ? 0 : 5000,
      default_capacity: cap0, min_players: 4, pay_mode: smp.pay_mode || 'account', pay_link: smp.pay_link || '', hold_minutes: 30, promote_minutes: 120,
      cancel_mode: smp.cancel_mode || 'hours', show_names: true, levels: ['초급', '초중급', '중급', '중상급', '상급'], contact_phone: null, contact_kakao: null, contact_insta: null };
    pay = (p.bank || p.account) ? { bank: p.bank || '', account: p.account || '', holder: p.holder || '', fee_won: p.fee_won == null ? null : p.fee_won, note: '입금자명은 신청한 이름으로 해 주세요' } : null;
    var t0 = Date.now() - 30 * 86400e3;
    admins = [{ id: nid++, name: ROLE_NAME[CID] || '대표 (예시)', role: 'owner', created_by: 'SY', created_at: iso(t0), revoked_at: null },
      { id: nid++, name: '방장 민수 (예시)', role: 'staff', created_by: ROLE_NAME[CID] || '대표 (예시)', created_at: iso(t0 + 2 * 86400e3), revoked_at: null }];
    me = STAFF ? admins[1] : admins[0];
    var seen = {};
    slots.forEach(function (x) {
      var wd = x.wd || (x.date ? isodow(x.date) : 6), k = wd + x.start + x.end + x.level; if (seen[k]) return; seen[k] = 1;
      templates.push({ id: nid++, court_id: CID, weekday: wd, start_time: t8(x.start), end_time: t8(x.end), level: x.level, capacity: x.cap || cap0, fee_won: x.fee == null ? null : x.fee, active: true, created_at: iso(t0) });
    });
    templates.sort(function (a, b) { return a.weekday - b.weekday || (a.start_time < b.start_time ? -1 : 1); });
    for (var d = addDays(monday(TODAY), -28); d < TODAY; d = addDays(d, 1))   // 통계용 지난 4주
      templates.forEach(function (t) { if (t.weekday === isodow(d)) newSession(t, d); });
    gen();
    sessions.sort(function (a, b) { return a.play_date < b.play_date ? -1 : a.play_date > b.play_date ? 1 : a.start_time < b.start_time ? -1 : 1; });
    var firstUp = sessions.filter(function (s) { return starts(s) > Date.now(); })[0];
    sessions.forEach(function (s) { fill(s, s === firstUp); rebalance(s); });
    var me0 = admins[0];
    audit = [];
    [[t0, admins[0].name, '반복 일정 추가', null, null, templates[0] && { weekday: templates[0].weekday, start_time: templates[0].start_time, level: templates[0].level, capacity: templates[0].capacity }],
     [t0 + 2 * 86400e3, admins[0].name, '관리자 추가', admins[1].name, null, { name: admins[1].name, role: 'staff' }]].forEach(function (r) {
      audit.unshift({ id: nid++, at: iso(r[0]), court_id: CID, actor: r[1], actor_id: me0.id, action: r[2], target: r[3], old_value: r[4], new_value: r[5] }); });
  }

  // ---------- 서버 함수 흉내 ----------
  function own() { if (me.role !== 'owner') err('forbidden'); }
  function findS(id) { var s = sessions.filter(function (x) { return x.session_id === id; })[0]; if (!s) err('not_found'); return s; }
  function findG(id) { for (var i = 0; i < sessions.length; i++) for (var j = 0; j < sessions[i].signups.length; j++) if (sessions[i].signups[j].id === id) return [sessions[i], sessions[i].signups[j]]; err('not_found'); }
  function orderOf(s, g) { var L = sorted(s).filter(live); return L.indexOf(g) + 1; }
  function noshows(g) {
    var y = addDays(TODAY, -365);
    return sessions.reduce(function (n, s) { return n + (s.play_date < y ? 0 : s.signups.filter(function (x) { return x.status === 'noshow' && (x.dev === g.dev || (g.phone && x.phone === g.phone)); }).length); }, 0);
  }
  function outS(s) {
    var L = sorted(s), lv = L.filter(live), seats = lv.filter(seat);
    return { session_id: s.session_id, court_id: CID, play_date: s.play_date, start_time: s.start_time, end_time: s.end_time, level: s.level, capacity: s.capacity, fee_won: s.fee_won,
      status: s.status, confirmed: seats.length, waiting: lv.filter(function (g) { return g.status === 'waiting'; }).length,
      male: seats.filter(function (g) { return g.gender === 'M'; }).length, female: seats.filter(function (g) { return g.gender === 'F'; }).length,
      wait_max: Math.floor((s.capacity + 1) / 2), holding: lv.filter(function (g) { return g.status === 'hold'; }).length, purged: false, edited: s.edited, template_id: s.template_id,
      signups: L.map(function (g) { return { id: g.id, order: live(g) ? lv.indexOf(g) + 1 : null, created_at: g.created_at, nickname: g.nickname, gender: g.gender, level: g.level, dupr: g.dupr,
        phone: g.phone, status: g.status, paid: g.paid, late_fee_paid: g.late_fee_paid, cancel_by: g.cancel_by, cancelled_at: g.cancelled_at, direct: g.direct, hold_until: g.hold_until,
        reported_at: g.reported_at, reapply: s.signups.some(function (e) { return e !== g && e.dev === g.dev && e.created_at < g.created_at; }), noshows: noshows(g) }; }) };
  }
  function checkTime(b) {
    if (!b.p_start || !b.p_end || t8(b.p_end) <= t8(b.p_start)) err('invalid');
    var lv = String(b.p_level || '').trim(); if (lv.length < 1 || lv.length > 20) err('invalid');
    if (!(b.p_capacity >= 1 && b.p_capacity <= 100)) err('invalid');
    if (b.p_fee != null && !(b.p_fee >= 0 && b.p_fee <= 1000000)) err('invalid');
    return lv;
  }
  var F = {
    op_admin_me: function () { expire(); gen();
      return { admin: { id: me.id, name: me.name, role: me.role }, court: court, today: TODAY, now: iso(Date.now()), templates: templates, pay: me.role === 'owner' ? pay : null }; },
    op_admin_sessions: function (b) { expire();
      if (!b.p_from || !(b.p_days >= 1 && b.p_days <= 42)) err('invalid');
      var to = addDays(b.p_from, b.p_days - 1);
      return sessions.filter(function (s) { return s.play_date >= b.p_from && s.play_date <= to; })
        .sort(function (a, c) { return a.play_date < c.play_date ? -1 : a.play_date > c.play_date ? 1 : a.start_time < c.start_time ? -1 : 1; }).map(outS); },
    op_admin_notice: function (b) { var n = String(b.p_notice || '').trim(); if (n.length > 200) err('invalid');
      var old = { notice: court.notice, paused: court.paused }; court.notice = n; court.paused = !!b.p_paused; log('공지와 신청 막기', null, old, { notice: n, paused: court.paused });
      return { notice: court.notice, paused: court.paused }; },
    op_admin_contact: function (b) {
      var old = { contact_phone: court.contact_phone, contact_kakao: court.contact_kakao, contact_insta: court.contact_insta };
      if (b.p_reset) { court.contact_phone = court.contact_kakao = court.contact_insta = null; }
      else {
        var ph = String(b.p_phone || '').trim(), kk = String(b.p_kakao || '').trim(), ig = String(b.p_insta || '').trim();
        if (ph && !/^0\d{1,3}-?\d{3,4}-?\d{4}$/.test(ph)) err('contact_phone');
        if (kk && !/^https:\/\/(open|pf)\.kakao\.com\/[A-Za-z0-9_\/-]+$/.test(kk)) err('contact_kakao');
        if (ig && !/^[A-Za-z0-9_.]{1,30}$/.test(ig)) err('contact_insta');
        court.contact_phone = ph; court.contact_kakao = kk; court.contact_insta = ig;
      }
      log('코트 연락처', null, old, { contact_phone: court.contact_phone, contact_kakao: court.contact_kakao, contact_insta: court.contact_insta });
      return { contact_phone: court.contact_phone, contact_kakao: court.contact_kakao, contact_insta: court.contact_insta }; },
    op_admin_session_save: function (b) {
      var lv = checkTime(b), d = b.p_date; if (!d) err('invalid');
      if (b.p_id == null) {
        if (d < TODAY || d > plus6m(TODAY)) err('date_range');
        var s = newSession(null, d, { start_time: t8(b.p_start), end_time: t8(b.p_end), level: lv, capacity: b.p_capacity, fee_won: b.p_fee });
        log('모임 추가', slotName(s), null, { play_date: d, start_time: s.start_time, end_time: s.end_time, level: lv, capacity: s.capacity, fee_won: s.fee_won });
        return { play_date: d, session_id: s.session_id };
      }
      var x = findS(b.p_id);
      if (d !== x.play_date && (x.play_date < TODAY || d < TODAY || d > plus6m(TODAY))) err('date_range');
      var old = { play_date: x.play_date, start_time: x.start_time, end_time: x.end_time, level: x.level, capacity: x.capacity, fee_won: x.fee_won };
      x.play_date = d; x.start_time = t8(b.p_start); x.end_time = t8(b.p_end); x.level = lv; x.capacity = b.p_capacity; x.fee_won = b.p_fee; x.edited = true;
      rebalance(x);
      log('모임 수정', slotName(x), old, { play_date: d, start_time: x.start_time, end_time: x.end_time, level: lv, capacity: x.capacity, fee_won: x.fee_won });
      return { play_date: d, session_id: x.session_id }; },
    op_admin_session_status: function (b) {
      var s = findS(b.p_id), old = s.status; if (!/^(open|closed|cancelled)$/.test(b.p_status)) err('invalid');
      s.status = b.p_status;
      if (b.p_status === 'cancelled') s.signups.forEach(function (g) { if (live(g)) { g.status = 'cancelled'; g.cancel_by = 'court'; g.cancelled_at = iso(Date.now()); g.hold_until = null; } });
      log('모임 상태', slotName(s), { status: old }, { status: s.status }); return { status: s.status }; },
    op_admin_signup_mark: function (b) {
      var r = findG(b.p_signup), s = r[0], g = r[1], f = b.p_field, v = !!b.p_value, n = orderOf(s, g), old = { status: g.status, paid: g.paid, late_fee_paid: g.late_fee_paid };
      if (f === 'remove') { if (!live(g)) err('invalid'); g.status = 'cancelled'; g.cancel_by = 'admin'; g.cancelled_at = iso(Date.now()); g.hold_until = null; rebalance(s); }
      else if (f === 'attended' || f === 'noshow') { if (!/^(confirmed|attended|noshow)$/.test(g.status)) err('invalid'); g.status = v ? f : 'confirmed'; }
      else if (f === 'paid') g.paid = v;
      else if (f === 'late_fee_paid') g.late_fee_paid = v;
      else err('invalid');
      log({ remove: '신청 지우기', attended: '참석 체크', noshow: '노쇼 체크', paid: '입금 체크', late_fee_paid: '취소비 체크' }[f], slotName(s) + ' 모임 ' + n + '번', old, { status: g.status, paid: g.paid, late_fee_paid: g.late_fee_paid });
      return { status: g.status }; },
    op_admin_signup_add: function (b) {
      var s = findS(b.p_session); if (s.status === 'cancelled') err('closed');
      var nick = String(b.p_nickname || '').trim(); if (nick.length < 1 || nick.length > 12 || /[<>]/.test(nick)) err('nickname');
      if (!/^(M|F)$/.test(b.p_gender)) err('gender'); if (court.levels.indexOf(b.p_level) < 0) err('level');
      if (b.p_dupr != null && (isNaN(b.p_dupr) || b.p_dupr < 1 || b.p_dupr > 8)) err('dupr');
      var ph = String(b.p_phone || '').replace(/\D/g, ''); if (b.p_phone && !/^01[016789]\d{7,8}$/.test(ph)) err('phone');
      var act = s.signups.filter(live).length; if (act >= s.capacity + Math.floor((s.capacity + 1) / 2)) err('full');
      var st = act < s.capacity ? 'confirmed' : 'waiting';
      var g = { id: nid++, nickname: nick, gender: b.p_gender, level: b.p_level, dupr: b.p_dupr, phone: ph || null, dev: 'admin' + nid, status: st, paid: false, late_fee_paid: false,
        cancel_by: null, cancelled_at: null, hold_until: null, reported_at: holdMode() ? iso(Date.now()) : null, direct: true, created_at: iso(Date.now()) };
      s.signups.push(g); log('직접 추가', slotName(s) + ' 모임 ' + orderOf(s, g) + '번', null, { status: st });
      return { signup_id: g.id, status: st, order: act + 1 }; },
    op_admin_template_save: function (b) {
      if (!(b.p_weekday >= 1 && b.p_weekday <= 7)) err('invalid');
      var lv = checkTime(b), t;
      if (b.p_id == null) {
        t = { id: nid++, court_id: CID, weekday: b.p_weekday, start_time: t8(b.p_start), end_time: t8(b.p_end), level: lv, capacity: b.p_capacity, fee_won: b.p_fee, active: b.p_active !== false, created_at: iso(Date.now()) };
        templates.push(t); log('반복 일정 추가', null, null, { weekday: t.weekday, start_time: t.start_time, end_time: t.end_time, level: lv, capacity: t.capacity, fee_won: t.fee_won, active: t.active });
      } else {
        t = templates.filter(function (x) { return x.id === b.p_id; })[0]; if (!t) err('not_found');
        var old = clone(t); delete old.court_id; delete old.created_at;
        t.weekday = b.p_weekday; t.start_time = t8(b.p_start); t.end_time = t8(b.p_end); t.level = lv; t.capacity = b.p_capacity; t.fee_won = b.p_fee; t.active = b.p_active !== false;
        log('반복 일정 수정', null, old, { weekday: t.weekday, start_time: t.start_time, end_time: t.end_time, level: lv, capacity: t.capacity, fee_won: t.fee_won, active: t.active });
        sessions = sessions.filter(function (s) {
          if (s.template_id !== t.id || s.edited || s.play_date < TODAY || s.status !== 'open') return true;
          if (t.active && isodow(s.play_date) === t.weekday) { s.start_time = t.start_time; s.end_time = t.end_time; s.level = t.level; s.capacity = t.capacity; s.fee_won = t.fee_won; rebalance(s); return true; }
          return s.signups.length > 0;
        });
      }
      templates.sort(function (a, c) { return a.weekday - c.weekday || (a.start_time < c.start_time ? -1 : 1); });
      gen(); return clone(t); },
    op_admin_settings: function (b) { own();
      var old = clone(court), N = function (v, lo, hi) { if (v == null || isNaN(v) || v < lo || v > hi) err('invalid'); return v; };
      if (/^(link|link_account)$/.test(b.p_pay_mode) && !/^https:\/\/\S+$/.test(String(b.p_pay_link || ''))) err('invalid');
      court.cancel_hours = N(b.p_cancel_hours, 0, 72); court.late_fee_won = N(b.p_late_fee, 0, 100000); court.default_capacity = N(b.p_default_capacity, 1, 100);
      court.min_players = N(b.p_min_players, 0, 100); court.show_names = !!b.p_show_names; court.cancel_mode = b.p_cancel_mode === 'day_before' ? 'day_before' : 'hours';
      court.pay_mode = /^(account|link|account_hold|link_account)$/.test(b.p_pay_mode) ? b.p_pay_mode : 'account'; court.pay_link = String(b.p_pay_link || '');
      court.hold_minutes = N(b.p_hold_minutes, 5, 1440); court.promote_minutes = N(b.p_promote_minutes, 5, 1440);
      var o = {}, n = {}; Object.keys(court).forEach(function (k) { if (JSON.stringify(old[k]) !== JSON.stringify(court[k])) { o[k] = old[k]; n[k] = court[k]; } });
      log('설정', null, o, n); return clone(court); },
    op_admin_pay_save: function (b) { own();
      var old = clone(pay), v = { bank: String(b.p_bank || '').trim(), account: String(b.p_account || '').trim(), holder: String(b.p_holder || '').trim(), fee_won: b.p_fee, note: String(b.p_note || '').trim() };
      if (v.account && !/^[0-9-]{4,40}$/.test(v.account)) err('invalid');
      pay = v.bank || v.account || v.holder ? v : null; log('계좌', null, old, pay); return { ok: true }; },
    op_admin_admins: function () { own(); return admins.map(function (a) { var x = clone(a); x.me = a.id === me.id; return x; }); },
    op_admin_admin_add: function (b) { own(); var n = String(b.p_name || '').trim(); if (n.length < 1 || n.length > 30) err('invalid');
      var a = { id: nid++, name: n, role: 'staff', created_by: me.name, created_at: iso(Date.now()), revoked_at: null }; admins.push(a);
      log('관리자 추가', n, null, { name: n, role: 'staff' }); return { name: n, key: CID + '-staff' }; },
    op_admin_admin_revoke: function (b) { own(); var a = admins.filter(function (x) { return x.id === b.p_admin && x.role === 'staff'; })[0]; if (!a) err('not_found');
      a.revoked_at = iso(Date.now()); log('관리자 회수', a.name, null, null); return { ok: true }; },
    op_admin_owner_transfer: function (b) { own(); var a = admins.filter(function (x) { return x.id === b.p_admin && x.role === 'staff' && !x.revoked_at; })[0]; if (!a) err('not_found');
      log('대표 넘기기', a.name, { owner: me.name }, { owner: a.name }); a.role = 'owner'; me.role = 'staff'; return { ok: true }; },
    op_admin_audit: function (b) { own(); return audit.filter(function (x) { return !b.p_admin || x.actor_id === b.p_admin; }).slice(0, b.p_limit || 300); }
  };

  window.OPMOCK = function (fn, body) {
    return new Promise(function (ok, no) {
      setTimeout(function () {   // 서버 호출처럼 아주 잠깐 늦게
        try {
          if (!SM) err('bad_key');
          if (!court) init();
          if (!F[fn]) err('invalid');
          ok(clone(F[fn](body || {})));
        } catch (e) { no(e.code ? e : Object.assign(new Error('invalid'), { code: 'invalid' })); }
      }, 120);
    });
  };
  window.OPMOCK.bar = function () {
    return '<div class="op-demo opa-sample"><p><b>예시 관리 화면</b> 서버에 연결하지 않아요. 눌러 본 것은 이 창에만 반영되고 새로고침하면 처음으로 돌아가요. 이름, 전화번호, 인원은 모두 예시예요. ' +
      '"신청 화면 보기"로 열리는 화면은 이 예시 명단과 이어지지 않아요.</p><p>' +
      VIEWS.map(function (v) { return '<a class="btn sm' + (v[0] === raw ? '' : ' ghost') + '" href="#' + v[0] + '">' + v[1].replace(/&/g, '&amp;').replace(/</g, '&lt;') + '</a>'; }).join(' ') + '</p></div>';
  };
})();
