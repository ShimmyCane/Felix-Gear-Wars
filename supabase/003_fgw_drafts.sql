-- Felix Gear Wars: editing-mode drafts on the Books (lore) page, in the Family project.
-- One draft file per session. A session is the caller's IP address plus the calendar day (the day the reader
-- edited on, sent by the page). The IP is never stored: only a SHA-256 hash of "ip|day" is kept as the session key.
-- Drafts are never published from here. The page only reads its own published text; reviewers read these rows later.
-- Writes go through the function fgw_save_draft (no direct insert or update for the browser).
-- Run after test_003_fgw_drafts.sql passed. Safe to re-run.

create table if not exists public.fgw_drafts (
  session_key text primary key,                    -- sha256 of "ip|day", computed in fgw_save_draft
  day date not null,                               -- the calendar day of the session
  doc jsonb not null default '{}'::jsonb,          -- { "<book>-<chapter>": { paras: [html...], at, base, day, sent } }
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

alter table public.fgw_drafts enable row level security;
revoke all on public.fgw_drafts from anon;
revoke all on public.fgw_drafts from authenticated;
grant select on public.fgw_drafts to authenticated;

drop policy if exists "Family can read fgw_drafts" on public.fgw_drafts;
create policy "Family can read fgw_drafts" on public.fgw_drafts
  for select to authenticated using (true);

-- Save the chapters in p_doc into this session's file. A chapter already in the file is replaced only by a copy
-- that is at least as new (its "at" time). Returns the whole session file, so the page can bring in newer copies.
create or replace function public.fgw_save_draft(p_day text, p_doc jsonb)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
  hdr json := coalesce(nullif(current_setting('request.headers', true), ''), '{}')::json;
  ip text := trim(split_part(coalesce(hdr->>'x-forwarded-for', hdr->>'x-real-ip', 'unknown'), ',', 1));
  key text;
  cur jsonb;
  k text;
  v jsonb;
begin
  if p_day !~ '^\d{4}-\d{2}-\d{2}$' then raise exception 'day must be YYYY-MM-DD'; end if;
  if jsonb_typeof(p_doc) <> 'object' then raise exception 'doc must be an object'; end if;
  if length(p_doc::text) > 2000000 then raise exception 'draft too large'; end if;
  key := encode(sha256(convert_to(ip || '|' || p_day, 'UTF8')), 'hex');

  select doc into cur from public.fgw_drafts where session_key = key for update;
  if cur is null then cur := '{}'::jsonb; end if;
  for k, v in select * from jsonb_each(p_doc) loop
    if jsonb_typeof(v) = 'object' and ((cur -> k) is null or coalesce(v ->> 'at', '') >= coalesce(cur -> k ->> 'at', '')) then
      cur := jsonb_set(cur, array[k], v, true);
    end if;
  end loop;

  insert into public.fgw_drafts (session_key, day, doc, updated_at)
  values (key, p_day::date, cur, now())
  on conflict (session_key) do update set doc = excluded.doc, updated_at = excluded.updated_at;
  return cur;
end;
$$;

revoke all on function public.fgw_save_draft(text, jsonb) from public, anon;
grant execute on function public.fgw_save_draft(text, jsonb) to authenticated;

insert into public.app_table_registry (app, object_name, object_type, access, description, repo)
values ('felix-gear-wars', 'fgw_drafts', 'table', 'owner', 'Felix Gear Wars: Books editing-mode drafts, one file per session (IP and day, hashed) (family)', 'ShimmyCane/Felix-Gear-Wars')
on conflict (app, object_name) do nothing;
