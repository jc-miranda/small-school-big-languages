# SB Idiomas — Design System v1.0

**Status:** aprovado pelo responsável do projeto em 22/12/2026.

## 1. Propósito e governança

Referência visual para Small School, Big Languages. A identidade deve ser acolhedora, educacional, divertida sem infantilização excessiva, moderna e inclusiva. A proposta visual enviada pelo responsável é a referência de direção artística. O arquivo está em `docs/design/referencia-mestra.png` (ver seção 12).

ChatGPT responde pela direção visual e UX/UI; Claude pela implementação; o responsável aprova as decisões. Não alterar fluxos, regras de negócio, rotas ou funcionalidades existentes sem autorização. Não inventar professores, alunos, depoimentos, funcionalidades ou garantias de fluência. Auditar os componentes e tokens existentes antes de aplicar mudanças. Este documento não autoriza uma reformulação global imediata.

## 2. Cores

| Token | HEX |
|---|---|
| Primary 900 | #281343 |
| Primary 800 | #45158A |
| Primary 700 | #5819B5 |
| Primary 600 | #6924D9 |
| Primary 500 | #8547E8 |
| Primary 400 | #A477EF |
| Primary 300 | #C6A5F5 |
| Primary 200 | #E0CDF9 |
| Primary 100 | #EFE5FC |
| Background | #FAF8FD |
| Surface | #FFFFFF |
| Surface Lilac | #EFE5FC |
| Text Primary | #281343 |
| Text Secondary | #62566F |
| Border | #DED3EA |
| Success | #15803D |
| Warning | #A16207 |
| Error | #B91C1C |
| Info | #2563EB |

Primary 600 é a cor de ações principais; Primary 800 para destaques e ícones; Primary 900 para títulos e rodapé. Cores funcionais não substituem a identidade roxa. Validar contraste de cada combinação; não usar somente cor para comunicar estados.

## 3. Tipografia

Fraunces para títulos institucionais, com fallback Georgia, serif. Inter para textos, menus, botões, formulários e interfaces administrativas, com fallback Arial, sans-serif.

| Token | Desktop | Mobile | Peso |
|---|---:|---:|---:|
| Display | 64px | 40px | 700 |
| H1 | 56px | 36px | 700 |
| H2 | 40px | 30px | 700 |
| H3 | 28px | 24px | 600 |
| H4 | 22px | 20px | 600 |
| Body Large | 18px | 18px | 400 |
| Body | 16px | 16px | 400 |
| Body Small | 14px | 14px | 400 |
| Caption | 12px | 12px | 500 |

Usar Inter 500/600 para controles e 400 para texto corrido. Evitar truncar conteúdo essencial.

## 4. Espaçamentos e layout

Escala: 4, 8, 12, 16, 24, 32, 48, 64, 80, 96 px. Ícone/texto: 8px; elementos relacionados: 12px; campos: 16px; padding e gap de cards: 24px; título/conteúdo: 32px; seções mobile: 48px; desktop: 80px. Largura máxima de conteúdo recomendada: 1280px; margens laterais desktop: 48–64px; mobile: 20px. Ajustar sem gerar rolagem horizontal.

Raios: pequeno 8px, médio 12px, grande 24px, pill 999px. Sombras suaves e discretas.

## 5. Componentes

- Botão primário: fundo #6924D9, texto branco, pill, altura mínima 48px.
- Secundário: contorno e texto #6924D9, fundo transparente ou branco, pill.
- Terciário: fundo #EFE5FC, texto #45158A.
- Desabilitado: fundo #E7E1ED, texto #857A91; comportamento realmente desabilitado.
- Campos: fundo branco, borda #DED3EA, raio 12px; foco com borda 2px #6924D9; rótulo persistente; erro com mensagem textual. Ajustar borda padrão se necessário para contraste não textual.
- Cards: fundo branco ou lilás suave, raio 24px, padding 24px; borda discreta quando necessária. Cards de curso com dimensões consistentes.
- Iconografia: Lucide Icons, família consistente; ícones decorativos não substituem rótulos essenciais.
- Estados de hover, foco, pressionado, carregamento e erro devem ser definidos na especificação de cada componente antes da implementação.

## 6. Zuri

Preservar características originais: proporções, rosto, cores, expressões e personalidade. Não substituir por mascotes genéricas. Preferir ativos oficiais existentes, WebP ou PNG transparente quando disponíveis.

| Contexto | Presença |
|---|---|
| Home / SB Kids | Alta |
| SB Teens / SB Adults | Moderada |
| Login / matrícula | Discreta |
| Administração | Mínima |
| Incentivo | Contextual |

Kids: curiosidade e aventura; Teens: cotidiano e estudo; Adults: comunicação e tecnologia. Novas poses dependem de aprovação visual.

Decisões de 22/12/2026 sobre os ativos atuais e o refinamento artístico: ver subetapa 03.1, na seção 11.

**Padrão anatômico oficial (desde a Entrega A, publicada em 25/12/2026):**

- **Orelhas:** menores, ovais e com pontas arredondadas. O interior é rosa liso, sem tufos de pelos.
- **Referência obrigatória:** as matrizes aprovadas em `docs/design/zuri/entrega-a/matrizes/`. Novas ilustrações, poses e derivados seguem esse padrão.
- **Versão anterior:** as ilustrações publicadas até a versão `133bdcea6d02` não são mais referência de anatomia. Os arquivos continuam em `pwa/` só como contingência.
- **Ícone oficial da marca externa:** `zuri-marca.png`, aplicado nos cabeçalhos da área pública (principal, páginas jurídicas e login) e no favicon. Substitui o `marca-zuri-*.png` anterior. O ícone do app instalado (`icon-192/512/maskable`, `apple-touch-icon`) não mudou.

Detalhes, aplicações e testes: ver "Entrega A — Identidade visual da Zuri", na seção 11.

## 7. Responsividade

| Faixa | Largura |
|---|---|
| Mobile | até 639px |
| Tablet | 640–1023px |
| Desktop | 1024–1439px |
| Desktop amplo | a partir de 1440px |

Home: menu horizontal desktop e hambúrguer mobile; hero duas colunas desktop/tablet e vertical mobile; cursos 3/2/1 colunas; diferenciais 3/2/2; metodologia horizontal/grid/vertical; inscrição e FAQ lado a lado no desktop e empilhados nos demais. Validar breakpoints contra a estrutura atual antes de alterar código.

## 8. Acessibilidade

Meta WCAG AA: contraste textual de 4,5:1 para texto normal e 3:1 para texto grande; contraste não textual de 3:1 quando aplicável. Navegação por teclado, foco visível, semântica, textos alternativos adequados, áreas de toque de pelo menos 44×44px como padrão do projeto, respeito a movimento reduzido. Testar zoom, reflow e estados de interação. A aprovação visual não constitui certificação de conformidade.

## 9. Fluxo de trabalho

1. Design System (aprovado conceitualmente).
2. Cabeçalho e navegação.
3. Hero.
4. Cursos.
5. Diferenciais e metodologia.
6. Institucional.
7. Inscrição, FAQ e rodapé.
8. Validação responsiva integral da home.
9. Páginas internas e área do aluno.

Cada etapa: análise atual → proposta → aprovação → implementação pelo Claude → capturas desktop/tablet/mobile → auditoria visual → aprovação final. Preservar acesso à área do aluno, matrícula e demais funcionalidades existentes.

## 10. Pendências de verificação

A aparência atual do site publicado e os tokens efetivamente existentes no código ainda não foram validados. As cores e fontes são decisões de design aprovadas, não uma extração certificada da identidade anterior. Validar ativos originais da Zuri, fontes carregadas, compatibilidade dos breakpoints e contraste antes de implementar. Não iniciar mudanças globais apenas com este documento.

## 11. Registro de etapas

| Etapa | Situação | Referência |
|---|---|---|
| 01 — Design System | Aprovado em 22/12/2026 | este documento |
| 02 — Cabeçalho e navegação | Concluída e aprovada pela direção visual em 22/12/2026 | PR #11 |
| 03 — Hero | **Concluída**: aprovada, publicada e validada em produção em 22/12/2026 (versão `f56eed33744e`) | PR #13 (merge `1d2e47e`) |
| 03.1 — Refinamento artístico da Zuri | Aprovada em 22/12/2026 (Zuri da cintura para cima com símbolo de idiomas) | ver abaixo |
| 04 — Idiomas para todas as idades (`#publicos`) | **Concluída**: aprovada, publicada e validada em produção em 22/12/2026 (versão `410b93e36f11`) | PR #15 (merge `862a648`) |
| 04.1 — Transição entre Hero e públicos | **Concluída**: aprovada, publicada e validada em produção em 22/12/2026 | PR #17 (merge `e4c5e7c`) |
| 05 — Diferenciais e metodologia | **Concluída**: aprovada, publicada e validada em produção em 22/12/2026 (versão `c625a0e3d9e5`) | PR #19 (merge `719e327`) |
| 06 — Conheça a SB Idiomas (institucional) | **Concluída**: aprovada, publicada e validada em produção em 22/12/2026 (versão `74bbc6394ad7`) | PR #21 (merge `6b39197`) |
| 07.1 — Formulário de agendamento | **Concluída**: aprovada, publicada e validada em produção em 22/12/2026 (versão `e383491d2dad`, deploy `ef1bebb4`) | PR #23 (commits `9d638d4` e `4e9a3b1`; merge `9afaef7`) |
| 07.2 — FAQ e rodapé | **Concluída**: aprovada, publicada e validada em produção em 22/12/2026 (versão `262730c54dcd`, deploy `49bfb3a1`) | PR #25 (commits `350a4b9` e `22fcebd`; merge `81e3466`) |
| 08 — Revisão integrada e acabamento | **Concluída**: aprovada, publicada e validada em produção em 23/12/2026 (versão `aec756b22d05`, deploy `9cd95fd1`) | PR #27 (merge `63c59de`) |
| 08.1 — Capa oficial de compartilhamento | **Concluída**: publicada com a Etapa 08 (`/og-capa-v2.jpg`) | PR #27 (commits `605a4f7` e `e37ba35`) |
| 08.2 — Miniatura de compartilhamento | **Concluída**: análise técnica aprovada; decisão documental, sem mudança no site | PR #27 (commit `11ecda9`) |
| Entrega A — Identidade visual da Zuri | **Concluída**: aprovada, publicada em 25/12/2026 (versão `a338656fbacd`, deployment `37456445`), com parecer visual favorável do diretor de arte | PR #38 (commits `841dd78` e `82665e9`; merge `df33302`) |

**Etapa 02 — o que ficou valendo**

- Cabeçalho público fixo: 80 px (desktop, ≥1024), 72 px (tablet, 640–1023), 64 px (mobile, ≤639). Conteúdo até 1280 px; margens 48/64 px (desktop), 32 px (tablet), 20 px (mobile).
- Marca: `pwa/icon-512.png` + "SB Idiomas" em Fraunces 700 (24/22/18 px; 14 px com ícone de 32 px abaixo de 360 px).
- Navegação: Início, Cursos (`#publicos`), Como funciona (`#como-funciona`), em Inter 15 px 500, centralizada no desktop; seção ativa marcada por traço e peso, não só por cor.
- Ações: Entrar (login existente) e Aula grátis (matrícula existente, pill #6924D9, hover #5819B5, 48 px). No mobile, Entrar fica dentro do menu, com destaque; Aula grátis só na barra.
- Menu hambúrguer abaixo de 1024 px, com `aria-expanded`/`aria-controls`; fecha ao escolher item, ao clicar fora e com Esc (foco volta ao botão).
- Links de seção rolam sem criar âncora no histórico (corrige o Voltar após Cursos → Entrar).
- Tokens `--ds-*` declarados em `:root` e usados só no cabeçalho; os sete temas da área logada não foram alterados.
- Pendente para etapas futuras: alinhar a largura das demais seções (hoje 1200 px) ao contêiner de 1280 px.

**Subetapa 03.1 — Refinamento artístico da Zuri (decisões de 22/12/2026)**

- A versão `pwa/zuri-hero-nova.webp` (camiseta, bermuda e tênis) está **descartada** da direção visual do redesign.
- A identidade da Zuri de **moletom lilás** é preservada.
- As imagens existentes em `pwa/` servem como referência da identidade da personagem, **não** como padrão definitivo de qualidade artística: há limitações de resolução (no máximo 640 px de altura), acabamento dos contornos e rebarbas.
- As novas ilustrações passam por refinamento artístico, preservando proporções, rosto, cores, expressões e personalidade (seção 6).
- A criação das novas ilustrações é responsabilidade do ChatGPT (direção visual), com aprovação do responsável pelo projeto. O Claude não gera, corrige nem amplia imagens da Zuri.
- Nenhuma imagem existente é excluída fisicamente nesta etapa; a troca no site só acontece com as novas ilustrações aprovadas e dentro da especificação da etapa correspondente.
- **Aprovação (22/12/2026):** aprovada a nova Zuri da cintura para cima, de moletom lilás, segurando um livro com o símbolo de idiomas (Aa/文), produzida pela direção visual.

**Etapa 03 — Hero (concluída: aprovada, publicada e validada em produção em 22/12/2026)**

- **Imagem publicada:** `pwa/zuri-hero-final.webp` (caminho público `/zuri-hero-final.webp`), WebP com perda **q92** escolhida pela direção visual: 1116 × 1259 px, transparência preservada integralmente (canal alpha idêntico ao da matriz), **128 KB** (128.112 bytes), **83,5% menor** que a versão sem perda (777 KB). Sem diferença perceptível nos contornos, olhos, livro, símbolo de idiomas e moletom (comparações ampliadas 3× em fundo claro e escuro).
- **Matriz sem perda:** `docs/design/zuri/zuri-hero-final-matriz-lossless.webp` (777 KB, pixels idênticos ao PNG matriz do pacote), fora dos arquivos publicados (`docs/` não entra no deploy).
- **Conteúdo:** H1 "Pequenas turmas, grandes idiomas."; lead "Inglês e espanhol online, ao vivo e em turmas pequenas."; CTA "Agendar aula experimental gratuita" (mesmo `scrollToEnrollForm()`); apoio "A escola chama no WhatsApp para agendar."; alt "Zuri, mascote da SB Idiomas, segurando um livro aberto".
- **Layout:** faixa de ponta a ponta no fundo #FAF8FD, conteúdo no mesmo contêiner do cabeçalho (até 1280 px; margens 20/32/48/64 px). Desktop (≥1024): `minmax(0,1.05fr) minmax(0,1fr)`, gap 48 px, Zuri até 500 px. Tablet (640–1023): duas colunas iguais, gap 24 px. Mobile (≤639): uma coluna, CTA antes da Zuri, Zuri centralizada até 350 px; o texto do CTA pode quebrar em 2 linhas em 320 px.
- **Tipografia responsiva aprovada:** H1 Fraunces 700 — 56 px a partir de 1200 px; **redução fluida de 56 até 48 px entre 1024 e 1199 px** (mantém o título em 2 linhas); 32–40 px no tablet; 32–36 px no mobile. Lead Inter 400 18 px (desktop) e 16 px; CTA Inter 600 16/15 px, pill #6924D9 (hover #5819B5), mínimo 48 px.
- **Elementos decorativos aprovados:** formas orgânicas (#EFE5FC) e onda inferior (#E0CDF9) em camada própria; três traços roxos (#6924D9) no canto superior esquerdo do título (30/22/16 px); três estrelas de quatro pontas ao redor da Zuri (#8547E8, #6924D9, #A477EF), posicionadas em % da imagem somente sobre áreas transparentes. Todos em SVG simples, sem animação, `aria-hidden` e sem clique.
- **Corrigido:** recorte de título/CTA em 320–334 px e da Zuri em 821–975 px.
- **Cache:** o service worker usa rede primeiro e o servidor envia `max-age=0, must-revalidate`; a imagem é nova em produção, sem versão anterior em cache.
- **Publicação:** merge `1d2e47e` (PR #13), publicado pelo fluxo `deploy_pages.py` com `index.html`, `_headers` e `/zuri-hero-final.webp` juntos; versão no ar `f56eed33744e`. A pasta `docs/` (matriz e documentos) não foi publicada.
- **Validação em produção (22/12/2026):** script e CSP idênticos ao `main`; imagem servida como `image/webp`, 128.112 bytes, idêntica byte a byte; 145/145 verificações do Hero e 98/98 do cabeçalho nas larguras de 320 a 1920 px; estrelas só sobre áreas transparentes da Zuri; demais seções idênticas ao `main` (HTML, estilos e tamanhos); service worker ativo, imagem guardada no cache de reserva e servida também offline; 0 bloqueios de CSP e 0 erros de JavaScript.
- **Fica para depois:** botões flutuantes (Etapa 08).

**Etapa 04 — Idiomas para todas as idades (concluída: aprovada, publicada e validada em produção em 22/12/2026)**

- **Seção:** substitui "Para quem é" mantendo o `id="publicos"` (link "Cursos" do cabeçalho). Uma escola só, três públicos; o SB Kids é citado apenas no cartão infantil; não existem SB Teens nem SB Adults.
- **Conteúdo:** H2 "Idiomas para todas as idades"; subtítulo "Aprenda um novo idioma de acordo com seu momento de vida e seus objetivos."; cartões Crianças ("Aprendizado lúdico e interativo, com o apoio do ambiente SB Kids."), Adolescentes ("Aprendizado conectado aos seus interesses e às situações do dia a dia.") e Adultos ("Aprenda um novo idioma para a vida pessoal e profissional."); CTA único "Agendar aula experimental gratuita" (mesmo `scrollToEnrollForm()`; o formulário continua perguntando quem vai aprender).
- **Imagens publicadas:** `pwa/zuri-kids-final.webp`, `pwa/zuri-teens-final.webp`, `pwa/zuri-adults-final.webp` — WebP q92, **640 × 722 px**, transparência preservada (alpha idêntico ao da matriz reduzida), 88 + 88 + 93 KB = **268 KB** (era 597 KB, **−55%**). Matrizes PNG 1181 × 1332 em `docs/design/zuri/zuri-{kids,teens,adults}-matriz.png` (fora do deploy).
- **Layout aprovado:** fundo #FAF8FD, cartões #EFE5FC com raio 24 px, mesmo contêiner do cabeçalho (até 1280 px). Desktop: 3 cartões iguais, título 40 px, cartões 24 px, texto 16 px, gap 24 px, 64 px vertical. Tablet: empilhados, 36/24/16 px, gap 20 px, 48 px vertical. Mobile: empilhados, 30/20/16 px, gap 16 px, 40 px vertical, CTA na largura toda.
- **Ilustrações exibidas:** 106 px (mobile), 158 px (tablet), 44% do cartão no desktop (163 px em 1440), 140 px quando empilhada no desktop e 124 px em 320 px. Transição aprovada: no desktop, o cartão com menos de 360 px coloca a ilustração acima do texto (até ~1200 px de tela); em 320 px também; em 320 px os três cartões têm a mesma altura (`grid-auto-rows: 1fr`, sem altura fixa).
- **Formas orgânicas** #EFE5FC só nas margens da seção (ocultas no mobile), `aria-hidden`.
- **Publicação:** merge `862a648` (PR #15), publicado pelo fluxo `deploy_pages.py` com `index.html`, `_headers` e as três imagens juntos; versão no ar `410b93e36f11`. A pasta `docs/` não foi publicada.
- **Validação em produção (22/12/2026):** script e CSP idênticos ao `main`; as três imagens servidas como `image/webp`, idênticas byte a byte (87.576, 88.262 e 92.506 bytes); 197/197 verificações da seção nas 15 larguras, 145/145 do Hero e 98/98 do cabeçalho; formulário de agendamento funcionando (pergunta "Quem vai aprender?" mantida); demais seções idênticas ao `main`; service worker ativo, imagens no cache de reserva e disponíveis offline; 0 bloqueios de CSP e 0 erros de JavaScript.

**Etapa 04.1 — Transição entre o Hero e a seção de públicos (concluída em 22/12/2026)**

- **Ajuste:** no desktop (≥1024 px), o `padding-bottom` do `.pubHeroIn` passou de 48–64 px para **36 px**; o `padding-top` continua 48–64 px. Espaço entre a base da Zuri e a crista da onda: 34 px (1024), 44 px (1280) e 50 px (≥1440) → **~22 px** em todas as larguras desktop.
- **Forma orgânica lilás** atrás da Zuri: `top`/`bottom` compensados com `calc()` para manter exatamente o desenho anterior (ela é medida em % da altura do Hero).
- **Sem mudança:** tablet e celular (11–27 px), imagens, textos, CTA, onda (forma, cores e altura), tokens e a seção de públicos.
- **Publicação:** merge `e4c5e7c` (PR #17), publicado pelo fluxo `deploy_pages.py`; só CSS do `index.html` mudou (CSP e `_headers` inalterados; o script `app.js` continua na versão `410b93e36f11`).
- **Validação em produção:** medidas iguais às aprovadas nas 8 larguras (1920, 1440, 1280, 1024, 821, 768, 390, 320); capturas idênticas pixel a pixel à versão aprovada; 145/145 verificações do Hero, 197/197 da seção e 98/98 do cabeçalho; formulário de agendamento funcionando; demais seções idênticas ao `main`; 0 bloqueios de CSP e 0 erros de JavaScript.

**Etapa 05 — Diferenciais e metodologia (concluída: aprovada, publicada e validada em produção em 22/12/2026)**

- **Diferenciais (`section.pubWhy`):** título centralizado "A escola continua entre uma aula e outra" e três cartões #EFE5FC (raio 24 px) com os ícones existentes do sprite (`reuniao`, `pronuncia`, `duvidas`) em #6924D9, sobre placa branca: Aulas ao vivo com o professor; Teste oral com nota na hora; Dúvidas em conversa privada (textos mantidos). Desktop: 3 lado a lado com altura igual; tablet e celular: empilhados, ícone à esquerda.
- **Como funciona (`section.pubHow`, `id="como-funciona"` mantido):** `<ol>` com marcadores numerados 1–3 (círculo branco, borda e número #6924D9, todos iguais — informativos, sem indicar progresso) ligados por linha #E0CDF9. Desktop horizontal; tablet e celular vertical.
- **Medidas:** H2 Fraunces 700 40/36/30 px; títulos Inter 600 18 px (17 px no celular); descrições Inter 400 16 px/1.6 #62566F; mesmo contêiner do cabeçalho (até 1280 px; margens 20/32/48/64 px); espaço entre cartões 24 px (desktop) e 16 px; espaço entre as seções 80/64/48 px (inclui a passagem da seção de públicos para os diferenciais).
- **Transições:** fundo #FAF8FD contínuo com a Etapa 04; a base de "Como funciona" dissolve no fundo da página (#F6F4FB) antes do formulário, sem linha dura.
- **CSS:** bloco `etapa05-diferenciais`; regras antigas de `.pubWhy`/`.pubHow` removidas (inclusive dos seletores agrupados do H2).
- **Diferenças aceitas em relação ao mockup:** ícones de linha do sprite (em vez de ilustrados), marcadores 1–3 com o mesmo estilo (informativos, sem indicar progresso) e tablet empilhado/vertical conforme a especificação.
- **Publicação:** merge `719e327` (PR #19), publicado pelo fluxo `deploy_pages.py` com `index.html` e `_headers` juntos (CSP nova); versão no ar `c625a0e3d9e5`.
- **Validação em produção:** script e CSP idênticos ao `main`; 182/182 verificações da Etapa 05 nas 15 larguras; âncora `#como-funciona` e cabeçalho fixo funcionando (link leva à seção abaixo do cabeçalho e fica marcado); formulário com "Quem vai aprender?" como primeira pergunta; 145/145 do Hero, 197/197 da seção de públicos e 98/98 do cabeçalho; seção de públicos, formulário, FAQ e rodapé idênticos ao `main`; 0 bloqueios de CSP e 0 erros de JavaScript.
- **Verificação da Zuri Adultos (390 px):** a ausência numa captura de página inteira foi do método de captura (imagem com `decoding="async"` ainda não decodificada), não do site; o mesmo ocorria na versão 04.1. Para visitantes, as três ilustrações aparecem em todas as larguras. As capturas passaram a aguardar a decodificação das imagens.

**Etapa 06 — Conheça a SB Idiomas (concluída: aprovada, publicada e validada em produção em 22/12/2026)**

- **Seção:** `section.pubSobre`, entre "Como funciona" e o formulário de agendamento. Título "Conheça a SB Idiomas" e o texto institucional aprovado; sem botões, ícones, fotos, cartões, ilustrações da Zuri ou idiomas específicos; nenhum item novo no menu.
- **Painel:** fundo #EFE5FC, raio 24 px, sem sombra; título Fraunces 700 40/36/30 px #281343 centralizado; texto Inter 400 16 px/1.6 #62566F centralizado, até 720 px; espaçamento interno 40×48 (desktop), 32×32 (tablet) e 24×20 px (celular); altura definida pelo conteúdo; mesmo contêiner das etapas aprovadas.
- **Formas orgânicas** #E0CDF9 (55% de opacidade) só em CSS (`::before`/`::after`), nos cantos inferiores, limitadas à faixa do espaçamento inferior do painel (nunca atrás do texto).
- **Transição:** espaço de 80/64/48 px entre "Como funciona" e o painel e entre o painel e o formulário; o fundo #FAF8FD da metodologia passa a ser contínuo e a dissolução no fundo da página (antes em "Como funciona") foi movida para a base da nova seção.
- **Publicação:** merge `6b39197` (PR #21), publicado pelo fluxo `deploy_pages.py` com `index.html` e `_headers` juntos (CSP nova); versão no ar `74bbc6394ad7`.
- **Validação em produção:** script e CSP idênticos ao `main`; capturas da seção idênticas pixel a pixel à versão aprovada (1440, 768, 390 e 320 px); 155/155 verificações da Etapa 06 nas 15 larguras; 182/182 da Etapa 05, 197/197 da seção de públicos, 145/145 do Hero e 98/98 do cabeçalho; formulário com "Quem vai aprender?" como primeira pergunta; 0 bloqueios de CSP e 0 erros de JavaScript.

**Etapa 07.1 — Formulário de agendamento (concluída: aprovada, publicada e validada em produção em 22/12/2026)**

- **Escopo:** só o formulário público (`#enroll-form`, 7 passos) e a tela de confirmação. Contratos preservados: Worker (endpoint, campos, `best_time` combinado com limite de 120), Turnstile, IBGE, campo-armadilha, histórico por passo, `schoolWhatsLink` e abertura automática do WhatsApp; dados só na memória da página.
- **Visual:** cartão branco até 780 px, raio 24, padding 32/24/20; título da seção Fraunces 700 40/36/30; pergunta Fraunces 700 28/26/24; opções com borda funcional #9382A8, raio 16, hover #FAF8FD + borda #6924D9, selecionada #EFE5FC + borda #6924D9 + marca de confirmação; campos de 56 px, raio 12, foco 2 px #6924D9; botões pill #6924D9 (hover #5819B5); barra de progresso 6 px (100% no passo 7). Erro #B91C1C e sucesso #15803D (tokens do Design System); tons de apoio derivados: fundo da caixa de erro #FDF2F2 e círculo de sucesso #15803D a 12%.
- **Textos alterados (só apresentação; valores internos iguais):** "Quantas aulas por semana?"; "3 aulas por semana — Para praticar com mais frequência"; "Já falo bem — Quero aprimorar meu idioma"; passo 6 "Como podemos entrar em contato?" com descrição da escola (e da criança no fluxo infantil); botão final "Solicitar minha aula gratuita"; "secretaria" → "escola" no formulário (documentos jurídicos não alterados). Fluxo infantil, objetivos: "Escola ou trabalho" aparece como "Aprendizagem escolar — Estudos e atividades da escola"; "Viagem — Usar o idioma em viagens"; "Família e amigos — Falar com quem a criança ama".
- **Acessibilidade:** erros junto ao campo (`aria-invalid` + `aria-describedby`), limpos ao corrigir, foco no primeiro inválido; grupos de opções nomeados pela pergunta; caixa de aceite com nome completo; carregamento de cidades e envio anunciados; títulos e campos com `scroll-margin` para não ficarem sob o cabeçalho fixo.
- **Confirmação:** mesmo cabeçalho público; "Seu pedido foi registrado!", bloco "O que acontece agora?", "Enviar pelo WhatsApp" e "Voltar ao início" (volta à página pública, nunca ao login). O botão do WhatsApp ocupa toda a largura do conteúdo, alinhado às bordas do painel "O que acontece agora?".
- **Rodada de correções:** ícones outline locais (SVG 24 px, #6924D9, 12 px até o texto, `aria-hidden`) nas opções dos passos 1–5, sem alterar o sprite compartilhado. Mapeamento: Crianças (criança), Adolescentes e Família e amigos (grupo), Adultos (pessoa), idiomas (balão de conversa, sem bandeiras), Falar com confiança (estrela), Escola ou trabalho (maleta; livro no fluxo infantil), Viagem (avião), Gosto de aprender (capelo), níveis (círculo, barras, tendência, alvo), frequências (calendário) e Ainda não sei (interrogação). Selects com chevron simples #6924D9 (neutro #857A91 quando desabilitado), sem o círculo antigo e com 48 px reservados à direita. Caixa de aceite de 24 px alinhada à primeira linha do texto. Falhas do servidor só mostram a mensagem recebida quando ela é uma frase para pessoas; caso contrário, aparece a mensagem amigável padrão. Mobile compacto (até 359 px): título da seção com 26 px, sem a margem lateral antiga, e "Selecione o estado" na Cidade desabilitada.
- **Publicação:** PR #23, implementação `9d638d4` e rodada de correções `4e9a3b1` (commit aprovado), merge `9afaef7`. Publicado pelo fluxo `deploy_pages.py` com `index.html` e `_headers` juntos; versão no ar `e383491d2dad` (deploy `ef1bebb4`). A versão `6dc3d26ef296` informada antes da publicação estava errada: a verificação local usou um substituto do blake3, já que o pacote não pode ser instalado. Em produção, `index.html`, script principal e CSP são idênticos byte a byte ao commit `9afaef7`.
- **Validação em produção:**
  - formulário: 319/319 verificações (15 larguras; fluxos de crianças e adultos; ícones; selects habilitado, desabilitado e carregando; validações; aceite; verificando, enviando e falha do servidor, inclusive com resposta técnica; confirmação);
  - CTAs, adolescentes e resumo: 14/14 (os CTAs da página levam ao formulário visível abaixo do cabeçalho em 1440 e 390 px; fluxo de adolescentes completo; edição pelo resumo mantém os dados);
  - regressão: cabeçalho 98/98, Hero 145/145, públicos 197/197, Etapa 05 182/182, Etapa 06 155/155; DOM das seções idêntico ao `main` (12/12);
  - área logada (login, 7 temas, Kids, Configurações): 22 de 24 capturas idênticas pixel a pixel; nas outras 2 (390 px) há diferença de no máximo 2/255 em 42 pixels do logotipo, apenas ruído de renderização, com o arquivo idêntico;
  - 0 bloqueios de CSP e 0 erros de JavaScript.

  Worker, IBGE, Turnstile e WhatsApp foram simulados, sem pedidos nem mensagens reais. Na primeira rodada da verificação de CTAs, um clique no link "Enviar pelo WhatsApp" pode ter aberto a página pública do link do WhatsApp em uma aba nova, sem enviar mensagem. O teste foi corrigido para interceptar todas as abas e não clicar no link.
- **Limitações conhecidas preservadas:** zoom de 200% simulado (720 × 450 px, densidade 2); hover e foco capturados com a tela visível; ícones das opções próprios do formulário (fora do sprite); revisão dos botões flutuantes (acessibilidade e WhatsApp) continua pendente para a Etapa 08 (resolvida na Etapa 08).

**Etapa 07.2 — FAQ e rodapé (concluída: aprovada, publicada e validada em produção em 22/12/2026)**

- **FAQ** (`section.pubFaq#faq`, `aria-labelledby`):
  - seis perguntas definidas pela direção visual;
  - `<details>`/`<summary>` nativos, todas fechadas no início, várias podem ficar abertas;
  - fundo #FAF8FD com transição suave a partir do formulário;
  - título Fraunces 700 40/36/30;
  - lista até 860 px;
  - cartões brancos com borda #DED3EA e raio 16;
  - perguntas Inter 600 16 #281343, respostas Inter 400 16 #62566F;
  - chevron SVG local de 20 px #6924D9, decorativo, gira ao abrir (sem animação com movimento reduzido);
  - foco de 3 px #6924D9;
  - a âncora `#faq` leva o título para logo abaixo do cabeçalho fixo.
- **Rodapé** (`footer.pubFooter`):
  - fundo sólido #45158A, conteúdo até 1280 px nas margens do sistema;
  - identidade só em texto (sem o ícone da marca, por decisão da direção visual): "SB Idiomas", "Small School, Big Languages" e "Pequenas turmas, grandes idiomas.";
  - navegação Início, Cursos, Como funciona e Perguntas frequentes, com as mesmas funções de rolagem do cabeçalho;
  - faixa inferior com Termos de Uso, Política de Privacidade, Cookies e "© 2026 SB Idiomas. Todos os direitos reservados.";
  - sem Entrar, CTA, WhatsApp, contatos, redes sociais ou a nota de cookies;
  - identidade e navegação lado a lado a partir de 640 px; uma coluna no celular.
- **Documentos pelo rodapé:**
  - Termos e Política abrem do topo, com identidade pública (`.pubLegal`) e "Voltar ao site";
  - a volta, inclusive pelo botão Voltar do navegador, restaura a posição da página e o foco;
  - um sinal de uso único entregue pelo rodapé a `openLegalDoc` isola a mudança: aberto pelo login ou pelo formulário, o comportamento é o de antes;
  - o conteúdo jurídico não foi alterado.
- **Escopo:** classes próprias, independentes dos sete temas; `.faqItem`, `.showcaseSection`, `.pubFoot` e `.card` não foram alterados.
- **Decisões finais:**
  - o ícone da marca saiu do rodapé, que ficou só com texto, a pedido da direção visual (commit `22fcebd`); o logotipo do cabeçalho e o das telas jurídicas foram mantidos;
  - a versão pública dos documentos não mostra o botão de "Regras de Uso e Segurança", documento do portal cuja tela pertence ao login;
  - no rodapé, Cursos e Como funciona usam as mesmas funções de rolagem do cabeçalho;
  - no tablet e no desktop, o rodapé reserva 72 px embaixo para os botões flutuantes não cobrirem os links.
- **Publicação:** PR #25, implementação `350a4b9` e ajuste do rodapé `22fcebd` (commit final aprovado), merge `81e3466`. Publicado pelo fluxo `deploy_pages.py` com `index.html` e `_headers` juntos; versão no ar `262730c54dcd`, deploy `49bfb3a1`. Em produção, `index.html`, script principal e CSP são idênticos byte a byte ao commit `81e3466`.
- **Validação em produção:**
  - FAQ, rodapé e documentos: 374/374 (15 larguras, de 320 a 2560 px; teclado; acessibilidade; movimento reduzido; âncoras; documentos abertos pelo rodapé; volta com posição; painel de cookies; 7 temas; zoom de 200%);
  - regressão: cabeçalho 98/98, Hero 145/145, públicos 197/197, Etapa 05 182/182, Etapa 06 155/155, formulário 319/319; DOM e estilos das seções não alteradas idênticos (16/16);
  - área logada (login, 7 temas, Kids, Configurações): 23 de 24 capturas idênticas pixel a pixel; na restante, diferença de no máximo 2/255 no logotipo, ruído de renderização já observado na 07.1;
  - 0 bloqueios de CSP e 0 erros de JavaScript.

  Os serviços externos foram interceptados em todo o navegador, inclusive em novas abas: nenhuma aba nova, nenhum acesso ao WhatsApp e nenhum pedido real.

**Etapas 08, 08.1 e 08.2 — Revisão integrada, acabamento e compartilhamento (concluídas: aprovadas, publicadas e validadas em produção em 23/12/2026)**

- **Base:** auditoria `RELATORIO-auditoria-etapa08.md` e decisões aprovadas pela escola. Bloco CSS `etapa08-acabamento`, escopo da página pública; a tela de confirmação fica de fora.
- **Públicos:**
  - forma superior removida;
  - forma inferior mantida, com máscara em degradê que zera a opacidade exatamente na base da seção, sem recorte;
  - onda, estrelas e traço do Hero preservados.
- **WhatsApp flutuante:** retirado temporariamente da página pública (inclusive da confirmação), por decisão da escola.
  - `waFloatHTML()` continua no código para reativação.
  - O WhatsApp do formulário (destino, mensagem, abertura e botão da confirmação) e o suporte da área logada não mudaram.
- **Botão de acessibilidade público:**
  - 44 × 44 px, fundo #FFFFFF, ícone #6924D9, borda #DED3EA, sombra suave;
  - 16 px da esquerda e da base mais `env(safe-area-inset-*)`, independente do tema salvo;
  - painel acima do botão, limitado à altura da tela;
  - a linha de tema claro/escuro some só na página pública;
  - o foco vai ao primeiro controle visível;
  - ocultação com campo focado e com o painel de cookies preservada.
- **Rodapé:**
  - sem a faixa clara de 92 px nem a reserva dupla em 640 px; o #45158A vai até o fim da página;
  - reserva inferior só para o botão de acessibilidade: 72 px + área segura, e 40 px a partir de 1440.
- **Hero responsivo (ajuste final):**
  - 320–639: composição vertical, H1 36 px;
  - 640–819: vertical, H1 40 px, Zuri até 360 px;
  - 820–1023: duas colunas, H1 40–44 px;
  - 1024–1199: duas colunas, H1 48–56 px;
  - a partir de 1200: duas colunas, H1 56 px;
  - título em até 3 linhas, nunca uma palavra por linha; na composição vertical, ordem título, subtítulo, CTA, apoio e Zuri;
  - subtítulo e apoio em #62566F;
  - subtítulo "Aprenda idiomas online, com aulas ao vivo e em turmas pequenas.".
- **Comunicação:**
  - título "SB Idiomas — Small School, Big Languages" (estático e JavaScript);
  - descrição institucional nova em meta, Open Graph, Twitter, manifesto e `llms.txt`;
  - e-mail retirado do `llms.txt`;
  - opções reais do formulário (inglês e espanhol) e informações do SB Kids preservadas.
  - Etapa 08.1, nova capa oficial de compartilhamento, aprovada pela direção visual e pela escola:
    - arquivo `pwa/og-capa-v2.jpg`, JPEG 1200 × 630 px, 195.912 bytes, SHA-256 `6aad18c5d2e08d1767ad1a422bfd80b3f116448f3c9c44dcd17a8d01d3430306`;
    - feito a partir da arte aprovada (SHA-256 `4156f9f0…d9bac1`), com uma única correção pedida pela direção visual: o ícone redesenhado no canto superior esquerdo foi trocado pelo asset oficial do cabeçalho (`pwa/icon-512.png`), reduzido para 89 × 89 px na mesma posição, com os cantos do cabeçalho (12/44), sem IA; o resto da composição não foi editado (só a recompressão JPEG, qualidade 95, PSNR 48 dB fora da área do logotipo);
    - publicada em `/og-capa-v2.jpg` (`deploy_pages.py`, `image/jpeg`); o nome novo evita o cache das plataformas;
    - `og:image` e `twitter:image` apontam para ela, com textos alternativos novos;
    - a capa anterior (`/og-capa.jpg`) continua publicada para os compartilhamentos já feitos;
    - uso exclusivo em prévias de link.
  - Etapa 08.2, miniatura quadrada (análise técnica aprovada):
    - os metadados mantêm só a capa horizontal `og-capa-v2.jpg`, com uma única tag `og:image`, sem página ou URL alternativa de compartilhamento;
    - nenhuma plataforma documenta a escolha automática da imagem pelo formato da prévia. O Open Graph só define que a primeira tag tem preferência; Facebook, WhatsApp, LinkedIn, Telegram e X não documentam o uso de uma segunda imagem para prévias compactas. Por isso uma segunda tag poderia trocar a capa horizontal sem garantia de benefício;
    - aceita-se o recorte que cada plataforma faz nas miniaturas compactas;
    - a capa quadrada (1200 × 1200, sem o ícone do logotipo) fica reservada para materiais institucionais, redes sociais e campanhas, fora dos metadados do site.
- **Formulário:**
  - sem a animação antiga de entrada;
  - perguntas internas em H3, com aparência, `id` e foco iguais;
  - fundo da página pública #FAF8FD contínuo.
- **Acessibilidade:** link "Pular para o conteúdo" como primeiro elemento focalizável. Leva o foco ao título do Hero, abaixo do cabeçalho fixo.
- **Publicação:**
  - PR #27, com os commits:
    - `187dce8`: implementação;
    - `4f302be`: Hero responsivo;
    - `605a4f7`: capa 08.1;
    - `e37ba35`: logotipo oficial na capa;
    - `11ecda9`: decisões da 08.2.
  - Merge `63c59de`, publicado pelo Muse com `deploy_pages.py` (40 arquivos), com `index.html` e `_headers` juntos.
  - Versão no ar `aec756b22d05`, deploy `9cd95fd1`.
  - Em produção, a página, o script principal (570.043 bytes), a CSP, `/og-capa-v2.jpg`, `/og-capa.jpg` (mantida), `/manifest.json` e `/llms.txt` são idênticos byte a byte ao commit `63c59de`.
- **Validação em produção:**
  - Etapa 08: 281/281 verificações. A bateria cobriu:
    - as 15 larguras, de 320 a 2560 px, e o Hero por faixa (no máximo 3 linhas, nunca uma palavra por linha);
    - o rodapé até o fim da página;
    - a ausência do WhatsApp flutuante e o WhatsApp do formulário preservado;
    - o botão e o painel de acessibilidade nos 7 temas salvos e o "Pular para o conteúdo";
    - capas e metadados, documentos jurídicos, painel de cookies e confirmação;
    - movimento reduzido, paisagem e zoom de 200%.
  - Regressão: cabeçalho 98/98, Hero 145/145, públicos 197/197, Etapa 05 182/182, Etapa 06 155/155, formulário 319/319, FAQ e rodapé 374/374. DOM e estilos das seções não alteradas idênticos (10/10).
  - Área logada (login, 7 temas, Kids, Configurações): 9 de 24 capturas idênticas pixel a pixel. As outras 15 diferem no máximo 2–3/255, só no logotipo e na foto de perfil: ruído de decodificação de imagem entre servidores, já observado nas etapas 07.1 e 07.2. No mesmo servidor, branch e `main` deram 24/24 idênticas.
  - 0 bloqueios de CSP e 0 erros de JavaScript.
  - Serviços externos interceptados em todo o navegador, inclusive em novas abas: nenhum pedido real, nenhum acesso ao WhatsApp.
- **Testes ajustados à referência aprovada:**
  - suíte do Hero da Etapa 03: duas colunas a partir de 820 px, em vez de 640;
  - teste de posição da pergunta do formulário (07.1): agora espera a rolagem suave terminar. Antes media no meio da animação; a posição final é idêntica na `main` e na branch.
- **Limitações dos testes:**
  - automatizados em Chromium (Playwright);
  - áreas seguras do iPhone verificadas só por análise de código;
  - zoom de 200%, orientação horizontal e teclado virtual simulados;
  - sem teste em aparelho físico nem com leitor de tela real;
  - o deslocamento de layout na carga (CLS ≈ 1,0 nas medições locais) vem da animação de entrada do Hero, já existia antes da etapa e não foi alterado;
  - a análise da 08.2 se baseia na documentação pública das plataformas; o comportamento real delas pode mudar.
- **Correção da auditoria:** as ilustrações da seção de públicos já tinham `loading="lazy"` e dimensões reservadas. O "eager" do relatório de auditoria veio do script de medição, que forçava o carregamento.

**Etapa 09 — Refinamento pós-publicação do login (concluído: aprovado e publicado em produção em 24/12/2026)**

- **Entrada do site:**
  - navegador comum sem sessão ativa: a raiz abre a página institucional, mesmo com termos aceitos ou contas lembradas;
  - botão Entrar e endereço com `?entrar`: login, ou "Suas contas" quando há contas lembradas;
  - app instalado: abre direto no login (ou em "Suas contas");
  - sessões ativas e links de convite e de recuperação seguem como antes;
  - Aula grátis continua levando ao formulário de inscrição existente, sem mudanças.
- **"← Página inicial":**
  - link discreto no cabeçalho do login e de "Suas contas", só no navegador comum;
  - desktop: canto superior direito; tablet e celular: linha própria acima da marca, à esquerda, longe do botão de acessibilidade;
  - alvo de toque de 44 px; ao voltar, `?entrar` sai do endereço.
- **Login em tela inteira (a partir de 1024 px):**
  - cabeçalho, área principal e rodapé cabem na altura útil de 1280×720, 1366×768, 1440×900 e 1920×1080;
  - tamanhos acompanham a altura da janela, e o cartão fica mais compacto em janelas baixas;
  - sem `overflow: hidden`: zoom, mensagens e o aceite dos termos fazem a página rolar normalmente;
  - tablet e celular sem mudanças.
- **Zuri ancorada:** a base arredondada do moletom fica fora do recorte (só CSS) e a cintura encosta no rodapé; o arquivo, as proporções e a expressão não mudam, e não há sombra nem plataforma.
- **Quebras de linha (zoom e telas estreitas):** o ponto final do aceite fica sempre junto de "Política de Privacidade", e o link do rodapé que abre uma linha nova não mostra o separador vertical à esquerda.
- **Publicação:**
  - PR #36, merge `dcd60e6e03b5abb1fce9f27e07ba4e9c59c28c7a`;
  - versão `133bdcea6d02`, deployment `ce4691eb`, publicada pelo Muse;
  - integridade: 54/54 arquivos conferidos por SHA-256.
- **Referências preservadas:**
  - versão anterior em produção: `7674193b39e9`;
  - hotfix histórica: `dc7d101`.
- **Testes locais (antes da publicação, navegador simulado):**
  - navegação, "← Página inicial", app instalado simulado, sessões, convite, recuperação, link expirado, zoom de 200% e aceite pendente;
  - 1280×720, 1366×768, 1440×900, 1920×1080, 1024×768, tablet e celular simulados;
  - suítes de autenticação e de quebras de linha.
- **Verificação em produção pelo Muse:** publicação e integridade dos 54 arquivos.
- **Não validado em produção** (coberto só pelos testes locais, ou não coberto):
  - aplicativo instalado;
  - tablet e celular reais;
  - resoluções adicionais de desktop;
  - aceite jurídico anterior combinado com contas lembradas;
  - console de JavaScript e CSP (indisponíveis na ferramenta de validação);
  - preferências de cookies.

**Entrega A — Identidade visual da Zuri (concluída: aprovada e publicada em produção em 25/12/2026)**

- **Novo padrão anatômico:** orelhas menores, ovais, com pontas arredondadas e interior rosa liso, sem tufos de pelos (seção 6).
- **Pacote recebido:** `zuri-recursos-oficiais.zip` (SHA-256 `53b070fe1974d321d877882982e12e33f24124fe4e08b3fdb3bb64fe0f7dab27`), com os 8 hashes conferidos.
- **Ilustrações aprovadas e aplicações (só a área externa):**

  | Matriz | Aplicação | Arquivos publicados |
  |---|---|---|
  | `zuri-login.png` | Zuri do login e de "Suas contas" | `zuri-v2-login-646/969/1292.webp` |
  | `zuri-hero.png` | Hero da página institucional | `zuri-v2-hero-1052.webp` |
  | `zuri-kids.png` | Card Kids da seção de públicos | `zuri-v2-kids-640.webp` |
  | `zuri-teens.png` | Card Teens | `zuri-v2-teens-640.webp` |
  | `zuri-adults.png` | Card Adults | `zuri-v2-adults-640.webp` |
  | `zuri-marca.png` | Ícone oficial da marca externa: cabeçalho público principal (`.pubLogo`), cabeçalho das páginas jurídicas, cabeçalho do login e favicon | `marca-zuri-v2-64/128/256.webp`, `favicon-v2-16/32/48.png`, `favicon.ico` |

- **Matrizes preservadas:** os seis PNGs estão em `docs/design/zuri/entrega-a/matrizes/`, idênticos byte a byte aos do pacote, com os hashes em `SHA256SUMS-matrizes.txt`. O gerador (`gerar_derivados.py`) confere esses hashes antes de rodar.
- **Derivados:** só recorte da margem transparente, para manter a proporção dos arquivos anteriores. Só redução (nunca ampliação), sem redesenho nem mudança de cor. Saída em WebP: q90 no login, q85 no Hero e q92 nos cards; a marca em WebP sem perdas. Tamanhos e hashes estão no relatório da entrega.
- **Estrelas duplicadas do Hero removidas:** o layout desenhava três estrelas sobre o Hero, que repetiam as da nova ilustração. Saíram os três `<svg class="pubHeroStar…">` e as regras `.pubHeroStar*` (commit `82665e9`). Os três traços perto do título (`.pubHeroSpark`) foram mantidos.
- **Fora da entrega:** área interna, SB Kids, manifesto, service worker, ícones do app instalado, formulário de inscrição, autenticação, banco, infraestrutura e nome da escola. Layout, textos, espaçamentos e CSS do login não mudaram.
- **Reservadas para a Entrega B:** `zuri-cadastro.png` e `zuri-confirmacao.png` (redesign do formulário de inscrição). Não entraram no repositório nem no site.
- **Testes locais (antes do merge, Chromium via Playwright, servidor local com a CSP real):**
  - 21 viewports × 4 telas (página institucional, cards, página jurídica, login) = 84 combinações. Larguras de 320 a 1920; alturas 1280×720, 1366×768, 1440×900 e 1920×1080; retrato e paisagem de tablet e celular; zoom de 200% simulado;
  - antes e depois: sem rolagem horizontal, caixas das imagens iguais com no máximo 0,8 px de diferença, altura das páginas igual com no máximo 1 px de diferença, rolagem vertical do login igual à anterior, nenhuma sobreposição nova;
  - depois da remoção das estrelas: as 188 caixas de imagem sem nenhuma diferença e a altura das páginas igual nas 84 combinações;
  - nenhuma violação de CSP ou erro de JavaScript novo; `srcset` escolhendo o arquivo certo; favicons novos carregados;
  - matrizes sem halo sobre fundos branco, lilás, roxo e escuro; diferença média de 0,66 a 1,01 entre derivado e matriz reduzida.
- **Validação em produção (Muse, depois da publicação):**
  - commit publicado `df333024f3c0697a7b0a37c3fa399f59c712499e`, versão `a338656fbacd`, deployment `37456445`, em 25/12/2026, por volta das 10h11 (GMT-3);
  - integridade: 68/68 assets conferidos por SHA-256;
  - parecer visual favorável do diretor de arte.
  - Os testes de viewports, zoom, CSP e JavaScript descritos acima foram feitos só localmente e não foram repetidos em produção.
- **Limitações declaradas pelo Muse (validação em produção):**
  1. **Favicon:** não foi possível ver o favicon na aba do navegador. Os arquivos novos foram publicados e os hashes SHA-256 deles foram conferidos.
  2. **JavaScript e CSP:** a ferramenta do Muse não permitiu abrir o console do navegador. Nenhum erro apareceu visualmente nas páginas, mas não é possível afirmar que não houve erro de JavaScript ou violação de CSP em produção.
  3. **Responsividade:** validada só em desktop, a 1920×959. Tablet, celular e janelas mais baixas não foram testados, porque a ferramenta não redimensiona a janela.
  4. **Cache:** não foi verificado o comportamento de navegadores que ainda guardam arquivos da versão anterior.
  5. **Aplicativo instalado:** não foi testado. O manifesto, o service worker e os ícones do app instalado continuaram idênticos aos da versão anterior.
  6. **Capturas:** as imagens de evidência vieram de páginas salvas em PDF e depois convertidas para PNG, com enquadramento mais estreito que o da janela real.
  7. **Autenticação e operações reais:** a validação foi só de leitura, sem login real, recuperação de senha, inscrição de aula experimental nem consulta ao banco.
- **Observação do Muse:** ao voltar da Política de Privacidade para o login, o Turnstile sumiu por um momento e reapareceu em seguida. O desafio não foi concluído, porque a validação era só de leitura.
- **Limites dos testes locais:** foram feitos só em Chromium, sem Safari, Firefox ou aparelhos físicos. Os resultados de viewports, orientações, zoom, JavaScript e CSP valem para o ambiente local e não devem ser apresentados como testes repetidos em produção.
- **Contingência:**
  - versão anterior em produção: `133bdcea6d02` (Etapa 09, deployment `ce4691eb`);
  - os arquivos anteriores (`zuri-hero-final`, `zuri-*-final`, `zuri-acenando-esquerda-*`, `marca-zuri-*.png`, `favicon-16/32/48.png` e `favicon-v1.ico`, cópia do favicon anterior) continuam publicados;
  - para voltar atrás: reverter o merge `df33302` e publicar de novo, ou republicar a versão `133bdcea6d02`.
- **Relatório completo:** `docs/design/zuri/entrega-a/LEIAME.md`.

**Pendências das etapas anteriores resolvidas na Etapa 08**

- Faixa clara abaixo do rodapé no celular e reserva dupla em 640 px: resolvidas (rodapé #45158A até o fim da página).
- Espaçamento inferior e comportamento dos botões flutuantes: WhatsApp flutuante retirado da página pública; reserva só para o botão de acessibilidade, com áreas seguras.
- Forma lilás da seção de públicos: a superior foi removida e a inferior ganhou máscara em degradê, sem recorte.
- Cor do texto do Hero: subtítulo e apoio em #62566F.
- Revisão visual integrada da landing page: concluída (auditoria e implementação da Etapa 08).

**Pendências técnicas e de segurança (separadas do redesign visual)**

- **Dados pessoais no repositório público:**
  - o PR #28 retira nomes, logins reais e a origem pessoal do número do WhatsApp dos comentários do código publicado (aguardando aprovação e publicação);
  - continuam as classes CSS `av-joao` e `av-debbyh`, os textos de `docs/` e o histórico do Git;
  - decidir se o repositório passa a ser privado.
- **Backup:**
  - o PR #28 faz o `backup_escola.py` listar as tabelas a partir do banco (antes ficavam de fora provas, dúvidas, pedidos de aula experimental, SB Kids, suporte e WhatsApp);
  - continuam pendentes o backup dos arquivos do Storage, o teste de restauração e a confirmação de que a rotina semanal está rodando.
- **Lista de idiomas em quatro camadas:**
  - formulário, Worker, função `insert_enrollment_v2` e restrição `enroll_language`;
  - abrir um idioma só no formulário faz os pedidos falharem;
  - proposta: uma fonte única (tabela de idiomas ofertados);
  - até lá, mudar na ordem banco → função → Worker → formulário.
- **Auditoria de cookies e armazenamento** (tarefa separada):
  - o registro `ssbe-last-activity`, gravado em qualquer clique na página pública;
  - o progresso do SB Kids, guardado no aparelho com chaves iguais para todas as contas, que se mistura entre contas no mesmo aparelho e vai para o banco da conta seguinte. Correção aprovada para a auditoria: marcar no aparelho a conta dona do progresso e descartar o progresso local quando outra conta abrir o SB Kids;
  - o que já foi misturado não pode ser separado automaticamente.
- **Verificação de segurança** (roteiro detalhado em documento local, fora do repositório público):
  - captcha exigido pelo servidor no login;
  - 2FA nas contas de professor e equipe (hoje opcional);
  - permissões por perfil e turma testadas com contas de teste;
  - visibilidade de dados de perfil entre colegas;
  - registro de ações feito no servidor (hoje é feito pelo navegador);
  - um possível problema na gravação do resultado do teste de pronúncia, a confirmar com contas de teste.
- **Desempenho:** investigar o deslocamento de layout na carga, causado pela animação de entrada do Hero.

**Pendências para o redesign visual (próximas etapas)**

- **Etapa 09 — Login:** o WhatsApp flutuante da tela de entrada (texto de "suporte" e cor do ícone dependente do tema) e a opção "Lembrar minhas contas", que vem marcada por padrão (decisão de privacidade).
- **Área logada e SB Kids:** abas azul-marinho no SB Kids, fora da paleta roxo/lavanda/branco; o PIN da Área dos Pais, com proteção fraca e só local.
- **App instalado (PWA):** a tela de abertura é escura (`background_color #14101f`, `theme_color #6d28d9`), fora da identidade clara. Mudar depende de aprovação visual.

## 12. Referência-mestra

- **Arquivo:** `docs/design/referencia-mestra.png`, guardado sem modificações em 22/12/2026.
- **Papel:** referência-mestra visual de todo o redesign. Orienta composição, hierarquia, presença da Zuri e atmosfera.
- **Formato:** 1024 × 1536 px. O conteúdo é JPEG (JFIF), apesar da extensão `.png`; foi mantido byte a byte como recebido. SHA-256: `892a1790abc4ff849abe85d76902f848fe3e44f6d99547862d28ea30500b7686`.
- **Não é publicado no site:** a pasta `docs/` não faz parte do deploy.
- **Limites:** a imagem não autoriza implementação direta. Cada etapa segue o fluxo da seção 9 e depende da proposta de alta fidelidade e das especificações da direção visual. Textos, idades, itens de menu, redes sociais, balões e promessas que aparecem nela só entram no site depois de confirmados (regras das seções 1 e 6).
