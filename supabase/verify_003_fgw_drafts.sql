-- Read-only checks to paste back after 003_fgw_drafts.sql. Changes nothing.
select relname, relrowsecurity as rls_on from pg_class where relname = 'fgw_drafts';
select tablename, policyname, cmd, roles from pg_policies where schemaname = 'public' and tablename = 'fgw_drafts' order by 1, 2;
select routine_name, security_type from information_schema.routines where routine_schema = 'public' and routine_name = 'fgw_save_draft';
select has_function_privilege('anon', 'public.fgw_save_draft(text, jsonb)', 'execute') as anon_can_save,
       has_function_privilege('authenticated', 'public.fgw_save_draft(text, jsonb)', 'execute') as signed_in_can_save;
select app, object_name, object_type, access from public.app_table_registry where app = 'felix-gear-wars' and object_name = 'fgw_drafts';
select object_name from public.app_table_unregistered where object_name = 'fgw_drafts';
