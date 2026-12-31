-- Read-only checks to paste back after 005_fgw_time_end.sql. Changes nothing.
select column_name, data_type, column_default from information_schema.columns where table_schema = 'public' and table_name = 'fgw_time_grants' order by ordinal_position;
select conname, pg_get_constraintdef(oid) from pg_constraint where conrelid = 'public.fgw_time_grants'::regclass order by 1;
select kind, count(*) from public.fgw_time_grants group by kind;
