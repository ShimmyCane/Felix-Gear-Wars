-- Read-only checks to paste back after 002_fgw_readers.sql. Changes nothing.
select relname, relrowsecurity as rls_on from pg_class where relname in ('fgw_readers', 'fgw_reader_progress') order by 1;
select tablename, policyname, cmd, roles from pg_policies where schemaname = 'public' and tablename in ('fgw_readers', 'fgw_reader_progress') order by 1, 2;
select app, object_name, object_type, access from public.app_table_registry where app = 'felix-gear-wars';
select object_name from public.app_table_unregistered where object_name in ('fgw_readers', 'fgw_reader_progress');
