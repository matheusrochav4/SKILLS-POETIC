# 01 · Sistema visual (card 1080 × 1080)

Medidas e cores que o `builder_1080.js` já aplica. Mudar aqui = mudar no builder (e vice-versa).

## Grid
| item | valor |
|---|---|
| card | 1080 × 1080, cantos retos, `clip` |
| margens | 80 px dos lados (área útil 920), 56 em cima, 72 embaixo |
| contador | "N de T" 32 px cinza + seta → 38 px, canto superior direito, altura 52; último card e versão V2 só "T de T", sem seta (M28) |
| título | 54 px, centralizado, 28 px abaixo do contador; linhas montadas (cada linha um array de segmentos) |
| corpo | ocupa o que sobra, conteúdo centralizado na vertical e na horizontal, 48 px abaixo do título |
| rodapé | 1ª linha 34 px, demais 30 px cinza, colado embaixo |

## Tipografia
- IBM Plex Sans: textos.
- Fjalla One: números de impacto, ícones-palavra (LTV, CAC, FAZER) e números de lista.
- Tamanhos: frase de card de texto 68 px; corpo de bloco 48 px; dado 36 a 38 px; descrição de lista
  32 px; legenda e rótulo de dado 26 a 28 px; rótulo (eyebrow) 26 px em caixa alta com espaçamento 3,4.
- Piso: 24 px (só etiquetas do cartão do material e legenda de série chegam perto).
- Viúva: a frase é montada linha a linha; o texto corrido (dados, descrições) leva NBSP nas 2 últimas
  palavras (`GL`) (M26).

## Cores (brand book 2026, M19, M22, M34)
| uso | claro | escuro |
|---|---|---|
| fundo | #F2F2F2 | #280000 |
| texto | #050505 | #FFFFFF |
| auxiliar | #606060 | #9C9C9C |
| linhas e divisórias | #05050559 / #0505051F | #FFFFFF66 / #FFFFFF33 |
| vermelho | #E50914 | #E50914 |
| apagado (diagrama, chip inativo) | #D4D4D4 / #9C9C9C | #FFFFFF33 / #FFFFFF66 |

- #FF481F só em gradiente, nunca sólido.
- Etiqueta (destaque) = caixa #E50914 inteira com letra branca bold. Nunca marca-texto pela metade
  (M20).

## Regras de composição
1. **Vermelho é sinal:** 1 ideia vermelha por card (o dado ou a resposta a guardar). Etiqueta
   vermelha só na capa, na síntese e no CTA; no miolo a palavra-chave do título vai em bold (M22).
2. **Escuro nunca sozinho:** em par ou com transição (bloco "metade", meio claro meio escuro); 2 a 3
   por post (M25).
3. **Rótulo (eyebrow) centralizado acima do conteúdo e agrupado com ele**; em bloco de duas seções,
   cada grupo centralizado na sua metade (P31).
4. **Duas colunas = grade em linhas:** cabeçalho, visual, cada par de dados e o número na mesma altura
   dos dois lados, com o mesmo número de linhas e rótulos em par (M27).
5. **Encher a área não é espalhar:** lista e colunas são blocos compactos centralizados; nada de
   space_between (M30).
6. **Centralizar pelo desenho, não pela caixa:** o diagrama é desenhado centrado no frame "Desenho"
   (M31).
7. **Capa abre com afirmação, nunca pergunta** (M33).
8. **Duas versões do CTA:** texto (nome do material em etiqueta) e V2 visual (cartão do material como no
   site, capa 1200×630 inteira) (M18).
