-- Read-only checks to paste back after 004_fgw_time_grants.sql. Changes nothing.
select relname, relrowsecurity as rls_on from pg_class where relname = 'fgw_time_grants';
select policyname, cmd, roles from pg_policies where schemaname = 'public' and tablename = 'fgw_time_grants' order by 1;
select app, object_name, object_type, access from public.app_table_registry where app = 'felix-gear-wars' and object_name = 'fgw_time_grants';
select count(*) as grants_today from public.fgw_time_grants where granted_at >= date_trunc('day', now());
