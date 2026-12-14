---
name: poetic-post-frase
description: POETIC POST FRASE. Transforma QUALQUER palestra, aula ou entrevista gravada num bloco de 5 cards de frase estilo tweet (1080×1350, fundo branco, avatar, nome, selo azul e @ da pessoa, texto normal + fecho em negrito) no pen.dev, no Figma ou no Artlab (a pessoa escolhe), com a descrição do post num painel ao lado. Cobre o processo inteiro: transcrever (leva junto a skill roi-transcrever), ler a transcrição inteira, minerar as frases pelo critério hook-first da régua viral (leva junto a régua da roi-cortes-virais), achar cada frase na transcrição com tempo e fala original e medir a fidelidade do card à fala, conferir o contexto, quebrar as linhas à mão sem palavra sozinha, escrever a descrição na ordem dos cards, montar no destino escolhido e, só com ok, exportar um PNG por frase com as transcrições e o "00 - ONDE ACHAR CADA FRASE.txt". Acionar quando pedirem "cards de frase dessa palestra", "frases do Dener/Flávio dessa palestra", "POETIC post frase", "tira 5 frases dessa palestra", "post de frase estilo tweet", "bloco de frases", ou pedirem pra atualizar/melhorar esta skill.
---

# POETIC POST FRASE

> **Antes de tudo: ler `LEIA_PRIMEIRO.md`** (contexto completo da skill) e olhar `exemplos/` (posts reais aprovados).

> Versão: ver `VERSION` · histórico: `CHANGELOG.md` · como atualizar: §7.
> Nasceu em 14/12/2026 dos blocos Q01 a Q05 (Dener Lippert e Flávio Augusto: M&GA Day, G4 Valley, A Liga) e da
> entrega de 08/12 em `CARDS FRASE\DENER`. Cada regra veio de um ajuste real do dono da skill.
> Portátil: nenhuma pasta é suposta. O que é da máquina fica em `~/.config/poetic_post_frase/config.json`.

## 0. Regras de ouro
1. **A frase é dele, não nossa.** O card pode enxugar (tirar "né", repetição), nunca acrescentar palavra, trocar
   número ou mudar o sentido. Toda frase tem tempo e fala original achados na transcrição (`frase.py localizar`).
2. **Ler a transcrição inteira antes de escolher.** 5 frases por palestra pelo critério de
   `references/01_MINERACAO.md` (régua viral em `02_REGUA_VIRAL.md`). Menos que 5 com motivo é melhor que 5 fracas.
3. **Contexto conferido.** 1 minuto antes e depois de cada fala: não é ironia, não é citação de outro, não muda de
   sentido fora dali. Fala de apresentador, mediador ou plateia não entra.
4. **Quebra de linha à mão, sem palavra sozinha, negrito = o fecho em linha nova** (`03_CARD.md`).
5. **Descrição ao lado do bloco, na ordem dos cards**, contando o que ficou fora de cada card (`04_DESCRICAO.md`).
6. **Texto publicado:** sem travessão, pt-br, números iguais aos da transcrição.
7. **Nada sai do board sem ok.** Exportar e entregar só quando a pessoa pedir. HTML só local.
8. **Arquivo de erros (opcional):** se o config tiver `erros_md`, ler antes de entregar e pôr no relatório a linha
   `Conferência de erros: seções X lidas; N itens checados; nenhum repetido`. Se tiver `registrar_erro`, todo ajuste
   novo pedido vai pra lá no mesmo dia, e pra cá com `registrar_licao.py`.
9. **Nenhuma etapa pulada:** `frase.py etapas <bloco> --ate mostrar` antes de mostrar o bloco, `--ate entregar`
   antes de exportar.

## 0b. Primeira execução neste computador
1. `py -3 -I SC/configurar.py --verificar` (SC = pasta `scripts` desta skill). Faltou config ou pasta:
   `configurar.py --instalar [--trabalho "<pasta>"]` (cria `blocos\`, `entrega\` e `pen\Post Frases.pen` vazio).
2. Perguntar à pessoa (AskUserQuestion), só na primeira vez:
   - **onde entregar** os PNGs (`--pasta entrega=<pasta>`);
   - **onde montar as artes: pen.dev, Figma ou Artlab** (`--pasta destino=pen|figma|artlab`; Artlab também
     `artlab_doc="<início do nome do documento>"`). Ver `destinos/DESTINOS.md`;
   - **qual arquivo do pen.dev** usar, se o destino for pen.dev e já tiver um (`--pasta pen_arquivo=<arquivo .pen>`);
   - **chave do ElevenLabs** pra transcrever: variável `ELEVENLABS_API_KEY` ou um `.env`
     (`--pasta elevenlabs_env=<arquivo>`). Sem chave, a transcrição tem que vir pronta (TXT com `[hh:mm:ss]` ou SRT).
3. pen.dev: MCP `pencil` conectado (`get_app_state`) e o arquivo do config aberto. Figma: Figma desktop, qualquer
   plano (plugin local POETIC montar; importar o `manifest.json` uma vez). Artlab: app aberto com o documento.
4. Vão junto, em `junto/`, as skills `roi-transcrever` (transcrição) e `roi-cortes-virais` (cortes 9:16 dos
   episódios do ROI Hunters, com os módulos do PodcastCutter dentro). Pra usá-las sozinhas, copiar cada pasta pra
   `~/.claude/skills/` (`INSTALAR.md`). A mineração de frases usa só a régua (`references/02_REGUA_VIRAL.md`).

## 1. Onde tudo mora
| Item | Onde |
|---|---|
| Config deste computador | `~/.config/poetic_post_frase/config.json` (`configurar.py --mostrar`) |
| Bloco (fonte única) | `<blocos>/<slug>/bloco.json` + `transcricoes/` + `_export/` |
| Destino das artes | `destino` do config: pen, figma ou artlab (`destinos/DESTINOS.md`) |
| Arquivo do pen.dev | `pen_arquivo` do config (a pasta dele guarda JS e avatares em qualquer destino); avatares em `<pasta do .pen>/images/perfis/<arroba>.png`; JS em `poetic_frase/` |
| Entrega | `<entrega>/<PESSOA>/` |
| Transcrição | `junto/roi-transcrever/transcrever.py` (cache em `~/.cache/poetic_transcricao`) |
| Avatares que já vêm | `assets/perfis/` (Dener Lippert `denerlippert`, Flávio Augusto `geracaodevalor`) |

Referências: `01_MINERACAO.md` (critério das frases), `02_REGUA_VIRAL.md` (régua dos cortes 100k), `03_CARD.md`
(medidas e quebra de linha), `04_DESCRICAO.md`, `05_ENTREGA.md`, `08_LICOES.md`, `09_DOD.md`, `10_CASOS.md`.
Scripts: rodar com `py -3 -I`.

## 2. Pipeline (a etapa de cada passo entre colchetes)
`F = py -3 -I SC/frase.py` · `B = <blocos>/<slug>/bloco.json`

**Passo 1. Abrir o bloco** [configuracao]
`F novo <slug> --nome "Dener Lippert" --arroba denerlippert --evento "M&GA Day 05/10" [--avatar <foto>]`
Avatar: foto de perfil pública da pessoa (YouTube ou Instagram), quadrada; o script recorta e grava em `images/perfis`.

**Passo 2. Transcrição** [transcricao]
- Do vídeo ou áudio: `F transcrever B "<arquivo ou pasta>"` (uma voz) · `--falantes 2 --nomes "A,B"` (várias vozes
  num canal) · `--mic "LABEL=NOME"` (mic isolado por pessoa). Conferir `gaps >3min: nenhum`.
- Já existe transcrição: `F usar-transcricao B "<arquivo .txt ou .srt>" [--offset hh:mm:ss]`. O offset é pra parte que
  não começa no zero do vídeo original (ex.: parte 2 que começa em 01:48:25).
- Várias vozes: anotar o rótulo do palestrante em `pessoa.rotulo_transcricao` no bloco.json.

**Passo 3. Ler a transcrição inteira** [leitura] e marcar: `F etapas B --manual leitura "<o que achei>"`.

**Passo 4. Minerar as frases** [mineracao] pelo `01_MINERACAO.md`. Escrever em `B` cada frase como card
(`normal` com `\n` à mão, `negrito` = o fecho, `dica` = tempo aproximado). Marcar `--manual mineracao "..."`.

**Passo 5. Localizar e checar a fala** [localizacao]
`F localizar B`: tempo, fala original literal, cobertura e palavras novas de cada card. OK precisa de cobertura
≥ 90% e no máximo 2 palavras novas. AVISO: ler e corrigir o card ou justificar. FALHA: o card não é o que ele disse,
ou a fala é de outra pessoa.

**Passo 6. Contexto** [contexto]: ler 1 min antes e depois de cada tempo na transcrição. Marcar
`--manual contexto "<frase a frase: ok / o que mudou>"`.

**Passo 7. Descrição** pelo `04_DESCRICAO.md`, no campo `descricao` do bloco.json.

**Passo 8. Checar** [checagem]: `F checar B` até 0 erro (largura em px com a Inter, palavra sozinha, travessão,
fidelidade, descrição na ordem). Ler os avisos.

**Passo 9. Montar** [board]
1. `F build B` grava o JS em `<pasta do .pen>/poetic_frase/<slug>.js` e já manda pro destino do config.
2. **pen.dev:** no `mcp__pencil__execute` (uri do .pen): `eval(ReadAsset("poetic_frase/<slug>.js"))`. Monta o bloco
   abaixo do último "Frases ·" e a descrição 80 px à direita, e tira screenshot. Depois `F ids B '<JSON da linha IDS>'`.
   **Artlab:** o build monta e grava os ids sozinho. **Figma:** rodar POETIC montar no Figma desktop e
   `F ids B '<o JSON da janela do plugin>'`.
3. Olhar card por card [prints_olhados]: pen.dev `TakeScreenshot` de cada Slide tweet; Figma/Artlab exportar os
   slides (`F export-js B`) e abrir os PNG. Salvar o arquivo (pen.dev `mcp__pencil__save`).

**Passo 10. Mostrar** à pessoa: onde está o bloco (pen.dev, Figma ou Artlab), as 5 frases com tempo e status da fidelidade, avisos.
Antes: `F etapas B --ate mostrar`.

**Passo 11. Exportar e entregar (só com ok)** [entrega]
`F export-js B` (pen.dev: colar o `Export(...)` no execute; Artlab: exporta sozinho; Figma: o plugin seleciona e
renomeia, exportar a seleção em PNG 1x pra `<bloco>/_export`) → `F entregar B --de <bloco>/_export` → abrir a pasta e
conferir.
Antes: `F etapas B --ate entregar` e o arquivo de erros, se houver [conferencia_erros].

## 3. Quando pedirem ajuste
- Corrigir no `bloco.json` (texto, quebra, descrição) e refazer: `checar` → apagar o bloco antigo no destino →
  `build` → `ids`. Nunca consertar só no board (o export e o índice saem do bloco.json).
- Exceção: ajuste fino de posição no canvas.
- Registrar o ajuste: `registrar_erro` do config (se houver) e `py -3 SC/registrar_licao.py ...`.

## 4. Relatório
1. Destino, bloco (código QNN, id) e arquivo salvo.
2. As frases: texto do card, `[tempo]`, status da fidelidade; o que foi enxugado.
3. O que ficou de fora e por quê (frases boas descartadas).
4. Avisos abertos e o que depende de decisão da pessoa.
5. Se entregou: a pasta e o que tem dentro.
6. Linha de conferência de erros, se o arquivo estiver configurado.

## 7. Atualizar esta skill
- Lição nova: `py -3 SC/registrar_licao.py --titulo ... --sintoma ... --causa ... --correcao ... --area ...`
  (numera, sobe a versão, escreve no CHANGELOG).
- Mudou script ou referência: `py -3 -I SC/checar_skill.py` até `SKILL OK`.
- Bloco novo feito: uma linha no `10_CASOS.md`.
- Mudou algo em `destinos/`: editar a cópia mestra (`_SKILL YT/_POETIC_DESTINOS`) e rodar o `sincronizar.py` dela.
- Mandar pra outra pessoa: `py -3 -I SC/empacotar.py` (zip na Área de Trabalho, com a roi-transcrever e a
  roi-cortes-virais junto).
