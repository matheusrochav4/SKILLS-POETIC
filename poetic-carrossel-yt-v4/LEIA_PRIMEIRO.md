# LEIA PRIMEIRO · POETIC - Carrossel YT V4

> Para o Claude: este arquivo dá o contexto inteiro antes de abrir o `SKILL.md`. Leia tudo, olhe os
> `exemplos/` e só então siga o `SKILL.md`. A ordem das etapas é travada pelo `scripts/etapas.py`.

## 1. O que esta skill entrega
Pega um **carrossel do Instagram da V4 Company** (link do post) e refaz no formato **"tweet com foto"**, o
layout do carrossel do Alfredo Soares, pra virar post do YouTube:
- cards **1080×1080**, fundo preto, margem de 80;
- cabeçalho do canal: avatar redondo, "V4 Company", selo e @v4company;
- **os mesmos textos e negritos do post original**, em texto corrido, com " >" puxando o próximo card;
- **foto** de cantos arredondados embaixo do texto, recortada na proporção exata do espaço que sobrou;
- último card = **CTA** como card tweet: a arte do CTA da V4 limpa, sem texto, e a ação numa caixa vermelha;
- README do projeto, descrição do post e comentário fixado.

## 2. Olhe os exemplos antes de começar
`exemplos/` traz dois carrosséis reais aprovados (JPG de cada card):
- `NEYMAR/`: "Neymar x Santos", 10 cards, com `descricao e comentario.txt` (o padrão de descrição e do
  comentário fixado);
- `VIRGINIA/`: 10 cards, com o **CTA padrão atual** no último card.

**O padrão visual é o destes cards:**
- título do parágrafo em negrito;
- parágrafos separados por respiro;
- foto sem texto, sem logo e sem faixa da arte original;
- cabeça das pessoas inteira, com folga acima.

## 3. Como funciona (o modelo mental)
```
link do post ─► coleta (Chrome do Playwright, logado no IG) ─► slides + texto de cada card
     │
     ▼
carrossel.json (fonte única: textos, foto de cada card, box, cx/cy)
     │                                   foto: post da V4 primeiro → matéria → Commons → gerar
     ▼                                   tratar no Google Flow (tirar texto, estender, upscale 2K)
gerar_build.py ─► JS na API do pen.dev ─► rodar no destino (§4)
     │ ajustar (fonte 34 → 32) ─► medir (altura de cada foto) ─► recortar.py ─► prévia ─► máscara
     ▼
revisão (nitidez, auditoria das fotos, revisar_board, print de cada card) ─► ok ─► export PNG + PDF
```
- **O carrossel.json é a fonte única.** Corrige-se lá e regenera-se. Nunca remendar só no board.
- **`scripts/etapas.py`** lista as 22 etapas e diz o que falta. Copiar pro TodoWrite e só marcar uma etapa quando ele der OK.
- **Etapas de olho** (leitura dos slides, prévia, prints) são marcadas com `--manual` só depois de feitas de verdade.

## 4. Onde a arte é montada (escolha da pessoa)
**pen.dev, Figma ou Artlab**, escolhido na primeira vez (`configurar.py --pasta destino=...`). Todo JS que os
scripts geram (build, ajustar, medir, negrito, máscara, revisão) roda pelo mesmo comando:
`py -3 -I destinos/destino.py rodar <arquivo.js> --estado <slug>` (SKILL.md §1b, `destinos/DESTINOS.md`).
- **pen.dev:** imprime o `eval(ReadAsset(...))` pro execute.
- **Figma:** plugin local "POETIC montar", qualquer plano. A pessoa roda o plugin e cola aqui o resultado da janela.
- **Artlab:** monta sozinho. Os ids que os próximos passos usam são os do estado (`s1`, `s3`...).

## 5. Primeira execução neste computador
1. `py -3 -I scripts/configurar.py --verificar`.
2. Faltou algo: perguntar a pasta de trabalho e rodar `--instalar`. Ele cria as pastas, o .pen vazio e o avatar, e
   instala Pillow, numpy e o playwright-core.
3. Perguntar (AskUserQuestion):
   - onde montar as artes (pen.dev, Figma ou Artlab);
   - onde gerar imagem nova;
   - onde fazer o upscale. O padrão é o Google Flow, com 0 crédito.
4. Chrome próprio da skill: a pessoa entra no Instagram e no Google uma vez nessa janela. O login é dela.

## 6. Regras que não se quebram
1. O conteúdo é o da V4, o layout é o do Alfredo. Nada de frase nova. Mudança de forma vai listada no README.
2. Imagem do próprio post primeiro. Busca externa só com o motivo escrito.
3. Nenhuma foto crua ou mole no board. Upscale idêntico no Flow, conferido por alinhamento e por rosto.
4. Máscara só depois do Flow de TODAS as fotos e da prévia dos recortes olhada.
5. Texto publicado sem travessão e sem palavra órfã: o build cola as 2 últimas palavras.
6. Exportar só com o ok da pessoa. Se o Google ou o Instagram pedirem login, parar e pedir.
7. Regras gerais de design em `references/00_DESIGN.md`: ler antes de montar e de novo antes de entregar.

## 7. Mapa dos arquivos
| arquivo | pra quê |
|---|---|
| `SKILL.md` | o pipeline (10 passos) |
| `references/00_DESIGN.md` | regras de design (grid, cabeçalho, texto, foto, CTA) |
| `references/06_PROCESSO_POR_CARD.md` | processo fixo de foto, card por card |
| `references/01_GRID.md` · `02_TEXTO.md` · `03_IMAGENS.md` | medidas, texto, imagens |
| `references/04_PEN.md` · `05_FLOW.md` · `11_PROVEDORES_IMAGEM.md` | pen.dev e export, Google Flow, outros provedores |
| `references/08_LICOES.md` · `09_DOD.md` · `10_CASOS.md` | lições, definição de pronto, casos |
| `scripts/` | novo_carrossel, baixar_slides, gerar_build, recortar, canvas_flow, mascara, etapas... |
| `destinos/` | pen.dev, Figma, Artlab (`DESTINOS.md`) |
| `assets/` | avatar do canal, CTA padrão, fontes Inter |
| `INSTALAR.md` | instalar em outro computador |
| `exemplos/` | carrosséis reais aprovados (Neymar, Virginia) |

## 8. Antes de dizer "pronto"
- `etapas.py CFG --ate mostrar` sem pendência, antes de mostrar o board.
- `etapas.py CFG --ate entregar` = "TUDO OK pra entregar", antes do relatório.
- `references/09_DOD.md` item por item. Se o config tiver `erros_md`, a linha `Conferência de erros: ...`.
