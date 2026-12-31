-- Rolled-back test for 003_fgw_drafts.sql. Run first. It ends in a RESULT message and leaves nothing behind.
-- The IP comes from a simulated request header, as PostgREST sets it for a real call.
do $$
declare
  saved jsonb; again jsonb; older jsonb; cnt int; pol int; rls boolean; reg int; anon_ok boolean; bad_day boolean := false;
  k1 text;
begin
  create table if not exists public.fgw_drafts (
    session_key text primary key,
    day date not null,
    doc jsonb not null default '{}'::jsonb,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
  );
  alter table public.fgw_drafts enable row level security;
  revoke all on public.fgw_drafts from anon;
  revoke all on public.fgw_drafts from authenticated;
  grant select on public.fgw_drafts to authenticated;
  drop policy if exists "Family can read fgw_drafts" on public.fgw_drafts;
  create policy "Family can read fgw_drafts" on public.fgw_drafts for select to authenticated using (true);

  -- the function body from 003, created here so the test runs the same code
  perform set_config('request.headers', '{"x-forwarded-for": "203.0.113.7, 10.0.0.1"}', true);
  create or replace function public.fgw_save_draft(p_day text, p_doc jsonb)
  returns jsonb language plpgsql security definer set search_path = public as $f$
  declare
    hdr json := coalesce(nullif(current_setting('request.headers', true), ''), '{}')::json;
    ip text := trim(split_part(coalesce(hdr->>'x-forwarded-for', hdr->>'x-real-ip', 'unknown'), ',', 1));
    key text; cur jsonb; k text; v jsonb;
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
    insert into public.fgw_drafts (session_key, day, doc, updated_at) values (key, p_day::date, cur, now())
    on conflict (session_key) do update set doc = excluded.doc, updated_at = excluded.updated_at;
    return cur;
  end;
  $f$;

  saved := public.fgw_save_draft('2026-12-31', '{"1-3": {"paras": ["<em>one</em>"], "at": "2026-12-31T10:00:00Z"}}');
  again := public.fgw_save_draft('2026-12-31', '{"1-3": {"paras": ["newer"], "at": "2026-12-31T11:00:00Z"}, "2-1": {"paras": ["two"], "at": "2026-12-31T09:00:00Z"}}');
  older := public.fgw_save_draft('2026-12-31', '{"1-3": {"paras": ["older copy"], "at": "2026-12-31T08:00:00Z"}}');
  select count(*) into cnt from public.fgw_drafts;
  k1 := (select session_key from public.fgw_drafts limit 1);
  if (older -> '1-3' ->> 'at') <> '2026-12-31T11:00:00Z' then raise exception 'older copy replaced a newer one'; end if;
  if (again -> '2-1' ->> 'paras') is null then raise exception 'new chapter not added'; end if;
  begin perform public.fgw_save_draft('31-12-2026', '{}'); bad_day := false; exception when others then bad_day := true; end;
  if not bad_day then raise exception 'bad day was accepted'; end if;
  select count(*) into pol from pg_policies where schemaname = 'public' and tablename = 'fgw_drafts';
  select relrowsecurity into rls from pg_class where relname = 'fgw_drafts';
  select count(*) into reg from public.app_table_registry where app = 'felix-gear-wars' and object_name = 'fgw_drafts';
  anon_ok := has_function_privilege('anon', 'public.fgw_save_draft(text, jsonb)', 'execute');

  raise exception 'RESULT: session_rows=% policies=% rls=% registry=% anon_can_save=% ip_stored=no', cnt, pol, rls, reg, anon_ok;
end $$;
