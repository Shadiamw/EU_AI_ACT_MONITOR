-- Phase 6 Part 3 Rule 5 (manual check M7, AC-06 storage-layer permissions).
-- Connect with the application role named in DATABASE_URL. Do not put the URL or any
-- password in this file. Example:
--   psql "$PSQL_URL" -v ON_ERROR_STOP=1 -f tools/m7_grants.sql
-- where PSQL_URL is DATABASE_URL with the SQLAlchemy driver prefix removed.
--
-- Lists, for CURRENT_USER, the privileges on the five insert-only tables, then every
-- trigger on those tables whose definition blocks UPDATE and DELETE.

SELECT current_user AS role;

SELECT table_name, privilege_type
FROM information_schema.role_table_grants
WHERE grantee = current_user
  AND table_schema = 'public'
  AND table_name IN (
      'ledger_entry',
      'disposition',
      'report',
      'report_submission',
      'ledger_verification_run'
  )
ORDER BY table_name, privilege_type;

SELECT c.relname AS table_name,
       t.tgname AS trigger_name,
       pg_get_triggerdef(t.oid) AS definition
FROM pg_trigger t
JOIN pg_class c ON c.oid = t.tgrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE NOT t.tgisinternal
  AND n.nspname = 'public'
  AND c.relname IN (
      'ledger_entry',
      'disposition',
      'report',
      'report_submission',
      'ledger_verification_run'
  )
  AND pg_get_triggerdef(t.oid) ILIKE '%UPDATE%'
  AND pg_get_triggerdef(t.oid) ILIKE '%DELETE%'
ORDER BY c.relname, t.tgname;
