# Zuri acenando do login (Etapa 09.6, PR B)

## Versão definitiva em uso: pata levantada à esquerda (rodada final, 23/12/2026)

Aprovada pela direção visual e pelo proprietário. **É a referência oficial da mascote no login.**

Características preservadas sem alteração (sem espelhar, redesenhar ou recolorir):
- pata levantada no lado esquerdo da imagem, do ponto de vista de quem olha a tela;
- almofadinhas em roxo profundo e patas em roxo mais escuro;
- casaco lilás claro sem estrela e cordões brancos;
- expressão alegre e traços de movimento em roxo escuro.

| Arquivo | Dimensões | SHA-256 | Observação |
|---|---|---|---|
| `docs/design/zuri/zuri-acenando-esquerda-matriz.png` | 1312 × 1199 | `a8fd7cf2d476f88fc8d9f8c66f541b31c842c7f6b4ca600a2b03d1ba09f8fc4b` | PNG recebido, bytes intactos (matriz) |
| `pwa/zuri-acenando-esquerda-1312.webp` | 1312 × 1199 | `436c28b3c0b93519e7158e0de034c7b062efabf2e647bd4bd16ee18bd2acc6e2` | WebP q90, alfa sem perdas (telas 2× e 3× no desktop) |
| `pwa/zuri-acenando-esquerda-984.webp` | 984 × 899 | `bfab330c132d14306fa789c3e5b3b2eb8a765dd0fd725c594ff52bf2dd0b7911` | Redução (celulares 3×) |
| `pwa/zuri-acenando-esquerda-656.webp` | 656 × 600 | `0c65e1aed85221f16ccbabbafb31c525b1b8e7f0bab238fbd6f05301e44388d7` | Redução (telas 1×, tablet e celular 2×) |

**Conferências feitas:**
- Sobre o fundo lilás, a diferença média em relação ao PNG fica abaixo de 1 nível de cor (0,64 / 0,75 / 0,95).
- As almofadinhas e as bordas estão intactas.
- O arquivo tem pixels quase transparentes nas bordas (alfa abaixo de 60), que não aparecem sobre o lilás.
- **Limites visíveis:** margem transparente de 3 px em cima, 0 px embaixo, 67 px à esquerda e 89 px à direita. Como a base visível fica na borda inferior, a imagem pode encostar direto na divisão com o rodapé (desktop) ou passar por trás do card (tablet e celular).

**Uso:** `sbAuthIntroHTML`, com `srcset` 656w / 984w / 1312w.

---

## Versão anterior (substituída, preservada)

Os arquivos `pwa/zuri-acenando-1313.webp`, `pwa/zuri-acenando-656.webp` e `docs/design/zuri/zuri-acenando-login-matriz-recebida.webp` continuam no repositório e na lista de publicação, sem uso na tela. Não foram excluídos.

Registro original:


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
