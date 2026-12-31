-- Rolled-back test for 004_fgw_time_grants.sql. Run first. It ends in a RESULT message and leaves nothing behind.
do $$
declare
  cnt int; pol int; rls boolean; reg int; bad int;
begin
  create table if not exists public.fgw_time_grants (
    id uuid primary key default gen_random_uuid(),
    reader text not null,
    minutes int not null check (minutes between 1 and 120),
    granted_at timestamptz not null default now(),
    granted_by text not null default ''
  );
  create index if not exists fgw_time_grants_day on public.fgw_time_grants (granted_at);
  alter table public.fgw_time_grants enable row level security;
  revoke all on public.fgw_time_grants from anon;
  grant select, insert on public.fgw_time_grants to authenticated;
  drop policy if exists "Family can read fgw_time_grants" on public.fgw_time_grants;
  create policy "Family can read fgw_time_grants" on public.fgw_time_grants for select to authenticated using (true);
  drop policy if exists "Family can add fgw_time_grants" on public.fgw_time_grants;
  create policy "Family can add fgw_time_grants" on public.fgw_time_grants for insert to authenticated with check (true);
  insert into public.app_table_registry (app, object_name, object_type, access, description, repo)
  values ('felix-gear-wars', 'fgw_time_grants', 'table', 'owner', 'test', 'ShimmyCane/Felix-Gear-Wars')
  on conflict (app, object_name) do nothing;

  insert into public.fgw_time_grants (reader, minutes, granted_by) values ('everyone', 7, 'test'), ('everyone', 7, 'test');
  select count(*) into cnt from public.fgw_time_grants;
  begin
    insert into public.fgw_time_grants (reader, minutes) values ('everyone', 500);
    bad := 1;
  exception when check_violation then bad := 0;
  end;
  select count(*) into pol from pg_policies where schemaname = 'public' and tablename = 'fgw_time_grants';
  select relrowsecurity into rls from pg_class where relname = 'fgw_time_grants';
  select count(*) into reg from public.app_table_registry where app = 'felix-gear-wars' and object_name = 'fgw_time_grants';

  raise exception 'RESULT: rows=% over_limit_rejected=% policies=% rls=% registry=%', cnt, (bad = 0), pol, rls, reg;
end $$;
