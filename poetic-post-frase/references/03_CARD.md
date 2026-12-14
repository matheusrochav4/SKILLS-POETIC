# 03 · O card e o bloco no pen.dev (medidas do bloco Q02, aprovado)

O `frase.py build` monta tudo isto do zero; esta página é pra conferir e pra ajustar à mão se precisar.

## Bloco ("Frases · <Nome> · <Evento>")
- Frame vertical, fundo `#E9E9EB`, padding 56, gap 36.
- Cabeçalho: selo vermelho `#E50914` (raio 6, padding 8/16) com o código `QNN` em IBM Plex Mono 40 branco; título
  Inter 700 64 `#141416`; linha de baixo em IBM Plex Mono 22 `#6B6B73` ("Card estilo tweet · 1080×1350 ·
  Transcrição ... · tempo da fala embaixo de cada card").
- "Cards": linha horizontal, gap 40. Cada "Card N" é vertical (gap 14): o "Slide tweet" e embaixo o
  "Tempo da fala" (`N · [hh:mm:ss]`, IBM Plex Mono 26 `#E50914`). Só o Slide tweet é exportado.
- Posição: abaixo do último bloco "Frases ·" da página (mesmo x, 236 px abaixo). Página vazia: FindEmptySpace.
- Código: o próximo número depois do maior "Descricao QNN" da página (ou `codigo` no bloco.json).

## Slide tweet (o card publicado)
- 1080×1350, fundo branco, clip, vertical, padding 96, gap 48, conteúdo centralizado na altura.
- Perfil (gap 26, centro): avatar 124×124 redondo (`images/perfis/<arroba>.png`, cover); nome Inter 700 44
  `#0F1419` + selo azul verificado 44×44 (`#1D9BF0`, check branco); @arroba Inter 38 `#536471`.
- Frase: Inter 54, entrelinha 1,28, `#0F1419`, largura útil **888 px**. Texto normal (400) e depois negrito (700),
  cada um num texto separado.

## Quebra de linha (regras do dono da skill)
- **À mão**, com `\n`, pra parecer post de rede social (2 a 5 palavras por linha, quebra no ritmo da fala).
- **Nenhuma palavra sozinha na linha** (G27). O `checar` acusa.
- Nenhuma linha passa de 888 px (o `checar` mede com a Inter de verdade, em `assets/fontes`).
- Cabe até ~14 linhas no card; passou disso, a frase está longa demais pra card.

## Avatar
- Foto de perfil da pessoa (canal do YouTube ou Instagram), quadrada. `frase.py novo --avatar <arquivo>` recorta no
  centro, reduz pra 400×400 e grava em `<pasta do .pen>/images/perfis/<arroba>.png`.
- Já vem na skill: `assets/perfis/denerlippert.png` (Dener Lippert) e `geracaodevalor.png` (Flávio Augusto,
  @geracaodevalor).
- Nome e @ exatamente como no perfil público da pessoa.
