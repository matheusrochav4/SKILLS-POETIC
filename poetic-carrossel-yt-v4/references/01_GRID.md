# 01 · Grid do card "tweet com foto" (v2.0: 1080 × 1080; margem 80 desde a v2.3)

Board já montado com a margem antiga: `gerar_build.py CFG --margens <linha>`, depois `--ajustar` (2x), `--medir`, `recortar.py --alturas ... --de auto` e `--trocar`.

Desde 07/12/2026 (P32) os cards são quadrados. O grid antigo (1080 × 1440, medido no Alfredo) está no fim, como histórico.

## Medidas (px no 1080 × 1080)
| elemento | valor |
|---|---|
| card | 1080 × 1080, fundo #000000, **margem 80 nos 4 lados** (área útil 920; `comum.MARGEM`). Desde 07/12/2026 a pedido do dono da skill ("melhorar as margens"); antes 64/62/72/62 |
| cabeçalho (YouTube, M41) | avatar redondo 124 sem anel (foto do canal, `images/perfis/yt_<canal>.jpg`); nome Roboto 700 36 branco; selo #F1F1F1 de 30 com "✓" Inter 700 19 #0F0F0F (gap 12); @ Roboto 500 26 #F1F1F1 (6 abaixo do nome); gap 16 até o avatar. `gerar_build.py --cabecalho yt` (padrão) |
| cabeçalho antigo (Instagram) | anel de story 124, fresta 114, foto 106, nome/@ Inter 28, selo azul: está nos boards de 07/12 (China e os 10 posts); `--cabecalho ig` |
| respiro até o texto | 40 (24 quando compacta) |
| título (capa) | Inter 700 **70**, entrelinha 1,2 (Muse aprovado; os boards antigos têm 44) |
| corpo | Inter 34, **mínimo 32** (`--fmin`), entrelinha 1,3, #F2F2F2; cada parágrafo é um texto, com **24** de respiro entre eles |
| respiro até a foto | 30 (20 quando compacta) |
| foto | **sempre `width` e `height` fill_container** (920 de largura, termina em y = 1000), cantos 20, **altura de ~380 ou mais**. Não coube: dividir o card (até 10) ou trocar a imagem. Nunca tamanho fixo (L026) |
| card só de texto | sem foto, centralizado, 44 px (36 px se o texto passar de 200 letras) |
| CTA (card tweet) | cabeçalho + frase de apoio (Inter 34) + "CTA linha" horizontal numa linha só: "CTA texto" Inter 700 36 branco, gap 12, e "Destaque" #E50915 cantos 12 padding 4/14/7/14 com o trecho da ação; foto fill_container (fica maior, ~560 a 670). Ver `00_DESIGN.md` §7 |
| card cheio (formato antigo) | arte inteira sem cabeçalho: não usar mais (o CTA agora é card tweet) |

## Histórico: 1080 × 1440

Origem: carrossel do Alfredo Soares https://www.instagram.com/p/DgnIIJcm1Yo/ (1080 × 1350), medido em
`carrosseis/alfredosoares_DgnIIJcm1Yo/LAYOUT.md`. Na V4 aplicamos em **1080 × 1440** (Muse e China
Nordeste), com as mesmas margens.

## Medidas (px no 1080 × 1440)
| elemento | valor |
|---|---|
| fundo | #000000 |
| padding do card | 109 em cima, 62 dos lados, 150 embaixo (área útil 956 de largura) |
| avatar | 152 de diâmetro: anel em gradiente de story (#FEDA75, #FA7E1E, #D62976, #962FBF, #4F5BD5, 45°), fresta preta de 140, foto de 130 |
| nome | "V4 Company", Inter 700 30, branco; selo azul #1D9BF0 de 30 com "✓" logo depois (gap 8) |
| @ | "@v4company", Inter 30, #838588; 6 px abaixo do nome; bloco nome/@ a 19 px do avatar |
| respiro até o texto | 68 |
| título (só capa e CTA) | Inter 700 48, entrelinha 1,2, branco; 30 px até o corpo |
| corpo | Inter 36, entrelinha 1,3, #F2F2F2; parágrafo = linha em branco |
| respiro até a foto | 40 |
| foto | largura 956, `height: fill_container` (absorve a variação do texto), cantos 22, fill image cover |
| último card (CTA) | sem foto, conteúdo centralizado na altura |

## A regra que segura tudo
O topo do texto é fixo e a base da foto é fixa (150 px da borda). Quem varia é a altura da foto. Por
isso a foto de cada card tem altura diferente e o recorte só pode ser feito DEPOIS do build (o build
imprime as alturas).

## Faixa de altura da foto
- No Alfredo: de 324 a 538 (em 1350).
- No China Nordeste: de 357 a 739 (em 1440).
- **Abaixo de ~340 o card fica só texto.** Avisar o dono da skill e propor onde enxugar. Não cortar texto da
  V4 por conta própria.

## Board no pen.dev
- Frame cinza #E6E6E6 com padding 80 e gap 48.
- Dentro, o título do board (Inter 700 40) e uma linha "Cards" com gap 60, onde os cards se chamam
  "Card 1" a "Card N".
- Cada card tem os nós Perfil, Respiro topo, Texto (Titulo, Corpo), Respiro foto e Foto.
- Os nomes importam: o `--trocar` acha a Foto pelo nome do card pai.
