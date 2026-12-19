-- SB Idiomas — Provas: professor cria/publica, aluno responde uma vez,
-- professor corrige e a nota entra no Boletim.
-- Gabarito em tabela separada (exam_answer_keys): aluno nunca lê a
-- resposta certa. Envio do aluno só pela função submit_exam (atômica,
-- valida turma/prazo/publicação e impede segunda entrega).

create table if not exists public.exams (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references public.classes(id) on delete cascade,
  created_by uuid not null references public.profiles(id),
  title text not null check (char_length(btrim(title)) between 1 and 200),
  instructions text,
  due_at timestamptz,
  points numeric not null default 10 check (points > 0 and points <= 100),
  status text not null default 'draft' check (status in ('draft','published')),
  published_at timestamptz,
  created_at timestamptz not null default now()
);

create table if not exists public.exam_questions (
  id uuid primary key default gen_random_uuid(),
  exam_id uuid not null references public.exams(id) on delete cascade,
  position int not null default 1,
  kind text not null check (kind in ('multiple','text')),
  prompt text not null check (char_length(btrim(prompt)) between 1 and 2000),
  options jsonb not null default '[]'::jsonb,
  points numeric not null default 1 check (points >= 0 and points <= 100),
  created_at timestamptz not null default now()
);

create table if not exists public.exam_answer_keys (
  question_id uuid primary key references public.exam_questions(id) on delete cascade,
  correct_option int not null check (correct_option >= 0 and correct_option <= 9)
);

create table if not exists public.exam_submissions (
  id uuid primary key default gen_random_uuid(),
  exam_id uuid not null references public.exams(id) on delete cascade,
  student_id uuid not null references public.profiles(id) on delete cascade,
  submitted_at timestamptz not null default now(),
  grade numeric check (grade is null or (grade >= 0 and grade <= 100)),
  feedback text,
  graded_at timestamptz,
  graded_by uuid references public.profiles(id),
  unique (exam_id, student_id)
);

create table if not exists public.exam_answers (
  id uuid primary key default gen_random_uuid(),
  submission_id uuid not null references public.exam_submissions(id) on delete cascade,
  question_id uuid not null references public.exam_questions(id) on delete cascade,
  choice int check (choice is null or (choice >= 0 and choice <= 9)),
  answer_text text check (answer_text is null or char_length(answer_text) <= 5000),
  unique (submission_id, question_id)
);

create index if not exists exams_class_idx on public.exams (class_id, created_at desc);
create index if not exists exam_questions_exam_idx on public.exam_questions (exam_id, position);
create index if not exists exam_submissions_exam_idx on public.exam_submissions (exam_id, submitted_at);
create index if not exists exam_answers_submission_idx on public.exam_answers (submission_id);

alter table public.exams enable row level security;
alter table public.exam_questions enable row level security;
alter table public.exam_answer_keys enable row level security;
alter table public.exam_submissions enable row level security;
alter table public.exam_answers enable row level security;

revoke all on public.exams, public.exam_questions, public.exam_answer_keys,
  public.exam_submissions, public.exam_answers from public, anon, authenticated;
grant select, insert, update, delete on public.exams to authenticated;
grant select, insert, update, delete on public.exam_questions to authenticated;
grant select, insert, update, delete on public.exam_answer_keys to authenticated;
grant select on public.exam_submissions to authenticated;
grant update (grade, feedback, graded_at, graded_by)
  on public.exam_submissions to authenticated;
grant select on public.exam_answers to authenticated;
grant all on public.exams, public.exam_questions, public.exam_answer_keys,
  public.exam_submissions, public.exam_answers to service_role;

-- Provas: professor da turma vê tudo (rascunho incluído); aluno da turma
-- só vê prova publicada. Escrever, só professor da turma.
drop policy if exists exams_select on public.exams;
create policy exams_select on public.exams for select to authenticated
using (
  public.is_teacher(class_id)
  or (status = 'published' and public.is_member(class_id))
);
drop policy if exists exams_insert on public.exams;
create policy exams_insert on public.exams for insert to authenticated
with check (created_by = auth.uid() and public.is_teacher(class_id));
drop policy if exists exams_update on public.exams;
create policy exams_update on public.exams for update to authenticated
using (public.is_teacher(class_id))
with check (public.is_teacher(class_id));
drop policy if exists exams_delete on public.exams;
create policy exams_delete on public.exams for delete to authenticated
using (public.is_teacher(class_id));

-- Questões: mesma regra da prova a que pertencem.
drop policy if exists exam_questions_select on public.exam_questions;
create policy exam_questions_select on public.exam_questions for select to authenticated
using (exists (
  select 1 from public.exams e where e.id = exam_id
    and (public.is_teacher(e.class_id)
         or (e.status = 'published' and public.is_member(e.class_id)))
));
drop policy if exists exam_questions_write on public.exam_questions;
create policy exam_questions_write on public.exam_questions for all to authenticated
using (exists (
  select 1 from public.exams e where e.id = exam_id and public.is_teacher(e.class_id)
))
with check (exists (
  select 1 from public.exams e where e.id = exam_id and public.is_teacher(e.class_id)
));

-- Gabarito: só professor da turma, nunca aluno.
drop policy if exists exam_keys_all on public.exam_answer_keys;
create policy exam_keys_all on public.exam_answer_keys for all to authenticated
using (exists (
  select 1 from public.exam_questions q
  join public.exams e on e.id = q.exam_id
  where q.id = question_id and public.is_teacher(e.class_id)
))
with check (exists (
  select 1 from public.exam_questions q
  join public.exams e on e.id = q.exam_id
  where q.id = question_id and public.is_teacher(e.class_id)
));

-- Entregas: aluno vê a própria; professor vê as da turma e corrige
-- (UPDATE só nas colunas de nota/feedback, pelo grant acima).
drop policy if exists exam_submissions_select on public.exam_submissions;
create policy exam_submissions_select on public.exam_submissions for select to authenticated
using (
  student_id = auth.uid()
  or exists (select 1 from public.exams e where e.id = exam_id and public.is_teacher(e.class_id))
);
drop policy if exists exam_submissions_grade on public.exam_submissions;
create policy exam_submissions_grade on public.exam_submissions for update to authenticated
using (exists (
  select 1 from public.exams e where e.id = exam_id and public.is_teacher(e.class_id)
))
with check (exists (
  select 1 from public.exams e where e.id = exam_id and public.is_teacher(e.class_id)
));

-- Respostas: aluno vê as próprias; professor vê as da turma.
drop policy if exists exam_answers_select on public.exam_answers;
create policy exam_answers_select on public.exam_answers for select to authenticated
using (exists (
  select 1 from public.exam_submissions s
  join public.exams e on e.id = s.exam_id
  where s.id = submission_id
    and (s.student_id = auth.uid() or public.is_teacher(e.class_id))
));

-- Envio da prova pelo aluno: uma única vez, só prova publicada da
-- própria turma e dentro do prazo. Grava entrega + respostas juntas.
create or replace function public.submit_exam(p_exam_id uuid, p_answers jsonb)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
  v_uid uuid := auth.uid();
  v_exam public.exams%rowtype;
  v_submission_id uuid;
  v_item jsonb;
  v_question public.exam_questions%rowtype;
  v_choice int;
  v_text text;
begin
  if v_uid is null then
    raise exception 'not authenticated';
  end if;
  select * into v_exam from public.exams where id = p_exam_id;
  if not found or v_exam.status <> 'published' then
    raise exception 'exam not published';
  end if;
  if not exists (
    select 1 from public.class_members m
    where m.class_id = v_exam.class_id and m.user_id = v_uid and m.role = 'student'
  ) then
    raise exception 'not a student of this class';
  end if;
  if v_exam.due_at is not null and now() > v_exam.due_at then
    raise exception 'exam deadline passed';
  end if;
  if exists (
    select 1 from public.exam_submissions s
    where s.exam_id = p_exam_id and s.student_id = v_uid
  ) then
    raise exception 'exam already submitted';
  end if;
  if p_answers is null or jsonb_typeof(p_answers) <> 'array' then
    raise exception 'invalid answers';
  end if;

  insert into public.exam_submissions (exam_id, student_id)
  values (p_exam_id, v_uid)
  returning id into v_submission_id;

  for v_item in select * from jsonb_array_elements(p_answers) loop
    select * into v_question from public.exam_questions
    where id = (v_item->>'question_id')::uuid and exam_id = p_exam_id;
    if not found then
      raise exception 'question does not belong to exam';
    end if;
    v_choice := nullif(v_item->>'choice', '')::int;
    v_text := nullif(btrim(coalesce(v_item->>'answer_text', '')), '');
    if v_question.kind = 'multiple' then
      if v_choice is not null and (v_choice < 0
          or v_choice >= jsonb_array_length(v_question.options)) then
        raise exception 'invalid choice';
      end if;
      v_text := null;
    else
      v_choice := null;
      if v_text is not null and char_length(v_text) > 5000 then
        raise exception 'answer too long';
      end if;
    end if;
    insert into public.exam_answers (submission_id, question_id, choice, answer_text)
    values (v_submission_id, v_question.id, v_choice, v_text)
    on conflict (submission_id, question_id) do nothing;
  end loop;

  return v_submission_id;
end;
$$;

revoke all on function public.submit_exam(uuid, jsonb) from public, anon;
grant execute on function public.submit_exam(uuid, jsonb) to authenticated;
