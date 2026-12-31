-- Rolled-back test for 005_fgw_time_end.sql. Run first. It ends in a RESULT message and leaves nothing behind.
do $$
declare
  cnt int; ok_end boolean; rej_add boolean; rej_end boolean; kinds int;
begin
  alter table public.fgw_time_grants add column if not exists kind text not null default 'add';
  alter table public.fgw_time_grants drop constraint if exists fgw_time_grants_kind_check;
  alter table public.fgw_time_grants add constraint fgw_time_grants_kind_check check (kind in ('add', 'end'));
  alter table public.fgw_time_grants drop constraint if exists fgw_time_grants_minutes_check;
  alter table public.fgw_time_grants add constraint fgw_time_grants_minutes_check
    check ((kind = 'add' and minutes between 1 and 120) or (kind = 'end' and minutes = 0));

  insert into public.fgw_time_grants (reader, minutes, kind, granted_by) values ('everyone', 0, 'end', 'test');
  ok_end := true;
  begin
    insert into public.fgw_time_grants (reader, minutes, kind) values ('everyone', -100, 'add');
    rej_add := false;
  exception when check_violation then rej_add := true;
  end;
  begin
    insert into public.fgw_time_grants (reader, minutes, kind) values ('everyone', 5, 'end');
    rej_end := false;
  exception when check_violation then rej_end := true;
  end;
  insert into public.fgw_time_grants (reader, minutes, kind) values ('everyone', 7, 'add');
  select count(*) into cnt from public.fgw_time_grants;
  select count(distinct kind) into kinds from public.fgw_time_grants;

  raise exception 'RESULT: rows=% end_ok=% negative_add_rejected=% end_with_minutes_rejected=% kinds=%', cnt, ok_end, rej_add, rej_end, kinds;
end $$;
