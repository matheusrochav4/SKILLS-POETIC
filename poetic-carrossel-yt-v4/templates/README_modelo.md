# {SLUG} (V4) no formato tweet

- Conteúdo: post da V4 https://www.instagram.com/p/{CODIGO}/ (N cards, X curtidas e Y comentários na coleta; slides em `../ref_{CODIGO}/slides`).
- Layout: carrossel do Alfredo Soares https://www.instagram.com/p/DgnIIJcm1Yo/ (medidas em `../alfredosoares_DgnIIJcm1Yo/LAYOUT.md`), o mesmo grid do Muse e do China Nordeste.
- No pen.dev: o `Post YT V4.pen` (pasta `pen_pasta` do config), frame "... V4 · formato tweet" (id ...); N cards de 1080 × 1080.
- Fonte única: `carrossel.json` (textos, fotos, recortes). Feito com a skill POETIC - Carrossel YT V4.

## Textos
Os mesmos do post da V4, card por card, em texto corrido. A chamada da faixa vermelha virou a última linha, com ">". As 2 últimas palavras de cada parágrafo estão coladas por NBSP.

Mudanças:
- **Capa**: ...

## Imagens (regra M37: primeiro as do próprio post da V4)
Recortes em `<pen_pasta>/images/{SLUG}/f<n>_<nome>.jpg`.

| card | imagem | origem |
|---|---|---|
| 1 | ... | post da V4, card 1 |

## Upscale no Flow (G28)
- Entradas: `<entradas>/flow_{SLUG}/`; saídas 2752 × 1536 em `flow_2k/`.
- Conferência: (colar a saída do conferir_upscale.py); rostos em `flow_2k/comparacao_rostos.jpg`.
- Recorte final: fator ≤ 1 em todas.
