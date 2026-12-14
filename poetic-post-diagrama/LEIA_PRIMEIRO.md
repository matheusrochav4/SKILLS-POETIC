# LEIA PRIMEIRO · POETIC - POST DIAGRAMA

> Para o Claude: este arquivo dá o contexto inteiro antes de abrir o `SKILL.md`. Leia tudo, olhe os
> `exemplos/` e só então siga o `SKILL.md` passo a passo.

## 1. O que esta skill entrega
Um **post de carrossel "conceito em diagrama"** pro perfil da V4 Company (post do YouTube ou do Instagram):
- 8 a 10 cards **1080×1080**: capa com um diagrama, ideia, desdobramento, exemplo, curiosidade/virada,
  aplicação, síntese e o CTA de um **material rico** do site da V4. O CTA sai em duas versões: texto e V2 visual;
- a **descrição completa** do post (1.500 a 2.200 caracteres, na ordem dos cards);
- a **checagem**: cada número do card com a página da fonte e a conta refeita.

A fonte é um livro, um material, uma aula ou uma base de conhecimento. O primeiro caso foi o livro
"O Cientista do Marketing Digital" (Dener Lippert): 10 posts, de C01 a C10.

## 2. Olhe os exemplos antes de começar
`exemplos/` traz dois posts reais aprovados:
- `C01 - Seu CAC é maior do que parece/`: formato de duas colunas (jeito comum x jeito certo), a conta do CAC.
- `C05 - Nem todo cliente vale o mesmo/`: a matriz RFV repetida em vários cards e o card escuro de curiosidade.

Cada pasta tem `cards/` (os PNG finais), `descricao do post.txt`, `checagem dos cards.txt` e o board inteiro
num JPG (cards, checagem e descrição lado a lado). **O padrão visual é o destes cards:**
- fundo #F2F2F2 e card escuro #280000;
- 1 ideia em vermelho #E50914 por card;
- título de 54 px, nada abaixo de 24 px, margens de 80;
- números em Fjalla One;
- contador "N de 10 →" no topo.

## 3. Como funciona (o modelo mental)
```
fonte (PDF) ──estudar_fonte.py──► estudo (texto por página, figuras, índice)
                                         │ pauta + arco de aprendizado
                                         ▼
                 spec JSON por post (novo_post.py → preencher → validar_post.py)
                                         │
                                         ▼
     builder/builder_1080.js (construtor, API do pen.dev: Insert/Update/Get)
                                         │  scripts/montar.py post <spec>
              ┌──────────────────────────┼──────────────────────────┐
           pen.dev                     Figma                     Artlab
     (execute + eval)       (plugin local POETIC montar)   (render pelo MCP do Artlab)
                                         │
                      revisão de designer → ok → exportar → organizar_aprovacao.py
```
- **O spec JSON é a fonte única do post.** Corrige-se o spec e remonta-se o board. Nunca remendar à mão no board.
- **Os tipos de card** (`references/03_FORMATOS.md`): capa, frase, diagrama (desenho livre em código),
  colunas, bloco, lista, fase, barras, cta, cta_v2. Cada post usa um miolo diferente do post vizinho.
- **Materiais do CTA** ficam em `builder/materiais.json` e as capas em `assets/materiais/`. Material novo: copiar
  os textos da página do site (v4company.com/recursos/materiais-ricos) e salvar a capa em 1200×630.

## 4. Onde a arte é montada (escolha da pessoa)
A pessoa escolhe **pen.dev, Figma ou Artlab** na primeira vez (`configurar.py --pasta destino=...`). O mesmo spec
monta igual nos três. Detalhes em `destinos/DESTINOS.md`.
- **pen.dev:** dois `execute`: POST, e depois FINALIZE + AUDIT num execute separado.
- **Figma:** qualquer plano. O `montar.py post` grava o plugin, e a pessoa roda "POETIC montar" no Figma desktop.
  Antes, ela importa o `figma_plugin/manifest.json` uma vez.
- **Artlab:** app interno da V4. Monta sozinho, com o brand book ligado, e já devolve a auditoria.

## 5. Primeira execução neste computador
1. `py -3 -I scripts/configurar.py --verificar`.
2. Faltou algo: `--instalar`, que cria a pasta de trabalho com o .pen vazio, o construtor e as capas.
3. Perguntar à pessoa onde montar (pen.dev, Figma ou Artlab) e gravar o destino.
4. Perguntar se ela já tem um `.pen` ou pastas de estudo/aprovação. Se tiver: `--pasta pen_arquivo=... estudos=... aprovacao=...`.

## 6. Regras que não se quebram
1. A fonte não aparece no card (nada de "segundo o livro"). Ela fica só na checagem.
2. Todo número tem fonte e conta refeita. Se a fonte erra a conta, o card usa a certa e a checagem registra.
3. Montar já em 1080×1080. Nunca converter imagem exportada.
4. Revisar como designer sênior antes de mostrar: rótulo junto do conteúdo, metades equilibradas, nada
   colado na borda nem miúdo.
5. Exportar só com o ok da pessoa.
6. Texto publicado sem travessão, sem palavra sozinha na última linha, em pt-br.
7. O AUDIT tem que voltar vazio (`[]`).
8. Ajuste pedido pela pessoa vira lição: `scripts/registrar_licao.py`.

## 7. Mapa dos arquivos
| arquivo | pra quê |
|---|---|
| `SKILL.md` | o pipeline passo a passo (seguir à risca) |
| `references/00_ESTUDO.md` | dissecar a fonte e montar as folhas de estudo |
| `references/01_SISTEMA.md` | grid, tipografia, cores |
| `references/02_ROTEIRO.md` | da fonte à pauta, arco, checagem, descrição |
| `references/03_FORMATOS.md` | o spec JSON e cada tipo de card |
| `references/04_PEN.md` · `05_EXPORT.md` · `06_ARTLAB.md` | pen.dev, export, Artlab |
| `references/08_LICOES.md` · `09_DOD.md` · `10_CASOS.md` | lições, definição de pronto, casos |
| `scripts/montar.py` | monta e exporta no destino do config |
| `scripts/novo_post.py` · `validar_post.py` · `organizar_aprovacao.py` | spec novo, validação, pasta de aprovação |
| `destinos/` | pen.dev, Figma, Artlab (`DESTINOS.md`) |
| `INSTALAR.md` | instalar em outro computador |
| `exemplos/` | posts reais aprovados (C01, C05) |

## 8. Antes de dizer "pronto"
- `references/09_DOD.md` item por item.
- Abrir o PNG exportado de cada card, não só o print do board.
- Se o config tiver `erros_md`: ler e pôr no relatório a linha `Conferência de erros: ...`.
