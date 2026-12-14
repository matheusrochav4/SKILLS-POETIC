# 03 · O spec JSON e os tipos de card

Um arquivo por post: `cascata/poetic_diagrama/<serie>/<COD>.json`. Exemplo com todos os tipos:
`templates/post_exemplo.json` (é vitrine de formatos e por isso reprova no validador).

```json
{"codigo":"C01","titulo":"Seu CAC é maior do que parece","sub":"formato do miolo: duas colunas",
 "cards":[ ... ],"checagem":["OK · ..."],"nota_descricao":"...","descricao":"..."}
```

## Campos comuns de card
| campo | uso |
|---|---|
| `tipo` | capa, frase, diagrama, colunas, bloco, lista, fase, barras, cta, cta_v2 |
| `rotulo` | nome da lâmina no board e no arquivo exportado ("capa", "ideia", "síntese", "material rico") |
| `title` | linhas do título (opcional); cada linha é um array de segmentos |
| `dark` | true = card escuro #280000 |
| `rodape` | linhas no pé do card (1ª em 34 px, demais 30 px cinza) |
| `alt` | true = versão alternativa do card anterior (o CTA V2); não conta no "N de T" |

**Segmento** (dentro de uma linha):
- `"texto"`: normal;
- `{"t":"x"}`: bold;
- `{"t":"x","red":true}`: vermelho;
- `{"t":"x","tag":true}`: etiqueta vermelha;
- `{"t":"x","aux":true}`: cinza;
- `{"t":"x","fj":true}`: Fjalla.

Cada linha é uma linha na tela. Quem quebra é você, não o pen.dev.

## Tipos
- **frase**: `linhas` (68 px; `fs` muda) + `sub` (cinza 40 px). Para ideia, curiosidade, virada e
  síntese.
- **capa / diagrama**: frame "Desenho" de `w` × `h` (padrão 920 × 560) no corpo. `desenho` é código JS
  que recebe `D` (id do frame), `H` (helpers) e `C` (cores):
  - `H.rect(D,x,y,w,h,cor)`;
  - `H.dot(D,cx,cy,r,cor)`;
  - `H.path(D,"M..",[0,0,w,h],{stroke,strokeWidth})` (path com viewBox igual ao frame);
  - `H.lbl(D,texto,x,y,{al:"left|center|right",fs,b,c,w})`: rótulo ancorado em x. Fonte mínima 26 em
    eixo e legenda, 30 em rótulo principal.

  O desenho tem que ficar centrado no frame (M31) e nada pode encostar nas bordas.
- **colunas**: `L` e `R` com
  - `h` (cabeçalho) e `sub`;
  - `bar` [[rótulo, altura px, "dk|r|md|off|claro"]]: alturas proporcionais aos valores, em pilha;
  - `ic` (palavra grande Fjalla), `ir` (vermelha), `is` (tamanho);
  - `rows` [[rótulo, valor, vermelho?]]: os dois lados com o mesmo número de linhas (M27);
  - `big` / `bigsub` / `br` (número grande e rótulo).

  Depois de montar, rodar `FINALIZE` (ajusta a divisória).
- **bloco**: `modo` "linha" (divisória) ou "metade" (metade de baixo escura, sangrando). `secoes`
  (2), cada uma com:
  - `rot` (eyebrow);
  - `chips` (fluxo: string ou {t, off, red});
  - `big` (número);
  - `linhas` (48 px);
  - `sub` (cinza).
- **lista**: `itens` [{n, t, d, red}]. O número em Fjalla vem com `nw` 80 (dígito) ou 250 (palavra
  como "20 dias"). Até 6 itens; `fim` = linha depois da lista.
- **fase**: `total`, `ativa`, `rot` (eyebrow), `texto`, `sub`. Barra de progresso + número gigante.
- **barras**: `series` (legenda, até 3) e `grupos` [{t, v:[%,%,%], red}]. O último valor do grupo com
  `red` fica vermelho.
- **cta**: `pergunta` (linhas) + `material` (slug do `materiais.json`). Monta "Material gratuito:" e a
  etiqueta com o nome.
- **cta_v2**: igual, com o cartão do material (capa 600 × 315, tag, tipo, título, descrição oficial,
  tempo). Sempre com `alt: true`.

## Material novo
Somar em `builder/materiais.json`:
- `titulo`, `tag`, `tipo`, `tempo` e `desc` copiados da página do material no site;
- `img` com a og:image salva em `cascata/images/materiais/<slug>.png`, 1200×630.

Depois rodar `sync_builder.py`.
