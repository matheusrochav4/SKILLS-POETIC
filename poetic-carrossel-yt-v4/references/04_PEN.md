# 04 · pen.dev (MCP pencil) neste fluxo

Arquivo: `pen_arquivo` do config (`configurar.py --mostrar`). Uri pro execute: o `file:///` desse caminho, com os
espaços como `%20`. Vale quando o destino é pen.dev; Figma e Artlab em `destinos/DESTINOS.md`.

## Antes
- `get_app_state`: o Post YT V4.pen tem que ser o documento ativo. O execute age sempre no ativo.
- Ler o execute.md do skill do pencil se for usar função nova (`read_skill`).

## Gotchas que já pegaram
- **Não existe `Visit`.** Use `Get(id, (node, ctx) => {...})`. Ele visita o nó e todos os
  descendentes. `ctx.parentCtx.node` é o pai e `ctx.bounds` tem x, y, width e height.
- **Globais:** variável sem const/let persiste entre execute (ex.: `cnRow`), mas não confiar nisso.
  Guardar os ids no `carrossel.json` (`pen.board`, `pen.linha`).
- **Lugar livre:** `FindEmptySpace(<id âncora>, {width, height, direction:"bottom", padding:200})`. A
  âncora é o último board POETIC (`10_CASOS.md`).
- **Imagem em fill:** caminho relativo ao .pen (`./images/<slug>/f1_capa.jpg`), mode "cover" (ou
  contain, stretch). Trocou o arquivo com o mesmo nome? Somar `?v=N` na url, senão o pen.dev mostra o
  antigo.
- **cover corta o centro:** por isso o recorte vem pronto na proporção exata (recortar.py).
- **Screenshot** (`TakeScreenshot([ids])`) sai com ~300 px de largura. Dá pra ver enquadramento e viúva,
  não nitidez: nitidez se confere no arquivo (folha, rostos).
- Card novo com imagem às vezes sai preto no 1º screenshot: fotografar de novo.
- `mcp__pencil__save` no fim de cada passo que mexe no board.

- **Bounds logo depois de reestruturar um card** podem vir com y estranho (ex.: 1010) no mesmo turno,
  e o screenshot mostra o certo. Confiar no screenshot e medir de novo num execute seguinte.

## Foto em máscara (mascara.py)
- "Foto" = frame com `layout:"none"`, `clip:true`, cantos 20, fundo #1A1A1A; dentro, frame "Imagem" com a
  imagem inteira (cover) em x/y negativos. Ele reenquadra arrastando a "Imagem" (duplo clique entra na moldura).
- Se ele mexeu, a posição está no .pen (não no carrossel.json): rodar o mascara.py de novo DESFAZ o que ele
  fez. Antes de rodar de novo, perguntar.

## Export (só com ok do dono da skill)
- O export PNG pela extensão do VS Code grava 0 byte. Pelo app Pen, `Export` funciona.
- **Antes:** conferir por `Get` que toda "Foto" tem 920 de largura e termina em y = 1000 (L026), e que
  nenhuma linha passa de 920.
- **Como (testado em 07/12, Muse):** num execute, com os ids dos cards na ordem:
  - `Export(ids,"png","<pasta temporária>",{scale:1})`: 1080×1080, um `<id>.png` por card;
  - `Export(ids,"pdf","<pasta temporária>",{scale:1})`: um `export.pdf` vetorial, 1 página por card.
- **Entrega** na pasta que a pessoa pedir (no computador do dono da skill, `Desktop\Post YT V4-assets`): PNGs renomeados para
  `<Board>\<Board> - 01.png` ... (RGB, sobrescrevendo os antigos) e o PDF como `<Board>.pdf`.
- Conferir o tamanho de cada PNG, o número de páginas do PDF e abrir a folha dos cards.
- **Junto do export (13/12, Neymar):** `<Board> - descricao e comentario.txt` na mesma pasta. Descrição no padrão D12
  do arquivo de erros (1.500 a 2.200 caracteres, abertura forte em até 280, item N = card N com os números dos
  cards, sem travessão, CTA + link real + "O link também está fixado no primeiro comentário.") e o comentário
  fixado (CTA + link + uma pergunta). Link da V4: o formulário do site (`https://forms.v4company.com/?canal=institucional`)
  com `utm_source=youtube&utm_medium=post&utm_campaign=<slug>`; conferir que abre (200).
- Depois de qualquer ajuste o export antigo fica desatualizado: avisar e exportar de novo quando ele pedir.

## Versão 1080×1350 de um board pronto (09/12/2026, CazéTV)
- `Copy("<board>", pos.parentId, {x,y,name})` com `FindEmptySpace(<board>,{direction:"bottom"})` duplica o board inteiro.
- Na cópia: `Update(card,{height:1350})` em cada card; a "Foto" (fill_container) cresce sozinha os 270 px.
- Medir as fotos (`d.bounds.height`) e rodar `mascara.py CFG --linha <linha da cópia> --alturas ... --pasta v2_1350`; aplicar só x/y/w/h/url nas "Imagem" (não apagar). Conferir no print: foto 16:9 em caixa mais alta corta as laterais, então pessoa na borda pede `x` encostado (0).
- Se o MCP disser "transport not connected" com o app aberto: o log do Pen (`%APPDATA%\Pen\logs`) mostra `EADDRINUSE \\.\pipe\pencil-desktop`; fechar o Pen inteiro e abrir de novo.
