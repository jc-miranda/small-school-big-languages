-- SB Kids: progresso por aluno no banco (2026-12-20)
-- Uma linha por aluno; data jsonb guarda mapa/estrelas/atividades.
-- RLS: aluno lê/escreve só o seu; professor de turma do aluno lê.
create table if not exists public.kids_progress (
  user_id uuid primary key references public.profiles(id) on delete cascade,
  data jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.kids_progress enable row level security;
revoke all on public.kids_progress from public, anon;
grant select, insert, update on public.kids_progress to authenticated;
drop policy if exists kids_progress_select on public.kids_progress;
create policy kids_progress_select on public.kids_progress
  for select to authenticated
  using (
    user_id = auth.uid()
    or exists (
      select 1
      from public.class_members aluno
      join public.class_members prof
        on prof.class_id = aluno.class_id
       and prof.user_id = auth.uid()
       and prof.role = 'teacher'
      where aluno.user_id = kids_progress.user_id
        and aluno.role = 'student'
    )
  );
drop policy if exists kids_progress_insert on public.kids_progress;
create policy kids_progress_insert on public.kids_progress
  for insert to authenticated
  with check (user_id = auth.uid());
drop policy if exists kids_progress_update on public.kids_progress;
create policy kids_progress_update on public.kids_progress
  for update to authenticated
  using (user_id = auth.uid())
  with check (user_id = auth.uid());
