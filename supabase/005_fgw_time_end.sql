-- Felix Gear Wars: "end today" rows for the add-time skill (fgw_time_grants). kind 'add' is a grant (1 to 120 minutes);
-- kind 'end' stops play for the day on each signed-in device (minutes is 0). Run after test_005_fgw_time_end.sql passed.
-- Safe to re-run.

alter table public.fgw_time_grants add column if not exists kind text not null default 'add';
alter table public.fgw_time_grants drop constraint if exists fgw_time_grants_kind_check;
alter table public.fgw_time_grants add constraint fgw_time_grants_kind_check check (kind in ('add', 'end'));
alter table public.fgw_time_grants drop constraint if exists fgw_time_grants_minutes_check;
alter table public.fgw_time_grants add constraint fgw_time_grants_minutes_check
  check ((kind = 'add' and minutes between 1 and 120) or (kind = 'end' and minutes = 0));
