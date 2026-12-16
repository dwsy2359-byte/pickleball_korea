-- 오픈플레이 모집판 (1단계) Supabase 스키마
-- 실행: Supabase 대시보드 > SQL Editor에 이 파일 전체를 붙여넣고 Run. 다시 실행해도 되게 만들었다
--       (표는 있으면 그대로 두고, 함수와 정책은 새로 만든다).
-- 브라우저는 publishable 키(anon 역할)만 쓴다. secret 키는 필요 없다.
-- anon이 직접 읽을 수 있는 것: op_courts, op_templates, op_sessions(키, 계좌, 신청자 이름 없음)와 view op_session_counts.
-- 나머지(op_signups, op_admins, op_audit, op_site_keys, op_court_pay, op_meta)는 anon 정책이 없고
-- 아래 SECURITY DEFINER 함수로만 다룬다.
-- 키(기기 토큰, 관리자 키, SY 키)는 sha256 해시로만 저장하고 비교한다.
-- 상태 값: hold 결제 대기(결제 링크 코트, 자리를 잠깐 잡아 둠), confirmed 확정, waiting 대기, cancelled 취소, late_cancel 늦은 취소, attended 참석, noshow 노쇼
-- 칸 상태: open 열림, closed 닫힘(신청 막음), cancelled 취소(코트 사정)
-- 성별: M 남, F 여

create extension if not exists pgcrypto with schema extensions;

-- ---------- 표 ----------
create table if not exists op_courts (
  court_id text primary key check (court_id ~ '^[a-z0-9_]{2,40}$'),
  name text not null check (char_length(name) between 1 and 60),
  active boolean not null default true,
  paused boolean not null default false,              -- 신청 잠시 막기
  notice text not null default '' check (char_length(notice) <= 200),
  cancel_hours integer not null default 3 check (cancel_hours between 0 and 72),
  late_fee_won integer not null default 5000 check (late_fee_won between 0 and 100000),
  default_capacity integer not null default 12 check (default_capacity between 1 and 100),
  min_players integer not null default 4 check (min_players between 0 and 100),   -- 최소 인원 (안내만, 0이면 없음)
  pay_mode text not null default 'account' check (pay_mode in ('account','link','account_hold','link_account')),  -- account 계좌 안내(바로 확정), link 결제 링크(네이버 예약 등) + 결제 대기, account_hold 계좌 + 결제 대기, link_account 결제 링크와 계좌 둘 다 + 결제 대기
  pay_link text not null default '' check (char_length(pay_link) <= 300),
  hold_minutes integer not null default 30 check (hold_minutes between 5 and 1440),        -- 신청 뒤 결제 대기 시간 (link)
  promote_minutes integer not null default 120 check (promote_minutes between 5 and 1440), -- 대기에서 올라온 사람의 결제 대기 시간 (link)
  cancel_mode text not null default 'hours' check (cancel_mode in ('hours','day_before')), -- hours 시작 N시간 전, day_before 전날 23:59까지(당일 불가)
  show_names boolean not null default true,           -- 이름 공개 (기본 켜짐, 가운데 가림)
  levels text[] not null default array['초급','초중급','중급','중상급','상급'],
  created_at timestamptz not null default now()
);

create table if not exists op_templates (
  id bigint generated always as identity primary key,
  court_id text not null references op_courts(court_id) on delete cascade,
  weekday smallint not null check (weekday between 1 and 7),   -- 1 월 ... 7 일
  start_time time not null,
  end_time time not null,
  level text not null check (char_length(level) between 1 and 20),
  capacity integer not null check (capacity between 1 and 100),
  fee_won integer check (fee_won between 0 and 1000000),
  active boolean not null default true,
  created_at timestamptz not null default now(),
  check (end_time > start_time)
);

create table if not exists op_sessions (
  id bigint generated always as identity primary key,
  court_id text not null references op_courts(court_id) on delete cascade,
  template_id bigint references op_templates(id) on delete set null,
  play_date date not null,
  start_time time not null,
  end_time time not null,
  level text not null check (char_length(level) between 1 and 20),
  capacity integer not null check (capacity between 1 and 100),
  fee_won integer check (fee_won between 0 and 1000000),
  status text not null default 'open' check (status in ('open','closed','cancelled')),
  edited boolean not null default false,               -- 한 주 수정으로 바뀐 칸 (반복 일정 수정이 덮어쓰지 않음)
  purged boolean not null default false,               -- 30일 지나 신청을 지운 칸 (아래 final_* 숫자만 남음)
  final_confirmed integer, final_waiting integer, final_male integer, final_female integer,
  created_at timestamptz not null default now(),
  check (end_time > start_time),
  unique (template_id, play_date)
);
create index if not exists op_sessions_court_date on op_sessions (court_id, play_date);

create table if not exists op_signups (
  id bigint generated always as identity primary key,
  session_id bigint not null references op_sessions(id) on delete cascade,
  court_id text not null references op_courts(court_id) on delete cascade,
  nickname text not null,                             -- 신청자 이름(실명, 2026-12-15 소유자 결정). 공개 목록에는 가운데를 가려서(op__mask) 내보냄
  gender text not null check (gender in ('M','F')),
  level text not null,
  dupr numeric(4,3),
  phone text,                                          -- 연락받을 휴대폰 번호(숫자만, 신청 화면 필수, 2026-12-16 소유자 결정). 대표와 관리자만 봄. 신청 기록과 함께 모임 30일 뒤 지움
  device_hash text not null,
  status text not null check (status in ('hold','confirmed','waiting','cancelled','late_cancel','attended','noshow')),
  paid boolean not null default false,
  late_fee_paid boolean not null default false,
  added_by bigint,                                     -- 관리자가 직접 추가한 신청이면 op_admins.id
  created_at timestamptz not null default clock_timestamp(),   -- 신청 순서 기준 (다시 신청하면 새 행, 새 시각)
  cancelled_at timestamptz,
  cancel_by text check (cancel_by in ('self','admin','court','expired')),
  hold_until timestamptz,                              -- 결제 대기 마감 (hold)
  reported_at timestamptz,                             -- 신청자가 "결제했어요"를 누른 시각 (link 코트의 확정 순서 기준)
  sort_grp smallint not null default 0,                -- 순서 계산용 (트리거가 채움)
  sort_at timestamptz,
  updated_at timestamptz not null default now()
);
create index if not exists op_signups_session on op_signups (session_id, created_at);
create index if not exists op_signups_device on op_signups (device_hash, created_at);
-- 한 기기, 한 칸에 살아 있는 신청은 하나
drop index if exists op_signups_one_live;
create unique index op_signups_one_live on op_signups (session_id, device_hash)
  where status in ('hold','confirmed','waiting','attended','noshow');
-- 다른 기기에서 불러오기용 4자리 비밀번호 (2026-12-16 소유자 결정). bcrypt 해시로만 저장, 신청 기록과 같이 지움
alter table op_signups add column if not exists pin_hash text;

-- 코트 연락처 (2026-12-16 소유자 결정): null이면 사이트 기본값(data.json의 contact 또는 참여 방법 글), ''이면 숨김, 값이 있으면 그 값.
-- 운영자가 관리 화면에서 고침 (op_admin_contact). op_courts는 공개로 읽히므로 공개해도 되는 문의 창구만 넣는다
alter table op_courts add column if not exists contact_phone text check (contact_phone ~ '^([0-9-]{9,14})?$');
alter table op_courts add column if not exists contact_kakao text check (contact_kakao ~ '^(https://(open\.kakao\.com/o/|pf\.kakao\.com/)[A-Za-z0-9_]+)?$');
alter table op_courts add column if not exists contact_insta text check (contact_insta ~ '^[A-Za-z0-9_.]{0,30}$');

-- 다른 기기 연결: 전화번호와 비밀번호가 맞으면 그 신청을 이 기기에서도 보고 취소할 수 있음 (신청이 지워지면 같이 지움)
create table if not exists op_links (
  signup_id bigint not null references op_signups(id) on delete cascade,
  device_hash text not null,
  created_at timestamptz not null default now(),
  primary key (signup_id, device_hash)
);
create index if not exists op_links_device on op_links (device_hash);

-- 비밀번호 틀린 횟수: 코트+전화번호 해시별, 10번 틀리면 30분 막음 (2026-12-16 소유자 결정). 전화번호 원문은 넣지 않음
create table if not exists op_pin_tries (
  key_hash text primary key,
  fails integer not null default 0,
  locked_until timestamptz,
  updated_at timestamptz not null default now()
);

create table if not exists op_admins (
  id bigint generated always as identity primary key,
  court_id text not null references op_courts(court_id) on delete cascade,
  name text not null check (char_length(name) between 1 and 30),
  role text not null check (role in ('owner','staff')),          -- owner 대표 관리자, staff 관리자
  key_hash text not null unique,
  created_by bigint references op_admins(id) on delete set null,  -- null이면 SY가 만듦
  created_at timestamptz not null default now(),
  revoked_at timestamptz
);

create table if not exists op_audit (
  id bigint generated always as identity primary key,
  court_id text,
  admin_id bigint,                 -- null이면 SY
  actor text not null,             -- 그때의 관리자 이름 (회수된 뒤에도 남게)
  at timestamptz not null default now(),
  action text not null,            -- 바꾼 것
  target text,
  old_value jsonb,
  new_value jsonb
);
create index if not exists op_audit_court_at on op_audit (court_id, at desc);

create table if not exists op_site_keys (
  key_hash text primary key,
  created_at timestamptz not null default now()
);

create table if not exists op_court_pay (
  court_id text primary key references op_courts(court_id) on delete cascade,
  bank text not null default '' check (char_length(bank) <= 30),
  account text not null default '' check (char_length(account) <= 40),
  holder text not null default '' check (char_length(holder) <= 30),
  fee_won integer check (fee_won between 0 and 1000000),
  note text not null default '입금자명은 신청한 이름으로 해 주세요' check (char_length(note) <= 100),
  updated_at timestamptz not null default now()
);

-- 노쇼 기록: 노쇼로 체크된 신청만 남김. 신청 기록(30일 뒤 삭제)과 따로, 모임 날짜로부터 1년 뒤 지움 (2026-12-16 소유자 결정)
-- 같은 코트에서 같은 기기 또는 같은 전화번호면 "노쇼 n회"로 셈
create table if not exists op_noshows (
  signup_id bigint primary key,                        -- 신청 행은 30일 뒤 지워지므로 외래키 없음
  court_id text not null references op_courts(court_id) on delete cascade,
  device_hash text not null,
  phone text,
  play_date date not null,
  created_at timestamptz not null default now()
);
create index if not exists op_noshows_court on op_noshows (court_id, phone);

create table if not exists op_meta (
  key text primary key,
  value timestamptz
);

-- ---------- 접근 막기 (RLS) ----------
-- 1단계 첫 버전에서 만든 표에 나중에 더한 열 (다시 실행해도 됨)
alter table op_courts add column if not exists min_players integer not null default 4 check (min_players between 0 and 100);
alter table op_courts add column if not exists pay_mode text not null default 'account' check (pay_mode in ('account','link','account_hold','link_account'));
-- account_hold(계좌 + 결제 대기, 2026-12-16 소유자 결정), link_account(결제 링크와 계좌 둘 다, 2026-12-16 소유자 요청) 추가
alter table op_courts drop constraint if exists op_courts_pay_mode_check;
alter table op_courts add constraint op_courts_pay_mode_check check (pay_mode in ('account','link','account_hold','link_account'));
alter table op_courts add column if not exists pay_link text not null default '' check (char_length(pay_link) <= 300);
alter table op_courts add column if not exists hold_minutes integer not null default 30 check (hold_minutes between 5 and 1440);
alter table op_courts add column if not exists promote_minutes integer not null default 120 check (promote_minutes between 5 and 1440);
alter table op_courts add column if not exists cancel_mode text not null default 'hours' check (cancel_mode in ('hours','day_before'));
alter table op_signups add column if not exists hold_until timestamptz;
alter table op_signups add column if not exists reported_at timestamptz;
alter table op_signups add column if not exists sort_grp smallint not null default 0;
alter table op_signups add column if not exists sort_at timestamptz;
alter table op_signups add column if not exists phone text;
alter table op_signups drop constraint if exists op_signups_status_check;
alter table op_signups add constraint op_signups_status_check check (status in ('hold','confirmed','waiting','cancelled','late_cancel','attended','noshow'));
alter table op_signups drop constraint if exists op_signups_cancel_by_check;
alter table op_signups add constraint op_signups_cancel_by_check check (cancel_by in ('self','admin','court','expired'));

-- 순서 기준: 계좌 코트는 신청 시각. 결제 대기를 쓰는 코트(link, account_hold, link_account)는 확정(결제했어요/입금했어요 누른 시각) > 결제 대기 > 대기(신청 시각)
create or replace function op__sort() returns trigger language plpgsql as $$
declare m text;
begin
  select pay_mode into m from op_courts where court_id = new.court_id;
  if new.status not in ('hold','confirmed','waiting','attended','noshow') then new.sort_grp := 9; new.sort_at := new.created_at;
  elsif m in ('link','account_hold','link_account') then
    new.sort_grp := case when new.status = 'hold' then 1 when new.status = 'waiting' then 2 else 0 end;
    new.sort_at := case when new.status in ('confirmed','attended','noshow') then coalesce(new.reported_at, new.created_at) else new.created_at end;
  else new.sort_grp := 0; new.sort_at := new.created_at; end if;
  return new;
end $$;
drop trigger if exists op_signups_sort on op_signups;
create trigger op_signups_sort before insert or update on op_signups for each row execute function op__sort();
update op_signups set sort_at = sort_at where sort_at is null;

-- 노쇼 체크하면 노쇼 기록에 남기고, 체크를 풀면 지움
create or replace function op__noshow_log() returns trigger language plpgsql as $$
begin
  if new.status = 'noshow' and (tg_op = 'INSERT' or old.status is distinct from 'noshow') then
    insert into op_noshows (signup_id, court_id, device_hash, phone, play_date)
    select new.id, new.court_id, new.device_hash, new.phone, s.play_date from op_sessions s where s.id = new.session_id
    on conflict (signup_id) do nothing;
  elsif tg_op = 'UPDATE' and old.status = 'noshow' and new.status <> 'noshow' then
    delete from op_noshows where signup_id = new.id;
  end if;
  return null;
end $$;
drop trigger if exists op_signups_noshow on op_signups;
create trigger op_signups_noshow after insert or update of status on op_signups for each row execute function op__noshow_log();
-- 이미 체크된 노쇼 옮기기 (다시 실행해도 됨)
insert into op_noshows (signup_id, court_id, device_hash, phone, play_date)
select g.id, g.court_id, g.device_hash, g.phone, s.play_date from op_signups g join op_sessions s on s.id = g.session_id
where g.status = 'noshow' on conflict (signup_id) do nothing;

-- 휴대폰 번호: 숫자만 남겨 010/011/016/017/018/019로 시작하는 10~11자리면 그 값, 아니면 null
create or replace function op__phone(p text) returns text language sql immutable as $$
  select case when d ~ '^01[016789][0-9]{7,8}$' then d end from (select regexp_replace(coalesce(p, ''), '[^0-9]', '', 'g') d) x $$;

alter table op_courts enable row level security;
alter table op_links enable row level security;
alter table op_pin_tries enable row level security;
alter table op_templates enable row level security;
alter table op_sessions enable row level security;
alter table op_signups enable row level security;
alter table op_admins enable row level security;
alter table op_audit enable row level security;
alter table op_site_keys enable row level security;
alter table op_court_pay enable row level security;
alter table op_meta enable row level security;
alter table op_noshows enable row level security;

revoke all on op_courts, op_templates, op_sessions, op_signups, op_admins, op_audit, op_site_keys, op_court_pay, op_meta from anon, authenticated;
grant select on op_courts, op_templates, op_sessions to anon, authenticated;

drop policy if exists op_courts_read on op_courts;
create policy op_courts_read on op_courts for select to anon, authenticated using (true);
drop policy if exists op_templates_read on op_templates;
create policy op_templates_read on op_templates for select to anon, authenticated using (true);
drop policy if exists op_sessions_read on op_sessions;
create policy op_sessions_read on op_sessions for select to anon, authenticated using (true);
-- op_signups, op_admins, op_audit, op_site_keys, op_court_pay, op_meta, op_links, op_pin_tries: anon 정책 없음

-- ---------- 공개 view: 칸별 인원 숫자만 (신청자 이름, 기기 값 없음) ----------
-- 이 view는 만든 사람(postgres) 권한으로 op_signups를 세서 숫자만 내보낸다.
drop view if exists op_session_counts;
create view op_session_counts as
select s.id as session_id, s.court_id, s.play_date, s.start_time, s.end_time, s.level, s.capacity, s.fee_won, s.status,
       coalesce(s.final_confirmed, c.confirmed, 0) as confirmed,
       coalesce(s.final_waiting, c.waiting, 0) as waiting,
       coalesce(s.final_male, c.male, 0) as male,
       coalesce(s.final_female, c.female, 0) as female,
       (s.capacity + 1) / 2 as wait_max,
       case when s.purged then 0 else coalesce(c.holding, 0) end as holding
from op_sessions s
left join lateral (
  select count(*) filter (where g.status in ('hold','confirmed','attended','noshow'))::int as confirmed,   -- 자리 찬 수 (결제 대기 포함)
         count(*) filter (where g.status = 'waiting')::int as waiting,
         count(*) filter (where g.status in ('hold','confirmed','attended','noshow') and g.gender = 'M')::int as male,
         count(*) filter (where g.status in ('hold','confirmed','attended','noshow') and g.gender = 'F')::int as female,
         count(*) filter (where g.status = 'hold')::int as holding
  from op_signups g where g.session_id = s.id and not s.purged
) c on true;
revoke all on op_session_counts from anon, authenticated;
grant select on op_session_counts to anon, authenticated;

-- ---------- 내부 도우미 (anon이 못 부름) ----------
create or replace function op__h(t text) returns text language sql immutable
set search_path = public, extensions as $$ select encode(extensions.digest(t, 'sha256'), 'hex') $$;

create or replace function op__newkey() returns text language sql volatile
set search_path = public, extensions as $$
  select rtrim(translate(encode(extensions.gen_random_bytes(32), 'base64'), '+/', '-_'), '=') $$;

create or replace function op__today() returns date language sql stable
as $$ select (now() at time zone 'Asia/Seoul')::date $$;

create or replace function op__starts(d date, t time) returns timestamptz language sql immutable
as $$ select (d + t) at time zone 'Asia/Seoul' $$;

create or replace function op__err(code text) returns void language plpgsql as $$
begin raise exception '%', code using errcode = 'P0001'; end $$;

create or replace function op__fail(code text) returns jsonb language plpgsql as $$
begin raise exception '%', code using errcode = 'P0001'; end $$;

-- 칸 이름: "12/20(토) 09:00 초급"
create or replace function op__slot(s op_sessions) returns text language sql stable as $$
  select to_char(s.play_date, 'FMMM/FMDD') || '(' || (array['월','화','수','목','금','토','일'])[extract(isodow from s.play_date)::int] || ') '
         || to_char(s.start_time, 'HH24:MI') || ' ' || s.level $$;

-- 살아 있는 신청의 순서 (확정과 대기를 이어서 셈)
create or replace function op__order(p_signup bigint) returns integer language sql stable as $$
  select rn::int from (
    select id, row_number() over (order by sort_grp, sort_at, id) rn from op_signups
    where session_id = (select session_id from op_signups where id = p_signup)
      and status in ('hold','confirmed','waiting','attended','noshow')) x where id = p_signup $$;

-- 정원에 맞춰 확정/대기를 다시 맞춘다 (취소 뒤 대기 1번 자동 확정, 정원 변경)
create or replace function op__rebalance(p_session bigint) returns void language plpgsql as $$
declare cap integer; s op_sessions; c op_courts; seats integer; r record;
begin
  select * into s from op_sessions where id = p_session;
  select * into c from op_courts where court_id = s.court_id;
  cap := s.capacity;
  if c.pay_mode not in ('link','account_hold','link_account') then
    with q as (
      select id, status, row_number() over (order by sort_grp, sort_at, id) rn from op_signups
      where session_id = p_session and status in ('hold','confirmed','waiting','attended','noshow'))
    update op_signups g set status = case when q.rn <= cap then 'confirmed' else 'waiting' end, updated_at = now()
    from q where g.id = q.id
      and ((q.rn <= cap and q.status in ('waiting','hold')) or (q.rn > cap and q.status = 'confirmed'));
    return;
  end if;
  -- 결제 링크 코트: 자리(결제 대기 + 확정)가 정원보다 많으면 순서 뒤부터 대기로, 적으면 대기 앞사람을 결제 대기로 올림
  select count(*) into seats from op_signups where session_id = p_session and status in ('hold','confirmed','attended','noshow');
  if seats > cap then
    for r in select id from op_signups where session_id = p_session and status in ('hold','confirmed')
             order by sort_grp desc, sort_at desc, id desc limit seats - cap loop
      update op_signups set status = 'waiting', hold_until = null, updated_at = now() where id = r.id;
    end loop;
  elsif seats < cap and now() < op__starts(s.play_date, s.start_time) and s.status <> 'cancelled' then
    for r in select id, reported_at from op_signups where session_id = p_session and status = 'waiting'
             order by created_at, id limit cap - seats loop
      if r.reported_at is not null then
        update op_signups set status = 'confirmed', hold_until = null, updated_at = now() where id = r.id;
      else
        update op_signups set status = 'hold', updated_at = now(),
          hold_until = least(now() + make_interval(mins => c.promote_minutes), op__starts(s.play_date, s.start_time)) where id = r.id;
      end if;
    end loop;
  end if;
end $$;

-- 결제 대기 시간이 지난 신청을 풀고 다음 대기자를 올림 (화면을 열거나 신청할 때마다 돈다)
create or replace function op__expire(p_court text) returns void language plpgsql as $$
declare r record;
begin
  for r in select distinct session_id from op_signups
           where (p_court is null or court_id = p_court) and status = 'hold' and hold_until <= now() loop
    perform 1 from op_sessions where id = r.session_id for update;
    update op_signups set status = 'cancelled', cancel_by = 'expired', cancelled_at = now(), hold_until = null, updated_at = now()
    where session_id = r.session_id and status = 'hold' and hold_until <= now();
    perform op__rebalance(r.session_id);
  end loop;
end $$;

-- 반복 일정에서 오늘부터 15일치(오늘 + 14일) 칸을 만든다 (있으면 그대로). 신청 화면도 15일치를 보여 준다 (2026-12-16 소유자 결정)
create or replace function op__gen(p_court text) returns void language plpgsql as $$
declare t0 date := op__today(); d date;
begin
  if not exists (select 1 from op_courts where court_id = p_court and active) then return; end if;
  for d in select generate_series(t0, t0 + 14, interval '1 day')::date loop
    insert into op_sessions (court_id, template_id, play_date, start_time, end_time, level, capacity, fee_won)
    select t.court_id, t.id, d, t.start_time, t.end_time, t.level, t.capacity, t.fee_won
    from op_templates t where t.court_id = p_court and t.active and t.weekday = extract(isodow from d)
    on conflict (template_id, play_date) do nothing;
  end loop;
end $$;

-- 모임 날짜 30일 지난 신청 삭제(칸별 숫자만 남김), 1년 지난 수정 기록 삭제. 한 시간에 한 번만 돈다
create or replace function op__purge() returns void language plpgsql as $$
declare last timestamptz;
begin
  select value into last from op_meta where key = 'purge';
  if last is not null and last > now() - interval '1 hour' then return; end if;
  insert into op_meta (key, value) values ('purge', now()) on conflict (key) do update set value = now();
  update op_sessions s set purged = true,
    final_confirmed = c.confirmed, final_waiting = c.waiting, final_male = c.male, final_female = c.female
  from (select session_id, confirmed, waiting, male, female from op_session_counts) c
  where c.session_id = s.id and not s.purged and s.play_date < op__today() - 30;
  delete from op_signups g using op_sessions s where g.session_id = s.id and s.purged;
  delete from op_audit where at < now() - interval '1 year';
  delete from op_noshows where play_date < op__today() - 365;
  delete from op_pin_tries where updated_at < now() - interval '1 day' and (locked_until is null or locked_until < now());
end $$;

-- 이 기기의 신청인지: 신청한 기기이거나, 전화번호와 비밀번호로 연결한 기기
create or replace function op__owns(p_signup bigint, p_signup_hash text, p_hash text) returns boolean language sql stable as $$
  select p_signup_hash = p_hash or exists (select 1 from op_links l where l.signup_id = p_signup and l.device_hash = p_hash) $$;

-- 이 기기가 계좌를 볼 수 있으면 계좌와 금액 (확정 또는 늦은 취소 신청이 있을 때만)
create or replace function op__pay_for(p_court text, p_hash text) returns jsonb language plpgsql stable
set search_path = public, extensions as $$
declare p op_court_pay; c op_courts; conf bigint[]; late bigint[]; hold bigint[];
begin
  select * into p from op_court_pay where court_id = p_court;
  if p.court_id is null or p.account = '' then return null; end if;
  select * into c from op_courts where court_id = p_court;
  if c.pay_mode = 'link' then return null; end if;   -- 결제 링크 코트는 계좌를 안 보임
  -- account_hold, link_account 코트는 결제 대기 중인 기기에도 계좌를 보임 (2026-12-16 소유자 결정)
  select array_agg(g.session_id) filter (where g.status in ('confirmed','attended','noshow')),
         array_agg(g.session_id) filter (where g.status = 'late_cancel'),
         array_agg(g.session_id) filter (where g.status = 'hold')
    into conf, late, hold
  from op_signups g join op_sessions s on s.id = g.session_id
  where g.court_id = p_court and op__owns(g.id, g.device_hash, p_hash) and s.status <> 'cancelled' and s.play_date >= op__today()
    and (g.status in ('confirmed','attended','noshow','late_cancel') or (g.status = 'hold' and c.pay_mode in ('account_hold','link_account')));
  if conf is null and late is null and hold is null then return null; end if;
  return jsonb_build_object('bank', p.bank, 'account', p.account, 'holder', p.holder, 'fee_won', p.fee_won,
    'note', p.note, 'late_fee_won', c.late_fee_won,
    'confirmed_sessions', coalesce(to_jsonb(conf), '[]'::jsonb), 'late_sessions', coalesce(to_jsonb(late), '[]'::jsonb),
    'hold_sessions', coalesce(to_jsonb(hold), '[]'::jsonb));
end $$;

-- 이 기기의 신청 (오늘 이후 칸): 순서, 대기 번호, 칸 상태 포함
create or replace function op__mine(p_court text, p_hash text) returns jsonb language sql stable as $$
  select coalesce(jsonb_agg(jsonb_build_object(
    'signup_id', g.id, 'session_id', g.session_id, 'status', g.status, 'session_status', s.status,
    'cancel_by', g.cancel_by, 'nickname', g.nickname, 'gender', g.gender, 'level', g.level, 'dupr', g.dupr,
    'hold_until', g.hold_until, 'reported_at', g.reported_at, 'paid', g.paid,
    'order', o.rn, 'wait_no', case when g.status = 'waiting' then o.rn - s.capacity end) order by s.play_date, s.start_time, g.created_at), '[]'::jsonb)
  from op_signups g join op_sessions s on s.id = g.session_id
  left join lateral (
    select x.rn from (select id, row_number() over (order by sort_grp, sort_at, id) rn from op_signups
      where session_id = g.session_id and status in ('hold','confirmed','waiting','attended','noshow')) x where x.id = g.id) o on true
  where g.court_id = p_court and op__owns(g.id, g.device_hash, p_hash) and s.play_date >= op__today()
    and (g.status in ('hold','confirmed','waiting','attended','noshow','late_cancel') or (g.cancel_by = 'court'))
$$;

create or replace function op__nick_ok(n text) returns boolean language sql immutable as $$
  select char_length(n) between 2 and 12
     and n !~* '(https?:|://|www\.|\.(com|net|org|kr|io|me|co|ly|xyz|link|club)($|[^a-z])|open\.kakao|/)'
     and char_length(regexp_replace(n, '\D', '', 'g')) < 7
     and n !~ '01[016789][-. ]?[0-9]{3,4}'
     and n !~ '[<>\x00-\x1f]' $$;

-- 공개 목록용 이름 가리기: 홍길동 -> 홍*동, 김수 -> 김*, 남궁민수 -> 남**수
create or replace function op__mask(n text) returns text language sql immutable as $$
  select case when char_length(n) <= 1 then n
              when char_length(n) = 2 then left(n, 1) || '*'
              else left(n, 1) || repeat('*', char_length(n) - 2) || right(n, 1) end $$;

create or replace function op__device_ok(t text) returns boolean language sql immutable as $$
  select t ~ '^[A-Za-z0-9_-]{20,100}$' $$;

-- 관리자 키 확인: 회수된 키와 틀린 키는 같은 오류
create or replace function op__auth(p_key text, p_owner boolean) returns op_admins language plpgsql
set search_path = public, extensions as $$
declare a op_admins;
begin
  if p_key is null or char_length(p_key) < 20 then perform op__err('bad_key'); end if;
  select * into a from op_admins where key_hash = op__h(p_key) and revoked_at is null;
  if a.id is null then perform op__err('bad_key'); end if;
  if p_owner and a.role <> 'owner' then perform op__err('forbidden'); end if;
  return a;
end $$;

create or replace function op__site(p_key text) returns void language plpgsql
set search_path = public, extensions as $$
begin
  if p_key is null or char_length(p_key) < 20 or not exists (select 1 from op_site_keys where key_hash = op__h(p_key)) then
    perform op__err('bad_key'); end if;
end $$;

create or replace function op__log(p_court text, a op_admins, p_action text, p_target text, p_old jsonb, p_new jsonb) returns void language sql as $$
  insert into op_audit (court_id, admin_id, actor, action, target, old_value, new_value)
  values (p_court, a.id, coalesce(a.name, 'SY'), p_action, p_target, p_old, p_new) $$;

-- 명단 기록용 칸 이름과 순서 (신청자 이름 없음)
create or replace function op__signup_target(p_signup bigint) returns text language sql stable as $$
  select op__slot(s) || ' 칸 ' || coalesce(op__order(g.id)::text || '번', '취소된 신청')
  from op_signups g join op_sessions s on s.id = g.session_id where g.id = p_signup $$;

-- ---------- 공개 함수 (anon) ----------
-- 이번 주와 다음 주 칸, 인원, 이 기기의 신청과 순서, (확정/늦은 취소 기기만) 계좌
create or replace function op_week(p_court text, p_device text default null) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare c op_courts; h text; res jsonb;
begin
  perform op__purge();
  select * into c from op_courts where court_id = p_court;
  if c.court_id is null or not c.active then perform op__err('no_court'); end if;
  perform op__gen(p_court);
  perform op__expire(p_court);
  if p_device is not null and op__device_ok(p_device) then h := op__h(p_device); end if;
  res := jsonb_build_object(
    'court', jsonb_build_object('court_id', c.court_id, 'name', c.name, 'notice', c.notice, 'paused', c.paused,
       'cancel_hours', c.cancel_hours, 'late_fee_won', c.late_fee_won, 'min_players', c.min_players, 'show_names', c.show_names, 'levels', to_jsonb(c.levels),
       'pay_mode', c.pay_mode, 'pay_link', case when c.pay_mode in ('link','link_account') then c.pay_link else '' end,
       'hold_minutes', c.hold_minutes, 'promote_minutes', c.promote_minutes, 'cancel_mode', c.cancel_mode,
       'contact_phone', c.contact_phone, 'contact_kakao', c.contact_kakao, 'contact_insta', c.contact_insta,
       'pay_set', c.pay_mode <> 'link' and exists (select 1 from op_court_pay p where p.court_id = c.court_id and p.account <> '')),   -- 계좌가 있는지만 (대기 기기 안내용)
    'today', op__today(), 'now', now(),
    'sessions', (select coalesce(jsonb_agg(to_jsonb(v) || jsonb_build_object('starts_at', op__starts(v.play_date, v.start_time))
                 order by v.play_date, v.start_time), '[]'::jsonb)
                 from op_session_counts v where v.court_id = p_court and v.play_date between op__today() and op__today() + 14),   -- 15일치
    'names', case when c.show_names then (select coalesce(jsonb_agg(to_jsonb(n) order by n.session_id, n.ord), '[]'::jsonb) from op_names(p_court) n) else '[]'::jsonb end,
    'mine', case when h is null then '[]'::jsonb else op__mine(p_court, h) end,
    'pay', case when h is null then null else op__pay_for(p_court, h) end);
  return res;
end $$;

-- 이름 공개가 켜진 코트만: 칸별 순서, 가운데를 가린 이름, 성별 (꺼진 코트는 빈 결과). 전체 이름은 내보내지 않음
drop function if exists op_names(text);
create or replace function op_names(p_court text) returns table (session_id bigint, ord integer, nickname text, gender text, waiting boolean, hold boolean)
language sql stable security definer set search_path = public, extensions as $$
  select x.session_id, x.rn::int, op__mask(x.nickname), x.gender, x.status = 'waiting', x.status = 'hold'
  from (select g.session_id, g.nickname, g.gender, g.status, s.capacity,
               row_number() over (partition by g.session_id order by g.sort_grp, g.sort_at, g.id) rn
        from op_signups g join op_sessions s on s.id = g.session_id join op_courts c on c.court_id = s.court_id
        where s.court_id = p_court and c.show_names and c.active and s.status <> 'cancelled'
          and s.play_date >= op__today() and g.status in ('hold','confirmed','waiting','attended','noshow')) x
$$;

-- 여러 칸 한 번에 신청. 이미 살아 있는 신청이 있는 칸은 이름/성별/레벨/DUPR만 고침(순서 유지)
-- 전화번호 필수(2026-12-16 소유자 결정)로 인자가 늘어서 옛 함수를 지움
-- 4자리 비밀번호(p_pin, 2026-12-16)가 늘어서 옛 함수를 지움. 비밀번호 없이 온 신청(예전 화면)은 받되 다른 기기에서 불러올 수 없음
drop function if exists op_signup(bigint[], text, text, text, numeric, text, boolean);
drop function if exists op_signup(bigint[], text, text, text, numeric, text, boolean, text);
create or replace function op_signup(p_sessions bigint[], p_nickname text, p_gender text, p_level text, p_dupr numeric,
                                     p_device text, p_consent boolean, p_phone text default null, p_pin text default null) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare h text; nick text := btrim(coalesce(p_nickname, '')); s op_sessions; c op_courts; court text;
        out jsonb := '[]'::jsonb; cur op_signups; act int; wmax int; today_n int; new_n int := 0; new_id bigint; o int; st text;
        ph text := op__phone(p_phone); pin_h text;
begin
  if p_consent is not true then perform op__err('consent'); end if;
  if ph is null then perform op__err('phone'); end if;
  if p_pin is not null and p_pin !~ '^[0-9]{4}$' then perform op__err('pin'); end if;
  if p_pin is not null then pin_h := extensions.crypt(p_pin, extensions.gen_salt('bf', 6)); end if;
  if p_device is null or not op__device_ok(p_device) then perform op__err('device'); end if;
  if not op__nick_ok(nick) then perform op__err('nickname'); end if;
  if p_gender is null or p_gender not in ('M','F') then perform op__err('gender'); end if;
  -- DUPR 허용 범위 1.000~8.000은 확인 필요 (DUPR 공식 범위를 확인하지 않았음)
  if p_dupr is not null and (p_dupr < 1 or p_dupr > 8 or p_dupr <> round(p_dupr, 3)) then perform op__err('dupr'); end if;
  if p_sessions is null or cardinality(p_sessions) = 0 or cardinality(p_sessions) > 20 then perform op__err('sessions'); end if;
  select array_agg(distinct x order by x) into p_sessions from unnest(p_sessions) x;
  select count(distinct court_id), min(court_id) into act, court from op_sessions where id = any(p_sessions);
  if act <> 1 then perform op__err('sessions'); end if;
  select * into c from op_courts where court_id = court;
  if not c.active then perform op__err('no_court'); end if;
  if not (p_level = any(c.levels)) then perform op__err('level'); end if;
  perform op__expire(court);
  h := op__h(p_device);
  select count(*) into today_n from op_signups
   where device_hash = h and created_at >= (op__today()::timestamp at time zone 'Asia/Seoul');
  -- 칸을 잠가서 동시에 눌러도 정원을 넘지 않게
  perform 1 from op_sessions where id = any(p_sessions) order by id for update;
  for s in select * from op_sessions where id = any(p_sessions) order by play_date, start_time, id loop
    select * into cur from op_signups where session_id = s.id and op__owns(id, device_hash, h) and status in ('hold','confirmed','waiting','attended','noshow')
      order by created_at limit 1;
    if cur.id is not null then
      update op_signups set nickname = nick, gender = p_gender, level = p_level, dupr = p_dupr, phone = ph, pin_hash = coalesce(pin_h, pin_hash), updated_at = now() where id = cur.id;
      o := op__order(cur.id);
      out := out || jsonb_build_object('session_id', s.id, 'result', 'updated', 'signup_id', cur.id, 'status', cur.status, 'hold_until', cur.hold_until,
                                       'order', o, 'wait_no', case when cur.status = 'waiting' then o - s.capacity end);
      continue;
    end if;
    if s.status <> 'open' or c.paused then out := out || jsonb_build_object('session_id', s.id, 'result', 'closed'); continue; end if;
    if now() >= op__starts(s.play_date, s.start_time) then out := out || jsonb_build_object('session_id', s.id, 'result', 'started'); continue; end if;
    if today_n + new_n >= 10 then out := out || jsonb_build_object('session_id', s.id, 'result', 'limit'); continue; end if;
    select count(*) into act from op_signups where session_id = s.id and status in ('hold','confirmed','waiting','attended','noshow');
    wmax := (s.capacity + 1) / 2;
    if act >= s.capacity + wmax then out := out || jsonb_build_object('session_id', s.id, 'result', 'full'); continue; end if;
    -- 결제 링크 코트는 자리가 있으면 결제 대기(hold_minutes 동안 자리 잡아 둠), 계좌 코트는 바로 확정
    st := case when act >= s.capacity then 'waiting' when c.pay_mode in ('link','account_hold','link_account') then 'hold' else 'confirmed' end;
    insert into op_signups (session_id, court_id, nickname, gender, level, dupr, phone, pin_hash, device_hash, status, hold_until)
    values (s.id, s.court_id, nick, p_gender, p_level, p_dupr, ph, pin_h, h, st,
            case when st = 'hold' then least(now() + make_interval(mins => c.hold_minutes), op__starts(s.play_date, s.start_time)) end)
    returning id into new_id;
    new_n := new_n + 1;
    out := out || jsonb_build_object('session_id', s.id, 'result', st, 'signup_id', new_id, 'order', op__order(new_id),
                                     'hold_until', (select hold_until from op_signups where id = new_id),
                                     'wait_no', case when st = 'waiting' then act + 1 - s.capacity end);
  end loop;
  return jsonb_build_object('results', out, 'pay', op__pay_for(court, h), 'mine', op__mine(court, h));
end $$;

-- 내 신청 취소. 대기 1번 자동 확정(결제 링크 코트는 결제 대기로)
--  cancel_mode hours: 확정된 신청이 시작까지 cancel_hours보다 적게 남기고 취소하면 늦은 취소 (대기자는 무료, 2026-12-15 소유자 결정)
--  cancel_mode day_before: 전날 23:59(한국 시간)까지 무료, 이용 당일에는 확정된 신청 취소 불가 (2026-12-16 소유자 결정). 결제 대기와 대기는 언제든 취소
create or replace function op_cancel(p_signup bigint, p_device text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare g op_signups; s op_sessions; c op_courts; late boolean := false; h text;
begin
  if p_device is null or not op__device_ok(p_device) then perform op__err('device'); end if;
  h := op__h(p_device);
  select * into g from op_signups where id = p_signup;
  if g.id is null or not op__owns(g.id, g.device_hash, h) then perform op__err('not_yours'); end if;
  perform op__expire(g.court_id);
  select * into g from op_signups where id = p_signup;
  select * into s from op_sessions where id = g.session_id for update;
  if g.status not in ('hold','confirmed','waiting') then perform op__err('not_active'); end if;
  if now() >= op__starts(s.play_date, s.start_time) then perform op__err('started'); end if;
  select * into c from op_courts where court_id = s.court_id;
  if c.cancel_mode = 'day_before' then
    if g.status = 'confirmed' and op__today() >= s.play_date then perform op__err('same_day'); end if;
  else
    late := g.status = 'confirmed' and now() > op__starts(s.play_date, s.start_time) - make_interval(hours => c.cancel_hours);
  end if;
  update op_signups set status = case when late then 'late_cancel' else 'cancelled' end, hold_until = null,
         cancelled_at = now(), cancel_by = 'self', updated_at = now() where id = g.id;
  perform op__rebalance(s.id);
  return jsonb_build_object('status', case when late then 'late_cancel' else 'cancelled' end,
    'late_fee_won', case when late then c.late_fee_won end, 'pay', op__pay_for(s.court_id, h), 'mine', op__mine(s.court_id, h));
end $$;

-- 결제했어요: 결제 대기(hold) 신청을 확정으로. 순서는 이 버튼을 누른 시각 기준. 실제 결제는 운영자가 확인(paid 체크)
create or replace function op_pay_report(p_signup bigint, p_device text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare g op_signups; h text;
begin
  if p_device is null or not op__device_ok(p_device) then perform op__err('device'); end if;
  h := op__h(p_device);
  select * into g from op_signups where id = p_signup;
  if g.id is null or not op__owns(g.id, g.device_hash, h) then perform op__err('not_yours'); end if;
  perform op__expire(g.court_id);
  perform 1 from op_sessions where id = g.session_id for update;
  select * into g from op_signups where id = p_signup;
  if g.status = 'cancelled' and g.cancel_by = 'expired' then perform op__err('expired'); end if;
  if g.status <> 'hold' then perform op__err('not_hold'); end if;
  update op_signups set status = 'confirmed', reported_at = clock_timestamp(), hold_until = null, updated_at = now() where id = g.id;
  return jsonb_build_object('status', 'confirmed', 'order', op__order(g.id), 'mine', op__mine(g.court_id, h));
end $$;

-- 다른 기기에서 불러오기: 이 코트에서 같은 전화번호와 비밀번호로 한 신청(오늘 이후 칸)을 이 기기에 연결
-- 틀리면 오류 대신 결과로 돌려줌 (오류를 내면 틀린 횟수 기록까지 되돌려지므로). 10번 틀리면 30분 막음 (2026-12-16 소유자 결정)
create or replace function op_link(p_court text, p_phone text, p_pin text, p_device text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare h text; ph text := op__phone(p_phone); k text; t op_pin_tries; n int := 0;
begin
  if p_device is null or not op__device_ok(p_device) then perform op__err('device'); end if;
  if ph is null then perform op__err('phone'); end if;
  if p_pin is null or p_pin !~ '^[0-9]{4}$' then perform op__err('pin'); end if;
  h := op__h(p_device);
  k := op__h('pin:' || coalesce(p_court, '') || ':' || ph);
  insert into op_pin_tries (key_hash) values (k) on conflict (key_hash) do nothing;
  select * into t from op_pin_tries where key_hash = k for update;
  if t.locked_until is not null and t.locked_until > now() then
    return jsonb_build_object('linked', 0, 'error', 'locked', 'until', t.locked_until);
  end if;
  with m as (
    select g.id from op_signups g join op_sessions s on s.id = g.session_id
    where g.court_id = p_court and g.phone = ph and g.pin_hash is not null and g.pin_hash = extensions.crypt(p_pin, g.pin_hash)
      and s.play_date >= op__today()
  ), ins as (
    insert into op_links (signup_id, device_hash) select m.id, h from m
    on conflict (signup_id, device_hash) do nothing returning 1
  ) select (select count(*) from m) into n;
  if n = 0 then
    if t.fails + 1 >= 10 then
      update op_pin_tries set fails = 0, locked_until = now() + interval '30 minutes', updated_at = now() where key_hash = k;
      return jsonb_build_object('linked', 0, 'error', 'locked', 'until', now() + interval '30 minutes');
    end if;
    update op_pin_tries set fails = t.fails + 1, locked_until = null, updated_at = now() where key_hash = k;
    return jsonb_build_object('linked', 0, 'error', 'pin_wrong', 'left', 10 - (t.fails + 1));
  end if;
  delete from op_pin_tries where key_hash = k;
  return jsonb_build_object('linked', n);
end $$;

-- 하루 한 번 GitHub Actions가 부름: 정리 작업과 칸 만들기 (Supabase 무료 프로젝트 멈춤 방지)
create or replace function op_ping() returns text
language plpgsql security definer set search_path = public, extensions as $$
declare r record;
begin
  perform op__purge();
  perform op__expire(null);
  for r in select court_id from op_courts where active loop perform op__gen(r.court_id); end loop;
  return 'ok';
end $$;

-- ---------- 관리 함수 (관리자 키) ----------
create or replace function op_admin_me(p_key text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; c op_courts; p op_court_pay;
begin
  a := op__auth(p_key, false);
  perform op__purge(); perform op__gen(a.court_id); perform op__expire(a.court_id);
  select * into c from op_courts where court_id = a.court_id;
  select * into p from op_court_pay where court_id = a.court_id;
  return jsonb_build_object('admin', jsonb_build_object('id', a.id, 'name', a.name, 'role', a.role),
    'court', to_jsonb(c), 'today', op__today(), 'now', now(),
    'templates', (select coalesce(jsonb_agg(to_jsonb(t) order by t.weekday, t.start_time), '[]'::jsonb) from op_templates t where t.court_id = a.court_id),
    'pay', case when a.role = 'owner' and p.court_id is not null then to_jsonb(p) - 'court_id' end);
end $$;

-- 칸과 명단: p_from부터 p_days일 (최대 42일)
create or replace function op_admin_sessions(p_key text, p_from date, p_days integer default 14) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins;
begin
  a := op__auth(p_key, false);
  if p_from is null or p_days is null or p_days < 1 or p_days > 42 then perform op__err('invalid'); end if;
  perform op__expire(a.court_id);
  return (select coalesce(jsonb_agg(to_jsonb(v) || jsonb_build_object('purged', s.purged, 'edited', s.edited, 'template_id', s.template_id,
      'signups', (select coalesce(jsonb_agg(jsonb_build_object(
          'id', g.id, 'order', o.rn, 'created_at', g.created_at, 'nickname', g.nickname, 'gender', g.gender, 'level', g.level,
          'dupr', g.dupr, 'phone', g.phone, 'status', g.status, 'paid', g.paid, 'late_fee_paid', g.late_fee_paid, 'cancel_by', g.cancel_by,
          'cancelled_at', g.cancelled_at, 'direct', g.added_by is not null, 'hold_until', g.hold_until, 'reported_at', g.reported_at,
          'reapply', exists (select 1 from op_signups e where e.session_id = g.session_id and e.device_hash = g.device_hash and e.created_at < g.created_at),
          'noshows', (select count(*) from op_noshows n where n.court_id = g.court_id
                        and (n.device_hash = g.device_hash or (g.phone is not null and n.phone = g.phone))))
          order by o.rn nulls last, g.created_at), '[]'::jsonb)
        from op_signups g
        left join lateral (select x.rn from (select id, row_number() over (order by sort_grp, sort_at, id) rn from op_signups
           where session_id = g.session_id and status in ('hold','confirmed','waiting','attended','noshow')) x where x.id = g.id) o on true
        where g.session_id = s.id)) order by v.play_date, v.start_time), '[]'::jsonb)
    from op_session_counts v join op_sessions s on s.id = v.session_id
    where v.court_id = a.court_id and v.play_date between p_from and p_from + p_days - 1);
end $$;

-- 반복 일정 추가/수정. 이미 만들어진 앞으로의 칸(한 주 수정 안 한 칸)에도 바로 반영
create or replace function op_admin_template_save(p_key text, p_id bigint, p_weekday integer, p_start time, p_end time,
  p_level text, p_capacity integer, p_fee integer, p_active boolean default true) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; t op_templates; old jsonb; r record;
begin
  a := op__auth(p_key, false);
  if p_weekday not between 1 and 7 or p_start is null or p_end is null or p_end <= p_start
     or char_length(btrim(coalesce(p_level, ''))) not between 1 and 20 or p_capacity not between 1 and 100
     or (p_fee is not null and p_fee not between 0 and 1000000) then perform op__err('invalid'); end if;
  if p_id is null then
    insert into op_templates (court_id, weekday, start_time, end_time, level, capacity, fee_won, active)
    values (a.court_id, p_weekday, p_start, p_end, btrim(p_level), p_capacity, p_fee, coalesce(p_active, true)) returning * into t;
    perform op__log(a.court_id, a, '반복 일정 추가', null, null, to_jsonb(t) - 'court_id' - 'created_at');
  else
    select * into t from op_templates where id = p_id and court_id = a.court_id;
    if t.id is null then perform op__err('not_found'); end if;
    old := to_jsonb(t) - 'court_id' - 'created_at';
    update op_templates set weekday = p_weekday, start_time = p_start, end_time = p_end, level = btrim(p_level),
           capacity = p_capacity, fee_won = p_fee, active = coalesce(p_active, true) where id = p_id returning * into t;
    perform op__log(a.court_id, a, '반복 일정 수정', null, old, to_jsonb(t) - 'court_id' - 'created_at');
    for r in select * from op_sessions where template_id = t.id and not edited and play_date >= op__today() and status = 'open' loop
      if t.active and extract(isodow from r.play_date) = t.weekday then
        update op_sessions set start_time = t.start_time, end_time = t.end_time, level = t.level, capacity = t.capacity, fee_won = t.fee_won where id = r.id;
        perform op__rebalance(r.id);
      elsif not exists (select 1 from op_signups where session_id = r.id) then
        delete from op_sessions where id = r.id;
      end if;
    end loop;
  end if;
  perform op__gen(a.court_id);
  return to_jsonb(t);
end $$;

-- 한 주 수정: 칸 하나 추가(p_id null) 또는 그 주 칸 하나의 시간/레벨/정원/참가비 변경
create or replace function op_admin_session_save(p_key text, p_id bigint, p_date date, p_start time, p_end time,
  p_level text, p_capacity integer, p_fee integer) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; s op_sessions; c op_courts; old jsonb;
begin
  a := op__auth(p_key, false);
  select * into c from op_courts where court_id = a.court_id;
  if p_date is null or p_start is null or p_end is null or p_end <= p_start
     or char_length(btrim(coalesce(p_level, ''))) not between 1 and 20
     or (p_capacity is not null and p_capacity not between 1 and 100)
     or (p_fee is not null and p_fee not between 0 and 1000000) then perform op__err('invalid'); end if;
  -- 칸 날짜는 오늘부터 6개월 안 (2026-12-16 소유자 결정). 이미 지난 칸을 고칠 때만 지난 날짜를 그대로 둘 수 있다
  if p_date > (op__today() + interval '6 months')::date then perform op__err('date_range'); end if;
  if p_date < op__today() and (p_id is null or p_date <> (select play_date from op_sessions where id = p_id)) then perform op__err('date_range'); end if;
  if p_id is null then
    insert into op_sessions (court_id, play_date, start_time, end_time, level, capacity, fee_won, edited)
    values (a.court_id, p_date, p_start, p_end, btrim(p_level), coalesce(p_capacity, c.default_capacity), p_fee, true) returning * into s;
    perform op__log(a.court_id, a, '칸 추가', op__slot(s), null,
      jsonb_build_object('date', s.play_date, 'start', s.start_time, 'end', s.end_time, 'level', s.level, 'capacity', s.capacity, 'fee_won', s.fee_won));
  else
    select * into s from op_sessions where id = p_id and court_id = a.court_id for update;
    if s.id is null then perform op__err('not_found'); end if;
    old := jsonb_build_object('date', s.play_date, 'start', s.start_time, 'end', s.end_time, 'level', s.level, 'capacity', s.capacity, 'fee_won', s.fee_won);
    update op_sessions set play_date = p_date, start_time = p_start, end_time = p_end, level = btrim(p_level),
           capacity = coalesce(p_capacity, s.capacity), fee_won = p_fee, edited = true where id = p_id returning * into s;
    perform op__rebalance(s.id);
    perform op__log(a.court_id, a, '칸 수정', op__slot(s), old,
      jsonb_build_object('date', s.play_date, 'start', s.start_time, 'end', s.end_time, 'level', s.level, 'capacity', s.capacity, 'fee_won', s.fee_won));
  end if;
  return to_jsonb(s);
end $$;

-- 칸 상태: open 열림, closed 닫힘(신청 막음), cancelled 취소(코트 사정: 신청을 늦은 취소비 없이 정리)
create or replace function op_admin_session_status(p_key text, p_id bigint, p_status text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; s op_sessions; n int := 0;
begin
  a := op__auth(p_key, false);
  if p_status not in ('open','closed','cancelled') then perform op__err('invalid'); end if;
  select * into s from op_sessions where id = p_id and court_id = a.court_id for update;
  if s.id is null then perform op__err('not_found'); end if;
  update op_sessions set status = p_status where id = p_id;
  if p_status = 'cancelled' then
    update op_signups set status = 'cancelled', cancel_by = 'court', cancelled_at = now(), updated_at = now()
    where session_id = p_id and status in ('hold','confirmed','waiting','attended','noshow','late_cancel');
    get diagnostics n = row_count;
  end if;
  perform op__log(a.court_id, a, '칸 상태', op__slot(s), jsonb_build_object('status', s.status),
                  jsonb_build_object('status', p_status) || case when p_status = 'cancelled' then jsonb_build_object('cleared_signups', n) else '{}'::jsonb end);
  return jsonb_build_object('status', p_status, 'cleared', n);
end $$;

-- 명단 체크: attended 참석, noshow 노쇼, paid 입금, late_fee_paid 취소비 받음, remove 신청 지우기(관리자 취소, 취소비 없음)
create or replace function op_admin_signup_mark(p_key text, p_signup bigint, p_field text, p_value boolean) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; g op_signups; tgt text; old jsonb; nw jsonb;
begin
  a := op__auth(p_key, false);
  select * into g from op_signups where id = p_signup and court_id = a.court_id;
  if g.id is null then perform op__err('not_found'); end if;
  perform 1 from op_sessions where id = g.session_id for update;
  tgt := op__signup_target(g.id);
  if p_field = 'attended' or p_field = 'noshow' then
    if g.status not in ('confirmed','attended','noshow') then perform op__err('invalid'); end if;
    old := jsonb_build_object('status', g.status);
    update op_signups set status = case when p_value then p_field else 'confirmed' end, updated_at = now() where id = g.id;
    nw := jsonb_build_object('status', case when p_value then p_field else 'confirmed' end);
  elsif p_field = 'paid' then
    old := jsonb_build_object('paid', g.paid); update op_signups set paid = coalesce(p_value, false), updated_at = now() where id = g.id;
    nw := jsonb_build_object('paid', coalesce(p_value, false));
  elsif p_field = 'late_fee_paid' then
    if g.status <> 'late_cancel' then perform op__err('invalid'); end if;
    old := jsonb_build_object('late_fee_paid', g.late_fee_paid); update op_signups set late_fee_paid = coalesce(p_value, false), updated_at = now() where id = g.id;
    nw := jsonb_build_object('late_fee_paid', coalesce(p_value, false));
  elsif p_field = 'remove' and p_value then
    if g.status not in ('hold','confirmed','waiting','attended','noshow') then perform op__err('invalid'); end if;
    old := jsonb_build_object('status', g.status);
    update op_signups set status = 'cancelled', cancel_by = 'admin', cancelled_at = now(), updated_at = now() where id = g.id;
    perform op__rebalance(g.session_id);
    nw := jsonb_build_object('status', 'cancelled');
  else
    perform op__err('invalid');
  end if;
  perform op__log(a.court_id, a, case p_field when 'attended' then '참석 체크' when 'noshow' then '노쇼 체크' when 'paid' then '입금 체크'
                  when 'late_fee_paid' then '취소비 받음 체크' else '신청 지우기' end, tgt, old, nw);
  return jsonb_build_object('ok', true);
end $$;

-- 직접 추가: 카톡이나 전화로 받은 사람을 관리자가 대신 넣음 (정원과 대기 규칙은 같음)
drop function if exists op_admin_signup_add(text, bigint, text, text, text, numeric);
create or replace function op_admin_signup_add(p_key text, p_session bigint, p_nickname text, p_gender text, p_level text, p_dupr numeric,
                                               p_phone text default null) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; s op_sessions; c op_courts; act int; nick text := btrim(coalesce(p_nickname, '')); new_id bigint; st text;
begin
  a := op__auth(p_key, false);
  select * into s from op_sessions where id = p_session and court_id = a.court_id for update;
  if s.id is null then perform op__err('not_found'); end if;
  if s.status = 'cancelled' then perform op__err('closed'); end if;
  select * into c from op_courts where court_id = a.court_id;
  if char_length(nick) not between 1 and 12 or nick ~ '[<>\x00-\x1f]' then perform op__err('nickname'); end if;
  if p_gender is null or p_gender not in ('M','F') then perform op__err('gender'); end if;
  if not (p_level = any(c.levels)) then perform op__err('level'); end if;
  if p_dupr is not null and (p_dupr < 1 or p_dupr > 8) then perform op__err('dupr'); end if;
  -- 직접 추가는 전화번호 선택 (받았으면 넣어 두면 노쇼 기록이 이어짐)
  if btrim(coalesce(p_phone, '')) <> '' and op__phone(p_phone) is null then perform op__err('phone'); end if;
  perform op__expire(a.court_id);
  select count(*) into act from op_signups where session_id = s.id and status in ('hold','confirmed','waiting','attended','noshow');
  if act >= s.capacity + (s.capacity + 1) / 2 then perform op__err('full'); end if;
  st := case when act < s.capacity then 'confirmed' else 'waiting' end;
  -- 결제 링크 코트에서 관리자가 넣은 사람은 결제 대기 없이 확정 (네이버 등에서 이미 예약한 사람)
  insert into op_signups (session_id, court_id, nickname, gender, level, dupr, phone, device_hash, status, added_by, reported_at)
  values (s.id, s.court_id, nick, p_gender, p_level, p_dupr, op__phone(p_phone), 'admin:' || op__newkey(), st, a.id,
          case when c.pay_mode in ('link','account_hold','link_account') then clock_timestamp() end) returning id into new_id;
  perform op__log(a.court_id, a, '직접 추가', op__signup_target(new_id), null, jsonb_build_object('status', st));
  return jsonb_build_object('signup_id', new_id, 'status', st, 'order', act + 1);
end $$;

-- 공지 한 줄과 신청 잠시 막기 (대표와 관리자 모두, 2026-12-15 소유자 결정)
create or replace function op_admin_notice(p_key text, p_notice text, p_paused boolean) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; c op_courts; n op_courts; o jsonb := '{}'; w jsonb := '{}';
begin
  a := op__auth(p_key, false);
  if char_length(coalesce(p_notice, '')) > 200 or p_paused is null then perform op__err('invalid'); end if;
  select * into c from op_courts where court_id = a.court_id for update;
  update op_courts set notice = btrim(coalesce(p_notice, '')), paused = p_paused where court_id = a.court_id returning * into n;
  if c.notice is distinct from n.notice then o := o || jsonb_build_object('notice', c.notice); w := w || jsonb_build_object('notice', n.notice); end if;
  if c.paused is distinct from n.paused then o := o || jsonb_build_object('paused', c.paused); w := w || jsonb_build_object('paused', n.paused); end if;
  if w <> '{}'::jsonb then perform op__log(a.court_id, a, '공지와 신청 막기', null, o, w); end if;
  return jsonb_build_object('notice', n.notice, 'paused', n.paused);
end $$;

-- 코트 연락처 (관리자 누구나): 전화, 카카오톡 오픈채팅/채널 주소, 인스타그램 아이디. 빈 값은 숨김, p_reset이면 사이트 기본값으로
create or replace function op_admin_contact(p_key text, p_phone text, p_kakao text, p_insta text, p_reset boolean default false) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; c op_courts; n op_courts;
        ph text := btrim(coalesce(p_phone, '')); kk text := btrim(coalesce(p_kakao, '')); ig text := btrim(coalesce(p_insta, ''));
begin
  a := op__auth(p_key, false);
  if p_reset is not true then
    if ph <> '' and (ph !~ '^[0-9-]{9,14}$' or char_length(regexp_replace(ph, '\D', '', 'g')) not between 9 and 12) then perform op__err('contact_phone'); end if;
    if kk <> '' and kk !~ '^https://(open\.kakao\.com/o/|pf\.kakao\.com/)[A-Za-z0-9_]+$' then perform op__err('contact_kakao'); end if;
    if ig !~ '^[A-Za-z0-9_.]{0,30}$' then perform op__err('contact_insta'); end if;
  end if;
  select * into c from op_courts where court_id = a.court_id for update;
  if p_reset is true then
    update op_courts set contact_phone = null, contact_kakao = null, contact_insta = null where court_id = a.court_id returning * into n;
  else
    update op_courts set contact_phone = ph, contact_kakao = kk, contact_insta = ig where court_id = a.court_id returning * into n;
  end if;
  perform op__log(a.court_id, a, '코트 연락처', null,
    jsonb_build_object('contact_phone', c.contact_phone, 'contact_kakao', c.contact_kakao, 'contact_insta', c.contact_insta),
    jsonb_build_object('contact_phone', n.contact_phone, 'contact_kakao', n.contact_kakao, 'contact_insta', n.contact_insta));
  return jsonb_build_object('contact_phone', n.contact_phone, 'contact_kakao', n.contact_kakao, 'contact_insta', n.contact_insta);
end $$;

-- 설정 (대표만): 취소 규칙, 늦은 취소비, 기본 정원, 최소 인원, 이름 공개, 결제 방식(계좌/결제 링크), 결제 대기 시간
drop function if exists op_admin_settings(text, text, boolean, integer, integer, integer, boolean);
drop function if exists op_admin_settings(text, text, boolean, integer, integer, integer, integer, boolean);
drop function if exists op_admin_settings(text, integer, integer, integer, integer, boolean);
create or replace function op_admin_settings(p_key text, p_cancel_hours integer,
  p_late_fee integer, p_default_capacity integer, p_min_players integer, p_show_names boolean,
  p_cancel_mode text, p_pay_mode text, p_pay_link text, p_hold_minutes integer, p_promote_minutes integer) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; c op_courts; n op_courts; o jsonb := '{}'; w jsonb := '{}'; k text; lnk text := btrim(coalesce(p_pay_link, ''));
begin
  a := op__auth(p_key, true);
  if p_cancel_hours not between 0 and 72 or p_late_fee not between 0 and 100000
     or p_default_capacity not between 1 and 100 or p_min_players is null or p_min_players not between 0 and 100 or p_show_names is null
     or p_cancel_mode is null or p_cancel_mode not in ('hours','day_before') or p_pay_mode is null or p_pay_mode not in ('account','link','account_hold','link_account')
     or p_hold_minutes is null or p_hold_minutes not between 5 and 1440 or p_promote_minutes is null or p_promote_minutes not between 5 and 1440
     or char_length(lnk) > 300 or (lnk <> '' and lnk !~ '^https://[^\s<>"'']+$') or (p_pay_mode in ('link','link_account') and lnk = '') then perform op__err('invalid'); end if;
  select * into c from op_courts where court_id = a.court_id for update;
  update op_courts set cancel_hours = p_cancel_hours, late_fee_won = p_late_fee, default_capacity = p_default_capacity,
         min_players = p_min_players, show_names = p_show_names, cancel_mode = p_cancel_mode, pay_mode = p_pay_mode, pay_link = lnk,
         hold_minutes = p_hold_minutes, promote_minutes = p_promote_minutes
   where court_id = a.court_id returning * into n;
  foreach k in array array['cancel_hours','late_fee_won','default_capacity','min_players','show_names','cancel_mode','pay_mode','pay_link','hold_minutes','promote_minutes'] loop
    if to_jsonb(c) -> k is distinct from to_jsonb(n) -> k then o := o || jsonb_build_object(k, to_jsonb(c) -> k); w := w || jsonb_build_object(k, to_jsonb(n) -> k); end if;
  end loop;
  if c.pay_mode is distinct from n.pay_mode then
    -- 결제 방식을 바꾸면 순서 기준을 다시 계산. 결제 대기는 확정으로 (계좌 코트에는 결제 대기가 없음)
    if n.pay_mode = 'account' then update op_signups set status = 'confirmed', hold_until = null, updated_at = now() where court_id = a.court_id and status = 'hold'; end if;
    update op_signups set updated_at = now() where court_id = a.court_id;
  end if;
  if w <> '{}'::jsonb then perform op__log(a.court_id, a, '설정', null, o, w); end if;
  return to_jsonb(n);
end $$;

-- 참가비 계좌 (대표만). 계좌번호를 비우면 계좌 정보를 지움(안내 상자 숨김). 기록에는 계좌번호 뒤 4자리만
create or replace function op_admin_pay_save(p_key text, p_bank text, p_account text, p_holder text, p_fee integer, p_note text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; p op_court_pay; acc text := btrim(coalesce(p_account, ''));
  mask text;
begin
  a := op__auth(p_key, true);
  if char_length(coalesce(p_bank, '')) > 30 or char_length(acc) > 40 or acc !~ '^[0-9 -]*$' or char_length(coalesce(p_holder, '')) > 30
     or char_length(coalesce(p_note, '')) > 100 or (p_fee is not null and p_fee not between 0 and 1000000) then perform op__err('invalid'); end if;
  select * into p from op_court_pay where court_id = a.court_id;
  if acc = '' then
    delete from op_court_pay where court_id = a.court_id;
    if p.court_id is not null then
      perform op__log(a.court_id, a, '참가비 계좌 삭제', null, jsonb_build_object('bank', p.bank, 'account', '****' || right(regexp_replace(p.account, '\D', '', 'g'), 4), 'holder', p.holder, 'fee_won', p.fee_won), null);
    end if;
    return null;
  end if;
  insert into op_court_pay (court_id, bank, account, holder, fee_won, note, updated_at)
  values (a.court_id, btrim(coalesce(p_bank, '')), acc, btrim(coalesce(p_holder, '')), p_fee,
          coalesce(nullif(btrim(coalesce(p_note, '')), ''), '입금자명은 신청한 이름으로 해 주세요'), now())
  on conflict (court_id) do update set bank = excluded.bank, account = excluded.account, holder = excluded.holder,
     fee_won = excluded.fee_won, note = excluded.note, updated_at = now();
  mask := '****' || right(regexp_replace(acc, '\D', '', 'g'), 4);
  perform op__log(a.court_id, a, '참가비 계좌', null,
    case when p.court_id is null then null else jsonb_build_object('bank', p.bank, 'account', '****' || right(regexp_replace(p.account, '\D', '', 'g'), 4), 'holder', p.holder, 'fee_won', p.fee_won, 'note', p.note) end,
    jsonb_build_object('bank', btrim(coalesce(p_bank, '')), 'account', mask, 'holder', btrim(coalesce(p_holder, '')), 'fee_won', p_fee,
                       'note', coalesce(nullif(btrim(coalesce(p_note, '')), ''), '입금자명은 신청한 이름으로 해 주세요')));
  return (select to_jsonb(x) - 'court_id' from op_court_pay x where court_id = a.court_id);
end $$;

-- 관리자 목록, 추가, 회수, 대표 넘기기 (대표만)
create or replace function op_admin_admins(p_key text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins;
begin
  a := op__auth(p_key, true);
  return (select coalesce(jsonb_agg(jsonb_build_object('id', x.id, 'name', x.name, 'role', x.role, 'created_at', x.created_at,
            'created_by', coalesce(b.name, 'SY'), 'revoked_at', x.revoked_at, 'me', x.id = a.id) order by x.revoked_at nulls first, x.created_at), '[]'::jsonb)
          from op_admins x left join op_admins b on b.id = x.created_by where x.court_id = a.court_id);
end $$;

create or replace function op_admin_admin_add(p_key text, p_name text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; k text := op__newkey(); n op_admins;
begin
  a := op__auth(p_key, true);
  if char_length(btrim(coalesce(p_name, ''))) not between 1 and 30 then perform op__err('invalid'); end if;
  insert into op_admins (court_id, name, role, key_hash, created_by) values (a.court_id, btrim(p_name), 'staff', op__h(k), a.id) returning * into n;
  perform op__log(a.court_id, a, '관리자 추가', n.name, null, jsonb_build_object('id', n.id, 'name', n.name, 'role', n.role));
  return jsonb_build_object('id', n.id, 'name', n.name, 'key', k);   -- 키는 이때 한 번만 내려감
end $$;

create or replace function op_admin_admin_revoke(p_key text, p_admin bigint) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; x op_admins;
begin
  a := op__auth(p_key, true);
  select * into x from op_admins where id = p_admin and court_id = a.court_id and revoked_at is null;
  if x.id is null then perform op__err('not_found'); end if;
  if x.role = 'owner' then perform op__err('forbidden'); end if;
  update op_admins set revoked_at = now() where id = x.id;
  perform op__log(a.court_id, a, '관리자 회수', x.name, jsonb_build_object('id', x.id, 'name', x.name, 'role', x.role), null);
  return jsonb_build_object('ok', true);
end $$;

create or replace function op_admin_owner_transfer(p_key text, p_admin bigint) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins; x op_admins;
begin
  a := op__auth(p_key, true);
  select * into x from op_admins where id = p_admin and court_id = a.court_id and revoked_at is null and role = 'staff';
  if x.id is null then perform op__err('not_found'); end if;
  update op_admins set role = 'owner' where id = x.id;
  update op_admins set role = 'staff' where id = a.id;
  perform op__log(a.court_id, a, '대표 넘기기', x.name, jsonb_build_object('owner', a.name), jsonb_build_object('owner', x.name));
  return jsonb_build_object('ok', true);
end $$;

-- 수정 기록 (대표만, 최근 것부터, 관리자별 거르기)
create or replace function op_admin_audit(p_key text, p_admin bigint default null, p_limit integer default 200) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare a op_admins;
begin
  a := op__auth(p_key, true);
  return (select coalesce(jsonb_agg(to_jsonb(x) order by x.at desc), '[]'::jsonb) from (
    select id, admin_id, actor, at, action, target, old_value, new_value from op_audit
    where court_id = a.court_id and (p_admin is null or admin_id = p_admin)
    order by at desc limit least(greatest(coalesce(p_limit, 200), 1), 1000)) x);
end $$;

-- ---------- SY 전용 함수 (SY 키) ----------
create or replace function op_site_courts(p_site text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
begin
  perform op__site(p_site);
  return (select coalesce(jsonb_agg(jsonb_build_object('court_id', c.court_id, 'name', c.name, 'active', c.active, 'show_names', c.show_names,
    'created_at', c.created_at, 'admins', (select coalesce(jsonb_agg(jsonb_build_object('id', x.id, 'name', x.name, 'role', x.role,
       'created_at', x.created_at, 'revoked_at', x.revoked_at) order by x.revoked_at nulls first, x.role, x.created_at), '[]'::jsonb)
       from op_admins x where x.court_id = c.court_id)) order by c.created_at), '[]'::jsonb) from op_courts c);
end $$;

-- 코트 추가와 대표 지정. 대표 링크 키는 이때 한 번만 내려감
create or replace function op_site_court_add(p_site text, p_court text, p_name text, p_owner text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare k text := op__newkey(); n op_admins;
begin
  perform op__site(p_site);
  if p_court is null or p_court !~ '^[a-z0-9_]{2,40}$' or char_length(btrim(coalesce(p_name, ''))) not between 1 and 60
     or char_length(btrim(coalesce(p_owner, ''))) not between 1 and 30 then perform op__err('invalid'); end if;
  if exists (select 1 from op_courts where court_id = p_court) then perform op__err('exists'); end if;
  insert into op_courts (court_id, name) values (p_court, btrim(p_name));
  insert into op_admins (court_id, name, role, key_hash) values (p_court, btrim(p_owner), 'owner', op__h(k)) returning * into n;
  perform op__log(p_court, null::op_admins, '코트 추가', btrim(p_name), null, jsonb_build_object('court_id', p_court, 'owner', n.name));
  return jsonb_build_object('court_id', p_court, 'admin_id', n.id, 'key', k);
end $$;

-- 대표 새로 지정 (대표가 링크를 잃었을 때 등): 기존 대표는 관리자로 바뀜
create or replace function op_site_owner_new(p_site text, p_court text, p_owner text) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare k text := op__newkey(); n op_admins;
begin
  perform op__site(p_site);
  if not exists (select 1 from op_courts where court_id = p_court) or char_length(btrim(coalesce(p_owner, ''))) not between 1 and 30 then perform op__err('invalid'); end if;
  update op_admins set role = 'staff' where court_id = p_court and role = 'owner';
  insert into op_admins (court_id, name, role, key_hash) values (p_court, btrim(p_owner), 'owner', op__h(k)) returning * into n;
  perform op__log(p_court, null::op_admins, '대표 지정', n.name, null, jsonb_build_object('owner', n.name));
  return jsonb_build_object('court_id', p_court, 'admin_id', n.id, 'key', k);
end $$;

create or replace function op_site_admin_revoke(p_site text, p_admin bigint) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare x op_admins;
begin
  perform op__site(p_site);
  select * into x from op_admins where id = p_admin and revoked_at is null;
  if x.id is null then perform op__err('not_found'); end if;
  update op_admins set revoked_at = now() where id = x.id;
  perform op__log(x.court_id, null::op_admins, '관리자 회수', x.name, jsonb_build_object('id', x.id, 'name', x.name, 'role', x.role), null);
  return jsonb_build_object('ok', true);
end $$;

-- 모집판 끄기/켜기. 끄면 그 코트의 계좌 정보를 지움
create or replace function op_site_court_active(p_site text, p_court text, p_active boolean) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
declare c op_courts;
begin
  perform op__site(p_site);
  select * into c from op_courts where court_id = p_court;
  if c.court_id is null or p_active is null then perform op__err('invalid'); end if;
  update op_courts set active = p_active where court_id = p_court;
  if not p_active then delete from op_court_pay where court_id = p_court; end if;
  perform op__log(p_court, null::op_admins, '모집판 사용', null, jsonb_build_object('active', c.active), jsonb_build_object('active', p_active));
  return jsonb_build_object('ok', true);
end $$;

create or replace function op_site_audit(p_site text, p_court text default null, p_limit integer default 300) returns jsonb
language plpgsql security definer set search_path = public, extensions as $$
begin
  perform op__site(p_site);
  return (select coalesce(jsonb_agg(to_jsonb(x) order by x.at desc), '[]'::jsonb) from (
    select id, court_id, admin_id, actor, at, action, target, old_value, new_value from op_audit
    where p_court is null or court_id = p_court order by at desc limit least(greatest(coalesce(p_limit, 300), 1), 2000)) x);
end $$;

-- ---------- 함수 실행 권한 ----------
-- 모든 op 함수의 기본 실행 권한을 거두고, 브라우저가 부르는 것만 anon에 다시 준다 (op__ 도우미는 anon이 못 부름)
do $$
declare f record;
begin
  for f in select p.oid::regprocedure as sig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
           where n.nspname = 'public' and p.proname like 'op\_%' loop
    execute format('revoke all on function %s from public, anon, authenticated', f.sig);
    if f.sig::text !~ '^op__' then
      execute format('grant execute on function %s to anon, authenticated', f.sig);
    end if;
  end loop;
end $$;

-- PostgREST가 바뀐 함수 목록을 바로 다시 읽게 함
notify pgrst, 'reload schema';

-- ---------- 처음 한 번: SY 키 만들기 ----------
-- 아래 주석을 풀어 SQL Editor에서 한 번 실행하면 SY 키가 한 번만 화면에 나오고, 데이터베이스에는 해시만 남는다.
-- 나온 키를 안전한 곳에 보관하고 https://playpickleballkorea.com/openplay/site-admin.html#<키> 로 들어가 코트를 등록한다.
-- 키를 잃으면 같은 SQL을 다시 실행해 새 키를 만들고, 옛 키는 delete from op_site_keys where created_at < '<새 키 만든 시각>'; 으로 지운다.
--
-- with k as (select op__newkey() as site_key),
--      ins as (insert into op_site_keys (key_hash) select op__h(site_key) from k)
-- select site_key as "SY 키 (한 번만 보임, 복사해 두기)" from k;
