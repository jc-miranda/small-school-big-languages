# Zuri — identidade visual atualizada (Entrega A)

Matrizes aprovadas pelo proprietário (orelhas menores, ovais, interior rosa liso). Pacote recebido: `zuri-recursos-oficiais.zip`, SHA-256 `53b070fe1974d321d877882982e12e33f24124fe4e08b3fdb3bb64fe0f7dab27`.

**Escopo aplicado:** Zuri do login, do Hero e dos três cards de públicos, ícone da marca nos cabeçalhos externos e favicon.

**Fora desta entrega:** `zuri-cadastro.png` e `zuri-confirmacao.png` ficaram reservadas para a Entrega B (redesign do formulário) e não entraram no repositório. Área interna, SB Kids, manifesto, service worker, `icon-192/512/maskable`, `apple-touch-icon`, formulário, autenticação, banco e infraestrutura não foram alterados.

## Matrizes (bytes intactos)

Os seis PNGs em `matrizes/` são idênticos aos do pacote. Os hashes ficam em `SHA256SUMS-matrizes.txt` e são conferidos de novo a cada execução do gerador.

| Matriz | Resolução | SHA-256 |
|---|---|---|
| `zuri-login.png` | 1292 × 1217 | `1654fc097e03e248e07d536ef464479b56d3f9d995e977811118175329871d82` |
| `zuri-hero.png` | 1315 × 1196 | `9d33f5d78e98bee14d072c2c088b76db865c6ede4323165b9719171ddc2a1411` |
| `zuri-kids.png` | 1315 × 1197 | `a4e4eba74f9cd5864f080d44956528b54a459ef477f092807eab400436b59792` |
| `zuri-teens.png` | 1315 × 1197 | `0e1c8091e22d7bc6b21d8cf61449cd1ba46c52f8b0dae4075749837d6732141c` |
| `zuri-adults.png` | 1315 × 1197 | `2dbe3cb4cf1fec4e435f34547385274f00de2e32a4d301501d9f98fd553c6a87` |
| `zuri-marca.png` | 1254 × 1254 | `813aec5f0cac98fab5d3d5874abdccf4da28cdaf96e674b728b368957140a92c` |

## Inspeção das matrizes

- **Canal alfa:** o interior tem alfa 253 (cerca de 99%), como a Zuri de login anterior. A diferença não é visível e o arquivo não foi alterado.
- **Halos:** sobre fundo branco, lilás (`#ede9fe`), roxo (`#6d28d9`) e escuro (`#14101f`), as bordas não mostram franja clara nem escura. A suavização da borda está limpa.
- **Pontinhos residuais:** há pixels soltos com alfa ≤ 8 (≤ 3%) espalhados na margem transparente, sobra do recorte de fundo. São invisíveis em uso. Ficam fora dos recortes abaixo (o alfa máximo descartado é 5 no login, 2 no Hero e 1 nos cards). As matrizes continuam com eles.

## Como os derivados foram gerados

O gerador é `gerar_derivados.py`. Para rodar, a partir da raiz do repositório: `python3 docs/design/zuri/entrega-a/gerar_derivados.py`.

- **Recorte só da margem transparente.** As matrizes novas são mais largas (cerca de 1,1) que os arquivos anteriores (0,886 nos cards e no Hero). Sem recorte, o Hero ficaria 77 px mais baixo e a Zuri 27% menor. Cada derivado foi recortado para manter **a mesma proporção do arquivo anterior** naquele lugar. A escala é uniforme: nada foi esticado, redesenhado ou recolorido.
- **Login:** a base fica na borda inferior, como antes. O `clip-path: inset(0 0 4.6% 0)` do login continua caindo no punho do moletom, e por isso o CSS não mudou.
- **Cards:** a mesma margem inferior nas três imagens, para que a base fique alinhada.
- **Redução e formato:** só redução (Lanczos com transparência pré-multiplicada), nunca ampliação. WebP com alfa sem perdas, em q90 no login, q85 no Hero (para manter o peso da imagem LCP) e q92 nos cards. O ícone da marca usa WebP sem perdas, porque o degradê de fundo perde qualidade com compressão. Os favicons são PNG e ICO.
- **Fidelidade (diferença média em relação à matriz reduzida, nos quatro fundos):** login 0,66 a 0,92; Hero 0,91; cards 0,88 a 1,01; marca sem perdas; favicons exatos.

| Arquivo | Dimensões | Tamanho | SHA-256 |
|---|---|---|---|
| `pwa/zuri-v2-login-1292.webp` | 1292 × 1181 | 138.5 KB | `7bdb1176211e7c88f4ae017e9c938124d31d2b731496bd64e806e4c2b7996290` |
| `pwa/zuri-v2-login-969.webp` | 969 × 886 | 96.5 KB | `bb216032f697a097397596bec4583cceb4c4a10841a08a80ef067caa916e6ba7` |
| `pwa/zuri-v2-login-646.webp` | 646 × 590 | 56.5 KB | `6b7de94d7a1f154abfe10f05147cf373c1d7fca65c72d8da14306ece4283f65a` |
| `pwa/zuri-v2-hero-1052.webp` | 1052 × 1187 | 122.6 KB | `24dc31d83679bc89e6d99566a78efd1bcaf471f806d0ee1ffd740f3d865b0007` |
| `pwa/zuri-v2-kids-640.webp` | 640 × 722 | 76.5 KB | `42b07883ecaf32fc1b3087ff4dd2b443c0ea84d5bcff28f95a76d76b6505bd7a` |
| `pwa/zuri-v2-teens-640.webp` | 640 × 722 | 80.0 KB | `2203903d4d1214928a87b0c3e9ce4936dbf14589632de9b31668efb7c527dd63` |
| `pwa/zuri-v2-adults-640.webp` | 640 × 722 | 81.2 KB | `66d4ed47d3b6caf53e89ed368a4e1e62e2411999bbf99a6bb4a1e75efc4f5323` |
| `pwa/marca-zuri-v2-64.webp` | 64 × 64 | 7.8 KB | `d3aac04505ee66a414c4ee66101fc5ed9accb14ef68fc7534dc2d28f5df1d57b` |
| `pwa/marca-zuri-v2-128.webp` | 128 × 128 | 23.1 KB | `c6c6ed14967490aaac1dc7d82f7069e979a37d85321f0be3c36fbe7382674233` |
| `pwa/marca-zuri-v2-256.webp` | 256 × 256 | 68.4 KB | `4bc48d628ec5edc43443b2a71b103a65043f33072f515d3f777aa8db56ffaa45` |
| `pwa/favicon-v2-16.png` | 16 × 16 | 1.0 KB | `04048e11fe8db990cf2bcd161443739bd8bc300e552b360224c5123b26d79340` |
| `pwa/favicon-v2-32.png` | 32 × 32 | 3.1 KB | `00d7e0456c08a90a740df7a1066fad7216d86a6e875c6e849627819478598830` |
| `pwa/favicon-v2-48.png` | 48 × 48 | 6.3 KB | `d1051cc3ae5eee6f845f0489273e341fb92fccd7d8e2234d94519cc5d915f93a` |
| `pwa/favicon.ico` | 16 + 32 + 48 | 10.4 KB | `121ce07814e79e39c97d3e63519f76374d84f59445e38903941e8a0291d0f69d` |

O registro completo, com a caixa de recorte de cada arquivo, está em `derivados.json`.

## Versões anteriores (contingência)

Nenhum arquivo antigo foi excluído. `zuri-hero-final`, `zuri-*-final`, `zuri-acenando-esquerda-*`, `marca-zuri-*.png` e `favicon-16/32/48.png` continuam em `pwa/` e na lista de publicação. O `favicon.ico` precisa ficar no endereço fixo `/favicon.ico`, então o anterior foi copiado para `pwa/favicon-v1.ico` (SHA-256 `f56ba0641bebaa9ca40c007fc747d018c78e40b22da9a5fd1cb91e971136e58a`), que também é publicado.

**Para voltar atrás:** reverta as 11 linhas de `index.html`, rode `python3 csp_hashes.py index.html _headers` e restaure `pwa/favicon.ico` a partir de `pwa/favicon-v1.ico`.

## Aprovação e refinamento final (PR #38)

A avaliação visual e técnica aprovou as seis ilustrações e os recursos da marca, o recorte só das margens transparentes, a otimização em WebP, a qualidade q85 no Hero, a preservação de layout e responsividade e a manutenção dos arquivos anteriores para contingência.

**Refinamento autorizado:** foram removidas as três estrelas decorativas que o layout desenhava sobre o Hero. Saíram os três `<svg class="pubHeroStar…">` de `showcaseHTML` e as quatro regras `.pubHeroStar*`, que só serviam a elas. Ficam apenas as estrelas da própria ilustração.

- Os três traços perto do título (`.pubHeroSpark`) foram mantidos.
- Matrizes, derivados, dimensões da Zuri, espaçamentos e os demais elementos do Hero não mudaram.
- O hash CSP do bloco inline foi atualizado (`csp_hashes.py`).

**Revalidação, nos mesmos 21 viewports e nas mesmas 4 telas (84 combinações):**
- As 188 caixas de imagem têm posição e tamanho idênticos aos da versão anterior do PR (Δ 0).
- A altura das páginas não mudou.
- Não há rolagem horizontal, imagem quebrada ou sobreposição nova.
- Não houve violação de CSP nem erro de JavaScript novo.

**Para voltar atrás:** reverta esse commit e rode `python3 csp_hashes.py index.html _headers`.

## Publicação e encerramento

**Padrão anatômico oficial:** orelhas menores, ovais, com pontas arredondadas e interior rosa liso, sem tufos de pelos. As matrizes desta pasta passam a ser a referência da Zuri (ver seção 6 do `DESIGN_SYSTEM.md`).

**Ícone oficial da marca externa:** `zuri-marca.png`. Aparece nos cabeçalhos públicos (principal, páginas jurídicas e login) e no favicon.

**Merge e publicação:**
- PR #38: merge `df333024f3c0697a7b0a37c3fa399f59c712499e`, com os commits `841dd78` e `82665e9`.
- Publicado pelo Muse: versão `a338656fbacd`, deployment `37456445`, em 25/12/2026, por volta das 10h11 (GMT-3).
- Parecer visual favorável do diretor de arte.

**O que foi validado em cada ambiente:**
- **Testes locais (antes do merge):** viewports, zoom de 200%, rolagem, sobreposições, CSP, JavaScript, `srcset` e halos, conforme as seções acima. Foram feitos em Chromium (Playwright) com um servidor local que imita a publicação, e não foram repetidos em produção.
- **Produção (Muse):** 68/68 assets conferidos por SHA-256 e avaliação visual do diretor de arte.

**Limitações declaradas pelo Muse (validação em produção):**

1. **Favicon:** não foi possível ver o favicon na aba do navegador. Os arquivos novos foram publicados e os hashes SHA-256 deles foram conferidos.
2. **JavaScript e CSP:** a ferramenta do Muse não permitiu abrir o console do navegador. Nenhum erro apareceu visualmente nas páginas, mas não é possível afirmar que não houve erro de JavaScript ou violação de CSP em produção.
3. **Responsividade:** validada só em desktop, a 1920×959. Tablet, celular e janelas mais baixas não foram testados, porque a ferramenta não redimensiona a janela.
4. **Cache:** não foi verificado o comportamento de navegadores que ainda guardam arquivos da versão anterior.
5. **Aplicativo instalado:** não foi testado. O manifesto, o service worker e os ícones do app instalado continuaram idênticos aos da versão anterior.
6. **Capturas:** as imagens de evidência vieram de páginas salvas em PDF e depois convertidas para PNG, com enquadramento mais estreito que o da janela real.
7. **Autenticação e operações reais:** a validação foi só de leitura, sem login real, recuperação de senha, inscrição de aula experimental nem consulta ao banco.

**Observação do Muse:** ao voltar da Política de Privacidade para o login, o Turnstile sumiu por um momento e reapareceu em seguida. O desafio não foi concluído, porque a validação era só de leitura.

**Limites dos testes locais:** foram feitos só em Chromium, sem Safari, Firefox ou aparelhos físicos. Os resultados de viewports, orientações, zoom, JavaScript e CSP valem para o ambiente local e não devem ser apresentados como testes repetidos em produção.

**Contingência:**
- Versão anterior em produção: `133bdcea6d02` (deployment `ce4691eb`).
- Os arquivos anteriores continuam publicados.
- Para voltar atrás: reverter o merge `df33302` e publicar de novo, ou republicar a versão `133bdcea6d02`.

**Entrega B:** `zuri-cadastro.png` e `zuri-confirmacao.png` continuam reservadas para o redesign do formulário de inscrição. Não estão no repositório nem no site.
