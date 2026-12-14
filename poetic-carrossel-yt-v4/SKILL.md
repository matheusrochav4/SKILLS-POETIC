---
name: poetic-carrossel-yt-v4
description: POETIC - Carrossel YT V4. Adapta um carrossel do Instagram da V4 Company para o formato "tweet com foto" (layout do carrossel do Alfredo Soares, DgnIIJcm1Yo) no pen.dev (arquivo Post YT V4.pen), no Figma ou no Artlab (a pessoa escolhe). Cards 1080×1080 em fundo preto, margem 80, com o cabeçalho do canal no YouTube (avatar, nome, selo, @), os MESMOS textos e negritos do post em texto corrido com ">" puxando o próximo card, foto de cantos arredondados embaixo e, no fim, o CTA como card tweet (arte do CTA da V4 sem texto, limpa no Flow, e a chamada no card com só a ação numa caixa vermelha). Regras gerais de design (valem para qualquer carrossel) em references/00_DESIGN.md. Coleta o post pelo Chrome do Playwright MCP, usa primeiro as imagens do próprio post (busca externa só pro card sem imagem aproveitável), recorta cada foto na proporção exata do card, faz upscale idêntico no Google Flow quando a foto fica mole (com conferência de alinhamento e de rostos), monta o board e documenta tudo num README. Acionar quando o dono da skill mandar um link de carrossel da V4 e pedir "faz com esse agora", "adapta pro formato tweet", "formato do Alfredo", "POETIC", "carrossel YT V4", "passa esse carrossel pro formato tweet", ou pedir pra atualizar/melhorar esta skill.
---

# POETIC - Carrossel YT V4

> **Antes de tudo: ler `LEIA_PRIMEIRO.md`** (contexto completo da skill) e olhar `exemplos/` (posts reais aprovados).

> Versão: ver `VERSION` · histórico: `CHANGELOG.md` · como atualizar: §7.
> Nasceu em 06/12/2026 de dois carrosséis adaptados no mesmo dia: Muse (DglSpH7EcFP) e
> "A China comprou o Nordeste" (DgLmxdaEY9T). Cada regra daqui veio de um ajuste real do dono da skill.
> Objetivo: quem pediu abrir o board no pen.dev e só aprovar. "O dono da skill" nas regras = o dono da skill;
> em outro computador, leia como "a pessoa que está usando".
> **Portátil (v2.10):** a skill não supõe que nenhuma pasta exista. Tudo o que é da máquina vem do
> `configurar.py` (pastas, provedor de imagem); o que ela precisa vai junto em `assets/`. Instalação: `INSTALAR.md`.

## 0. Regras de ouro (ler sempre)
1. **O conteúdo é o da V4, o layout é o do Alfredo.** Mesmos textos, card por card. Só muda a forma
   (texto corrido, ">" no fim, lista com "•") e o que estiver errado (crase, typo). Toda mudança vai
   listada no README. Nada de frase nova inventada.
2. **Imagem do próprio post primeiro (M37).** Busca externa só pro card sem imagem aproveitável, com o
   motivo escrito no README.
3. **Recorte decidido no Python, na proporção exata do card.** O cover do pen.dev corta o centro.
4. **Foto mole não vai pro board (G28).** Upscale idêntico no Flow (ou no provedor escolhido, `11_PROVEDORES_IMAGEM.md`), conferido por alinhamento e por
   rosto, e recorte final sempre reduzindo. Nunca em pintura/obra de arte (G08).
5. **Texto publicado:** sem travessão, sem palavra órfã (o build cola as 2 últimas palavras com NBSP),
   aspas curvas, pt-br.
6. **Nada sai do pen.dev sem ok.** Exportar PNG só quando a pessoa pedir. HTML só local, nunca Artifact.
7. **Login é da pessoa.** Se o Google ou o Instagram pedir login ou confirmação, parar e pedir pra ela fazer na janela.
8. **Conferência antes de entregar:** o `09_DOD.md` sempre. Se o config tiver um arquivo de erros do dono
   (`erros_md`; no computador do dono da skill é o arquivo de erros (erros_md), seções 0, 3, 9 e 10), ler também e pôr a
   linha `Conferência de erros: ...` no relatório. Ajuste novo pedido pela pessoa vai pra lá no mesmo dia
   (script `registrar_erro` do config, se houver) e pra cá (`registrar_licao.py`).
9. **Regras gerais de design em `references/00_DESIGN.md`** (grid, cabeçalho, texto, tamanho e
   enquadramento das fotos, CTA, fluxo). Valem para qualquer carrossel. Ler antes de montar e de novo
   antes de entregar. O Muse V4 (board n81x5) é a referência visual aprovada.
10. **Processo fixo card por card (`references/06_PROCESSO_POR_CARD.md`).** Todo card passa pelas mesmas
   etapas A a I: o que o texto mostra → o que a foto mostra → bate? → se não, procurar (post, oficial,
   matéria, Commons) → achou em baixa: upscale no Flow → não achou: gerar no Flow no mood do carrossel →
   enquadrar a partir da imagem inteira → máscara → linha na auditoria do README. Antes de mostrar o
   board: `auditar_fotos.py` e olhar a folha card por card.
11. **Nenhuma foto crua no board (v2.7).** Foto que não passou pelo Flow e tem menos de 2000 px efetivos
   vai pro Flow (frame de vídeo, og de matéria, slide). Colagem do slide é remontada (`colagem.py`). A foto
   mostra o objeto EXATO da frase (buscar no Google Imagens pelo Chrome se as fontes não tiverem). Todo
   resultado do Flow é olhado atrás de texto inventado. Antes de mostrar: `revisar_board.py`.
12. **Nenhuma etapa pulada (v2.9, L048).** A ordem é travada pelo `scripts/etapas.py` (§0b). Máscara só
   depois do Flow de TODAS as fotos e da prévia dos recortes olhada (P54); toda pessoa com a cabeça inteira e
   folga acima (G54). Os scripts param sozinhos se a etapa anterior não foi feita: não contornar com
   `--sem-flow` sem ok do dono da skill.

## 0b. Execução sem pular etapa (obrigatório, v2.9)
Por que existe: no Neymar x Santos (13/12/2026) a máscara rodou antes do Flow (foto crua no board),
cabeça saiu cortada e nitidez/auditoria/revisão/README ficaram pra trás. O dono da skill: "melhore a skill
para ela seguir sempre todos os passos".
0. **Primeira execução neste computador** (a skill é copiada entre máquinas; NADA existe ainda):
   `py -3 -I SC/configurar.py --verificar`. Faltando algo:
   - pasta de trabalho: perguntar onde a pessoa quer (padrão Documentos\POETIC Carrossel YT V4) e rodar
     `configurar.py --instalar --trabalho "<pasta>"` (cria pastas, o .pen vazio, o avatar; instala Pillow,
     numpy e o playwright-core). Node.js ou Chrome faltando: dizer o que instalar e parar;
   - **onde montar as artes**: se o config não tiver `destino`, PERGUNTAR (AskUserQuestion) "Onde você quer
     montar as artes: pen.dev, Figma ou Artlab?" e gravar `configurar.py --pasta destino=pen|figma|artlab`
     (Artlab também `artlab_doc="<início do nome do documento>"`). Ver `destinos/DESTINOS.md`;
   - pen.dev: `get_app_state`; sem o app Pen ligado ao Claude, explicar (instalar o Pen, abrir o
     `pen_arquivo`, `/mcp` → pencil → Reconnect) e parar. Figma: Figma desktop (qualquer plano; plugin local
     POETIC montar). Artlab: app aberto com o documento;
   - depois, PERGUNTAR com AskUserQuestion, antes de qualquer outra coisa, duas perguntas:
   - "Onde você quer GERAR imagens novas (card sem foto aproveitável)?" e
   - "Onde você quer fazer o UPSCALE e a limpeza das fotos (tirar texto, abrir, restaurar)?"
   Opções: Google Flow no navegador (Recomendado, 0 crédito, precisa conta Google com Flow), Higgsfield
   (MCP/CLI, cobra crédito), Gemini API (chave própria), Adobe Firefly (MCP), Manual (a pessoa faz em
   outro programa e devolve os arquivos). Se escolher um que cobra, perguntar também se pode gastar
   crédito sem confirmar a cada carrossel. Gravar: `configurar.py --gerar <x> --upscale <y> [--credito sim]`.
   Nunca escolher sozinho. Já configurado: seguir com o que está gravado (e dizer qual é no relatório);
   pra trocar, a pessoa pede e roda o `configurar.py` de novo.
1. **No início:** `py -3 -I SC/etapas.py CFG` e copiar as 22 etapas pro TodoWrite, na ordem. Uma de
   cada vez: só marcar como feita quando o etapas.py mostrar OK.
2. **Etapas de olho** (não dá pra conferir por arquivo) são marcadas só DEPOIS de fazer de verdade:
   `etapas.py CFG --manual leitura "<o que cada slide tem>"`, `leitura_refs`, `previa_olhada`,
   `prints_olhados`, `conferencia_erros`. Marcar sem ter feito é mentir pro dono da skill (P17).
3. **Antes de mostrar o board** ("pronto pra ver", screenshot no chat, "abre o pen.dev"):
   `etapas.py CFG --ate mostrar` tem que sair sem pendência.
4. **Antes do relatório final:** `etapas.py CFG --ate entregar` sem pendência; colar a última linha
   ("TUDO OK pra entregar") no relatório.
5. **Bloqueio de verdade** (Flow fora do ar, login pedido, limite de uso): parar, dizer qual etapa
   travou e por quê. Nunca "adiantar" com a etapa seguinte (foi assim que a foto crua entrou no board).
6. **Ajuste do dono da skill depois da entrega:** o etapas.py volta a mostrar pendente o que ficou velho
   (prévia, máscara, revisão). Refazer na ordem até ficar OK de novo.

## 1b. Destino das artes (pen.dev, Figma ou Artlab)
Todo script desta skill que gera JS de montagem (`gerar_build.py`, `negrito.py`, `mascara.py`, `revisar_board.py`)
gera o JS do pen.dev. O mesmo JS roda nos três destinos:
1. Gravar a saída em `<pen_pasta>/poetic_carrossel/<x>.js`.
2. `py -3 -I destinos/destino.py rodar <pen_pasta>/poetic_carrossel/<x>.js --estado <slug>`:
   - **pen.dev:** imprime o `eval(ReadAsset("poetic_carrossel/<x>.js"))` pro execute;
   - **Figma:** grava o plugin; rodar POETIC montar no Figma desktop e ler o resultado na janela do plugin
     (copiar e colar aqui). Os ids (board, linha, cards) são os do Figma (`12:34`);
   - **Artlab:** monta e imprime o resultado. Os ids são os do estado (`s1`, `s3`...). Use sempre o mesmo
     `--estado <slug>` nos passos do mesmo board.
3. `negrito.py --dump` grava um JSON com `WriteAsset`: no Artlab ele vai sozinho pra `<pen_pasta>`; no Figma aparece
   em `assets` na janela do plugin, e o Claude grava o conteúdo em `<pen_pasta>/<caminho que aparece>`.
4. Export: pen.dev, `04_PEN.md`. Figma ou Artlab: `destino.py exportar --ids <cards> --pasta <temporária> --estado <slug>
   --pdf-de-pngs` (no Figma, rodar o plugin, exportar a seleção em PNG 1x pra pasta e chamar de novo com
   `--pdf-de-pngs` pro PDF). O PDF sai dos PNGs (no pen.dev ele é vetorial).

## 1. Onde tudo mora
| Item | Caminho |
|---|---|
| Esta skill | a pasta onde este SKILL.md está (= `SK`), em `~/.claude/skills/poetic-carrossel-yt-v4` (cópia ou junction) |
| Tudo da máquina | `py -3 -I SC/configurar.py --mostrar` imprime as pastas: `carrosseis`, `pen_pasta`, `pen_arquivo`, `entradas` |
| Destino das artes | `destino` do config: pen, figma ou artlab (§1b e `destinos/DESTINOS.md`) |
| Arquivo do pen.dev | `pen_arquivo` do config (padrão `<trabalho>\pen\Post YT V4.pen`, criado vazio pelo `--instalar`; abrir no app Pen ou `code -r`). A uri do `execute` é o `file:///` desse caminho |
| Imagens do board | `<pen_pasta>\images\<slug>\...` (avatar do canal: `<pen_pasta>\images\perfis\yt_v4company.jpg`, copiado de `assets/`) |
| Slides do post da V4 | `<carrosseis>\ref_<codigo>\` (slides/, video/, meta.json) |
| Projeto do carrossel | `...\carrosseis\v4_<slug>_tweet\` com `carrossel.json` (fonte única), `README.md`, `fontes/`, `flow_2k/` |
| Entrada do Flow/provedor | `<entradas>\flow_<slug>\in<n>_<nome>.jpg` |
| Flow por Chrome próprio (quando o do MCP está ocupado) | `SC\flow_cdp\flow.mjs` (estado, projeto, enviar, editar, baixar); ver `05_FLOW.md` |
| Configuração por computador (onde gerar e fazer upscale) | `%USERPROFILE%\.config\poetic_carrossel_yt_v4\config.json`, via `SC\configurar.py` |
| Controle de etapas | `SC\etapas.py` (lê `<projeto>\etapas.json`, que os scripts gravam) |
| Layout medido do Alfredo | `...\carrosseis\alfredosoares_DgnIIJcm1Yo\LAYOUT.md` |

Referências: `references/00_DESIGN.md` (regras gerais de design, ler sempre), `06_PROCESSO_POR_CARD.md` (processo fixo de foto, card por card), `01_GRID.md` (medidas), `02_TEXTO.md` (como adaptar o texto),
`03_IMAGENS.md` (ordem das fontes, recorte, upscale), `04_PEN.md` (pen.dev), `05_FLOW.md` (Flow no
navegador), `08_LICOES.md` (catálogo de lições), `09_DOD.md`, `10_CASOS.md` (carrosséis já feitos),
`11_PROVEDORES_IMAGEM.md` (tratar as imagens fora do Flow: MCP, API ou manual, com o mesmo contrato).

Scripts: rodar com `py -3 -I` (Pillow e numpy só no `py -3`). Exemplo completo de `carrossel.json`:
`templates/carrossel_exemplo.json` (o China Nordeste).

## 2. Pipeline
Variáveis: `SC = SK\scripts`, `CFG = ...\carrosseis\v4_<slug>_tweet\carrossel.json`.

Cada passo diz qual etapa do `etapas.py` ele fecha (entre colchetes). A ordem não muda.

**Passo 1. Coletar o post.** [coleta, leitura]
1. `py -3 SC/novo_carrossel.py <link> <slug>` (slug só com minúsculas, números e _) cria as pastas, o
   `carrossel.json` vazio e o README, e imprime o JS de coleta.
2. No Chrome do Playwright MCP (logado no IG), abrir o post e rodar o JS em `browser_evaluate` com
   `filename = <entradas>/ig_<codigo>.json` (o novo_carrossel.py imprime o caminho). Chrome do MCP ocupado por outra sessão: Chrome
   próprio com `--remote-debugging-port=9334` (ver `05_FLOW.md`) e o mesmo JS via `connectOverCDP`.
3. `py -3 -I SC/baixar_slides.py <esse json>` baixa os slides, os vídeos de card e o meta.json.
4. **Abrir cada slide** (Read) e anotar: texto do card, chamada da faixa, texto dentro da arte, onde
   está a imagem. Card de vídeo: abrir quadros do mp4. **Post panorâmico** (foto que atravessa a borda
   de um slide pro outro): juntar os slides vizinhos em 1080×1440 cada, lado a lado
   (`fontes/pan_NN_MM.jpg`), e recortar dali. Slide em outra resolução (720×960): redimensionar antes.
   Depois: `etapas.py CFG --manual leitura "<resumo por slide>"`.
5. Ler `00_DESIGN.md`, `02_TEXTO.md`, `03_IMAGENS.md` e `06_PROCESSO_POR_CARD.md` e marcar
   `--manual leitura_refs`. [leitura_refs]

**Passo 2. Texto.** [texto, datado] Preencher `cards[].h` (só capa) e `cards[].t` seguindo `02_TEXTO.md`.
Título do card em `**...**` (parágrafo inteiro; negrito no meio da frase não existe mais, L046).
Frase que veio cortada no post da V4 (ex.: "segundo a"): completar com a fonte que a legenda ou a matéria
cita e dizer no README. `py -3 -I SC/checar_datado.py CFG`: o que envelhece vira proposta atemporal.
O build cola sozinho "R$" ao número e o número à unidade (milhões, mil, anos...), além das 2 últimas palavras.

**Passo 3. Escolher a foto de cada card pelo processo fixo** [mood, origem] (`06_PROCESSO_POR_CARD.md`,
etapas 0 e A a F; regras em `00_DESIGN.md` §4 a §6 e `03_IMAGENS.md`).
- Etapa 0: escrever o `"mood"`.
- Por card: o que o texto mostra x o que a foto mostra; não bate: procurar; baixa: Flow; não tem: gerar.
- **Card de vídeo, ou foto pequena dentro de outra moldura no slide:** procurar a MESMA foto na
  matéria do fato (`buscar_imagens.py og <pasta> <arquivo de urls>`; olhar a folha, a ordem dos arquivos
  não é a da lista). Neymar x Santos card 2: aperto de mão de 360 px no slide, 1200 px no Lance!.
- Por card com foto: `nome`, `src`, `box` (tira logo, texto e faixa), `cx`/`cy`, `origem` (e `motivo`).
- Opções lado a lado: `folha.py`.

**Passo 4. Montar o board** (no destino do config, §1b). [board, negrito]
1. pen.dev: `get_app_state`, o Post YT V4.pen é o documento ativo. Figma e Artlab: `--ancora nenhum`.
2. Âncora = último board POETIC deste arquivo (`10_CASOS.md` vale no computador do dono da skill); arquivo novo ou sem board POETIC: `--ancora nenhum`.
3. `gerar_build.py CFG --ancora <id>` → gravar a saída em `<pen_pasta>/poetic_carrossel/<x>.js` e rodar (§1b);
   `--ajustar <linha>` duas vezes; `--medir <linha>` (alturas).
   A moldura da foto nasce CINZA, sem imagem: é assim que ela fica até a máscara.
4. CTA: já vem como último card do carrossel.json (§2b); o build monta e a máscara põe a foto.
5. `negrito.py CFG --dump <linha>` (rodar) e `--aplicar <linha>` (rodar).
6. Gravar `{"board","linha","cta"}` em `CFG.pen` e a linha no `10_CASOS.md`. [casos]

**Passo 5. Recortar.** [recorte] `recortar.py CFG --alturas <do --medir>` (recortes de referência e
fator de ampliação). Nada disso vai pro board.

**Passo 6. Tratar TODAS as fotos (Flow ou outro provedor)** [flow, flow_conferido] (tira texto/logo/faixa da
arte da V4, estende e restaura). Padrão: Google Flow, 0 crédito (`05_FLOW.md`). **Outro lugar (MCP, API ou
manual: Higgsfield, Gemini API, Firefly, Photoshop...)**: mesmo contrato de entrada e saída, resultado
importado com `importar_imagens.py CFG <pasta> --provedor <nome>` (`11_PROVEDORES_IMAGEM.md`). Provedor
que cobra: custo dito antes e ok da pessoa; Magnific só se ela pedir.
1. `canvas_flow.py CFG` monta as entradas 1920×1080.
2. Prompts num `flow_prompts.json` do projeto (`"in<n>_<nome>.jpg": "<prompt>"`, molde em `03_IMAGENS.md` §4):
   listar tudo que tem na foto e TODO texto/logo/etiqueta/emenda a tirar.
3. Enviar, editar e baixar em 2K: Chrome do MCP, ou `node SC/flow_cdp/flow.mjs enviar|editar|baixar`
   (Chrome próprio), ou o provedor escolhido + `importar_imagens.py`. Nano Banana 3 com "limite de uso": usar o 2.1 (o flow.mjs troca sozinho).
   Saída: `flow_2k/up_<nome>.jpg`.
4. `conferir_upscale.py CFG`: escala 1,0 e dx/dy 0. Corr abaixo de 0,90 só é aceitável quando a
   diferença é o texto tirado (dizer no README). Abrir `contato_up.jpg` e olhar rosto por rosto e cada
   texto que ficou (manchete conferida letra por letra).

**Passo 7. Prévia dos recortes** [previa, previa_olhada] (v2.9, G54).
1. `previa_recortes.py CFG --alturas <do --medir>` e ABRIR `flow_2k/previa_recortes.jpg`.
2. Em todo card: cabeça inteira de cada pessoa principal com folga acima; nada de texto, logo ou emenda
   dura; o objeto da frase grande o bastante.
3. Falhou: mexer em `flow_cy` (CENTRO do recorte, 0 a 1, não "folga") ou abrir no Flow pra cima:
   `canvas_abrir.py CFG --cards 2,5` → Flow → baixar como `flow_2k/ab_<nome>.jpg` →
   `canvas_abrir.py CFG --aplicar 2,5` (marca `flow_outpaint`, a máscara passa a usar a imagem inteira).
   Gerar a prévia de novo. Ficou certo: `--manual previa_olhada "<o que conferiu>"`.

**Passo 8. Máscara.** [mascara] `mascara.py CFG --linha <linha> --alturas <...> --js <arquivo>` e
rodar o arquivo (§1b). O script PARA se faltar Flow em alguma foto (P54) ou se a prévia estiver velha.
O `?v=` da imagem muda a cada rodada (o pen.dev guardava a versão antiga em cache).
Cada "Foto" vira moldura com clip e a imagem INTEIRA dentro, pro dono da skill reenquadrar. Depois da
máscara, não usar `--trocar`; pra trocar imagem, rodar o mascara.py de novo.

**Passo 9. Revisão antes de mostrar** [nitidez, auditoria, revisao_board, prints_olhados]
1. `nitidez.py --cfg CFG`; `auditar_fotos.py CFG --pasta <pasta da máscara>` e abrir a folha; colar a
   tabela "Auditoria das fotos" no README.
2. `revisar_board.py CFG --linha <id>` e rodar o JS (prints + linhas longas).
3. Screenshot de TODOS os cards, olhados contra o `09_DOD.md`; `--manual prints_olhados`.
4. Salvar (pen.dev `mcp__pencil__save`; Artlab salva sozinho; Figma salva sozinho). `etapas.py CFG --ate mostrar` sem pendência. Só então mostrar.

**Passo 10. Fechar.** [readme, casos, conferencia_erros]
1. README completo (sem "..."), memória e log da wiki.
2. `09_DOD.md` (e o `erros_md` do config, se houver) → `--manual conferencia_erros`.
3. `etapas.py CFG --ate entregar` = "TUDO OK pra entregar". Relatório (§5).

## 2b. Versão 2.0 (07/12/2026): card quadrado, foto contida e CTA da V4
- **Card 1080×1080** (P32): o dono da skill pediu quadrado, inclusive nos já feitos.
  - Cabeçalho de 124 px (do canal no YouTube, M41); cada parágrafo é um texto separado, com respiro de 24 px; fonte de 34 px.
  - O build roda em 3 passos, cada um rodado separado (pen.dev: um execute cada; Figma: uma execução do plugin cada; Artlab: `destino.py rodar` com o mesmo `--estado`):
    1. `--ancora` monta o board;
    2. `--ajustar` baixa a fonte até 32 px (`--fmin`) só nos cards com foto abaixo de 380 px e depois compacta os respiros (rodar 2 vezes); se ainda não couber, dividir o card (até 10);
    3. `--medir` dá as alturas pro `recortar.py --alturas`.
  - Card sem foto (frase solta, lista) sai só com texto, centralizado, em 44 px (36 se for longo).
  - Pra não colar o JS no execute: gravar a saída em `<pen_pasta>/poetic_carrossel/<x>.js` e rodar `eval(ReadAsset("poetic_carrossel/<x>.js"))`.
- **Foto vertical** (janela de celular ou de vídeo): `"contain": true`. A foto entra inteira, sem ampliar, com fundo da própria foto borrada. Nunca virar tira ampliada.
- **CTA PADRÃO (desde 12/12/2026, pedido do dono da skill no Virginia: "trocar esse CTA por esse aqui", o do
  Toguro; v2.10: vai pronto na skill):** o `novo_carrossel.py` já cria o último card com o CTA padrão:
  "Quer ajuda para fazer o Marketing da sua empresa se destacar?" + "**Clique no link dos comentários e agende
  uma demonstração gratuita.**" com `cta_destaque` "demonstração gratuita." (desce sozinho pra linha de baixo,
  na caixa vermelha), e a foto dos sócios de jaqueta vermelha já limpa (`assets/cta_padrao.jpg`, copiada pra
  `flow_2k/up_cta.jpg`). Os cards do post entram ANTES dele. Não precisa de board anterior (no computador do
  dono da skill, o card tm1TG do board Virginia é o mesmo CTA). Mudou o CTA padrão: trocar `assets/cta_padrao.jpg`
  e o texto no `novo_carrossel.py`.
- **CTA antigo (v2.5, 00_DESIGN §7), só se ele pedir o CTA do próprio post:** a arte do CTA da V4 vira a foto, com todo o
  texto tirado no Flow; o texto vai pro card. No `carrossel.json`:
  `"t": "<frase de apoio> + parágrafo + **Clique no link da descrição e blinde suas vendas.**"`,
  `"cta_destaque": "blinde suas vendas."`,
  `"foto": {"src": ".../slides/NN.jpg", "flow_box": [...], "flow_cy": 0}`. O build monta a linha de ação
  com o trecho de `cta_destaque` na caixa vermelha. Recorte só dentro da área da arte original.
  - CTA que é vídeo: usar um quadro final nítido do mp4.
  - `"cheio": true` (arte inteira no card, sem cabeçalho) é o formato antigo: não usar mais.
- **Detectar a área da foto:** `scripts/detectar_fotos.py <codigo>` (folha com o box em verde). Conferir sempre: capa sangrada e foto com texto por cima pedem box no olho.

## 3. Texto (resumo de `02_TEXTO.md`)
- Capa: `h` = título do card 1 e `t` = subtítulo tirado da legenda, terminando em " >". Conferir se a
  frase da legenda bate com o conteúdo antes de usar.
- Miolo: o texto do card + a chamada da faixa vermelha como última linha com " >".
- Boxes viram "•"; passos viram parágrafos "1.", "2.".
- Nota à mão e texto dentro da arte voltam pro texto.
- CTA: card tweet com a frase de apoio do CTA da V4 e a linha de ação numa linha só ("Clique no link
  da descrição para/e ..."), só a ação/oferta na caixa vermelha; foto = arte do CTA sem texto (00_DESIGN §7).

## 4. Imagens (resumo de `03_IMAGENS.md`)
- **Ordem das fontes:** (1) recorte da arte do próprio card da V4; (2) recorte de outro card do mesmo
  post; (3) og:image da matéria que é a fonte do fato; (4) Commons com licença livre.
- **Por que um card fica sem imagem do post:** o card é vídeo, ou a arte fica escondida atrás do texto.
- **Recorte:** box tira logo, texto e faixa; `cx`/`cy` escolhem o enquadramento; saída com 1840 px (2 × 920) de
  largura.
- **Upscale no Flow:** canvas 16:9 com a foto no centro e cinza onde falta quadro. O prompt pede
  "IDENTICAL" e trata o cinza como canvas vazio.

## 5. Entrega (relatório em pt-br)
1. Board: nome e id no pen.dev, salvo.
2. Por card: de onde veio a foto (post da V4 ou externa, e por quê).
3. Mudanças de texto.
4. Conferência do Flow: números de alinhamento e rostos olhados.
5. O que ficou pendente de decisão dele.
6. Caminho do README.
7. A linha `Conferência de erros: seções 0, 3, 9, 10 lidas; N itens checados; nenhum repetido` (ou o
   que foi repetido e corrigido).
8. Nunca dizer que exportou ou publicou sem ter feito: o export é com o ok dele (como fazer: `04_PEN.md`).

## 6. Quando o dono da skill pedir ajuste
- Corrigir na causa: no `carrossel.json` (texto, box, cx/cy) e regenerar com os scripts. Nunca
  consertar só no pen.dev.
- Exceção: troca pontual de fill, que é refeita pelo `--trocar`.
- Registrar no mesmo dia:
  1. se o config tiver `registrar_erro`: `python "<registrar_erro>" --area <IMAGEM|PROCESSO|...> ...`
  2. `py -3 SC/registrar_licao.py ...`
  3. `py -3 SC/checar_skill.py`

## 7. Atualizar esta skill
- Toda lição nova entra por `registrar_licao.py`, que numera, sobe a versão e escreve no CHANGELOG.
- Mudou um script ou uma referência: rodar `checar_skill.py` até dar `SKILL OK`.
- Carrossel novo feito: uma linha no `10_CASOS.md`, com o id do board.
