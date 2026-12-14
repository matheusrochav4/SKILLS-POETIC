# 00 · Estudo da fonte e folhas de estudo no pen.dev

Etapa feita uma vez por fonte, antes das pautas. Modelo: `estudos\livros\cientista_do_marketing\` e
as folhas "Livro 00" a "Livro 06" do `Post YT V4.pen` (Página 1, coluna x 5600).
Framework para o time: `FRAMEWORK - Do livro ao carrossel em diagrama (POETIC).md`, na pasta `estudos` do config (no computador do dono da skill).

## 1. Dissecar a fonte (`scripts/estudar_fonte.py`)
Python 3 com pymupdf (o `configurar.py --instalar` instala). Se o terminal quebrar acento: `py -3 -X utf8`.

```
py -3 SC/estudar_fonte.py extrair "<livro.pdf>" "<estudos>/<fonte>"      (<estudos> = pasta estudos do config)
```
Gera:
- `dados/texto_paginas.json`: texto por página;
- `figuras/pNNN_k.<ext>`: imagens com lado ≥ 200 px; as que aparecem em mais de 3 páginas (logo,
  vinheta) ficam fora;
- `paginas/pNNN.png`: a página de cada figura;
- `INDICE_rascunho.md`: tabela de figuras com capítulo (do sumário do PDF) e páginas candidatas a
  fórmula/tabela em texto.

Fórmula e tabela que são texto no PDF:
```
py -3 SC/estudar_fonte.py recortar "<livro.pdf>" 127 "CAC = (custo" --ate "total de novos clientes" "<fonte>/figuras/p127_formula_cac.png"
```

Depois, à mão (olhando `paginas/`):
1. preencher o conceito de cada figura e mover capa, foto e QR para "Outras imagens";
2. listar conceitos só em texto, com página;
3. anotar armadilhas (conta que não fecha, typo, termo trocado);
4. renomear para `INDICE.md`.

**Nunca** pôr o PDF nem o `texto_paginas.json` em pacote compartilhado.

## 2. Folhas de estudo (`builder/estudo_folhas.js`)
Um spec JSON por folha em `<pasta do .pen>/poetic_diagrama/estudo/<fonte>/<NN>.json`. Modelos:
`templates/estudo_exemplo_capa.json`, `_figuras.json`, `_pautas.json`. O `sync_builder.py` copia o
construtor e os modelos para o lado do .pen.

| tipo | campos |
|---|---|
| todos | `tipo`, `codigo` ("00"), `titulo`, `acento` (itálico Playfair), `sub`, `selo` (padrão "LIVRO") |
| capa | `capa_img`, `ficha` [{`rot`, `txt`, `cor` preto/vermelho/cinza, `mono`}] |
| figuras | `por_linha` (padrão 4), `figuras` [{`nome`, `img`, `h`, `local`, `conceito`, `mostra`, `fonte`, `aproveitar`}]; `rot_fonte` troca o rótulo "NO LIVRO" |
| pautas | `por_linha` (padrão 2), `pautas` [{`img`, `local`, `capa`, `arco` [linhas], `material`}] |

`img` é caminho RELATIVO ao .pen: `../estudos/livros/<fonte>/figuras/p020_1.jpeg`.

No pen.dev (um execute por folha, encadeando a âncora):
```js
eval(ReadAsset("poetic_diagrama/estudo_folhas.js"));
var r=FOLHA("<id da folha anterior ou E5Bt3>",ReadAsset("poetic_diagrama/estudo/<fonte>/01.json"));Print(r);
```
Depois, num execute separado, `TakeScreenshot([id])` para conferir. Os avisos "clipped" que saem na
mesma chamada da montagem são falsos (o layout calcula depois).

Como escrever cada cartão de figura:
- **conceito**: 3 a 6 palavras;
- **O QUE MOSTRA**: o desenho, sem interpretar;
- **NA FONTE**: o que o autor diz com ele;
- **COMO APROVEITAR**: a ideia de carrossel em uma frase (vai em vermelho).

Organização das folhas: 00 capa e mapa; 01 a 0N uma por tema (no Cientista, os pilares do livro);
a última com as pautas escolhidas.
