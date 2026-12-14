# Destinos das artes: pen.dev, Figma ou Artlab

As skills POETIC montam os cards com um construtor escrito na API do `execute` do pen.dev
(`Insert`, `Update`, `Get`, `Delete`, `FindEmptySpace`, `ReadAsset`, `WriteAsset`, `Print`). A pasta
`destinos/` faz o **mesmo JS** rodar em três lugares. Quem usa a skill escolhe onde, uma vez por
computador:

```
py -3 -I scripts/configurar.py --pasta destino=pen        (padrão)
py -3 -I scripts/configurar.py --pasta destino=figma
py -3 -I scripts/configurar.py --pasta destino=artlab artlab_doc="<início do nome do documento no Artlab>"
py -3 -I destinos/destino.py verificar
```

Na primeira execução, se o config não tiver `destino`, a skill pergunta: "Onde você quer montar as
artes: pen.dev, Figma ou Artlab?".

## Como cada destino funciona

| | pen.dev | Figma | Artlab |
|---|---|---|---|
| Precisa | app Pen + MCP `pencil` | Figma desktop, **qualquer plano** | app Artlab aberto + ponte do MCP (`%LOCALAPPDATA%\ArtlabBridge`) |
| Como roda | `execute` com `eval(ReadAsset(...))` | plugin local **POETIC montar** (`figma_plugin/`), que a pessoa roda | `destinos/montar.mjs` renderiza direto (sem clique) |
| Layout | do pen.dev | do Figma (auto-layout real) | do Artlab (o JS roda num pen.dev simulado; os passos seguintes usam as medidas reais lidas do Artlab) |
| Imagens | `./images/...` ao lado do .pen | embutidas no plugin | `set_image_fill` |
| Passos seguintes (medir, ajustar, trocar...) | outro `execute` | outra execução do plugin, com os ids do resultado | `destino.py rodar` com o mesmo `--estado`; ids do estado (`s1`, `s4`...) |
| Exportar PNG | `Export` | o plugin seleciona e renomeia; a pessoa exporta a seleção em PNG 1x | `destino.py exportar` grava `<id>.png` |

Todo passo passa pelo mesmo comando:

```
py -3 -I destinos/destino.py rodar <arquivo.js> --estado <nome do board> [--asset nome=arquivo]
py -3 -I destinos/destino.py exportar --ids <id1,id2...> --pasta <dir> --estado <nome do board> [--pdf-de-pngs]
```

### Figma: o plugin local
- 1ª vez no computador: Figma desktop → Plugins → Development → **Import plugin from manifest** →
  `<trabalho>\figma_plugin\manifest.json`.
- A cada montagem: o `destino.py rodar` regrava o `code.js`. No Figma: abrir o arquivo → Plugins →
  Development → **POETIC montar**. A janela mostra o resultado (ids, medidas, avisos): botão
  "copiar" e colar no Claude.
- Fontes: o plugin usa as fontes instaladas no Figma. Se faltar uma, ele usa Inter e avisa
  ("fonte ausente no Figma").
- Via MCP (`use_figma`): `destino.py rodar ... --mcp` grava também `<js>.figma.js` pra colar no
  `use_figma`. **Só pra assento pago** (Professional ou acima, Dev/Full). No Starter, o MCP do Figma
  libera poucas chamadas por mês e trava no meio (visto em 14/12/2026).

### Artlab
- O documento tem que estar aberto (`artlab_doc` = começo do nome). O board novo entra abaixo do que
  já existe na página.
- O estado de cada board fica em `<pasta do .pen>\_artlab\<nome>.json`. Apagar o arquivo = o próximo
  `rodar` cria um board novo.
- Passo só de leitura (medir) não renderiza de novo. Passo que muda algo renderiza o board no mesmo lugar
  (`replace_id`).
- `--marca` liga as conversões do brand book da V4 no Artlab (cinza fora da paleta, Mono → Sans, sem
  gradiente). A Post Diagrama usa; Frase e Carrossel não.

## Arquivos
- `destino.py`: o despachante (lê o config da skill pelo `scripts/configurar.py`).
- `montar.mjs`: figma-plugin, figma (use_figma), artlab, artlab-exportar, subir-figma, arvore.
- `pen_figma.js`: a camada pen.dev → Plugin API do Figma.
- `pen_sim.mjs`: o pen.dev simulado (Node), com layout estimado.
- `pen2jsx.mjs`: árvore do pen.dev → JSX do Artlab.
- `mcp_artlab.mjs`: cliente do MCP do Artlab pela ponte.
- `teste_figma_mock.mjs`: roda o plugin gerado num Figma falso que imita as regras da Plugin API (pega
  erro de código sem abrir o Figma; não confere o visual).

A cópia mestra fica em `_SKILL YT\_POETIC_DESTINOS` (computador do dono da skill). Mudou: editar lá e rodar
`py -3 _POETIC_DESTINOS\sincronizar.py`, que copia pras três skills. O `checar_skill.py` de cada skill
acusa cópia diferente da mestra.

## Limites conhecidos
- O que só existe no pen.dev não roda nos outros: `Export` (use `destino.py exportar`) e `TakeScreenshot` (ignorado).
- Artlab: imagem dentro de frame com filhos vira retângulo sem os filhos (os construtores POETIC não usam).
- Figma: `rotation` de nó usa o sentido do pen.dev (horário); gradiente segue o ângulo do pen.dev.
- Medida estimada (só no Artlab, no 1º passo): serve pra posicionar; o que depende de medida fina roda
  como passo seguinte, com as medidas reais.
