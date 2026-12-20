-- Schema public — Escola (small-school-big-english, ref mfwekcqnntgdhrmlrvna)
-- Schema only (sem dados). Gerado via introspecção pg_catalog (Management API).
-- Projeto único na conta; o SB Suporte compartilha este mesmo banco (tabelas support_*/whatsapp_* incluídas aqui).

-- Extensões
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements" WITH SCHEMA "extensions";
CREATE EXTENSION IF NOT EXISTS "pgcrypto" WITH SCHEMA "extensions";
CREATE EXTENSION IF NOT EXISTS "supabase_vault" WITH SCHEMA "vault";
CREATE EXTENSION IF NOT EXISTS "uuid-ossp" WITH SCHEMA "extensions";

-- Tabelas
CREATE TABLE public."assignments" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "class_id" uuid NOT NULL,
  "title" text NOT NULL,
  "instructions" text,
  "due_at" timestamp with time zone,
  "points" numeric,
  "created_by" uuid NOT NULL,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL
);
CREATE TABLE public."attachments" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "owner_id" uuid NOT NULL,
  "lesson_id" uuid,
  "assignment_id" uuid,
  "file_path" text NOT NULL,
  "file_name" text NOT NULL,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL
);
CREATE TABLE public."audit_log" (
  "id" bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
  "actor_id" uuid,
  "action" text NOT NULL,
  "entity" text,
  "entity_id" text,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL
);
CREATE TABLE public."class_diary" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "class_id" uuid NOT NULL,
  "lesson_id" uuid,
  "diary_date" date NOT NULL,
  "content_taught" text,
  "attendance" text,
  "notes" text,
  "feedback_1" text,
  "feedback_2" text,
  "feedback_3" text,
  "created_by" uuid NOT NULL,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL
);
CREATE TABLE public."class_members" (
  "class_id" uuid NOT NULL,
  "user_id" uuid NOT NULL,
  "role" text NOT NULL
);
CREATE TABLE public."classes" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "name" text NOT NULL,
  "description" text,
  "teacher_id" uuid NOT NULL,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL
);
CREATE TABLE public."doubt_messages" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "class_id" uuid NOT NULL,
  "student_id" uuid NOT NULL,
  "author_id" uuid NOT NULL,
  "body" text NOT NULL,
  "read_at" timestamp with time zone,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL,
  "media_path" text,
  "media_type" text,
  "media_mime" text,
  "media_name" text,
  "media_size" bigint,
  "transcript" text,
  "transcript_status" text
);
CREATE TABLE public."enrollment_requests" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "name" text NOT NULL,
  "language" text NOT NULL,
  "level" text NOT NULL,
  "whatsapp" text NOT NULL,
  "best_time" text,
  "status" text DEFAULT 'novo'::text,
  "created_at" timestamp with time zone DEFAULT now(),
  "state" text,
  "city" text
);
CREATE TABLE public."exam_answer_keys" (
  "question_id" uuid NOT NULL,
  "correct_option" integer NOT NULL
);
CREATE TABLE public."exam_answers" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "submission_id" uuid NOT NULL,
  "question_id" uuid NOT NULL,
  "choice" integer,
  "answer_text" text
);
CREATE TABLE public."exam_questions" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "exam_id" uuid NOT NULL,
  "position" integer DEFAULT 1 NOT NULL,
  "kind" text NOT NULL,
  "prompt" text NOT NULL,
  "options" jsonb DEFAULT '[]'::jsonb NOT NULL,
  "points" numeric DEFAULT 1 NOT NULL,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL
);
CREATE TABLE public."exam_submissions" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "exam_id" uuid NOT NULL,
  "student_id" uuid NOT NULL,
  "submitted_at" timestamp with time zone DEFAULT now() NOT NULL,
  "grade" numeric,
  "feedback" text,
  "graded_at" timestamp with time zone,
  "graded_by" uuid
);
CREATE TABLE public."exams" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "class_id" uuid NOT NULL,
  "created_by" uuid NOT NULL,
  "title" text NOT NULL,
  "instructions" text,
  "due_at" timestamp with time zone,
  "points" numeric DEFAULT 10 NOT NULL,
  "status" text DEFAULT 'draft'::text NOT NULL,
  "published_at" timestamp with time zone,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL
);
CREATE TABLE public."lesson_attendance" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "lesson_id" uuid,
  "class_id" uuid,
  "user_id" uuid NOT NULL,
  "role" text,
  "joined_at" timestamp with time zone DEFAULT now()
);
CREATE TABLE public."lessons" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "class_id" uuid NOT NULL,
  "title" text NOT NULL,
  "objective" text,
  "content" text,
  "scheduled_at" timestamp with time zone,
  "presentation_url" text,
  "created_by" uuid NOT NULL,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL,
  "reminded_at" timestamp with time zone
);
CREATE TABLE public."notifications" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "user_id" uuid NOT NULL,
  "class_id" uuid,
  "kind" text,
  "title" text,
  "body" text,
  "link" text,
  "read_at" timestamp with time zone,
  "created_at" timestamp with time zone DEFAULT now(),
  "emailed_at" timestamp with time zone,
  "pushed_at" timestamp with time zone
);
CREATE TABLE public."oral_tests" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "class_id" uuid NOT NULL,
  "student_id" uuid NOT NULL,
  "expected_text" text NOT NULL,
  "transcript" text,
  "score" numeric,
  "grade" numeric,
  "feedback" text,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL
);
CREATE TABLE public."profiles" (
  "id" uuid NOT NULL,
  "display_name" text NOT NULL,
  "institutional_email" text NOT NULL,
  "photo_path" text,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL,
  "theme" text DEFAULT 'violeta'::text,
  "personal_email" text
);
CREATE TABLE public."push_subscriptions" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "user_id" uuid NOT NULL,
  "endpoint" text NOT NULL,
  "subscription" jsonb NOT NULL,
  "created_at" timestamp with time zone DEFAULT now()
);
CREATE TABLE public."submissions" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "assignment_id" uuid NOT NULL,
  "student_id" uuid NOT NULL,
  "body" text,
  "link_url" text,
  "file_path" text,
  "grade" numeric,
  "feedback" text,
  "submitted_at" timestamp with time zone DEFAULT now() NOT NULL,
  "graded_at" timestamp with time zone
);
CREATE TABLE public."support_conversation_meta" (
  "contact" text NOT NULL,
  "tags" text[] DEFAULT '{}'::text[] NOT NULL,
  "notes" jsonb DEFAULT '[]'::jsonb NOT NULL,
  "protocol_code" text,
  "updated_at" timestamp with time zone DEFAULT now() NOT NULL,
  "updated_by" text
);
CREATE TABLE public."support_media" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL,
  "whatsapp_message_id" text,
  "meta_media_id" text,
  "media_type" text NOT NULL,
  "mime_type" text,
  "filename" text,
  "size_bytes" bigint,
  "data_base64" text,
  "transcript" text,
  "transcript_status" text DEFAULT 'pendente'::text NOT NULL,
  "has_data" boolean GENERATED ALWAYS AS ((data_base64 IS NOT NULL)) STORED
);
CREATE TABLE public."support_settings" (
  "key" text NOT NULL,
  "value" jsonb NOT NULL,
  "updated_at" timestamp with time zone DEFAULT now() NOT NULL,
  "updated_by" text
);
CREATE TABLE public."support_tickets" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "created_at" timestamp with time zone DEFAULT now(),
  "name" text,
  "contact" text,
  "role" text,
  "category" text,
  "message" text,
  "status" text DEFAULT 'novo'::text,
  "assignee" text,
  "whatsapp_message_id" text,
  "direction" text DEFAULT 'in'::text NOT NULL,
  "rating" smallint,
  "audited" boolean DEFAULT false NOT NULL,
  "awaiting_rating" boolean DEFAULT false NOT NULL,
  "bot_handled" boolean DEFAULT false NOT NULL,
  "event_type" text,
  "quoted_text" text,
  "quoted_whatsapp_message_id" text,
  "media_id" uuid,
  "media_type" text,
  "media_filename" text,
  "media_mime" text,
  "delivery_status" text,
  "delivery_status_at" timestamp with time zone,
  "delivery_error_code" integer,
  "delivery_error_title" text
);
CREATE TABLE public."wall_posts" (
  "id" uuid DEFAULT gen_random_uuid() NOT NULL,
  "class_id" uuid NOT NULL,
  "author_id" uuid NOT NULL,
  "body" text NOT NULL,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL
);
CREATE TABLE public."whatsapp_bot_state" (
  "contact" text NOT NULL,
  "name" text,
  "step" text DEFAULT 'menu'::text NOT NULL,
  "topic" text,
  "summary" text,
  "paused" boolean DEFAULT false NOT NULL,
  "last_message_id" text,
  "expires_at" timestamp with time zone,
  "updated_at" timestamp with time zone DEFAULT now() NOT NULL
);
CREATE TABLE public."whatsapp_delivery_events" (
  "whatsapp_message_id" text NOT NULL,
  "delivery_status" text NOT NULL,
  "status_at" timestamp with time zone NOT NULL,
  "recipient_id" text,
  "error_code" integer,
  "error_title" text,
  "created_at" timestamp with time zone DEFAULT now() NOT NULL
);

-- Constraints (PK/FK/unique/check)
ALTER TABLE public."assignments" ADD CONSTRAINT "assignments_class_id_fkey" FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE;
ALTER TABLE public."assignments" ADD CONSTRAINT "assignments_created_by_fkey" FOREIGN KEY (created_by) REFERENCES profiles(id);
ALTER TABLE public."assignments" ADD CONSTRAINT "assignments_pkey" PRIMARY KEY (id);
ALTER TABLE public."attachments" ADD CONSTRAINT "attachments_assignment_id_fkey" FOREIGN KEY (assignment_id) REFERENCES assignments(id) ON DELETE CASCADE;
ALTER TABLE public."attachments" ADD CONSTRAINT "attachments_lesson_id_fkey" FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE;
ALTER TABLE public."attachments" ADD CONSTRAINT "attachments_owner_id_fkey" FOREIGN KEY (owner_id) REFERENCES profiles(id);
ALTER TABLE public."attachments" ADD CONSTRAINT "attachments_pkey" PRIMARY KEY (id);
ALTER TABLE public."audit_log" ADD CONSTRAINT "audit_log_actor_id_fkey" FOREIGN KEY (actor_id) REFERENCES profiles(id);
ALTER TABLE public."audit_log" ADD CONSTRAINT "audit_log_pkey" PRIMARY KEY (id);
ALTER TABLE public."class_diary" ADD CONSTRAINT "class_diary_attendance_check" CHECK ((attendance = ANY (ARRAY['present'::text, 'absent'::text, 'excused'::text])));
ALTER TABLE public."class_diary" ADD CONSTRAINT "class_diary_class_id_fkey" FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE;
ALTER TABLE public."class_diary" ADD CONSTRAINT "class_diary_created_by_fkey" FOREIGN KEY (created_by) REFERENCES profiles(id);
ALTER TABLE public."class_diary" ADD CONSTRAINT "class_diary_lesson_id_fkey" FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE SET NULL;
ALTER TABLE public."class_diary" ADD CONSTRAINT "class_diary_pkey" PRIMARY KEY (id);
ALTER TABLE public."class_members" ADD CONSTRAINT "class_members_role_check" CHECK ((role = ANY (ARRAY['teacher'::text, 'student'::text])));
ALTER TABLE public."class_members" ADD CONSTRAINT "class_members_class_id_fkey" FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE;
ALTER TABLE public."class_members" ADD CONSTRAINT "class_members_user_id_fkey" FOREIGN KEY (user_id) REFERENCES profiles(id) ON DELETE CASCADE;
ALTER TABLE public."class_members" ADD CONSTRAINT "class_members_pkey" PRIMARY KEY (class_id, user_id);
ALTER TABLE public."classes" ADD CONSTRAINT "classes_teacher_id_fkey" FOREIGN KEY (teacher_id) REFERENCES profiles(id);
ALTER TABLE public."classes" ADD CONSTRAINT "classes_pkey" PRIMARY KEY (id);
ALTER TABLE public."doubt_messages" ADD CONSTRAINT "doubt_messages_body_check" CHECK (((char_length(body) <= 2000) AND ((char_length(btrim(body)) >= 1) OR (media_path IS NOT NULL))));
ALTER TABLE public."doubt_messages" ADD CONSTRAINT "doubt_messages_media_size_check" CHECK (((media_size IS NULL) OR ((media_size >= 1) AND (media_size <= 10485760))));
ALTER TABLE public."doubt_messages" ADD CONSTRAINT "doubt_messages_media_type_check" CHECK ((media_type = ANY (ARRAY['image'::text, 'video'::text, 'audio'::text, 'document'::text])));
ALTER TABLE public."doubt_messages" ADD CONSTRAINT "doubt_messages_transcript_status_check" CHECK ((transcript_status = ANY (ARRAY['pronta'::text, 'pendente'::text, 'indisponivel'::text, 'nao_aplica'::text])));
ALTER TABLE public."doubt_messages" ADD CONSTRAINT "doubt_messages_author_id_fkey" FOREIGN KEY (author_id) REFERENCES profiles(id) ON DELETE CASCADE;
ALTER TABLE public."doubt_messages" ADD CONSTRAINT "doubt_messages_class_id_fkey" FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE;
ALTER TABLE public."doubt_messages" ADD CONSTRAINT "doubt_messages_student_id_fkey" FOREIGN KEY (student_id) REFERENCES profiles(id) ON DELETE CASCADE;
ALTER TABLE public."doubt_messages" ADD CONSTRAINT "doubt_messages_pkey" PRIMARY KEY (id);
ALTER TABLE public."enrollment_requests" ADD CONSTRAINT "enroll_language" CHECK ((language = ANY (ARRAY['Inglês'::text, 'Espanhol'::text, 'ingles'::text, 'espanhol'::text, 'English'::text, 'Spanish'::text])));
ALTER TABLE public."enrollment_requests" ADD CONSTRAINT "enroll_lengths" CHECK (((char_length(COALESCE(level, ''::text)) <= 80) AND (char_length(COALESCE(best_time, ''::text)) <= 120) AND (char_length(COALESCE(state, ''::text)) <= 2) AND (char_length(COALESCE(city, ''::text)) <= 120)));
ALTER TABLE public."enrollment_requests" ADD CONSTRAINT "enroll_name_len" CHECK (((char_length(btrim(name)) >= 2) AND (char_length(btrim(name)) <= 120)));
ALTER TABLE public."enrollment_requests" ADD CONSTRAINT "enroll_whatsapp_digits" CHECK ((whatsapp ~ '^[0-9]{10,15}$'::text));
ALTER TABLE public."enrollment_requests" ADD CONSTRAINT "enrollment_requests_pkey" PRIMARY KEY (id);
ALTER TABLE public."exam_answer_keys" ADD CONSTRAINT "exam_answer_keys_correct_option_check" CHECK (((correct_option >= 0) AND (correct_option <= 9)));
ALTER TABLE public."exam_answer_keys" ADD CONSTRAINT "exam_answer_keys_question_id_fkey" FOREIGN KEY (question_id) REFERENCES exam_questions(id) ON DELETE CASCADE;
ALTER TABLE public."exam_answer_keys" ADD CONSTRAINT "exam_answer_keys_pkey" PRIMARY KEY (question_id);
ALTER TABLE public."exam_answers" ADD CONSTRAINT "exam_answers_answer_text_check" CHECK (((answer_text IS NULL) OR (char_length(answer_text) <= 5000)));
ALTER TABLE public."exam_answers" ADD CONSTRAINT "exam_answers_choice_check" CHECK (((choice IS NULL) OR ((choice >= 0) AND (choice <= 9))));
ALTER TABLE public."exam_answers" ADD CONSTRAINT "exam_answers_question_id_fkey" FOREIGN KEY (question_id) REFERENCES exam_questions(id) ON DELETE CASCADE;
ALTER TABLE public."exam_answers" ADD CONSTRAINT "exam_answers_submission_id_fkey" FOREIGN KEY (submission_id) REFERENCES exam_submissions(id) ON DELETE CASCADE;
ALTER TABLE public."exam_answers" ADD CONSTRAINT "exam_answers_pkey" PRIMARY KEY (id);
ALTER TABLE public."exam_answers" ADD CONSTRAINT "exam_answers_submission_id_question_id_key" UNIQUE (submission_id, question_id);
ALTER TABLE public."exam_questions" ADD CONSTRAINT "exam_questions_kind_check" CHECK ((kind = ANY (ARRAY['multiple'::text, 'text'::text])));
ALTER TABLE public."exam_questions" ADD CONSTRAINT "exam_questions_points_check" CHECK (((points >= (0)::numeric) AND (points <= (100)::numeric)));
ALTER TABLE public."exam_questions" ADD CONSTRAINT "exam_questions_prompt_check" CHECK (((char_length(btrim(prompt)) >= 1) AND (char_length(btrim(prompt)) <= 2000)));
ALTER TABLE public."exam_questions" ADD CONSTRAINT "exam_questions_exam_id_fkey" FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE;
ALTER TABLE public."exam_questions" ADD CONSTRAINT "exam_questions_pkey" PRIMARY KEY (id);
ALTER TABLE public."exam_submissions" ADD CONSTRAINT "exam_submissions_grade_check" CHECK (((grade IS NULL) OR ((grade >= (0)::numeric) AND (grade <= (100)::numeric))));
ALTER TABLE public."exam_submissions" ADD CONSTRAINT "exam_submissions_exam_id_fkey" FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE;
ALTER TABLE public."exam_submissions" ADD CONSTRAINT "exam_submissions_graded_by_fkey" FOREIGN KEY (graded_by) REFERENCES profiles(id);
ALTER TABLE public."exam_submissions" ADD CONSTRAINT "exam_submissions_student_id_fkey" FOREIGN KEY (student_id) REFERENCES profiles(id) ON DELETE CASCADE;
ALTER TABLE public."exam_submissions" ADD CONSTRAINT "exam_submissions_pkey" PRIMARY KEY (id);
ALTER TABLE public."exam_submissions" ADD CONSTRAINT "exam_submissions_exam_id_student_id_key" UNIQUE (exam_id, student_id);
ALTER TABLE public."exams" ADD CONSTRAINT "exams_points_check" CHECK (((points > (0)::numeric) AND (points <= (100)::numeric)));
ALTER TABLE public."exams" ADD CONSTRAINT "exams_status_check" CHECK ((status = ANY (ARRAY['draft'::text, 'published'::text])));
ALTER TABLE public."exams" ADD CONSTRAINT "exams_title_check" CHECK (((char_length(btrim(title)) >= 1) AND (char_length(btrim(title)) <= 200)));
ALTER TABLE public."exams" ADD CONSTRAINT "exams_class_id_fkey" FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE;
ALTER TABLE public."exams" ADD CONSTRAINT "exams_created_by_fkey" FOREIGN KEY (created_by) REFERENCES profiles(id);
ALTER TABLE public."exams" ADD CONSTRAINT "exams_pkey" PRIMARY KEY (id);
ALTER TABLE public."lesson_attendance" ADD CONSTRAINT "lesson_attendance_class_id_fkey" FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE;
ALTER TABLE public."lesson_attendance" ADD CONSTRAINT "lesson_attendance_lesson_id_fkey" FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE;
ALTER TABLE public."lesson_attendance" ADD CONSTRAINT "lesson_attendance_pkey" PRIMARY KEY (id);
ALTER TABLE public."lesson_attendance" ADD CONSTRAINT "lesson_attendance_lesson_id_user_id_key" UNIQUE (lesson_id, user_id);
ALTER TABLE public."lessons" ADD CONSTRAINT "lessons_class_id_fkey" FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE;
ALTER TABLE public."lessons" ADD CONSTRAINT "lessons_created_by_fkey" FOREIGN KEY (created_by) REFERENCES profiles(id);
ALTER TABLE public."lessons" ADD CONSTRAINT "lessons_pkey" PRIMARY KEY (id);
ALTER TABLE public."notifications" ADD CONSTRAINT "notif_lengths" CHECK (((char_length(title) <= 160) AND (char_length(COALESCE(body, ''::text)) <= 500) AND (char_length(COALESCE(link, ''::text)) <= 500)));
ALTER TABLE public."notifications" ADD CONSTRAINT "notif_link_safe" CHECK (((link IS NULL) OR (link ~ '^[a-z][a-z0-9_-]*$'::text) OR (link ~ '^https://(sb-idiomas|small-school-big-english)\.pages\.dev/'::text)));
ALTER TABLE public."notifications" ADD CONSTRAINT "notifications_class_id_fkey" FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE;
ALTER TABLE public."notifications" ADD CONSTRAINT "notifications_pkey" PRIMARY KEY (id);
ALTER TABLE public."oral_tests" ADD CONSTRAINT "oral_grade_range" CHECK ((((grade IS NULL) OR ((grade >= (0)::numeric) AND (grade <= (1000)::numeric))) AND ((score IS NULL) OR ((score >= (0)::numeric) AND (score <= (1000)::numeric)))));
ALTER TABLE public."oral_tests" ADD CONSTRAINT "oral_tests_class_id_fkey" FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE;
ALTER TABLE public."oral_tests" ADD CONSTRAINT "oral_tests_student_id_fkey" FOREIGN KEY (student_id) REFERENCES profiles(id);
ALTER TABLE public."oral_tests" ADD CONSTRAINT "oral_tests_pkey" PRIMARY KEY (id);
ALTER TABLE public."profiles" ADD CONSTRAINT "profiles_id_fkey" FOREIGN KEY (id) REFERENCES auth.users(id) ON DELETE CASCADE;
ALTER TABLE public."profiles" ADD CONSTRAINT "profiles_pkey" PRIMARY KEY (id);
ALTER TABLE public."profiles" ADD CONSTRAINT "profiles_institutional_email_key" UNIQUE (institutional_email);
ALTER TABLE public."push_subscriptions" ADD CONSTRAINT "push_subscriptions_pkey" PRIMARY KEY (id);
ALTER TABLE public."push_subscriptions" ADD CONSTRAINT "push_subscriptions_endpoint_key" UNIQUE (endpoint);
ALTER TABLE public."submissions" ADD CONSTRAINT "submissions_grade_range" CHECK (((grade IS NULL) OR ((grade >= (0)::numeric) AND (grade <= (1000)::numeric))));
ALTER TABLE public."submissions" ADD CONSTRAINT "submissions_assignment_id_fkey" FOREIGN KEY (assignment_id) REFERENCES assignments(id) ON DELETE CASCADE;
ALTER TABLE public."submissions" ADD CONSTRAINT "submissions_student_id_fkey" FOREIGN KEY (student_id) REFERENCES profiles(id);
ALTER TABLE public."submissions" ADD CONSTRAINT "submissions_pkey" PRIMARY KEY (id);
ALTER TABLE public."submissions" ADD CONSTRAINT "submissions_assignment_id_student_id_key" UNIQUE (assignment_id, student_id);
ALTER TABLE public."support_conversation_meta" ADD CONSTRAINT "support_conversation_meta_contact_check" CHECK ((contact ~ '^[0-9]{8,15}$'::text));
ALTER TABLE public."support_conversation_meta" ADD CONSTRAINT "support_conversation_meta_notes_check" CHECK ((jsonb_typeof(notes) = 'array'::text));
ALTER TABLE public."support_conversation_meta" ADD CONSTRAINT "support_conversation_meta_pkey" PRIMARY KEY (contact);
ALTER TABLE public."support_conversation_meta" ADD CONSTRAINT "support_conversation_meta_protocol_code_key" UNIQUE (protocol_code);
ALTER TABLE public."support_media" ADD CONSTRAINT "support_media_media_type_check" CHECK ((media_type = ANY (ARRAY['image'::text, 'audio'::text, 'video'::text, 'document'::text, 'sticker'::text])));
ALTER TABLE public."support_media" ADD CONSTRAINT "support_media_transcript_status_check" CHECK ((transcript_status = ANY (ARRAY['pendente'::text, 'pronta'::text, 'indisponivel'::text, 'nao_aplica'::text])));
ALTER TABLE public."support_media" ADD CONSTRAINT "support_media_pkey" PRIMARY KEY (id);
ALTER TABLE public."support_media" ADD CONSTRAINT "support_media_whatsapp_message_id_key" UNIQUE (whatsapp_message_id);
ALTER TABLE public."support_settings" ADD CONSTRAINT "support_settings_pkey" PRIMARY KEY (key);
ALTER TABLE public."support_tickets" ADD CONSTRAINT "support_tickets_delivery_status_check" CHECK (((delivery_status IS NULL) OR (delivery_status = ANY (ARRAY['sent'::text, 'delivered'::text, 'read'::text, 'failed'::text]))));
ALTER TABLE public."support_tickets" ADD CONSTRAINT "support_tickets_direction_check" CHECK ((direction = ANY (ARRAY['in'::text, 'out'::text, 'system'::text])));
ALTER TABLE public."support_tickets" ADD CONSTRAINT "support_tickets_rating_check" CHECK (((rating IS NULL) OR ((rating >= 1) AND (rating <= 5))));
ALTER TABLE public."support_tickets" ADD CONSTRAINT "support_tickets_media_id_fkey" FOREIGN KEY (media_id) REFERENCES support_media(id) ON DELETE SET NULL;
ALTER TABLE public."support_tickets" ADD CONSTRAINT "support_tickets_pkey" PRIMARY KEY (id);
ALTER TABLE public."support_tickets" ADD CONSTRAINT "support_tickets_whatsapp_message_id_key" UNIQUE (whatsapp_message_id);
ALTER TABLE public."wall_posts" ADD CONSTRAINT "wall_posts_author_id_fkey" FOREIGN KEY (author_id) REFERENCES profiles(id);
ALTER TABLE public."wall_posts" ADD CONSTRAINT "wall_posts_class_id_fkey" FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE;
ALTER TABLE public."wall_posts" ADD CONSTRAINT "wall_posts_pkey" PRIMARY KEY (id);
ALTER TABLE public."whatsapp_bot_state" ADD CONSTRAINT "whatsapp_bot_state_pkey" PRIMARY KEY (contact);
ALTER TABLE public."whatsapp_delivery_events" ADD CONSTRAINT "whatsapp_delivery_events_delivery_status_check" CHECK ((delivery_status = ANY (ARRAY['sent'::text, 'delivered'::text, 'read'::text, 'failed'::text])));
ALTER TABLE public."whatsapp_delivery_events" ADD CONSTRAINT "whatsapp_delivery_events_pkey" PRIMARY KEY (whatsapp_message_id, delivery_status, status_at);

-- Índices
CREATE INDEX doubt_messages_thread_idx ON public.doubt_messages USING btree (class_id, student_id, created_at);
CREATE INDEX doubt_messages_unread_idx ON public.doubt_messages USING btree (class_id, student_id) WHERE (read_at IS NULL);
CREATE INDEX exam_answers_submission_idx ON public.exam_answers USING btree (submission_id);
CREATE INDEX exam_questions_exam_idx ON public.exam_questions USING btree (exam_id, "position");
CREATE INDEX exam_submissions_exam_idx ON public.exam_submissions USING btree (exam_id, submitted_at);
CREATE INDEX exams_class_idx ON public.exams USING btree (class_id, created_at DESC);

-- RLS
ALTER TABLE public."assignments" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."attachments" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."audit_log" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."class_diary" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."class_members" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."classes" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."doubt_messages" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."enrollment_requests" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."exam_answer_keys" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."exam_answers" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."exam_questions" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."exam_submissions" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."exams" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."lesson_attendance" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."lessons" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."notifications" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."oral_tests" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."profiles" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."push_subscriptions" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."submissions" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."support_conversation_meta" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."support_media" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."support_settings" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."support_tickets" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."wall_posts" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."whatsapp_bot_state" ENABLE ROW LEVEL SECURITY;
ALTER TABLE public."whatsapp_delivery_events" ENABLE ROW LEVEL SECURITY;

-- Policies
CREATE POLICY "assignments_select" ON public."assignments" FOR SELECT TO PUBLIC USING (is_member(class_id));
CREATE POLICY "assignments_write" ON public."assignments" FOR ALL TO PUBLIC USING (is_teacher(class_id)) WITH CHECK (is_teacher(class_id));
CREATE POLICY "attachments_select" ON public."attachments" FOR SELECT TO PUBLIC USING ((owner_id = auth.uid()));
CREATE POLICY "attachments_write" ON public."attachments" FOR ALL TO PUBLIC USING ((owner_id = auth.uid())) WITH CHECK ((owner_id = auth.uid()));
CREATE POLICY "audit_insert" ON public."audit_log" FOR INSERT TO PUBLIC WITH CHECK ((actor_id = auth.uid()));
CREATE POLICY "audit_select" ON public."audit_log" FOR SELECT TO PUBLIC USING ((actor_id = auth.uid()));
CREATE POLICY "diary_select" ON public."class_diary" FOR SELECT TO PUBLIC USING (is_member(class_id));
CREATE POLICY "diary_write" ON public."class_diary" FOR ALL TO PUBLIC USING (is_teacher(class_id)) WITH CHECK (is_teacher(class_id));
CREATE POLICY "members_select" ON public."class_members" FOR SELECT TO PUBLIC USING ((is_member(class_id) OR (user_id = auth.uid())));
CREATE POLICY "members_write" ON public."class_members" FOR ALL TO PUBLIC USING (is_teacher(class_id)) WITH CHECK (is_teacher(class_id));
CREATE POLICY "classes_delete" ON public."classes" FOR DELETE TO PUBLIC USING ((teacher_id = auth.uid()));
CREATE POLICY "classes_insert" ON public."classes" FOR INSERT TO PUBLIC WITH CHECK ((teacher_id = auth.uid()));
CREATE POLICY "classes_select" ON public."classes" FOR SELECT TO PUBLIC USING ((is_member(id) OR (teacher_id = auth.uid())));
CREATE POLICY "classes_update" ON public."classes" FOR UPDATE TO PUBLIC USING ((teacher_id = auth.uid()));
CREATE POLICY "doubt_insert" ON public."doubt_messages" FOR INSERT TO "authenticated" WITH CHECK (((author_id = auth.uid()) AND (EXISTS ( SELECT 1
   FROM class_members m
  WHERE ((m.class_id = doubt_messages.class_id) AND (m.user_id = doubt_messages.student_id) AND (m.role = 'student'::text)))) AND ((student_id = auth.uid()) OR is_teacher(class_id))));
CREATE POLICY "doubt_mark_read" ON public."doubt_messages" FOR UPDATE TO "authenticated" USING (((author_id <> auth.uid()) AND (is_teacher(class_id) OR (student_id = auth.uid())))) WITH CHECK (((author_id <> auth.uid()) AND (is_teacher(class_id) OR (student_id = auth.uid()))));
CREATE POLICY "doubt_select" ON public."doubt_messages" FOR SELECT TO "authenticated" USING ((is_teacher(class_id) OR ((student_id = auth.uid()) AND (EXISTS ( SELECT 1
   FROM class_members m
  WHERE ((m.class_id = doubt_messages.class_id) AND (m.user_id = auth.uid()) AND (m.role = 'student'::text)))))));
CREATE POLICY "enroll_read" ON public."enrollment_requests" FOR SELECT TO PUBLIC USING (is_support_caller());
CREATE POLICY "enroll_update" ON public."enrollment_requests" FOR UPDATE TO PUBLIC USING (is_support_caller());
CREATE POLICY "exam_keys_all" ON public."exam_answer_keys" FOR ALL TO "authenticated" USING ((EXISTS ( SELECT 1
   FROM (exam_questions q
     JOIN exams e ON ((e.id = q.exam_id)))
  WHERE ((q.id = exam_answer_keys.question_id) AND is_teacher(e.class_id))))) WITH CHECK ((EXISTS ( SELECT 1
   FROM (exam_questions q
     JOIN exams e ON ((e.id = q.exam_id)))
  WHERE ((q.id = exam_answer_keys.question_id) AND is_teacher(e.class_id)))));
CREATE POLICY "exam_answers_select" ON public."exam_answers" FOR SELECT TO "authenticated" USING ((EXISTS ( SELECT 1
   FROM (exam_submissions s
     JOIN exams e ON ((e.id = s.exam_id)))
  WHERE ((s.id = exam_answers.submission_id) AND ((s.student_id = auth.uid()) OR is_teacher(e.class_id))))));
CREATE POLICY "exam_questions_select" ON public."exam_questions" FOR SELECT TO "authenticated" USING ((EXISTS ( SELECT 1
   FROM exams e
  WHERE ((e.id = exam_questions.exam_id) AND (is_teacher(e.class_id) OR ((e.status = 'published'::text) AND is_member(e.class_id)))))));
CREATE POLICY "exam_questions_write" ON public."exam_questions" FOR ALL TO "authenticated" USING ((EXISTS ( SELECT 1
   FROM exams e
  WHERE ((e.id = exam_questions.exam_id) AND is_teacher(e.class_id))))) WITH CHECK ((EXISTS ( SELECT 1
   FROM exams e
  WHERE ((e.id = exam_questions.exam_id) AND is_teacher(e.class_id)))));
CREATE POLICY "exam_submissions_grade" ON public."exam_submissions" FOR UPDATE TO "authenticated" USING ((EXISTS ( SELECT 1
   FROM exams e
  WHERE ((e.id = exam_submissions.exam_id) AND is_teacher(e.class_id))))) WITH CHECK ((EXISTS ( SELECT 1
   FROM exams e
  WHERE ((e.id = exam_submissions.exam_id) AND is_teacher(e.class_id)))));
CREATE POLICY "exam_submissions_select" ON public."exam_submissions" FOR SELECT TO "authenticated" USING (((student_id = auth.uid()) OR (EXISTS ( SELECT 1
   FROM exams e
  WHERE ((e.id = exam_submissions.exam_id) AND is_teacher(e.class_id))))));
CREATE POLICY "exams_delete" ON public."exams" FOR DELETE TO "authenticated" USING (is_teacher(class_id));
CREATE POLICY "exams_insert" ON public."exams" FOR INSERT TO "authenticated" WITH CHECK (((created_by = auth.uid()) AND is_teacher(class_id)));
CREATE POLICY "exams_select" ON public."exams" FOR SELECT TO "authenticated" USING ((is_teacher(class_id) OR ((status = 'published'::text) AND is_member(class_id))));
CREATE POLICY "exams_update" ON public."exams" FOR UPDATE TO "authenticated" USING (is_teacher(class_id)) WITH CHECK (is_teacher(class_id));
CREATE POLICY "att_insert" ON public."lesson_attendance" FOR INSERT TO PUBLIC WITH CHECK (((user_id = auth.uid()) AND is_member(class_id)));
CREATE POLICY "att_select" ON public."lesson_attendance" FOR SELECT TO PUBLIC USING (is_member(class_id));
CREATE POLICY "att_update" ON public."lesson_attendance" FOR UPDATE TO PUBLIC USING ((user_id = auth.uid()));
CREATE POLICY "lessons_select" ON public."lessons" FOR SELECT TO PUBLIC USING (is_member(class_id));
CREATE POLICY "lessons_write" ON public."lessons" FOR ALL TO PUBLIC USING (is_teacher(class_id)) WITH CHECK (is_teacher(class_id));
CREATE POLICY "notif_insert" ON public."notifications" FOR INSERT TO PUBLIC WITH CHECK (is_member(class_id));
CREATE POLICY "notif_select" ON public."notifications" FOR SELECT TO PUBLIC USING ((user_id = auth.uid()));
CREATE POLICY "notif_update" ON public."notifications" FOR UPDATE TO PUBLIC USING ((user_id = auth.uid()));
CREATE POLICY "oral_insert" ON public."oral_tests" FOR INSERT TO PUBLIC WITH CHECK ((student_id = auth.uid()));
CREATE POLICY "oral_select" ON public."oral_tests" FOR SELECT TO PUBLIC USING (((student_id = auth.uid()) OR is_teacher(class_id)));
CREATE POLICY "oral_update" ON public."oral_tests" FOR UPDATE TO PUBLIC USING (is_teacher(class_id));
CREATE POLICY "profiles_insert" ON public."profiles" FOR INSERT TO "authenticated" WITH CHECK ((id = auth.uid()));
CREATE POLICY "profiles_select" ON public."profiles" FOR SELECT TO "authenticated" USING (((id = auth.uid()) OR (EXISTS ( SELECT 1
   FROM (class_members a
     JOIN class_members b ON ((a.class_id = b.class_id)))
  WHERE ((a.user_id = auth.uid()) AND (b.user_id = profiles.id))))));
CREATE POLICY "profiles_select_suporte" ON public."profiles" FOR SELECT TO "authenticated" USING ((is_support_caller() AND (institutional_email ~ '^[a-z0-9][a-z0-9._-]*\.suporte@sbidiomas\.edu\.br$'::text)));
CREATE POLICY "profiles_update" ON public."profiles" FOR UPDATE TO "authenticated" USING ((id = auth.uid()));
CREATE POLICY "push_own" ON public."push_subscriptions" FOR ALL TO PUBLIC USING ((user_id = auth.uid())) WITH CHECK ((user_id = auth.uid()));
CREATE POLICY "submissions_insert" ON public."submissions" FOR INSERT TO PUBLIC WITH CHECK ((student_id = auth.uid()));
CREATE POLICY "submissions_select" ON public."submissions" FOR SELECT TO PUBLIC USING (((student_id = auth.uid()) OR (EXISTS ( SELECT 1
   FROM assignments a
  WHERE ((a.id = submissions.assignment_id) AND is_teacher(a.class_id))))));
CREATE POLICY "submissions_update" ON public."submissions" FOR UPDATE TO PUBLIC USING (((student_id = auth.uid()) OR (EXISTS ( SELECT 1
   FROM assignments a
  WHERE ((a.id = submissions.assignment_id) AND is_teacher(a.class_id))))));
CREATE POLICY "support insert conversation meta" ON public."support_conversation_meta" FOR INSERT TO PUBLIC WITH CHECK (is_support_caller());
CREATE POLICY "support read conversation meta" ON public."support_conversation_meta" FOR SELECT TO PUBLIC USING (is_support_caller());
CREATE POLICY "support update conversation meta" ON public."support_conversation_meta" FOR UPDATE TO PUBLIC USING (is_support_caller()) WITH CHECK (is_support_caller());
CREATE POLICY "support insert media" ON public."support_media" FOR INSERT TO "authenticated" WITH CHECK ((is_support_caller() AND (media_type = ANY (ARRAY['image'::text, 'video'::text, 'document'::text])) AND (COALESCE(size_bytes, (0)::bigint) <= 16777216) AND (length(COALESCE(data_base64, ''::text)) <= 24000000)));
CREATE POLICY "support read media" ON public."support_media" FOR SELECT TO "authenticated" USING (is_support_caller());
CREATE POLICY "support update media" ON public."support_media" FOR UPDATE TO "authenticated" USING (is_support_caller()) WITH CHECK (is_support_caller());
CREATE POLICY "support insert settings" ON public."support_settings" FOR INSERT TO PUBLIC WITH CHECK (is_support_caller());
CREATE POLICY "support read settings" ON public."support_settings" FOR SELECT TO PUBLIC USING (is_support_caller());
CREATE POLICY "support update settings" ON public."support_settings" FOR UPDATE TO PUBLIC USING (is_support_caller()) WITH CHECK (is_support_caller());
CREATE POLICY "admin read tickets" ON public."support_tickets" FOR SELECT TO PUBLIC USING (is_support_caller());
CREATE POLICY "admin update tickets" ON public."support_tickets" FOR UPDATE TO PUBLIC USING (is_support_caller());
CREATE POLICY "wall_delete" ON public."wall_posts" FOR DELETE TO PUBLIC USING (((author_id = auth.uid()) OR is_teacher(class_id)));
CREATE POLICY "wall_insert" ON public."wall_posts" FOR INSERT TO PUBLIC WITH CHECK ((is_member(class_id) AND (author_id = auth.uid())));
CREATE POLICY "wall_select" ON public."wall_posts" FOR SELECT TO PUBLIC USING (is_member(class_id));
CREATE POLICY "support read bot state" ON public."whatsapp_bot_state" FOR SELECT TO PUBLIC USING (is_support_caller());
CREATE POLICY "support update bot state" ON public."whatsapp_bot_state" FOR UPDATE TO PUBLIC USING (is_support_caller());

-- Funções/RPCs
CREATE OR REPLACE FUNCTION public.apply_whatsapp_delivery_event()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare e record; old_rank int; new_rank int;
begin
 if new.whatsapp_message_id is null or new.direction<>'out' then return new; end if;
 select * into e from public.whatsapp_delivery_events where whatsapp_message_id=new.whatsapp_message_id
 order by case delivery_status when 'failed' then 4 when 'read' then 3 when 'delivered' then 2 else 1 end desc,status_at desc limit 1;
 if found then
  old_rank:=case new.delivery_status when 'failed' then 4 when 'read' then 3 when 'delivered' then 2 when 'sent' then 1 else 0 end;
  new_rank:=case e.delivery_status when 'failed' then 4 when 'read' then 3 when 'delivered' then 2 else 1 end;
  if new_rank>=old_rank then
   new.delivery_status:=e.delivery_status; new.delivery_status_at:=e.status_at;
   new.delivery_error_code:=e.error_code; new.delivery_error_title:=e.error_title;
  end if;
 end if;
 return new;
end $function$;

CREATE OR REPLACE FUNCTION public.attach_media_to_ticket_v2(p_secret text, p_whatsapp_message_id text, p_media_id uuid)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'private'
AS $function$
declare m public.support_media%rowtype;
begin
 if not private.check_worker_secret(p_secret) then raise exception 'forbidden'; end if;
 select * into m from public.support_media where id=p_media_id;
 if not found then raise exception 'media not found'; end if;
 update public.support_media set whatsapp_message_id=coalesce(whatsapp_message_id,p_whatsapp_message_id) where id=p_media_id;
 update public.support_tickets set media_id=p_media_id,media_type=m.media_type,media_filename=m.filename,media_mime=m.mime_type
  where whatsapp_message_id=p_whatsapp_message_id;
end $function$;

CREATE OR REPLACE FUNCTION public.attach_outgoing_media(p_ticket_whatsapp_message_id text, p_media_id uuid, p_media_type text, p_filename text, p_mime_type text)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
 if not public.is_support_caller() then raise exception 'forbidden'; end if;
 update public.support_tickets set media_id=p_media_id,media_type=p_media_type,media_filename=left(p_filename,255),media_mime=left(p_mime_type,120)
  where whatsapp_message_id=p_ticket_whatsapp_message_id and direction='out';
end $function$;

CREATE OR REPLACE FUNCTION public.attach_whatsapp_media_v2(p_secret text, p_whatsapp_message_id text, p_meta_media_id text, p_media_type text, p_mime_type text, p_filename text, p_size_bytes bigint, p_data_base64 text, p_transcript text, p_transcript_status text)
 RETURNS uuid
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'private'
AS $function$
declare v_id uuid;
begin
 if not private.check_worker_secret(p_secret) then raise exception 'forbidden'; end if;
 if p_media_type not in ('image','audio','video','document','sticker') then raise exception 'invalid media type'; end if;
 if length(coalesce(p_data_base64,''))>24000000 then raise exception 'media too large'; end if;
 insert into public.support_media(whatsapp_message_id,meta_media_id,media_type,mime_type,filename,size_bytes,data_base64,transcript,transcript_status)
 values(p_whatsapp_message_id,p_meta_media_id,p_media_type,left(p_mime_type,120),left(p_filename,255),p_size_bytes,p_data_base64,left(p_transcript,20000),coalesce(p_transcript_status,'pendente'))
 on conflict (whatsapp_message_id) do update set meta_media_id=excluded.meta_media_id,media_type=excluded.media_type,mime_type=excluded.mime_type,filename=excluded.filename,size_bytes=excluded.size_bytes,data_base64=coalesce(excluded.data_base64,public.support_media.data_base64),transcript=coalesce(excluded.transcript,public.support_media.transcript),transcript_status=excluded.transcript_status
 returning id into v_id;
 update public.support_tickets set media_id=v_id,media_type=p_media_type,media_filename=left(p_filename,255),media_mime=left(p_mime_type,120)
  where whatsapp_message_id=p_whatsapp_message_id;
 return v_id;
end $function$;

CREATE OR REPLACE FUNCTION public.create_support_account(p_name text)
 RETURNS TABLE(institutional_email text, temp_password text)
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'auth', 'extensions'
AS $function$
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

CREATE OR REPLACE FUNCTION public.get_my_personal_email()
 RETURNS text
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$ select personal_email from public.profiles where id = auth.uid() $function$;

CREATE OR REPLACE FUNCTION public.get_support_media_v2(p_secret text, p_media_id uuid)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'private'
AS $function$
declare v jsonb;
begin
 if not private.check_worker_secret(p_secret) then raise exception 'forbidden'; end if;
 select to_jsonb(m) into v from public.support_media m where m.id=p_media_id;
 return v;
end $function$;

CREATE OR REPLACE FUNCTION public.guard_doubt_update()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path TO 'public'
AS $function$
begin if auth.uid() is not null and auth.uid()<>old.author_id and (new.body is distinct from old.body or new.author_id is distinct from old.author_id or new.student_id is distinct from old.student_id or new.class_id is distinct from old.class_id) then raise exception 'doubt_immutable'; end if; return new; end $function$;

CREATE OR REPLACE FUNCTION public.guard_enroll_rate()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin if exists(select 1 from public.enrollment_requests where whatsapp=new.whatsapp and created_at>now()-interval '1 hour') then raise exception 'rate_limited'; end if; return new; end $function$;

CREATE OR REPLACE FUNCTION public.guard_oral_grade()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin if auth.uid() is not null and auth.uid()=new.student_id then
 if tg_op='INSERT' and (new.score is not null or new.grade is not null or new.feedback is not null) then raise exception 'grade_forbidden'; end if;
 if tg_op='UPDATE' and (new.score is distinct from old.score or new.grade is distinct from old.grade or new.feedback is distinct from old.feedback) then raise exception 'grade_forbidden'; end if;
end if; return new; end $function$;

CREATE OR REPLACE FUNCTION public.guard_profile_email()
 RETURNS trigger
 LANGUAGE plpgsql
 SET search_path TO 'public'
AS $function$
begin if auth.uid() is not null and new.institutional_email is distinct from old.institutional_email then raise exception 'email_immutable'; end if; return new; end $function$;

CREATE OR REPLACE FUNCTION public.guard_student_grade()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
 if auth.uid() is not null and auth.uid()=new.student_id then
  if tg_op='INSERT' and (new.grade is not null or new.feedback is not null or (tg_table_name='submissions' and new.graded_at is not null)) then raise exception 'grade_forbidden'; end if;
  if tg_op='UPDATE' and (new.grade is distinct from old.grade or new.feedback is distinct from old.feedback or (tg_table_name='submissions' and new.graded_at is distinct from old.graded_at)) then raise exception 'grade_forbidden'; end if;
 end if; return new; end $function$;

CREATE OR REPLACE FUNCTION public.insert_enrollment_v2(p_secret text, p_name text, p_language text, p_level text, p_whatsapp text, p_best_time text, p_state text, p_city text)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'private'
AS $function$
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

CREATE OR REPLACE FUNCTION public.insert_whatsapp_outgoing(p_name text, p_contact text, p_message text, p_whatsapp_message_id text, p_assignee text, p_status text DEFAULT 'em_atendimento'::text, p_quoted_text text DEFAULT NULL::text, p_quoted_whatsapp_message_id text DEFAULT NULL::text)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare
  v_email text := lower(coalesce(auth.jwt() ->> 'email',''));
  v_status text := case when p_status = 'resolvido' then 'resolvido' else 'em_atendimento' end;
begin
  if not (v_email ~ '^[a-z0-9][a-z0-9._-]*\.suporte@sbidiomas\.edu\.br$'
          or v_email in ('joao.prof@sbidiomas.edu.br','deborah.prof@sbidiomas.edu.br','dominic.suporte@sbidiomas.edu.br')) then
    raise exception 'sem permissão para gravar mensagem de saída';
  end if;
  insert into public.support_tickets
    (name, contact, role, category, message, status, assignee, whatsapp_message_id, direction, awaiting_rating, quoted_text, quoted_whatsapp_message_id)
  values (p_name, p_contact, 'WhatsApp', 'whatsapp', p_message, v_status, p_assignee,
          p_whatsapp_message_id, 'out', v_status = 'resolvido', p_quoted_text, p_quoted_whatsapp_message_id)
  on conflict (whatsapp_message_id) do nothing;
  if v_status = 'resolvido' then
    update public.support_tickets set awaiting_rating = true
     where contact = p_contact and category = 'whatsapp' and direction <> 'system';
  end if;
end $function$;

CREATE OR REPLACE FUNCTION public.insert_whatsapp_ticket(p_name text, p_contact text, p_message text, p_whatsapp_message_id text, p_quoted_whatsapp_message_id text DEFAULT NULL::text)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare
  v_text text := btrim(coalesce(p_message,''));
  v_norm text;
  v_rating smallint := null;
  v_awaiting boolean := false;
  v_was_finished boolean := false;
  v_has_open boolean := false;
  v_label text;
begin
  if p_whatsapp_message_id is not null and exists (
    select 1 from public.support_tickets where whatsapp_message_id = p_whatsapp_message_id
  ) then return; end if;

  v_norm := regexp_replace(
    translate(lower(v_text), 'áàâãäéèêëíìîïóòôõöúùûüç', 'aaaaaeeeeiiiiooooouuuuc'),
    '[^a-z0-9 ]', ' ', 'g');
  v_norm := btrim(regexp_replace(v_norm, '\s+', ' ', 'g'));
  v_norm := regexp_replace(v_norm, '^nota ', '');
  v_rating := case v_norm
    when '1' then 1 when 'pessimo' then 1 when '1 pessimo' then 1 when 'pessimo 1' then 1
    when '2' then 2 when 'ruim' then 2 when '2 ruim' then 2 when 'ruim 2' then 2
    when '3' then 3 when 'regular' then 3 when '3 regular' then 3 when 'regular 3' then 3
    when '4' then 4 when 'bom' then 4 when '4 bom' then 4 when 'bom 4' then 4
    when '5' then 5 when 'otimo' then 5 when '5 otimo' then 5 when 'otimo 5' then 5
    else null end;

  if v_rating is not null then
    select exists (
      select 1 from public.support_tickets
      where contact = p_contact and category = 'whatsapp' and awaiting_rating
        and direction <> 'system'
    ) into v_awaiting;
  end if;

  if v_rating is not null and v_awaiting then
    insert into public.support_tickets
      (name, contact, role, category, message, status, whatsapp_message_id, direction, rating, audited, awaiting_rating, bot_handled, quoted_whatsapp_message_id)
    values (p_name, p_contact, 'WhatsApp', 'whatsapp', p_message, 'resolvido',
            p_whatsapp_message_id, 'in', v_rating, true, false, false, p_quoted_whatsapp_message_id)
    on conflict (whatsapp_message_id) do nothing;
    update public.support_tickets
       set rating = v_rating, awaiting_rating = false
     where contact = p_contact and category = 'whatsapp' and direction <> 'system';
    v_label := case v_rating when 1 then 'Péssimo' when 2 then 'Ruim' when 3 then 'Regular'
                             when 4 then 'Bom' else 'Ótimo' end;
    insert into public.support_tickets
      (name, contact, role, category, message, status, direction, event_type, audited, bot_handled, created_at)
    values (p_name, p_contact, 'WhatsApp', 'whatsapp',
            'Pesquisa de satisfação respondida: ' || v_label || ' (' || v_rating || '/5)',
            'resolvido', 'system', 'rating_answered', true, true, clock_timestamp());
  else
    select exists (
      select 1 from public.support_tickets
      where contact = p_contact and category = 'whatsapp' and direction <> 'system'
        and (status = 'resolvido' or audited or rating is not null)
    ) into v_was_finished;
    select exists (
      select 1 from public.support_tickets
      where contact = p_contact and category = 'whatsapp' and direction <> 'system'
        and status in ('novo','em_atendimento') and not audited
    ) into v_has_open;
    insert into public.support_tickets
      (name, contact, role, category, message, status, whatsapp_message_id, direction, audited, awaiting_rating, bot_handled, quoted_whatsapp_message_id)
    values (p_name, p_contact, 'WhatsApp', 'whatsapp', p_message, 'novo',
            p_whatsapp_message_id, 'in', false, false, false, p_quoted_whatsapp_message_id)
    on conflict (whatsapp_message_id) do nothing;
    update public.support_tickets
       set awaiting_rating = false
     where contact = p_contact and category = 'whatsapp' and awaiting_rating and direction <> 'system';
    if v_was_finished and not v_has_open then
      insert into public.support_tickets
        (name, contact, role, category, message, status, direction, event_type, audited, bot_handled, created_at)
      values (p_name, p_contact, 'WhatsApp', 'whatsapp',
              'Conversa reaberta: o cliente voltou a escrever depois de finalizada',
              'resolvido', 'system', 'reopened', true, true, clock_timestamp());
    end if;
  end if;
end $function$;

CREATE OR REPLACE FUNCTION public.insert_whatsapp_ticket_v2(p_secret text, p_name text, p_contact text, p_message text, p_whatsapp_message_id text, p_quoted_whatsapp_message_id text)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'private'
AS $function$ begin if not private.check_worker_secret(p_secret) then raise exception 'forbidden'; end if; if p_contact !~ '^[0-9]{10,15}$' or char_length(coalesce(p_message,''))>4096 or char_length(coalesce(p_name,''))>120 then raise exception 'invalid'; end if; perform public.insert_whatsapp_ticket(p_name,p_contact,p_message,p_whatsapp_message_id,p_quoted_whatsapp_message_id); end $function$;

CREATE OR REPLACE FUNCTION public.is_member(cid uuid)
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
AS $function$
  select exists(select 1 from public.class_members where class_id=cid and user_id=auth.uid())
$function$;

CREATE OR REPLACE FUNCTION public.is_support_caller()
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$ select coalesce((auth.jwt()->>'email') ~ '^[a-z0-9][a-z0-9._-]*\.suporte@sbidiomas\.edu\.br$' or (auth.jwt()->>'email') in ('joao.prof@sbidiomas.edu.br','deborah.prof@sbidiomas.edu.br'), false) $function$;

CREATE OR REPLACE FUNCTION public.is_teacher(cid uuid)
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
AS $function$
  select exists(select 1 from public.class_members where class_id=cid and user_id=auth.uid() and role='teacher')
$function$;

CREATE OR REPLACE FUNCTION public.list_support_team()
 RETURNS TABLE(display_name text, institutional_email text, created_at timestamp with time zone, last_sign_in_at timestamp with time zone)
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public', 'auth'
AS $function$
begin
  if not public.is_support_caller() then raise exception 'sem acesso'; end if;
  return query
    select coalesce(nullif(u.raw_user_meta_data->>'display_name',''), initcap(split_part(u.email,'.',1))),
           u.email, u.created_at, u.last_sign_in_at
    from auth.users u
    where u.email ~ '^[a-z0-9][a-z0-9._-]*\.suporte@sbidiomas\.edu\.br$'
    order by u.created_at;
end $function$;

CREATE OR REPLACE FUNCTION public.log_support_event(p_contact text, p_name text, p_event_type text, p_message text, p_assignee text)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare
  v_email text := lower(coalesce(auth.jwt() ->> 'email',''));
begin
  if not (v_email ~ '^[a-z0-9][a-z0-9._-]*\.suporte@sbidiomas\.edu\.br$'
          or v_email in ('joao.prof@sbidiomas.edu.br','deborah.prof@sbidiomas.edu.br','dominic.suporte@sbidiomas.edu.br')) then
    raise exception 'sem permissão para gravar evento';
  end if;
  insert into public.support_tickets
    (name, contact, role, category, message, status, assignee, direction, event_type, audited, bot_handled, created_at)
  values (p_name, p_contact, 'WhatsApp', 'whatsapp', p_message, 'resolvido', p_assignee,
          'system', p_event_type, true, true, clock_timestamp());
end $function$;

CREATE OR REPLACE FUNCTION public.set_my_personal_email(p_email text)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  if auth.uid() is null then raise exception 'sem acesso'; end if;
  if p_email is not null and trim(p_email) <> ''
     and trim(p_email) !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' then
    raise exception 'email invalido';
  end if;
  update public.profiles
     set personal_email = nullif(trim(coalesce(p_email,'')), '')
   where id = auth.uid();
end $function$;

CREATE OR REPLACE FUNCTION public.submit_exam(p_exam_id uuid, p_answers jsonb)
 RETURNS uuid
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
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
$function$;

CREATE OR REPLACE FUNCTION public.update_whatsapp_delivery_status_v2(p_secret text, p_whatsapp_message_id text, p_status text, p_status_at timestamp with time zone, p_recipient_id text DEFAULT NULL::text, p_error_code integer DEFAULT NULL::integer, p_error_title text DEFAULT NULL::text)
 RETURNS boolean
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'private'
AS $function$
declare n int;
begin
 if not private.check_worker_secret(p_secret) then raise exception 'forbidden'; end if;
 if p_status not in ('sent','delivered','read','failed') or coalesce(p_whatsapp_message_id,'')='' or char_length(p_whatsapp_message_id)>200 then raise exception 'invalid'; end if;
 insert into public.whatsapp_delivery_events(whatsapp_message_id,delivery_status,status_at,recipient_id,error_code,error_title)
 values(p_whatsapp_message_id,p_status,coalesce(p_status_at,now()),left(p_recipient_id,20),p_error_code,left(p_error_title,300))
 on conflict do nothing;
 update public.support_tickets set
  delivery_status=p_status,delivery_status_at=coalesce(p_status_at,now()),
  delivery_error_code=p_error_code,delivery_error_title=left(p_error_title,300)
 where whatsapp_message_id=p_whatsapp_message_id and direction='out'
 and (case p_status when 'failed' then 4 when 'read' then 3 when 'delivered' then 2 else 1 end)
     >= (case delivery_status when 'failed' then 4 when 'read' then 3 when 'delivered' then 2 when 'sent' then 1 else 0 end);
 get diagnostics n=row_count;
 return n>0;
end $function$;

CREATE OR REPLACE FUNCTION public.whatsapp_bot_context(p_contact text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare
  v_state public.whatsapp_bot_state%rowtype;
  v_found boolean;
  v_enabled boolean;
  v_latest_resolved_assignee text;
  v_latest_resolved_at timestamptz;
begin
  select * into v_state from public.whatsapp_bot_state where contact = p_contact;
  v_found := found;
  select coalesce((value)::boolean,false) into v_enabled
    from public.support_settings where key='whatsapp_bot_enabled';
  select assignee, created_at into v_latest_resolved_assignee, v_latest_resolved_at
    from public.support_tickets
   where contact=p_contact and category='whatsapp' and status='resolvido' and direction <> 'system'
   order by created_at desc
   limit 1;
  return jsonb_build_object(
    'bot_enabled', coalesce(v_enabled,false),
    'has_state', v_found,
    'step', case when v_found then v_state.step else null end,
    'topic', case when v_found then v_state.topic else null end,
    'summary', case when v_found then v_state.summary else null end,
    'paused', case when v_found then v_state.paused else false end,
    'expired', case when v_found then (v_state.expires_at is not null and v_state.expires_at < now()) else false end,
    'last_message_id', case when v_found then v_state.last_message_id else null end,
    'state_updated_at', case when v_found then v_state.updated_at else null end,
    'awaiting_rating', exists(select 1 from public.support_tickets where contact=p_contact and category='whatsapp' and awaiting_rating and direction <> 'system'),
    'has_human_open', exists(select 1 from public.support_tickets where contact=p_contact and category='whatsapp' and status='em_atendimento' and direction <> 'system' and assignee is not null and assignee <> 'Robô SB'),
    'has_new', exists(select 1 from public.support_tickets where contact=p_contact and category='whatsapp' and direction='in' and status='novo' and not audited),
    'was_finished', exists(select 1 from public.support_tickets where contact=p_contact and category='whatsapp' and direction <> 'system' and (status='resolvido' or audited or rating is not null)),
    'latest_resolved_assignee', v_latest_resolved_assignee,
    'latest_resolved_at', v_latest_resolved_at,
    'finished_after_state', case when v_found then exists(
      select 1 from public.support_tickets where contact=p_contact and category='whatsapp' and direction <> 'system'
        and (status='resolvido' or audited) and created_at > v_state.updated_at) else false end
  );
end $function$;

CREATE OR REPLACE FUNCTION public.whatsapp_bot_context_v2(p_secret text, p_contact text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'private'
AS $function$ begin if not private.check_worker_secret(p_secret) then raise exception 'forbidden'; end if; return public.whatsapp_bot_context(p_contact); end $function$;

CREATE OR REPLACE FUNCTION public.whatsapp_bot_save(p_contact text, p_name text, p_step text, p_topic text, p_summary text, p_paused boolean, p_last_message_id text, p_bot_message text, p_bot_wa_id text, p_transfer boolean, p_resolve boolean, p_summary_row text)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
begin
  insert into public.whatsapp_bot_state(contact,name,step,topic,summary,paused,last_message_id,expires_at,updated_at)
  values(p_contact,p_name,p_step,p_topic,p_summary,coalesce(p_paused,false),p_last_message_id,now()+interval '12 hours',now())
  on conflict (contact) do update set name=excluded.name, step=excluded.step, topic=excluded.topic,
    summary=excluded.summary, paused=excluded.paused, last_message_id=excluded.last_message_id,
    expires_at=excluded.expires_at, updated_at=now();
  if p_transfer then
    update public.support_tickets set bot_handled=false, status='novo', audited=false
     where contact=p_contact and category='whatsapp' and direction='in' and status in ('novo','em_atendimento');
    insert into public.support_tickets(name,contact,role,category,message,status,assignee,direction,event_type,audited,bot_handled,created_at)
    values(p_name,p_contact,'WhatsApp','whatsapp','Transferido pelo Robô SB para atendente humano','resolvido','Robô SB','system','bot_transfer',true,true,clock_timestamp());
  elsif p_resolve then
    update public.support_tickets set bot_handled=true, status='resolvido'
     where contact=p_contact and category='whatsapp' and direction <> 'system' and status in ('novo','em_atendimento');
    insert into public.support_tickets(name,contact,role,category,message,status,assignee,direction,event_type,audited,bot_handled,created_at)
    values(p_name,p_contact,'WhatsApp','whatsapp','Finalizado pelo Robô SB','resolvido','Robô SB','system','bot_resolved',true,true,clock_timestamp());
  else
    update public.support_tickets set bot_handled=true
     where contact=p_contact and category='whatsapp' and direction='in' and status='novo';
  end if;
  if p_summary_row is not null and btrim(p_summary_row) <> '' then
    insert into public.support_tickets(name,contact,role,category,message,status,assignee,direction,bot_handled,created_at)
    values(p_name,p_contact,'WhatsApp','whatsapp',p_summary_row,'novo','Robô SB','out',true,clock_timestamp());
  end if;
  if p_bot_message is not null and btrim(p_bot_message) <> '' then
    insert into public.support_tickets(name,contact,role,category,message,status,assignee,whatsapp_message_id,direction,bot_handled,created_at)
    values(p_name,p_contact,'WhatsApp','whatsapp',p_bot_message,
      case when p_transfer then 'novo' when p_resolve then 'resolvido' else 'em_atendimento' end,
      'Robô SB', p_bot_wa_id, 'out', true, clock_timestamp())
    on conflict (whatsapp_message_id) do nothing;
  end if;
end $function$;

CREATE OR REPLACE FUNCTION public.whatsapp_bot_save_v2(p_secret text, p_contact text, p_name text, p_step text, p_topic text, p_summary text, p_paused boolean, p_last_message_id text, p_bot_message text, p_bot_wa_id text, p_transfer boolean, p_resolve boolean, p_summary_row text)
 RETURNS void
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public', 'private'
AS $function$ begin if not private.check_worker_secret(p_secret) then raise exception 'forbidden'; end if; perform public.whatsapp_bot_save(p_contact,p_name,p_step,p_topic,p_summary,p_paused,p_last_message_id,p_bot_message,p_bot_wa_id,p_transfer,p_resolve,p_summary_row); end $function$;

-- Triggers
CREATE TRIGGER guard_doubt BEFORE UPDATE ON public.doubt_messages FOR EACH ROW EXECUTE FUNCTION guard_doubt_update();
CREATE TRIGGER guard_enroll_rate BEFORE INSERT ON public.enrollment_requests FOR EACH ROW EXECUTE FUNCTION guard_enroll_rate();
CREATE TRIGGER guard_grade BEFORE INSERT OR UPDATE ON public.oral_tests FOR EACH ROW EXECUTE FUNCTION guard_oral_grade();
CREATE TRIGGER guard_profile_email BEFORE UPDATE ON public.profiles FOR EACH ROW EXECUTE FUNCTION guard_profile_email();
CREATE TRIGGER guard_grade BEFORE INSERT OR UPDATE ON public.submissions FOR EACH ROW EXECUTE FUNCTION guard_student_grade();
CREATE TRIGGER support_tickets_apply_delivery BEFORE INSERT OR UPDATE OF whatsapp_message_id, direction ON public.support_tickets FOR EACH ROW EXECUTE FUNCTION apply_whatsapp_delivery_event();

-- Grants (tabelas)
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."assignments" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."assignments" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."assignments" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."assignments" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."attachments" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."attachments" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."attachments" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."attachments" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."audit_log" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."audit_log" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."audit_log" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."audit_log" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."class_diary" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."class_diary" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."class_diary" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."class_diary" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."class_members" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."class_members" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."class_members" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."class_members" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."classes" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."classes" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."classes" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."classes" TO "service_role";
GRANT SELECT ON TABLE public."doubt_messages" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."doubt_messages" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."doubt_messages" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."enrollment_requests" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."enrollment_requests" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."enrollment_requests" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."enrollment_requests" TO "service_role";
GRANT DELETE, INSERT, SELECT, UPDATE ON TABLE public."exam_answer_keys" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."exam_answer_keys" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."exam_answer_keys" TO "service_role";
GRANT SELECT ON TABLE public."exam_answers" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."exam_answers" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."exam_answers" TO "service_role";
GRANT DELETE, INSERT, SELECT, UPDATE ON TABLE public."exam_questions" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."exam_questions" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."exam_questions" TO "service_role";
GRANT SELECT ON TABLE public."exam_submissions" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."exam_submissions" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."exam_submissions" TO "service_role";
GRANT DELETE, INSERT, SELECT, UPDATE ON TABLE public."exams" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."exams" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."exams" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."lesson_attendance" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."lesson_attendance" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."lesson_attendance" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."lesson_attendance" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."lessons" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."lessons" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."lessons" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."lessons" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."notifications" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."notifications" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."notifications" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."notifications" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."oral_tests" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."oral_tests" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."oral_tests" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."oral_tests" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."profiles" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."profiles" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."push_subscriptions" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."push_subscriptions" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."push_subscriptions" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."push_subscriptions" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."submissions" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."submissions" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."submissions" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."submissions" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_conversation_meta" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_conversation_meta" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_conversation_meta" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_media" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_media" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_media" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_media" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_settings" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_settings" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_settings" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_settings" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_tickets" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_tickets" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_tickets" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."support_tickets" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."wall_posts" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."wall_posts" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."wall_posts" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."wall_posts" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."whatsapp_bot_state" TO "anon";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."whatsapp_bot_state" TO "authenticated";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."whatsapp_bot_state" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."whatsapp_bot_state" TO "service_role";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."whatsapp_delivery_events" TO "postgres";
GRANT DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE ON TABLE public."whatsapp_delivery_events" TO "service_role";
