-- Small School, Big English — permissões por turma/papel + auditoria + arquivos privados
create table if not exists public.audit_log (
  id bigint generated always as identity primary key,
  actor_id uuid references public.profiles(id),
  action text not null,
  entity text,
  entity_id text,
  created_at timestamptz not null default now()
);
alter table public.audit_log enable row level security;

create or replace function public.is_member(cid uuid) returns boolean
language sql security definer stable
set search_path = public
as $$
  select exists(select 1 from public.class_members where class_id=cid and user_id=auth.uid())
$$;
create or replace function public.is_teacher(cid uuid) returns boolean
language sql security definer stable
set search_path = public
as $$
  select exists(select 1 from public.class_members where class_id=cid and user_id=auth.uid() and role='teacher')
$$;
revoke all on function public.is_member(uuid) from public, anon;
revoke all on function public.is_teacher(uuid) from public, anon;
grant execute on function public.is_member(uuid) to authenticated;
grant execute on function public.is_teacher(uuid) to authenticated;

-- perfis: cada um vê o próprio e o de quem divide turma
create policy profiles_select on public.profiles for select using (
  id=auth.uid() or exists(select 1 from public.class_members a join public.class_members b on a.class_id=b.class_id where a.user_id=auth.uid() and b.user_id=profiles.id));
create policy profiles_insert on public.profiles for insert with check (id=auth.uid());
create policy profiles_update on public.profiles for update using (id=auth.uid());

-- turmas: membro vê; professor cria e edita a sua
create policy classes_select on public.classes for select using (public.is_member(id) or teacher_id=auth.uid());
create policy classes_insert on public.classes for insert with check (teacher_id=auth.uid());
create policy classes_update on public.classes for update using (teacher_id=auth.uid());
create policy classes_delete on public.classes for delete using (teacher_id=auth.uid());

create policy members_select on public.class_members for select using (public.is_member(class_id) or user_id=auth.uid());
create policy members_write on public.class_members for all using (public.is_teacher(class_id)) with check (public.is_teacher(class_id));

-- aulas/atividades/diário/mural: membro lê, professor da turma escreve
create policy lessons_select on public.lessons for select using (public.is_member(class_id));
create policy lessons_write on public.lessons for all using (public.is_teacher(class_id)) with check (public.is_teacher(class_id));
create policy assignments_select on public.assignments for select using (public.is_member(class_id));
create policy assignments_write on public.assignments for all using (public.is_teacher(class_id)) with check (public.is_teacher(class_id));
create policy diary_select on public.class_diary for select using (public.is_member(class_id));
create policy diary_write on public.class_diary for all using (public.is_teacher(class_id)) with check (public.is_teacher(class_id));
create policy wall_select on public.wall_posts for select using (public.is_member(class_id));
create policy wall_insert on public.wall_posts for insert with check (public.is_member(class_id) and author_id=auth.uid());
create policy wall_delete on public.wall_posts for delete using (author_id=auth.uid() or public.is_teacher(class_id));

-- entregas: aluno vê/cria a sua; professor da turma vê e corrige
create policy submissions_select on public.submissions for select using (
  student_id=auth.uid() or exists(select 1 from public.assignments a where a.id=assignment_id and public.is_teacher(a.class_id)));
create policy submissions_insert on public.submissions for insert with check (student_id=auth.uid());
create policy submissions_update on public.submissions for update using (
  student_id=auth.uid() or exists(select 1 from public.assignments a where a.id=assignment_id and public.is_teacher(a.class_id)));

-- teste oral: aluno registra o seu; professor da turma vê e avalia
create policy oral_select on public.oral_tests for select using (student_id=auth.uid() or public.is_teacher(class_id));
create policy oral_insert on public.oral_tests for insert with check (student_id=auth.uid());
create policy oral_update on public.oral_tests for update using (public.is_teacher(class_id));

create policy attachments_select on public.attachments for select using (owner_id=auth.uid());
create policy attachments_write on public.attachments for all using (owner_id=auth.uid()) with check (owner_id=auth.uid());

-- auditoria: cada um registra a própria ação e lê as próprias
create policy audit_insert on public.audit_log for insert with check (actor_id=auth.uid());
create policy audit_select on public.audit_log for select using (actor_id=auth.uid());

-- arquivos privados
insert into storage.buckets (id,name,public) values ('school-files','school-files',false)
on conflict (id) do nothing;
create policy school_files_rw on storage.objects for all
using (bucket_id='school-files' and (storage.foldername(name))[1]=auth.uid()::text)
with check (bucket_id='school-files' and (storage.foldername(name))[1]=auth.uid()::text);
