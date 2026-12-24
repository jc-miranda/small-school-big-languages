# Ícone oficial da Zuri (Etapa 09.6, PR A)

O ícone oficial foi aprovado pelo proprietário e a prancha comparativa foi aprovada visualmente em 23/12/2026.

## Origem

**A matriz transparente é derivada do WebP recebido, e não de um PNG original.**

- **Arquivo recebido:** WebP com perdas, 1254 × 1254, sRGB, sem transparência, com fundo preto fora do contorno arredondado.
  - SHA-256: `ec4117fedce6306f94e5b34b80c663d1aaed8a2d710d08e16c85860456ab6620`
  - Fica preservado intacto fora do repositório, com o hash registrado.
- **Procedimento autorizado:** remoção só do fundo preto externo ao contorno.
  - Interior idêntico: 0 pixels alterados.
  - Suavização da borda preservada: sobre preto, reproduz o original com diferença média de 0,27.
  - Tamanhos: só redução (Lanczos, com transparência pré-multiplicada).
  - Sem redesenho, regeneração ou ampliação.
  - Não há versão simplificada para 16 px.
- **Quadrado ajustado:** corta só a margem transparente; o conteúdo de 1164 × 1168 foi centralizado em 1168 × 1168, sem esticar.
- Se o PNG original chegar, refazer todos os derivados a partir dele com o mesmo procedimento.

## Arquivos

| Arquivo | Dimensões | SHA-256 | Uso |
|---|---|---|---|
| `zuri-icone-matriz-transparente-1254.png` | 1254×1254 | `809b0af46dac266b57ab987d73ee739b49dcbf8119a87da5870cddb389e753b1` | Matriz (não publicada) |
| `zuri-icone-quadrado-transparente-1168.png` | 1168×1168 | `f595267c6de46a0484971f6f832d30924651f36dc1bf4d021f396789e940532b` | Base dos derivados (não publicada) |
| `favicon.ico` | 16+32+48 | `f56ba0641bebaa9ca40c007fc747d018c78e40b22da9a5fd1cb91e971136e58a` | `/favicon.ico` (pedido automático dos navegadores) |
| `favicon-16.png` | 16×16 | `e998909a8e491dbd06a87c777eb9c5a4eed91649f0144585a5b0751335f71175` | `<link rel="icon">` 16×16 |
| `favicon-32.png` | 32×32 | `92e1e83c67e31dd12bc7ba666afda2c38c8620687b62e8c194d707ed56801618` | `<link rel="icon">` 32×32 |
| `favicon-48.png` | 48×48 | `fb34cfa964c75ba70e5b5916314c919547a8fdb0b59f0d4ae543ecc26b8c178e` | `<link rel="icon">` 48×48 |
| `marca-zuri-64.png` | 64×64 | `602127e809bdca6d82b72963ee4883afee61c9f2ae5798ccaceda140d63e3bb6` | `srcset` dos cabeçalhos (telas 1×) |
| `marca-zuri-128.png` | 128×128 | `67cb2dc9f4b379b5ae8756d77973b9b4680c43994b7a1cf849be82175bd5fd86` | `src` e `srcset` dos cabeçalhos (telas 2×) |
| `marca-zuri-256.png` | 256×256 | `eea232a4992c3379b2de4b8caf7f7557ee2689f0fa16cfe2a317d9a75eaf3ec1` | `srcset` dos cabeçalhos (telas 3×) |

## Onde é usado

| Local | Arquivos |
|---|---|
| Favicon (`<head>` do `index.html`) | `favicon-16`, `favicon-32` e `favicon-48`; `favicon.ico` na raiz |
| Cabeçalho da landing (`.pubLogo`) | `marca-zuri-64`, `-128` e `-256` (`sizes="44px"`) |
| Cabeçalho das páginas jurídicas públicas (`.pubLegalLogo`) | `marca-zuri-*` (`sizes="40px"`) |
| Cabeçalho da autenticação: login e páginas de Regras, Termos e Privacidade no fluxo de entrada (`AUTH_BRAND_ICON`) | `marca-zuri-*` (`sizes="94px"`) |

Nos cabeçalhos da autenticação, o recipiente (`.logo.authBrandLogo`) não tem fundo, borda nem sombra, como na landing (`.pubLogo`). O ícone já traz fundo e cantos próprios. Tamanho e posição são os mesmos de antes.

## O que continua com o ícone anterior

- **Área interna:** barra lateral, rodapé interno e tela de carregamento continuam com `SCHOOL_ICON` (`/icon-192.png`). Ficam para a Etapa 10.
- **Etapa 12:** manifesto, `icon-192`, `icon-512`, `icon-maskable-512`, `apple-touch-icon`, service worker e tela de abertura não mudam.
- Os arquivos antigos não foram excluídos.
