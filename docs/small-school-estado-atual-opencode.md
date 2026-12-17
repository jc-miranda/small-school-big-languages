# Small School, Big English — estado atual (para o OpenCode)

Data: 2026-12-17. Escola online privada para 2 pessoas (João Carlos e Déborah Ortiz), cada um professor numa matéria e aluno na outra. Site no ar, em uso e testado pelos dois.

## Endereço e hospedagem
- Site: https://small-school-big-english.pages.dev (Cloudflare Pages, conta do João, HTTPS, `noindex,nofollow`)
- Um único `index.html` (HTML/CSS/JS, comentários em português), sem build, sem bibliotecas pagas.
- Cópia de trabalho: `~/workspace/small-school-big-english/index.html` (na máquina da Jinx; publicar = exportar o artefato, copiar para esse arquivo e rodar `deploy_pages.py`, depois conferir o conteúdo ao vivo com curl).

## Backend (Supabase existente)
- Projeto: `mfwekcqnntgdhrmlrvna` (sa-east-1), URL https://mfwekcqnntgdhrmlrvna.supabase.co
- Chave publishable pública no código do site; chave secreta NUNCA no site nem neste documento.
- Cadastro público desligado (só convite/contas criadas), senha mínima 10, MFA TOTP disponível, `audit_log`, backup por exportação JSON em Ajustes.
- Tabelas (RLS por turma/papel em todas): `profiles` (display_name, photo_path, theme), `classes`, `class_members` (role teacher/student POR TURMA), `lessons` (class_id, title, objective, content JSON com status/PPP/roomSecret, scheduled_at, presentation_url), `assignments`, `submissions`, `class_diary`, `oral_tests`, `wall_posts`, `attachments`, `audit_log`.
- Bucket privado `school-files`: foto de perfil e anexos, acesso só à pasta do próprio uid, URLs assinadas.

## Contas e turmas
- 4 contas (domínio `smallschool.edu.com.br`, sem caixa de e-mail real; "esqueci minha senha" não funciona, redefinição é manual):
  - joao.professor@ / joao.aluno@ (João Carlos)
  - deborah.professor@ / deborah.aluno@ (Déborah Ortiz)
  - Senhas iniciais aleatórias entregues ao João; ele pode trocar em Ajustes. Não registrar senhas em documentos.
- Turmas: "Inglês — Mini-aulas" e "Espanhol — Juntos".
  - Inglês: João professor, Déborah professora e aluna, João aluno (teste).
  - Espanhol: Déborah professora, João aluno.
- Ícones de perfil por gênero+função (hienas): avatar-professor-m / avatar-aluno-m (João), avatar-professora-f / avatar-aluna-f (Déborah), em `school-files/<uid>/`, apontados por `profiles.photo_path`. Trocar depois em Ajustes > Meu perfil.
- Temas de cor por conta (6 temas), salvos em `profiles.theme`.

## Interface (decisões do João, não desfazer)
- Tema escuro roxo-marinho, violeta/rosa, ícone hieninha com balão "Hi!"; título da guia "Small School, Big English".
- Layout ocupa quase toda a largura (margem ~12px); barra lateral fixa em altura cheia, sem rolagem própria — só o conteúdo da direita rola.
- Hambúrguer recolhe a barra lateral para faixa só de ícones com tooltip do nome da seção (estilo ORCPRO); escolha lembrada no navegador.
- Seletor de turma no topo: botão único só com bandeira+idioma (🇺🇸 Inglês / 🇪🇸 Espanhol), listinha suspensa ao clicar. Tudo segue a turma selecionada, sem misturar matérias.
- Perfil só no topo direito: foto, nome e sobrenome, função (Professor(a)/Aluno(a)) embaixo, visível sem clicar. Clicar abre menuzinho: Ajustes, Trocar de conta, Sair da conta. Sem botões de trocar/sair na barra lateral e sem botão ⇄.
- Trocar de conta com um toque neste aparelho (sessões lembradas, nunca senha em texto puro); sair mostra "Continuar como".
- Foto de perfil é por conta: ao entrar/trocar, busca `photo_path` atual no banco e invalida miniatura antiga (nunca mostrar foto da conta anterior).
- Atividades: lista primeiro, botão "+ Nova atividade" abre janela separada; editar/excluir (com confirmação) só professor. Área de inserir arquivo bonita (arrastar e soltar, pt-BR) em todos os uploads.
- Pronúncia/teste oral: SÓ para aluno(a), na matéria da turma (inglês en-US / espanhol es-ES, frases próprias de cada matéria). Professor não vê a aba.
- Regras de Uso e Segurança dentro do site (Ajustes e rodapé do login); senha mínima citada = 10.

## Módulo de videochamada (já implementado)
Decisão de arquitetura: NÃO há servidor próprio de sinalização/TURN. A sala usa a infraestrutura WebRTC do Jitsi (open source, gratuita): sinalização e TURN/STUN do serviço, P2P quando a rede permite, sem limite de tempo, sem gravação, 2 pessoas, só navegador.
- Instância: `jitsi.riot.im` (permite iframe). NÃO usar `meet.ffmuc.net` (bloqueia incorporação: frame-ancestors restrito → tela branca) nem o meet.jit.si oficial (login de moderador + limite de tempo).
- Link por aula: `https://small-school-big-english.pages.dev/?reuniao=<id-da-aula>` (página única). Quem abre logado e sendo membro da turma cai direto na sala, nome/foto/papel automáticos, sem login separado e sem tela de confirmar nome (prejoin desativado).
- Nome real da sala: segredo aleatório de 48 hex guardado em `lessons.content.roomSecret` (legível só por membros via RLS, fora do link/tela/backup). Aula antiga ganha segredo na primeira entrada da professora; até lá a aluna vê aviso para aguardar.
- Aba Reunião lista reuniões de hoje/próximas (inclui as que começaram há até 2h) de todas as turmas da conta, recarrega ao abrir e a cada 30s; botões Entrar na reunião, Copiar link, Excluir reunião (só professora, com confirmação, apaga aula+link). "Aula rápida agora" cria reunião imediata.
- Na sala: vídeo/áudio, ligar/desligar câmera e microfone, chat, sair voltando para Reunião, regras rápidas ao lado, ícone hieninha de headset.
- Aluno(a) entra com microfone E câmera desligados; professor(a) câmera ligada, microfone desligado.
- Compartilhar tela só da professora, com menu "O que você quer compartilhar?": tela inteira / janela de aplicativo / guia do navegador (orienta o seletor do navegador) / Slides da escola (apresentações da aba Slides; apresentar na tela e tocar "Compartilhar para a aluna ver" — a aluna não vê o slide automaticamente sem compartilhar).
- Levantar a mão só da aluna, com aviso grande para a professora.
- Botão reserva "Abrir sala em nova guia" (mesma sala, nome/papel automáticos).

## Regras de uso dentro do app
Link privado (só logado e membro da turma); professora entra primeiro para testar; câmera ligada na aula; microfone desligado quando não falar (aluno já entra desligado); levantar a mão antes de falar; se travar, desligar câmera e manter áudio.

## Como testar a chamada entre duas pessoas
1. Professor entra, cria/abre uma aula (Aulas/Calendário ou "Aula rápida agora") e entra na reunião primeiro.
2. Copia o link da reunião (aba Reunião) e manda para a aluna.
3. Aluna abre logada — cai direto na sala, câmera/microfone desligados.
4. Testar: ligar câmera/microfone, compartilhar tela (4 opções), levantar a mão, chat, sair.
Local: servir o `index.html` com qualquer servidor estático (ex.: `python3 -m http.server`) — login e dados vêm do Supabase; câmera/microfone exigem HTTPS ou localhost.

## Pendências conhecidas
- Testar fluxos reais entre os dois: anexos entre contas, teste oral com voz real, MFA ativado, troca das senhas iniciais, backup periódico fora do Supabase (plano grátis pausa após ~1 semana sem uso, sem backup automático).
- Slides na reunião: sincronizar de verdade com a aluna ou manter "compartilhar para a aluna ver".
- Futuro opcional (decisão do João): domínio .com.br (~R$ 40/ano), GitHub para guardar código, e-mail institucional que recebe mensagens (serviço separado). Token de gerenciamento do Supabase vale 90 dias a partir de 2026-12-17.
- Não usar com alunos de verdade até os fluxos principais passarem no teste dos dois.
