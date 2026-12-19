-- Captcha (Turnstile) na matrícula — backend, 2026-12-19
--
-- Fluxo novo: o formulário público envia o pedido para POST /enrollment no
-- Worker (sb-suporte/whatsapp-webhook/worker.js), que confere o Turnstile
-- (siteverify) e só então chama esta RPC com o segredo do Worker
-- (WORKER_RPC_SECRET, conferido por private.check_worker_secret — mesmo
-- padrão de insert_whatsapp_ticket_v2).
--
-- O Worker chama o PostgREST com a publishable key, ou seja, como role
-- `anon`; por isso o EXECUTE é concedido a `anon`. Isso não abre a função
-- para o público: sem o segredo correto do Worker ela levanta 'forbidden'
-- antes de inserir qualquer coisa. PUBLIC e authenticated não executam.
--
-- As constraints da tabela (enroll_*) e o trigger guard_enroll_rate
-- (1 pedido por WhatsApp por hora) continuam valendo para o insert daqui.
--
-- NÃO faz parte deste arquivo (passos posteriores, separados):
--   * remover a policy anon de insert direto (enroll_insert);
--   * ativar captcha no Supabase Auth;
--   * publicar o Worker / ligar o widget Turnstile no formulário.

create or replace function public.insert_enrollment_v2(
  p_secret text,
  p_name text,
  p_language text,
  p_level text,
  p_whatsapp text,
  p_best_time text,
  p_state text,
  p_city text
)
returns void
language plpgsql
security definer
set search_path to 'public', 'private'
as $function$
declare
  v_name text := regexp_replace(btrim(coalesce(p_name, '')), '\s+', ' ', 'g');
  v_language text := btrim(coalesce(p_language, ''));
  v_level text := btrim(coalesce(p_level, ''));
  v_whatsapp text := regexp_replace(coalesce(p_whatsapp, ''), '\D', '', 'g');
  v_best_time text := btrim(coalesce(p_best_time, ''));
  v_state text := upper(btrim(coalesce(p_state, '')));
  v_city text := regexp_replace(btrim(coalesce(p_city, '')), '\s+', ' ', 'g');
begin
  if not private.check_worker_secret(p_secret) then
    raise exception 'forbidden';
  end if;

  -- Validação espelhada do Worker (defesa em profundidade); os limites são
  -- os mesmos das constraints enroll_* da tabela.
  if char_length(v_name) < 2 or char_length(v_name) > 120
     or v_name !~ '^[^\s]+(\s[^\s]+)+$' then
    raise exception 'invalid';
  end if;
  if v_language not in ('Inglês', 'Espanhol') then
    raise exception 'invalid';
  end if;
  if char_length(v_level) < 1 or char_length(v_level) > 80 then
    raise exception 'invalid';
  end if;
  if v_whatsapp !~ '^[0-9]{10,15}$' then
    raise exception 'invalid';
  end if;
  if char_length(v_best_time) < 1 or char_length(v_best_time) > 120 then
    raise exception 'invalid';
  end if;
  if v_state !~ '^[A-Z]{2}$' then
    raise exception 'invalid';
  end if;
  if char_length(v_city) < 2 or char_length(v_city) > 120 then
    raise exception 'invalid';
  end if;

  insert into public.enrollment_requests
    (name, language, level, whatsapp, best_time, state, city)
  values
    (v_name, v_language, v_level, v_whatsapp, v_best_time, v_state, v_city);
end
$function$;

revoke all on function public.insert_enrollment_v2(text, text, text, text, text, text, text, text)
  from public, anon, authenticated;
grant execute on function public.insert_enrollment_v2(text, text, text, text, text, text, text, text)
  to anon;

-- Depois do frontend novo no ar (matrícula só pelo Worker com captcha):
drop policy if exists enroll_insert on public.enrollment_requests;
