-- SB Idiomas — Dúvidas: chat privado aluno ↔ professor(es) da turma.
-- Uma conversa por aluno + turma. Aluno só vê a própria conversa;
-- professor só vê conversas das turmas em que é professor.
-- Sem relação com o SB Suporte (suporte continua sistema separado).

create table if not exists public.doubt_messages (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references public.classes(id) on delete cascade,
  student_id uuid not null references public.profiles(id) on delete cascade,
  author_id uuid not null references public.profiles(id) on delete cascade,
  body text not null check (char_length(btrim(body)) between 1 and 2000),
  read_at timestamptz,
  created_at timestamptz not null default now()
);

create index if not exists doubt_messages_thread_idx
  on public.doubt_messages (class_id, student_id, created_at);
create index if not exists doubt_messages_unread_idx
  on public.doubt_messages (class_id, student_id)
  where read_at is null;

alter table public.doubt_messages enable row level security;

-- Só contas logadas; nada para anon/public. UPDATE só da coluna read_at
-- (marcar como lida) — ninguém edita o texto de uma mensagem enviada.
revoke all on public.doubt_messages from public, anon, authenticated;
grant select on public.doubt_messages to authenticated;
grant insert (class_id, student_id, author_id, body)
  on public.doubt_messages to authenticated;
grant update (read_at) on public.doubt_messages to authenticated;
grant all on public.doubt_messages to service_role;

drop policy if exists doubt_select on public.doubt_messages;
create policy doubt_select on public.doubt_messages for select
to authenticated
using (
  public.is_teacher(class_id)
  or (
    student_id = auth.uid()
    and exists (
      select 1 from public.class_members m
      where m.class_id = doubt_messages.class_id
        and m.user_id = auth.uid()
        and m.role = 'student'
    )
  )
);

drop policy if exists doubt_insert on public.doubt_messages;
create policy doubt_insert on public.doubt_messages for insert
to authenticated
with check (
  author_id = auth.uid()
  and exists (
    select 1 from public.class_members m
    where m.class_id = doubt_messages.class_id
      and m.user_id = doubt_messages.student_id
      and m.role = 'student'
  )
  and (
    student_id = auth.uid()
    or public.is_teacher(class_id)
  )
);

-- Marcar como lida: só quem recebeu (nunca o autor da mensagem).
drop policy if exists doubt_mark_read on public.doubt_messages;
create policy doubt_mark_read on public.doubt_messages for update
to authenticated
using (
  author_id <> auth.uid()
  and (
    public.is_teacher(class_id)
    or student_id = auth.uid()
  )
)
with check (
  author_id <> auth.uid()
  and (
    public.is_teacher(class_id)
    or student_id = auth.uid()
  )
);

-- Tempo real (o sino já usa o mesmo canal de publicação).
do $$
begin
  if not exists (
    select 1 from pg_publication_tables
    where pubname = 'supabase_realtime'
      and schemaname = 'public'
      and tablename = 'doubt_messages'
  ) then
    alter publication supabase_realtime add table public.doubt_messages;
  end if;
end $$;
