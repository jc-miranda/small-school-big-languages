# Zuri acenando do login (Etapa 09.6, PR B)

A ilustração definitiva foi aprovada pela direção visual e pelo proprietário em 23/12/2026. É a referência oficial da mascote no login.

As características ficam preservadas sem alteração: patas em roxo mais escuro, almofadinhas em roxo profundo, casaco lilás claro sem estrela, cordões brancos, traços de movimento em roxo escuro, expressão facial original.

## Arquivos

| Arquivo | Dimensões | SHA-256 | Observação |
|---|---|---|---|
| `docs/design/zuri/zuri-acenando-login-matriz-recebida.webp` | 1313 × 1198 | `f893e57d3d46898b1878e7b8ce1a40772ac07ee206fd5603cbb2305196964b58` | Arquivo recebido, bytes intactos (matriz) |
| `pwa/zuri-acenando-1313.webp` | 1313 × 1198 | `f893e57d3d46898b1878e7b8ce1a40772ac07ee206fd5603cbb2305196964b58` | O mesmo arquivo, publicado para telas 2× e 3× |
| `pwa/zuri-acenando-656.webp` | 656 × 599 | `739e54df92650264c1f21cc282b6a16bb37cf5d43be5e2e57e6f29a4b8b20c64` | Só redução (Lanczos, transparência pré-multiplicada), WebP q92 com alfa sem perdas, para telas 1× e celulares |

## Formato e limitações

- O arquivo chegou como **WebP com perdas e com canal alfa**, não como PNG.
- O interior da figura tem opacidade de cerca de 99% (alfa 253), efeito da compressão do arquivo recebido. A diferença não é visível e o arquivo **não foi alterado**.
- Nada foi redesenhado, recolorido, recortado nem ampliado.

## Uso

- `authHTML` → `sbAuthIntroHTML`, com `srcset` 656w/1313w, nas telas de login e "Suas contas".
- As telas auxiliares não usam a Zuri grande.
