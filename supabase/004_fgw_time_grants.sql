-- Felix Gear Wars: extra screen time added by a grown-up, in the Family project (the add-time skill writes here).
-- One row per grant. reader is 'everyone' or a family member's id (the same id as family_members.id / fgw_readers.source_id).
-- Grants stack: each row adds its minutes. The game reads today's rows for the chosen reader and for 'everyone'.
-- Run after test_004_fgw_time_grants.sql passed. Safe to re-run.

create table if not exists public.fgw_time_grants (
  id uuid primary key default gen_random_uuid(),
  reader text not null,                            -- 'everyone', or a family member id
  minutes int not null check (minutes between 1 and 120),
  granted_at timestamptz not null default now(),
  granted_by text not null default ''              -- a short label only (never an email address)
);

create index if not exists fgw_time_grants_day on public.fgw_time_grants (granted_at);

alter table public.fgw_time_grants enable row level security;
revoke all on public.fgw_time_grants from anon;
grant select, insert on public.fgw_time_grants to authenticated;

drop policy if exists "Family can read fgw_time_grants" on public.fgw_time_grants;
create policy "Family can read fgw_time_grants" on public.fgw_time_grants
  for select to authenticated using (true);
drop policy if exists "Family can add fgw_time_grants" on public.fgw_time_grants;
create policy "Family can add fgw_time_grants" on public.fgw_time_grants
  for insert to authenticated with check (true);

insert into public.app_table_registry (app, object_name, object_type, access, description, repo)
values ('felix-gear-wars', 'fgw_time_grants', 'table', 'owner', 'Felix Gear Wars: extra screen time added by a grown-up (family)', 'ShimmyCane/Felix-Gear-Wars')
on conflict (app, object_name) do nothing;
