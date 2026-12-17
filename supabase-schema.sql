-- Small School, Big English — esquema inicial do banco (Supabase/Postgres)
-- Cadastro fechado: contas criadas/convidada pelo professor. RLS em todas as tabelas.

create extension if not exists pgcrypto;

create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  display_name text not null,
  institutional_email text not null unique,
  photo_path text,
  created_at timestamptz not null default now()
);

create table public.classes (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  description text,
  teacher_id uuid not null references public.profiles(id),
  created_at timestamptz not null default now()
);

create table public.class_members (
  class_id uuid references public.classes(id) on delete cascade,
  user_id uuid references public.profiles(id) on delete cascade,
  role text not null check (role in ('teacher','student')),
  primary key (class_id, user_id)
);

create table public.lessons (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references public.classes(id) on delete cascade,
  title text not null,
  objective text,
  content text,
  scheduled_at timestamptz,
  presentation_url text,
  created_by uuid not null references public.profiles(id),
  created_at timestamptz not null default now()
);

create table public.assignments (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references public.classes(id) on delete cascade,
  title text not null,
  instructions text,
  due_at timestamptz,
  points numeric,
  created_by uuid not null references public.profiles(id),
  created_at timestamptz not null default now()
);

create table public.submissions (
  id uuid primary key default gen_random_uuid(),
  assignment_id uuid not null references public.assignments(id) on delete cascade,
  student_id uuid not null references public.profiles(id),
  body text,
  link_url text,
  file_path text,
  grade numeric,
  feedback text,
  submitted_at timestamptz not null default now(),
  graded_at timestamptz,
  unique (assignment_id, student_id)
);

create table public.class_diary (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references public.classes(id) on delete cascade,
  lesson_id uuid references public.lessons(id) on delete set null,
  diary_date date not null,
  content_taught text,
  attendance text check (attendance in ('present','absent','excused')),
  notes text,
  feedback_1 text,
  feedback_2 text,
  feedback_3 text,
  created_by uuid not null references public.profiles(id),
  created_at timestamptz not null default now()
);

create table public.oral_tests (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references public.classes(id) on delete cascade,
  student_id uuid not null references public.profiles(id),
  expected_text text not null,
  transcript text,
  score numeric,
  grade numeric,
  feedback text,
  created_at timestamptz not null default now()
);

create table public.wall_posts (
  id uuid primary key default gen_random_uuid(),
  class_id uuid not null references public.classes(id) on delete cascade,
  author_id uuid not null references public.profiles(id),
  body text not null,
  created_at timestamptz not null default now()
);

create table public.attachments (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references public.profiles(id),
  lesson_id uuid references public.lessons(id) on delete cascade,
  assignment_id uuid references public.assignments(id) on delete cascade,
  file_path text not null,
  file_name text not null,
  created_at timestamptz not null default now()
);

alter table public.profiles enable row level security;
alter table public.classes enable row level security;
alter table public.class_members enable row level security;
alter table public.lessons enable row level security;
alter table public.assignments enable row level security;
alter table public.submissions enable row level security;
alter table public.class_diary enable row level security;
alter table public.oral_tests enable row level security;
alter table public.wall_posts enable row level security;
alter table public.attachments enable row level security;

-- Políticas detalhadas (professor x aluno, membro da turma) entram na migração,
-- testadas com as duas contas reais antes de publicar.
