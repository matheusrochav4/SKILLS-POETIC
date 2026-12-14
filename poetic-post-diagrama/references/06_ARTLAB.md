# 06 · Montar no Artlab (em vez do pen.dev)

Dois caminhos. O app Artlab precisa estar aberto nos dois.

**A. O mesmo spec JSON do pen.dev (padrão desde 14/12/2026).** `configurar.py --pasta destino=artlab
artlab_doc="<início do nome do documento>"` e `py -3 -I SC/montar.py post <spec.json>`. Monta com o
`builder_1080.js` num pen.dev simulado, renderiza no Artlab com o brand book ligado, roda `FINALIZE` e
`AUDIT` com as medidas reais. Export: `montar.py exportar <board> --estado <COD> --pasta <_raw>`. Detalhes
em `destinos/DESTINOS.md`. O mesmo spec monta igual no pen.dev e no Figma.

**B. Construtor nativo do Artlab (specs `.mjs`)**, usado a partir do livro novo do Dener (10/12/2026).
Scripts em `SK/artlab/` (Node):
- `mcp.mjs`: conexão pela ponte (`%LOCALAPPDATA%\ArtlabBridge`).
- `builder.mjs`: gera o JSX (folhas e cards 1080×1080). Mesmo sistema do `01_SISTEMA.md`. Tipos prontos: capa, frase, diagrama, bloco (metade), lista, cta, cta_v2. Também colunas, fase, series (barras por grupo) e bloco com `chips`/`sub`.
- `montar.mjs folhas <specs/folhas.mjs> <pasta figuras> <prefixo do documento>`
- `montar.mjs post <spec.mjs> <prefixo do documento> <x> <y>`
- `apagar.mjs <prefixo do documento> <página> <id...>`, `ids.mjs <prefixo> <página> <board>` (ids dos slides + texto fora da margem), `exportar.mjs <prefixo> <página> <pasta> <escala> id=nome`.

Regras:
1. Documento próprio por fonte, em `Documents\Artlab\<nome>\` (única raiz permitida), criado com `new_document`. UMA página só (o dono da skill não viu o estudo quando ficou em página separada, 10/12/2026): folhas em y 0, posts embaixo a partir de y 3200, um abaixo do outro. Terminar com `viewport_zoom_to_fit`. Depois de salvar, copiar o .fig pra `cascata\Artlab\`.
2. Spec do post é um `.mjs` (modelo: `templates/artlab_post_exemplo.mjs`); `desenho: H => ...` devolve JSX.
3. Corrigir no spec, apagar o board e montar de novo.
4. `ids.mjs` acusa a CAIXA do texto centralizado, que pode passar da margem com a letra dentro: conferir no export.
5. Livro em vetor (sem imagem no PDF): `estudar_fonte.py extrair` não acha figura. Recortar pela moldura com `page.get_drawings()` (retângulos de 180 a 400 pt de largura) e conferir numa folha de contato.
6. Sinal de menos: usar `−` (U+2212); "+2%" em Fjalla cola, escrever "+ 2%".

## Brand book V4 (obrigatório, o dono da skill pediu em 10/12/2026)
Fonte viva: https://v4-company-brand-book-2026.vercel.app/ (reler se mudou). O construtor só usa:
- **Cores:** #E50914 (principal), #280000, #F2F2F2, #FFFFFF, #050505, #1E2124, #606060, #312D2D, #FAF9F7; #FFDD00 e #0E8420 só em CTA. Nenhum cinza inventado: o "apagado" é contorno #606060 sem preenchimento (branco sobre #F2F2F2 é contraste reprovado).
- **Fontes:** IBM Plex Sans (sistema) e Fjalla One nos números de impacto (a Morganite é a 1ª opção do brand book, mas não está instalada; a Fjalla é a alternativa oficial). Nada de Inter, nem nas folhas de estudo.
- **Contraste:** sobre #280000, texto corrido só branco ou #F2F2F2 (vermelho só em número grande); sobre vermelho, só branco; vermelho sobre #F2F2F2 só em gráfico e texto grande.
- **Tracejado:** dash = gap. **Ícones:** Material Symbols Rounded (`H.icone`). **Gradiente:** nunca em card.
- **Decisão do dono da skill que vale sobre o brand book:** 1 ideia vermelha por card (M22) e CTA sem botão verde (05/12/2026).

Conferir: `node kit_v4.mjs <doc>` (uma vez por documento, cadastra o kit) e `node marca.mjs <doc>` (brand_lint). Tem que dar 0 erro e 0 aviso em todos os quadros.

Outros scripts: `refazer.mjs <doc> <specs> COD...` (apaga e monta no mesmo lugar), `revisao.mjs <doc> <pasta> todos` (exporta cada lâmina).
Desenhos prontos em `artlab/desenhos.mjs` (veio do `specs/_lib.mjs` do Cientista 2024): barras, tabela, régua, painel, grade, curvas, matriz, loop, e os materiais com a capa de `assets/materiais`. Modelo de spec que importa a biblioteca: `templates/artlab_post_exemplo.mjs`. O Artlab desenha `<svg>` sempre quadrado: viewBox quadrado.

## Trazer pautas de uma edição antiga da mesma fonte
1. Ver os cards antigos (abrir a aba do documento com `activate_document` antes de exportar, senão dá "no canvas renderer"; voltar pra aba do dono da skill no fim).
2. Conferir cada frase e número contra a fonte nova. O que não estiver nela sai ou troca, e vira linha ATUALIZADO na checagem.
3. Manter a ordem, os títulos e os desenhos; refazer no construtor (marca certa), sem copiar o arquivo antigo.
4. Spec longo: gravar com a ferramenta de escrita (heredoc grande não roda no Windows).

## Copiar um post do pen.dev pro Artlab com layout idêntico (10/12/2026)
Se o post já existe no pen.dev, não redesenhar: copiar. Os scripts desse caso ficam em `artlab/casos/` (caminhos do
computador do dono da skill, não vão no pacote): servem de exemplo; pra outro caso, copiar e trocar as constantes do topo.
Com o caminho A, o mais simples é montar o spec JSON de novo com `destino=artlab`.
1. No pen.dev: `Get(id,{includePathGeometry:true,resolveVariables:true})` + `WriteAsset`, um JSON `{node,bounds}` por post (guardado em `specs/pen_serie_c/`). Exportar os slides em 1080 pra referência (`pen_serie_c/ref/`).
2. `node casos/base_c.mjs COD...`: renderiza a cópia sem trocar nada e exporta. `conferir_pen_cmp (Python, em artlab/casos)` (% de pixels) e `conferir_pen_desl (Python, em artlab/casos) <ajuste_serie_c.json>` (desvio por texto, grava o ajuste fino). Repetir até sobrar só 1 px de arredondamento.
3. Trocas de texto por id do nó em `specs/_troca_serie_c.mjs`; `node casos/montar_c.mjs COD...` substitui os boards.
Diferenças entre os dois renderizadores, já tratadas no `pen2jsx.mjs`: o Artlab corta espaço no fim do texto (vira espaço duro); letter-spacing desloca texto centralizado (metade) e à direita (inteiro); rótulo com traço desconta meia letter-spacing no gap; svg só quadrado; cor com alfa 00 = sem preenchimento; gradiente invertido.
Cinza fora da paleta, IBM Plex Mono, gradiente e rótulo apagado são convertidos pro brand book dentro do `pen2jsx.mjs`, sem mudar a aparência. Conferir com `node lint.mjs <prefixo do documento>`: tem que dar 0 erro e 0 aviso (as sugestões ficam).
