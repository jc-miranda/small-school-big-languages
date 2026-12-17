# Segurança — Small School, Big English

Verificação em 2026-12-17. Dois estados: **hoje** (site na Cloudflare, dados no navegador) e **meta** (Supabase ligado). Não usar com alunos de verdade até a coluna "meta" estar pronta e testada.

Modelo de uso: duas pessoas, cada uma professora numa turma e aluna na outra. Por isso o papel (professor/aluno) é **por turma**, não fixo na conta.

| Ponto | Hoje | Meta (Supabase) |
|---|---|---|
| Login individual | Login local no navegador, senha só como hash; não é autenticação real | Conta individual por e-mail/senha no Supabase Auth, cadastro fechado por convite |
| 2FA | Não | Supabase Auth suporta MFA (app autenticador); ativar para as duas contas |
| Perfis/permissões | Troca de perfil no protótipo, sem barreira real | Papel por turma + regras no banco (RLS): cada um só lê/escreve o que é da sua turma e do seu papel; testar com as duas contas |
| Links de aula | Endereço público pages.dev, sem noindex ainda; sala de vídeo por link partilhado | Adicionar noindex/nofollow e robots; sala só aparece logado; nome de sala longo e aleatório |
| Dados guardados | Nome, e-mail de login, foto, aulas, atividades, notas — no navegador | Só o necessário: nome, e-mail, foto opcional, conteúdo das aulas. Sem RG, CPF, endereço ou telefone |
| HTTPS/TLS | Sim, Cloudflare com HTTPS | Sim, Cloudflare + Supabase |
| Arquivos | Anexos pequenos no navegador | Storage privado do Supabase, acesso só logado e por turma; criptografia em repouso da plataforma |
| Logs | Não | Tabela de auditoria própria (quem fez o quê e quando) + exportação; logs da plataforma no painel |
| Backup | Exportar/importar manual | Plano grátis do Supabase não tem backup automático: exportação semanal guardada fora; exclusão suave (lixeira) para recuperar enganos |
| LGPD | Uso privado entre duas pessoas, dados mínimos | Minimização, finalidade clara, consentimento, poder exportar e apagar dados da pessoa; sem dados sensíveis |
| Isolamento | Site na conta Cloudflare do João, fora do muse.ai | Projeto Supabase próprio do João; dados separados de outros usuários |

## Antes de usar com alunos

1. Supabase ligado, cadastro fechado, 2FA nas duas contas.
2. RLS testada: conta A não vê turma/dados da conta B onde não é membro.
3. noindex no site e sala de vídeo só para logados.
4. Backup semanal funcionando e teste de restauração feito.
5. Aviso simples de privacidade para os alunos (o que é guardado e por quê).
