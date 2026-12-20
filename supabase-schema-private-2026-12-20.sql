-- Schema private (somente schema, sem dados)
-- Projeto Supabase da escola / SB Suporte.
create schema if not exists private;

grant usage on schema private to "postgres";
grant create on schema private to "postgres";

create table if not exists private."worker_secrets" (
  "name" text not null,
  "sha256" text not null
);
alter table private.worker_secrets add constraint "worker_secrets_pkey" PRIMARY KEY (name);
CREATE UNIQUE INDEX worker_secrets_pkey ON private.worker_secrets USING btree (name);
CREATE OR REPLACE FUNCTION private.check_worker_secret(p_secret text)
 RETURNS boolean
 LANGUAGE sql
 SECURITY DEFINER
 SET search_path TO 'private', 'public'
AS $function$ select exists(select 1 from private.worker_secrets where name='whatsapp_rpc' and sha256=encode(extensions.digest(coalesce(p_secret,''),'sha256'),'hex')) $function$;
revoke all on function private."check_worker_secret"(p_secret text) from public, anon, authenticated;
grant execute on function private."check_worker_secret"(p_secret text) to "postgres";
grant insert on private."worker_secrets" to "postgres";
grant select on private."worker_secrets" to "postgres";
grant update on private."worker_secrets" to "postgres";
grant delete on private."worker_secrets" to "postgres";
grant truncate on private."worker_secrets" to "postgres";
grant references on private."worker_secrets" to "postgres";
grant trigger on private."worker_secrets" to "postgres";
grant maintain on private."worker_secrets" to "postgres";
