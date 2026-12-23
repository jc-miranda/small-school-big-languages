# SB Idiomas — Small School, Big Languages

Escola online de idiomas (hoje: inglês e espanhol).

- Site oficial: https://sb-idiomas.pages.dev
- Reserva: https://small-school-big-english.pages.dev
- `index.html` — fonte única do site (HTML/CSS/JS). Na publicação, `deploy_pages.py` separa o script principal como `/app.js?v=<versão>` versionado.
- `supabase-*.sql` — schema, RLS, Dúvidas (chat aluno↔professor) e Provas.
- `supabase-schema-atual-2026-12-20.sql` — retrato do schema `public` em 20/12/2026 (27 tabelas, RLS, funções/RPCs, triggers e grants; inclui as tabelas do suporte, que dividem o mesmo banco). O schema `private` (`worker_secrets` e `check_worker_secret`) está em `supabase-schema-private-2026-12-20.sql`. A correção de `is_member`/`is_teacher` fica em `supabase-rls.sql` e foi aplicada no banco em 20/12/2026.
- `deploy_pages.py` — publica no Cloudflare Pages. Sem argumento publica no **oficial** (`sb-idiomas`); para o reserva é preciso passar o nome do projeto. Publicar só no oficial, salvo decisão em contrário.
- `notify_email.py` / `backup_escola.py` — avisos por e-mail (Resend) e backup semanal **criptografado de conteúdo** fora do Supabase (para auditoria e recuperação parcial; não é backup integral da plataforma).
- `pwa/` — manifest e service worker (ícones binários já estão no repositório em `icons/`).
- `docs/` — estado, checklist de segurança e plano original (podem estar atrás da versão atual).

## Rodar deploy e rotinas (variáveis de ambiente)
- `deploy_pages.py` usa a pasta do próprio repositório; o CLI Cloudflare é lido de `CLOUDFLARE_BIN` (ou `cloudflare` no PATH).
- `notify_email.py` exige `SB_NOTIFY_EMAIL` (e-mail que recebe os avisos); `SB_VAPID_PRIVATE_KEY` aponta a chave push (padrão: `vapid_private.pem` na raiz, fora do Git).
- `backup_escola.py` (backup **criptografado** de conteúdo): exige `SB_BACKUP_DIR` (pasta protegida fora do repositório), `SB_AGE_RECIPIENTS_FILE` (as **duas** chaves públicas `age1…` da escola, uma por linha; nunca chave privada) e o `age` (`SB_AGE_BIN`, se não estiver no PATH). Só roda com a swap comprovadamente protegida (sem swap, zram sem disco de apoio ou dm-crypt comprovado; swap gerenciada pelo anfitrião de uma VM é recusada como não verificável) e com memória disponível suficiente no momento (padrão e mínimo 160 MB, considerando cgroup e pressão de memória). Só arquivos `.json.age` tocam o disco; rotação desligada por padrão (`SB_BACKUP_ROTACAO=N` liga). Saída 0 = completo, 1 = incompleto ou falha, 2 = condição obrigatória não atendida (nada consultado), 3 = outra execução em andamento. Não inclui Auth, Storage, o esquema `private`, a estrutura do banco, RLS, permissões nem as configurações do projeto: veja o topo do arquivo. Testes: `python3 testes_backup/testar_backup.py` (conector falso, dados fictícios e chaves descartáveis).
  - **Formato de chave aceito: só X25519 clássico** (`age1` + 58 caracteres). Destinatários pós-quânticos (`age1pq1…`), de plugins e chaves SSH são recusados antes de qualquer consulta, sem conversão automática e sem alternativa. O suporte pós-quântico pode ser avaliado numa intervenção futura e independente.
  - **São exigidas duas chaves públicas distintas** (a da escola e a de recuperação), uma por linha no arquivo de `SB_AGE_RECIPIENTS_FILE`. Comentários com `#` são permitidos. Nunca coloque chave privada nesse arquivo nem no ambiente do backup.
  - **Gerar chaves clássicas (o comando muda com a versão):**
    - `age-keygen` 1.2.x: o padrão já é X25519, então basta `age-keygen -o chave.txt`;
    - `age-keygen` 1.4.x: o padrão é **pós-quântico**. Use `age-keygen -pq=false -o chave.txt`;
    - em qualquer versão, confira que a chave pública começa com `age1` e **não** com `age1pq1`.
  - **Caminhos confiáveis:** a pasta de destino, o arquivo de destinatários, o `age`, o conector e o Python, e todas as pastas acima deles, precisam pertencer ao usuário ou ao root, sem link simbólico e sem escrita por outros usuários (exceções: `/tmp` do root e o grupo privado do próprio usuário). O backup nunca muda permissões de pastas acima da pasta de destino. A memória é vigiada durante a exportação, e tabelas paginadas não são consistentes em si: veja o topo do arquivo.
  - **O que é cifrado e o que não é:** os registros escolares só tocam o disco cifrados (`.json.age`, inclusive temporários e incompletos). Ficam em texto aberto apenas **metadados operacionais**: o comprovante `.verificado.json` e seu temporário (nomes das tabelas, contagens, hashes, tamanhos, data, projeto, versão do `age` e impressões das chaves públicas), a trava vazia e os logs (nomes de arquivos e de tabelas, contagens, categorias de erro e o diagnóstico da rotação). Esses metadados também devem ficar em local protegido.
  - **Limites:** é um backup de conteúdo (não restaura Auth, Storage, estrutura, RLS nem configurações; restauração só comprovada pelo teste de restauração); tabelas paginadas não são consistentes em si; durante a exportação os registros passam em texto aberto pela memória do script, do conector e da conexão TLS, por isso a swap protegida é obrigatória, e o script depende da confiabilidade da máquina e da infraestrutura onde roda.
  - **As chaves definitivas da escola ainda não foram geradas e não há autorização para isso.** Quando houver, a escola as gera num aparelho próprio e guarda as chaves privadas fora do ambiente do backup.
- Conectores e pacotes extras podem ser apontados por `SB_SUPABASE_API`, `SB_RESEND_API` e `SB_EXTRA_PKGS` (caminhos separados por `:`).

Versão atual inclui: login institucional, turmas por idioma (1A–4B), aulas PPP, atividades/missões da apostila com QR, Provas, Dúvidas, reunião Jitsi, pronúncia, boletim, matrícula pública (o botão flutuante de WhatsApp saiu da página pública na Etapa 08; continua na tela de entrada).

Senhas, chaves privadas e tokens NÃO ficam neste repositório (cofre/segredos dos serviços). A chave do `supabase-config.json` é a publishable (pública).
