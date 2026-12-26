# Zuri — formulário de inscrição (Entrega B)

**Pacote recebido:** `entrega-b-cadastro.zip`, SHA-256 `486254ad5a4558fbc9738e897c8f0f2b42441261d897b9e0c089e611e37dbeb7`. Os 16 hashes do manifesto conferem.

**Matrizes:** as duas são idênticas às reservadas no pacote da Entrega A.

## Matrizes (bytes intactos)

Os PNGs em `matrizes/` são idênticos aos do pacote. Os hashes ficam em `SHA256SUMS-matrizes.txt` e são conferidos de novo a cada execução do gerador.

| Matriz | Uso | Resolução | SHA-256 |
|---|---|---|---|
| `zuri-cadastro.png` | Passos do formulário (patas no rosto) | 1315 × 1197 | `48827bc93c36eceab56d7fb3c6bcec7b2d86a5cc04c784ad1314ca3b70c2a616` |
| `zuri-confirmacao.png` | Tela de confirmação (gesto de coração, sem coração luminoso) | 1315 × 1197 | `d83fc5f1a899f477273e78176f69c2e78f0d8b0732ba22b48d948b26c8c1780f` |

**Inspeção:**
- **Alfa:** o interior tem alfa de 251 a 254 (cerca de 99%), como nas matrizes da Entrega A, e a borda é suavizada.
- **Halos:** nenhum sobre fundo branco, lilás (`#EFE5FC`), roxo (`#6924D9`) ou escuro (`#14101F`). Ver `evidencias-playwright/entrega-b/b3/borda-*.png`.
- **Topo:** a ponta do topete da confirmação fica a 3 px da borda superior.
- **Base:** a barra do moletom termina na borda inferior. Por isso nem o topo nem a base são recortados.

## Derivados (decisão D1)

O gerador é `gerar_derivados.py`. Para rodar, a partir da raiz do repositório: `python3 docs/design/zuri/entrega-b/gerar_derivados.py`.

- **Recorte só lateral:** 960 px de largura, centrados na figura, com a altura inteira (1197 px). Os pixels descartados nas laterais têm alfa no máximo 1 (ruído invisível).
- **Tamanhos:** o derivado de 960 px é o próprio recorte, sem reamostragem. Os de 720 e 480 são só reduções (Lanczos com transparência pré-multiplicada). Não há ampliação.
- **Formato:** WebP q90 na cor, com alfa sem perdas (o alfa é idêntico ao da referência reduzida).
- **Fidelidade:** diferença média de 0,9 a 1,37 (escala de 0 a 255) em relação à referência sem perdas, igual nos quatro fundos. A comparação ampliada não mostra perda visível, então a qualidade q90 foi mantida.

| Arquivo | Dimensões | Tamanho | SHA-256 |
|---|---|---|---|
| `pwa/zuri-v2-cadastro-960.webp` | 960 × 1197 | 123.0 KB | `36d277017f5d7891614f49c9a8762c3646c765c3acb876de320a8e53a243e9b7` |
| `pwa/zuri-v2-cadastro-720.webp` | 720 × 898 | 85.9 KB | `fdd959c7685063a6376031543a69aef894250233e33792b5c4a96786fd3b86ce` |
| `pwa/zuri-v2-cadastro-480.webp` | 480 × 598 | 51.5 KB | `341880be71d799abd3cd1e3ada713e55c41a5105f319809a402fd8289a3c2ce7` |
| `pwa/zuri-v2-confirmacao-960.webp` | 960 × 1197 | 128.3 KB | `bb4aeef7cf175c99ee367e0b884de4760efeb87448ac6ee0a6d2c6ddffd2b537` |
| `pwa/zuri-v2-confirmacao-720.webp` | 720 × 898 | 88.9 KB | `6ae33119dc2f4e4fbb435443ad262a67af8642ae9a42abf733f52b92c0bd0dac` |
| `pwa/zuri-v2-confirmacao-480.webp` | 480 × 598 | 52.6 KB | `e41a19d6e9cde7227b952eb2c033c31ff2958d922896c5654fee616f53b6765f` |

O registro completo (caixa de recorte, alfa descartado e fidelidade por fundo) está em `derivados.json`.

## Onde cada recurso é usado

- **Zuri do cadastro (B.3):**
  - fica no card do formulário, ao lado dos controles a partir de 900 px de largura e abaixo deles em telas menores;
  - é decorativa (`aria-hidden`, `alt=""`), com `width` e `height` reservados e `loading="lazy"`, porque o formulário fica no fim da página.
- **Base orgânica lilás:**
  - feita em SVG inline, na cor `--ds-primary-100`, sem sombra, plataforma ou raster novo;
  - a parte de trás fica atrás da figura. A da frente é a mesma forma, recortada só abaixo da linha da barra do moletom, para a cintura nascer da base sem parecer flutuar.
- **Zuri da confirmação:** gerada e publicada agora, mas só entra na tela de confirmação na B.6.

## Contingência

- Nenhum arquivo anterior foi alterado ou excluído.
- Os recursos da Entrega A continuam como estão.
- Para voltar atrás, reverta o commit da B.3 e rode `python3 csp_hashes.py index.html _headers`.
