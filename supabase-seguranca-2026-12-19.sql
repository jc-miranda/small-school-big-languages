-- Segurança SB 2026-12-19
-- 1) profiles.personal_email: só o dono (via RPC), colegas não veem.
--    Sem grant de SELECT/INSERT/UPDATE na coluna para anon/authenticated;
--    colunas públicas continuam legíveis (RLS: dono ou colega de turma).
revoke all on table public.profiles from public, anon, authenticated;
grant select (id, display_name, institutional_email, photo_path, created_at, theme)
  on public.profiles to authenticated;
grant insert (id, display_name, institutional_email, photo_path, theme)
  on public.profiles to authenticated;
grant update (display_name, institutional_email, photo_path, theme)
  on public.profiles to authenticated;
alter policy profiles_select on public.profiles to authenticated;
alter policy profiles_insert on public.profiles to authenticated;
alter policy profiles_update on public.profiles to authenticated;

create or replace function public.get_my_personal_email()
returns text
language sql
stable
security definer
set search_path = public
as $$ select personal_email from public.profiles where id = auth.uid() $$;

create or replace function public.set_my_personal_email(p_email text)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  if auth.uid() is null then raise exception 'sem acesso'; end if;
  if p_email is not null and trim(p_email) <> ''
     and trim(p_email) !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' then
    raise exception 'email invalido';
  end if;
  update public.profiles
     set personal_email = nullif(trim(coalesce(p_email,'')), '')
   where id = auth.uid();
end $$;

revoke all on function public.get_my_personal_email() from public, anon;
revoke all on function public.set_my_personal_email(text) from public, anon;
grant execute on function public.get_my_personal_email() to authenticated;
grant execute on function public.set_my_personal_email(text) to authenticated;

-- 2) create_support_account: somente o dono (dominic.suporte@sbidiomas.edu.br).
create or replace function public.create_support_account(p_name text)
 returns table(institutional_email text, temp_password text)
 language plpgsql
 security definer
 set search_path to 'public', 'auth', 'extensions'
as $function$
declare
  v_name text := trim(coalesce(p_name,''));
  v_base text; v_email text; v_pass text; v_id uuid := gen_random_uuid(); n int := 1;
begin
  if lower(coalesce(auth.jwt()->>'email','')) <> 'dominic.suporte@sbidiomas.edu.br' then
    raise exception 'sem acesso: somente o dono pode criar contas de suporte';
  end if;
  if length(v_name) < 2 then raise exception 'nome curto'; end if;
  v_base := lower(regexp_replace(split_part(v_name,' ',1), '[^a-zA-Z0-9]', '', 'g'));
  v_base := translate(v_base, 'áàâãäéèêëíìîïóòôõöúùûüçñ', 'aaaaaeeeeiiiiooooouuuucn');
  if v_base = '' then raise exception 'nome invalido'; end if;
  v_email := v_base || '.suporte@sbidiomas.edu.br';
  while exists(select 1 from auth.users where email=v_email) loop
    n := n + 1;
    v_email := v_base || n || '.suporte@sbidiomas.edu.br';
  end loop;
  v_pass := 'Sb!' || substr(replace(gen_random_uuid()::text,'-',''),1,10) || '7';
  insert into auth.users (instance_id,id,aud,role,email,encrypted_password,email_confirmed_at,
    raw_app_meta_data,raw_user_meta_data,created_at,updated_at,confirmation_token,recovery_token,
    email_change_token_new,email_change,email_change_token_current,phone_change,phone_change_token,reauthentication_token)
  values ('00000000-0000-0000-0000-000000000000',v_id,'authenticated','authenticated',v_email,
    crypt(v_pass, gen_salt('bf')),now(),'{"provider":"email","providers":["email"]}'::jsonb,
    jsonb_build_object('display_name',v_name),now(),now(),'','','','','','','','');
  insert into auth.identities (id,user_id,provider_id,identity_data,provider,last_sign_in_at,created_at,updated_at)
  values (gen_random_uuid(),v_id,v_id::text,jsonb_build_object('sub',v_id::text,'email',v_email,'email_verified',true),'email',null,now(),now());
  insert into public.profiles (id,display_name,institutional_email) values (v_id,v_name,v_email)
  on conflict (id) do nothing;
  return query select v_email, v_pass;
end $function$;

revoke all on function public.create_support_account(text) from public, anon;
grant execute on function public.create_support_account(text) to authenticated, service_role;
