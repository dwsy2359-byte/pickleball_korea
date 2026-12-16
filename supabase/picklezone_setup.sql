-- 피클존 영등포 오픈플레이 모집판 시작 (2026-12-16 소유자 요청, 코치님 허락)
-- schema.sql을 먼저 실행한 뒤, Supabase SQL Editor에서 이 파일을 한 번만 실행한다.
-- 맨 아래 결과에 나오는 "대표 링크 키"는 한 번만 보인다. 복사해서 아래 주소로 코치님께만 전달:
--   https://playpickleballkorea.com/openplay/admin.html#<대표 링크 키>
-- 만드는 것: 코트(계좌 + 결제 대기 30분, 대기자 120분, 전날 23:59까지 무료 취소, 최소 4명, 기본 정원 7),
--           12/20(일) 18:00-20:00 초급&중급, 20:00-22:00 중급/상급 (정원 7, 20,000원), 대표 관리자(피클존 코치).
-- 계좌는 코치님이 관리 화면 "설정 > 참가비 계좌"에 직접 넣는다. 넣기 전에는 결제 대기 상자에 "계좌 안내가 아직 없어요"가 보인다.

do $$ begin
  if exists (select 1 from op_courts where court_id = 'picklezone') then
    raise exception '이미 picklezone 코트가 있어요. 이 파일은 처음 한 번만 실행해요.';
  end if;
end $$;

with c as (
  insert into op_courts (court_id, name, pay_mode, cancel_mode, min_players, default_capacity, late_fee_won, hold_minutes, promote_minutes)
  values ('picklezone', '피클존 영등포', 'account_hold', 'day_before', 4, 7, 0, 30, 120)
  returning court_id),
s as (
  insert into op_sessions (court_id, play_date, start_time, end_time, level, capacity, fee_won, edited)
  select c.court_id, v.d::date, v.t1::time, v.t2::time, v.lv, 7, 20000, true
  from c, (values ('2026-12-20', '18:00', '20:00', '초급&중급'),
                  ('2026-12-20', '20:00', '22:00', '중급/상급')) v(d, t1, t2, lv)
  returning id),
k as (select op__newkey() as key),
a as (
  insert into op_admins (court_id, name, role, key_hash)
  select c.court_id, '피클존 코치', 'owner', op__h(k.key) from c, k
  returning id)
select k.key as "대표 링크 키 (한 번만 보임, 복사해 두기)", (select count(*) from s) as "만든 칸 수"
from k, a;
