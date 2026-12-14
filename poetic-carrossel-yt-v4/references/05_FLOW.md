# 05 · Google Flow pelo navegador (upscale das fotos)

Conta Google da pessoa com acesso ao Flow, no Chrome do Playwright MCP ou no Chrome próprio da skill (`flow_cdp/flow.mjs chrome`). Gerar e editar
imagem custa 0 crédito. **Vídeo nunca, a não ser que ele peça.**

## Interface e conta (13/12/2026)
- O padrão do Flow virou **Nano Banana 3**, e ele deu "Você atingiu o limite de uso" na conta do dono da skill.
  O **Nano Banana 2.1** continua a 0 crédito: "Gatilho de configurações" (botão com o nome do modelo, na
  caixa de comando) → menu do modelo → "Nano Banana 2.1". O seletor persiste.
- Enviar: botão `Menu para adicionar arquivos` → menuitem "Enviar" (filechooser). Editar: abrir o item,
  "Editar", `.ProseMirror` ("O que você quer mudar?"), `button[aria-label="Iniciar geração"]`. A edição
  substitui a imagem do mesmo item (histórico no painel da direita); a url /edit/ continua a mesma.
- A grade do projeto é virtualizada (item fora da tela não existe no DOM); a faixa de cima da página de
  edição tem um botão por item (`button[aria-label="<arquivo>"]`).
- Download 2K: "Baixar mídia" → menuitem "2K", interceptando o blob (o clique normal derruba o Chrome
  automatizado, G06).

## Chrome do MCP ocupado (outra sessão do Claude): Chrome próprio via CDP
Nunca fechar o Chrome de outra sessão. Abrir um separado (login do Google e do Instagram feito pela
pessoa uma vez nesse perfil, que fica em `%LOCALAPPDATA%\chrome_poetic`):
`node SC/flow_cdp/flow.mjs chrome` e depois:
- `estado <png>` (diz se está sem login), `projeto` (novo projeto, imprime a url),
- `ig <codigo> <saida.json>` (coleta do post do Instagram; espera o login se precisar),
- `enviar <url projeto> <arquivos...>`,
- `editar <url projeto> <projeto>/flow_prompts.json <in1_x.jpg> <in2_y.jpg> ...` (garante o 2.1, ~80 s cada;
  rodar em segundo plano),
- `baixar <pasta flow_2k> "<url /edit/>=up_<nome>" ...`.
É o caminho padrão em computador novo (não precisa do Playwright MCP). O playwright-core é instalado
pelo `configurar.py --instalar` em `~/.config/poetic_carrossel_yt_v4/node`, FORA da skill: npm dentro de
pasta do Google Drive/OneDrive trava e corrompe o `node_modules` (visto em 13/12/2026).
O `launchPersistentContext` travava com o Chrome 159; o `connectOverCDP` funciona.

## Sequência
1. `browser_navigate` pra https://flow.google.com.
   - Caiu em /about ou apareceu "Confirme que é você": PARAR e pedir pro dono da skill confirmar o login no
     Chrome do MCP. Nunca digitar senha.
2. Abrir um projeto novo (ou o do carrossel) e conferir o padrão: Imagem, 16:9, Nano Banana 2.1 e
   Agente desligado. O seletor persiste entre sessões, então conferir sempre (G05).
3. **Enviar as entradas:** botão do canto superior direito "Menu para adicionar arquivos", menuitem
   "Enviar" e `browser_file_upload` com os `in<n>_<nome>.jpg`. O arquivo tem que estar dentro do
   workspace CLAUDE, por isso as entradas ficam em `_playwright_mcp_out`.
4. **Abrir cada item clicando na imagem:** `img[alt="Bloco mostrando a imagem de um usuário"]`. Clicar
   no nome só abre tooltip.
5. Na página de edição, digitar o prompt em `.ProseMirror` ("O que você quer mudar?") com
   `browser_type` + submit (Enter).
6. Trocar de item pela faixa de cima: `button[aria-label="<nome do arquivo>"]`.
7. Conferir a primeira saída na tela antes de mandar as outras: tem que estar igual à entrada, só mais
   nítida.
8. Anotar a url /edit/ de um item editado (pro download).

## Download em 2K
- O clique de download 2K derruba o Chrome automatizado (G06), então baixar pelo script.
- **Fechar o Chrome do MCP antes** (`browser_close`): o script usa o mesmo perfil.
- Com a skill: `node SC/flow_cdp/flow.mjs baixar ...` (§ do Chrome próprio). No computador do dono da skill também existe,
  a partir da pasta do projeto <projeto de vídeo>:
  `node platform/studio/flow_baixar_2k.mjs "<url /edit/...>" "<...\v4_<slug>_tweet\flow_2k>" p1 p2 ... pN`
- O script baixa as N primeiras miniaturas da faixa, as mais novas primeiro, e imprime o título de
  cada uma. Use "-" pra pular uma posição.
- A ordem da faixa NÃO é a ordem dos prompts (G07). Por isso:
  1. `conferir_upscale.py CFG --identificar` renomeia pela imagem pra `up_<nome>.jpg` e ignora entrada
     baixada junto.
  2. `conferir_upscale.py CFG` faz a conferência.
- Saída esperada: 2752 × 1536 por foto, em ~1 min cada.

## Ao terminar
Deixar o Flow no padrão: Agente desligado, Imagem 16:9, Nano Banana 2.1.

## Receitas de prompt que já funcionaram (13/12/2026, Neymar x Santos, todas de primeira no 2.1)
**Tirar arte da V4 de cima da foto** (número gigante, selo, escudo cortado, etiqueta, texto do card ao lado):
> Remove ALL graphic text and overlays: [cada um, com o texto entre aspas e a cor]. Where they were,
> naturally continue [o fundo]. Upscale and keep everything else IDENTICAL: [pessoa, roupa, patrocínios,
> pose, mãos]. Do not add, remove, restyle or reinterpret anything else and do not change his face.
> [frase do cinza]. Increase resolution and sharpness.

**Manchete que é o assunto do card:** "Keep the two white news headline cards IDENTICAL, letter by letter:
[o texto inteiro de cada uma]. Do not rewrite, add or change any letter." Saiu exata; conferir mesmo assim.

**Abrir pra cima (G54) e unificar emenda de panorama:** `canvas_abrir.py` + o prompt que ele imprime.

## Receitas de prompt que já funcionaram (08/12/2026)
**Tirar o texto da arte do CTA** (China, slide 10 inteiro no canvas, cinza dos lados):
> Remove ALL text and text boxes from this image: [lista de cada caixa e frase]. Where they were,
> naturally continue what is behind them: [o que está atrás]. Keep everything else IDENTICAL: [cada
> pessoa, rosto, roupa, marcas que já existem]. Do not add, remove, restyle or reinterpret anything else
> and do not change any face. The flat gray bands ... are empty canvas: fill them by naturally continuing
> the same [fundo], with no new people, text or logos. Only remove the text and increase resolution and sharpness.

O outpaint das laterais nesse passo inventou figuras gigantes: usar só a área da arte original.

**Abrir a imagem ("câmera se afastando")** (China, a arte limpa recortada e reduzida a 700 px de altura
no centro, cinza nos 4 lados):
> Keep the picture in the center IDENTICAL: [pessoas, rostos, marcas]. Do not change, move or restyle
> anything inside it and do not change any face. The flat gray bands around it on all four sides are
> empty canvas: fill them by naturally continuing the same scene outward, as if the camera zoomed out:
> [fundo acima das cabeças, o resto de cada ombro/roupa]. Keep the same people at the same size; no new
> people, faces, text or logos. Increase resolution and sharpness.

Saiu limpo, sem emenda. Recorte final com folga em volta (fator 0,73).

**Margem nas laterais de arte rente à borda** (Muse card 2, arte a 77% da largura no canvas): pedir para
continuar o mesmo gradiente do fundo e completar o personagem onde foi cortado pela borda.

## Download
- **Atenção:** o `flow_baixar_2k.mjs` baixa pela POSIÇÃO na faixa (as mais novas do projeto), não o item
  da url. Com vários itens editados, usar **`flow_baixar_por_nome.mjs`** (`"<nome na faixa>=<arquivo>"`,
  tenta cada miniatura e pula as entradas sem 2K) e, se a edição só aparecer no histórico do item (painel
  da direita), **`flow_baixar_historico.mjs`** `<url> <pasta> <arquivo>`. Os dois ficam em
  `<projeto de vídeo>/platform/studio`. (CazéTV 08/12)
- `flow_baixar_2k.mjs` às vezes falha na primeira (erro de evaluate); rodar de novo resolve.
- O item aberto pelo `img[alt="Bloco mostrando a imagem de um usuário"]` é o mais recente; conferir o
  nome do arquivo na página (`text=<arquivo>`).

## Gerar do zero no mood do carrossel (06_PROCESSO_POR_CARD, etapa F)
Na tela do projeto (não na de edição), campo "O que você quer criar?" (`.ProseMirror`), Nano Banana 2.1,
16:9, x2. Esperar ~80 s; os 2 resultados entram no topo da grade. Abrir o escolhido clicando na
miniatura e anotar a url /edit/ (o título que o Flow dá aparece no topo e no download).

Molde de prompt:
> Photorealistic cinematic editorial image, 16:9, [luz e paleta do "mood"], same mood as [o tema do
> carrossel]. [A cena concreta do que o texto do card mostra: o objeto específico, onde está, o que
> acontece]. [Símbolos do "mood" que cabem na cena]. Realistic scale, rich detail, [shallow depth of
> field / aerial drone shot]. No face visible [ou: no people visible], no text, no letters, no logos.

**Cena crível, não montada (G41, CazéTV 08/12):** o Flow tende a enfileirar as pessoas de frente pra
câmera e empilhar objetos na frente delas. O dono da skill reprovou: "a disposição dos objetos tá estranha, não
é o normal". No prompt:
- dizer de onde a câmera olha e pra onde as pessoas olham ("camera behind and to the side of the sofa,
  looking toward the TV"; ninguém posando de costas pro que está assistindo);
- poucos objetos, nomeados e onde ficariam numa casa de verdade ("a small coffee table with one bowl and
  two cans"), mais "realistic proportions and spacing, nothing crowded or stacked";
- "candid documentary photo" em vez de "photo of a group".
Ao olhar as 2 opções: as pessoas estão onde estariam? Os objetos fazem sentido no lugar? Se não, refazer.

Exemplos que o dono da skill aprovou (China, 08/12):
- card 8 "três movimentos": mesa de estratégia com mapa do Nordeste em relevo, miniaturas (eólicas,
  solar, data center, porto, ponte), mão de terno pondo a bandeirinha da China; bandeiras e o sertão na janela.
- card 2 "data center em Pecém": vista aérea de drone de um campus de data center em obra na costa, com
  subestação, guindastes, eólicas em volta e o mar com o porto ao fundo.

Baixar as duas (`p1 p2`): a da url aberta costuma vir como p1, mas conferir pela imagem. A escolhida vira
`flow_2k/up_<nome>.jpg` e a outra `flow_2k/alt_<nome>.jpg`.
