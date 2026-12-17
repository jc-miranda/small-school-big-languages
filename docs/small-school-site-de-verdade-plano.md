# Small School, Big English — site de verdade

Plano preparado em 2026-12-17 para João. Objetivo: sair do protótipo hospedado (dados no navegador de cada um, exportar/importar) para um site real, com login de verdade, banco de dados compartilhado e hospedagem própria, sem a faixa da plataforma no topo.

## Rota recomendada (começar grátis)

- **Site (hospedagem):** Cloudflare Pages, plano grátis. Endereço inicial tipo `smallschoolbigenglish.pages.dev`, HTTPS incluído, domínio próprio pode ligar depois sem custo extra de hospedagem.
- **Banco de dados + login + arquivos:** Supabase, plano grátis. Postgres de verdade, autenticação com e-mail e senha, armazenamento de arquivos (foto de perfil, anexos, entregas) e regras de acesso por usuário (RLS).
- **Vídeo:** sala Jitsi, como no protótipo, sem custo.
- **Código:** repositório no GitHub na conta do João, para o site atualizar a cada mudança e nunca ficar preso a uma plataforma.

Com isso: João e Debbyh entram de qualquer aparelho, veem os mesmos dados na hora (aulas, atividades, entregas, diário, notas, teste oral), sem exportar/importar. Cadastro fechado: só entra quem o professor convidar/criar, ninguém se cadastra sozinho.

## Limites honestos do plano grátis

- Supabase grátis: banco de 500 MB e 1 GB de arquivos, sobra para dois usuários por muito tempo.
- Projeto grátis pausa após cerca de 1 semana sem uso e não tem backup automático. Mitigação: uso semanal nas aulas mantém ativo; exportação de backup semanal guardada fora.
- Se um dia crescer (mais alunos), o Supabase Pro custa US$ 25/mês e remove pausa e adiciona backup diário. Não é necessário agora.

## Domínio e e-mail institucional

- `.edu.br` é restrito a instituições de ensino superior com comprovação do MEC; não dá para registrar como pessoa física.
- Caminho real: domínio `.com.br` no Registro.br, R$ 40/ano no CPF do João (ex.: `smallschool.com.br` ou `smallschoolbigenglish.com.br`, disponibilidade a confirmar no registro).
- Com domínio próprio, o login vira `joao.professor@smallschool.com.br`. Para esse e-mail também receber mensagens de verdade, precisa de um serviço de e-mail separado; sem ele, funciona só como login. Decisão pode esperar.

## O que muda no sistema

- Login local vira login real (Supabase Auth), com Lembrar de mim e recuperação de senha.
- Perfis professor/aluno viram permissões no banco: aluno só vê o dele; professor cria aulas, atividades, diário e corrige.
- Foto de perfil, anexos e entregas vão para o armazenamento de arquivos, não para o navegador.
- Dashboard, calendário, mural, presentations, boletim e teste oral leem do banco compartilhado.
- Nome na guia e ícone da hieninha ficam exatamente como estão, sem faixa de plataforma.

## Passos, na ordem

1. João cria as contas gratuitas (GitHub, Cloudflare, Supabase) com o e-mail dele. Senhas ficam com ele; acessos de trabalho entram pelo cofre seguro, nunca por chat.
2. Criar o projeto no Supabase e as tabelas: perfis, turmas, aulas, atividades, entregas, diário, notas, teste oral, mural, calendário.
3. Migrar o site atual para ler/escrever no banco, mantendo tema roxo elegante e ícone da hiena.
4. Publicar no Cloudflare Pages e testar com as duas contas, em aparelhos diferentes.
5. Opcional depois: registrar domínio .com.br (R$ 40/ano) e ligar no site; decidir e-mail institucional de verdade.

## Decisões do João

- Começar 100% grátis com endereço `.pages.dev`, ou já registrar domínio `.com.br` (R$ 40/ano)?
- Cadastro fechado por convite do professor (recomendado) ou aberto?
