-- Dúvidas com mídia: imagem/vídeo/áudio no bucket privado school-files,
-- caminho duvidas/<class_id>/<student_id>/<author_id>/<arquivo>.
-- Só aluno da conversa e professor da turma leem; só autor envia.
alter table public.doubt_messages
  add column if not exists media_path text,
  add column if not exists media_type text check (media_type in ('image','video','audio','document')),
  add column if not exists media_mime text,
  add column if not exists media_name text,
  add column if not exists media_size bigint check (media_size is null or media_size between 1 and 10485760),
  add column if not exists transcript text,
  add column if not exists transcript_status text check (transcript_status in ('pronta','pendente','indisponivel','nao_aplica'));
alter table public.doubt_messages drop constraint if exists doubt_messages_body_check;
alter table public.doubt_messages add constraint doubt_messages_body_check
  check (char_length(body) <= 2000 and (char_length(btrim(body)) >= 1 or media_path is not null));
grant insert (media_path, media_type, media_mime, media_name, media_size, transcript, transcript_status)
  on public.doubt_messages to authenticated;
update storage.buckets set allowed_mime_types = (
  select array(select distinct unnest(allowed_mime_types || array['audio/webm','audio/x-m4a','video/quicktime','text/csv'])))
  where id='school-files';
drop policy if exists doubt_files_select on storage.objects;
create policy doubt_files_select on storage.objects for select to authenticated
using (
  bucket_id='school-files'
  and (storage.foldername(name))[1]='duvidas'
  and (storage.foldername(name))[2] ~ '^[0-9a-f-]{36}$'
  and (
    public.is_teacher(((storage.foldername(name))[2])::uuid)
    or (
      (storage.foldername(name))[3]=auth.uid()::text
      and exists (select 1 from public.class_members m
        where m.class_id=((storage.foldername(name))[2])::uuid
          and m.user_id=auth.uid() and m.role='student')
    )
  )
);
drop policy if exists doubt_files_insert on storage.objects;
create policy doubt_files_insert on storage.objects for insert to authenticated
with check (
  bucket_id='school-files'
  and (storage.foldername(name))[1]='duvidas'
  and (storage.foldername(name))[2] ~ '^[0-9a-f-]{36}$'
  and (storage.foldername(name))[3] ~ '^[0-9a-f-]{36}$'
  and (storage.foldername(name))[4]=auth.uid()::text
  and exists (select 1 from public.class_members m
    where m.class_id=((storage.foldername(name))[2])::uuid
      and m.user_id=((storage.foldername(name))[3])::uuid and m.role='student')
  and (
    (storage.foldername(name))[3]=auth.uid()::text
    or public.is_teacher(((storage.foldername(name))[2])::uuid)
  )
);
