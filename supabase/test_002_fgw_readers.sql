-- Rolled-back test for 002_fgw_readers.sql. Run first. It ends in a RESULT message and leaves nothing behind.
do $$
declare
  cnt int; pol int; rls boolean; reg int; fk int;
begin
  create table if not exists public.fgw_readers (
    id uuid primary key default gen_random_uuid(),
    source_id uuid not null unique,
    name text not null,
    avatar text not null,
    role text not null default '',
    display_order int not null default 0,
    copied_at timestamptz not null default now()
  );
  create table if not exists public.fgw_reader_progress (
    reader_id uuid not null references public.fgw_readers (id) on delete cascade,
    book text not null,
    page int not null,
    state jsonb not null default '{}'::jsonb,
    updated_at timestamptz not null default now(),
    primary key (reader_id, book)
  );
  alter table public.fgw_readers enable row level security;
  alter table public.fgw_reader_progress enable row level security;
  revoke all on public.fgw_readers from anon;
  revoke all on public.fgw_reader_progress from anon;
  grant select, insert, update on public.fgw_readers to authenticated;
  grant select, insert, update on public.fgw_reader_progress to authenticated;
  drop policy if exists "Family can read fgw_readers" on public.fgw_readers;
  create policy "Family can read fgw_readers" on public.fgw_readers for select to authenticated using (true);
  drop policy if exists "Family can copy fgw_readers" on public.fgw_readers;
  create policy "Family can copy fgw_readers" on public.fgw_readers for insert to authenticated with check (true);
  drop policy if exists "Family can refresh fgw_readers" on public.fgw_readers;
  create policy "Family can refresh fgw_readers" on public.fgw_readers for update to authenticated using (true) with check (true);
  drop policy if exists "Family can read fgw_reader_progress" on public.fgw_reader_progress;
  create policy "Family can read fgw_reader_progress" on public.fgw_reader_progress for select to authenticated using (true);
  drop policy if exists "Family can save fgw_reader_progress" on public.fgw_reader_progress;
  create policy "Family can save fgw_reader_progress" on public.fgw_reader_progress for insert to authenticated with check (true);
  drop policy if exists "Family can update fgw_reader_progress" on public.fgw_reader_progress;
  create policy "Family can update fgw_reader_progress" on public.fgw_reader_progress for update to authenticated using (true) with check (true);
  insert into public.app_table_registry (app, object_name, object_type, access, description, repo)
  values ('felix-gear-wars', 'fgw_readers', 'table', 'owner', 'test', 'ShimmyCane/Felix-Gear-Wars'),
         ('felix-gear-wars', 'fgw_reader_progress', 'table', 'owner', 'test', 'ShimmyCane/Felix-Gear-Wars')
  on conflict (app, object_name) do nothing;

  insert into public.fgw_readers (source_id, name, avatar) values (gen_random_uuid(), 'test', '🐮');
  insert into public.fgw_reader_progress (reader_id, book, page)
  select id, 'book4', 3 from public.fgw_readers limit 1;
  select count(*) into cnt from public.fgw_reader_progress;
  select count(*) into pol from pg_policies where schemaname = 'public' and tablename in ('fgw_readers', 'fgw_reader_progress');
  select count(*) into rls from pg_class where relname in ('fgw_readers', 'fgw_reader_progress') and relrowsecurity;
  select count(*) into reg from public.app_table_registry where app = 'felix-gear-wars' and object_name in ('fgw_readers', 'fgw_reader_progress');
  select count(*) into fk from information_schema.referential_constraints where constraint_schema = 'public';

  raise exception 'RESULT: progress_rows=% policies=% rls_tables=% registry=% fks=%', cnt, pol, rls, reg, fk;
end $$;
