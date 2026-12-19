# SB Idiomas — Small School, Big Languages

Escola online do João e da Déborah (inglês e espanhol).

- Site oficial: https://sb-idiomas.pages.dev
- Reserva: https://small-school-big-english.pages.dev
- `index.html` — fonte única do site (HTML/CSS/JS). Na publicação, `deploy_pages.py` separa o script principal como `/app.js?v=<versão>` versionado.
- `supabase-*.sql` — schema, RLS, Dúvidas (chat aluno↔professor) e Provas.
- `deploy_pages.py` — publica nos dois projetos Cloudflare Pages (sem argumento: reserva; `sb-idiomas`: oficial).
- `notify_email.py` / `backup_escola.py` — avisos por e-mail (Resend) e backup semanal fora do Supabase.
- `pwa/` — manifest e service worker (ícones binários já estão no repositório em `icons/`).
- `docs/` — estado, checklist de segurança e plano original (podem estar atrás da versão atual).

Versão atual inclui: login institucional, turmas por idioma (1A–4B), aulas PPP, atividades/missões da apostila com QR, Provas, Dúvidas, reunião Jitsi, pronúncia, boletim, matrícula pública e botão flutuante de WhatsApp nas telas públicas.

Senhas, chaves privadas e tokens NÃO ficam neste repositório (cofre/segredos dos serviços). A chave do `supabase-config.json` é a publishable (pública).
