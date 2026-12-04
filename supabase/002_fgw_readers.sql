-- Felix Gear Wars: readers and their reading progress in the Family project.
-- fgw_readers is a COPY of family_members (id, name, avatar, role): the page copies the rows on each load and never writes
-- to family_members. fgw_reader_progress keeps each reader's last page per book. Run after test_002_fgw_readers.sql passed.
-- Safe to re-run.

create table if not exists public.fgw_readers (
  id uuid primary key default gen_random_uuid(),
  source_id uuid not null unique,                 -- family_members.id; the copy is keyed by it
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
  state jsonb not null default '{}'::jsonb,        -- path, sheet and knot, as the book keeps them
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
create policy "Family can read fgw_readers" on public.fgw_readers
  for select to authenticated using (true);
drop policy if exists "Family can copy fgw_readers" on public.fgw_readers;
create policy "Family can copy fgw_readers" on public.fgw_readers
  for insert to authenticated with check (true);
drop policy if exists "Family can refresh fgw_readers" on public.fgw_readers;
create policy "Family can refresh fgw_readers" on public.fgw_readers
  for update to authenticated using (true) with check (true);

drop policy if exists "Family can read fgw_reader_progress" on public.fgw_reader_progress;
create policy "Family can read fgw_reader_progress" on public.fgw_reader_progress
  for select to authenticated using (true);
drop policy if exists "Family can save fgw_reader_progress" on public.fgw_reader_progress;
create policy "Family can save fgw_reader_progress" on public.fgw_reader_progress
  for insert to authenticated with check (true);
drop policy if exists "Family can update fgw_reader_progress" on public.fgw_reader_progress;
create policy "Family can update fgw_reader_progress" on public.fgw_reader_progress
  for update to authenticated using (true) with check (true);

insert into public.app_table_registry (app, object_name, object_type, access, description, repo)
values ('felix-gear-wars', 'fgw_readers', 'table', 'owner', 'Felix Gear Wars readers: a copy of family_members (family)', 'ShimmyCane/Felix-Gear-Wars'),
       ('felix-gear-wars', 'fgw_reader_progress', 'table', 'owner', 'Felix Gear Wars: last page per reader and book (family)', 'ShimmyCane/Felix-Gear-Wars')
on conflict (app, object_name) do nothing;
