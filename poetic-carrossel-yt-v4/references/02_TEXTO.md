# 02 · Como adaptar o texto do card da V4

Princípio: **o texto é o da V4.** A adaptação só troca a forma (card de arte → texto corrido de tweet)
e corrige o que está errado. Cada mudança entra no README, na seção "Mudanças", card por card.

## Estrutura
| card | `h` | `t` |
|---|---|---|
| 1 (capa) | título do card 1 da V4 | subtítulo tirado da LEGENDA do post (a pergunta ou a promessa), terminando em " >" |
| miolo | (vazio) | texto do card + a chamada da faixa vermelha como última linha, com " >" |
| último (CTA) | (vazio) | frase de apoio do CTA da V4 (se houver) + parágrafo + linha de ação em negrito: "**Clique no link da descrição para receber o Muse.**" ou "**Clique no link da descrição e blinde suas vendas.**". O campo `cta_destaque` guarda o trecho que vai na caixa vermelha |

Todo card com foto termina em " >", menos o CTA (o `checar_skill` confere isso no exemplo).

### CTA (08/12/2026, Muse e China)
- Todo texto que estava na arte do CTA vai pro card. A arte fica sem nenhuma letra (limpa no Flow).
- Post do YouTube: "link da bio" vira "link da descrição"; "comente X" vira o link da descrição.
- A chamada grande da arte ("BLINDE SUAS VENDAS") vira o trecho em destaque da linha de ação, em
  minúscula ("blinde suas vendas.").
- A linha de ação cabe numa linha só (920 px a 36 px; reduzir a 34 se precisar). Caixa vermelha só no
  trecho da ação ou da oferta, nunca na frase toda (P36).

## Transformações que já aprovamos
- **Boxes, cartões, colunas** viram lista com "• " (uma linha por item, sem linha em branco entre eles).
- **Passos ou movimentos** viram parágrafos numerados "1.", "2.", "3.". Se o original repete o número
  (Muse: "03" duas vezes), corrigir a sequência.
- **Nota manuscrita ou etiqueta da arte** entra no texto entre vírgulas. Ex.: "a State Grid, maior
  estatal de energia elétrica do mundo, em linhas de transmissão".
- **Texto que estava dentro da imagem** (giz, letreiro) volta a ser frase. Ex.: o "DESENHA" da foto
  virou "O mercado vencedor é o que você desenha."
- **Reticências que cortam a ideia** ("...") são completadas com o que o próprio card mostra. Ex.:
  "Construa antes de competir: infraestrutura de marca, conteúdo e canal".
- **Frase repetida entre cards** (fecho de um card = abertura do próximo) fica só num lugar.

## Correções de língua (sempre)
- Crase: "chega à Europa e à África".
- Sem espaço antes de "?": "Sudeste?".
- Maiúscula em nome próprio: "Ocidente".
- Acento indevido: "radiotelescópio".
- Vírgula que explica vira dois-pontos: "tudo: a geografia".
- "Anota Aí" vira "Anota aí:". Aspas curvas “ ”.
- **Sem travessão** (U+2014 ou U+2013): trocar por dois-pontos, vírgula ou ponto. O `gerar_build.py` recusa
  texto com travessão.

## O que NÃO fazer
- Não reescrever pra "melhorar" a copy da V4 nem trocar número ou fato.
- Não usar frase da legenda que o conteúdo desmente. Ex.: a legenda dizia "três obras, três empresas,
  três estados", mas as obras estão em só dois estados (CE e BA); a frase ficou de fora e o motivo foi
  pro README.
- Não pôr "\n" no fim de parágrafo nem espaço duplo. Parágrafo = "\n\n"; item de lista = "\n".

## Viúva
O build cola as 2 últimas palavras de cada parágrafo com NBSP (3 quando termina em " >", pra ">" nunca
ficar sozinho). Mesmo assim, olhar o screenshot: palavra sozinha na última linha = refazer.

## Atemporal (08/12/2026, CazéTV)
O carrossel vai pro post do YouTube e fica no ar por anos: o texto não pode envelhecer.
- `py -3 -I scripts/checar_datado.py CFG` aponta, card a card, o que envelhece.
- **"Acabou de", "virou", "hoje", futuro** ("irá transmitir") de algo que já aconteceu: contar como
  história, no passado e com o ano. Ex.: "acabou de confirmar que irá transmitir todos os jogos da Copa
  2026" → "Na Copa do Mundo de 2026, a CazéTV teve os direitos de todos os 104 jogos".
- **Número que muda todo mês** (seguidores, inscritos, % da audiência): ordem de grandeza ou comparação.
  Ex.: "já ultrapassou 38 milhões de seguidores" → "soma dezenas de milhões de seguidores"; "62% da
  audiência tem menos de 34 anos" → "a maior parte da audiência tem menos de 34 anos".
- **Recorde ou fato com data**: fica, com o ano explícito ("Jogos Olímpicos de Paris 2024").
- **Print com números** (perfis, painéis) envelhece junto: trocar por foto sem números na tela.
- Fato novo usado no lugar (ex.: "a Globo ficou com cerca de metade") só com fonte; o que as fontes não
  fecham não se afirma.
- É mudança no texto da V4: propor a tabela "hoje x atemporal" e aplicar só com o ok do dono da skill.
