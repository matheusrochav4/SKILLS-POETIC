# 08 · Lições (catálogo vivo)

Cada lição veio de um carrossel real. Nova lição: `scripts/registrar_licao.py` (numera e sobe a versão).
Ajuste pedido pelo dono da skill vai TAMBÉM pro `_SKILL YT\arquivo de erros (erros_md)` (registrar_erro.py).

### L001 · Imagem do post da V4 primeiro
- **área:** imagens · **origem:** china_nordeste · **data:** 2026-12-06 · **ERROS:** M37
- **sintoma:** a 1ª versão usou só busca externa (Commons, imprensa), e o post da V4 já tinha arte pra quase todos os cards
- **causa:** busca externa tratada como padrão
- **correção:** ordem das fontes em 03_IMAGENS §1; externa só com o motivo no README (no China, 7 de 9 vieram do post)

### L002 · Foto mole: upscale idêntico no Flow
- **área:** flow · **origem:** china_nordeste · **data:** 2026-12-06 · **ERROS:** G28
- **sintoma:** fotos sem resolução no card (recorte de slide de 1080 ampliado até 1,97x)
- **causa:** o slide do IG já vem comprimido e o recorte usa só um pedaço dele
- **correção:** canvas_flow.py + prompt IDENTICAL + flow_baixar_2k.mjs + conferir_upscale.py; recorte final só reduz

### L003 · Recorte da capa pegou o logo da V4
- **área:** imagens · **origem:** china_nordeste · **data:** 2026-12-06
- **sintoma:** logo da V4 no topo da foto da capa
- **causa:** box começando em y 0
- **correção:** box da capa abaixo do logo (y0 ≥ 150 no slide 1080 × 1440)

### L004 · Canto escuro e gesto cortado
- **área:** imagens · **origem:** china_nordeste · **data:** 2026-12-06
- **sintoma:** card 9 com canto escuro da arte e o aperto de mão cortado
- **causa:** box largo demais e cy no topo
- **correção:** box (150,0,1080,575) e cy 0,5; conferir o gesto principal inteiro no screenshot

### L005 · O cover do pen.dev corta o centro
- **área:** pen · **origem:** muse · **data:** 2026-12-06
- **sintoma:** enquadramento ruim quando a imagem não tinha a proporção da foto
- **causa:** fill mode cover centraliza e corta
- **correção:** recortar no Python na proporção exata (956 × altura) depois do build

### L006 · Commons: thumb só nas larguras padrão
- **área:** imagens · **origem:** china_nordeste · **data:** 2026-12-06
- **sintoma:** HTTP 400 ao baixar thumb de 2560
- **causa:** o Commons só serve thumb em larguras padrão
- **correção:** pedir 3840 (iiurlwidth 3840); cada download leva ~1 min, rodar em segundo plano

### L007 · Frase da legenda que o conteúdo desmente
- **área:** texto · **origem:** china_nordeste · **data:** 2026-12-06
- **sintoma:** a legenda dizia "três obras, três empresas, três estados", mas as obras estão em dois estados
- **causa:** subtítulo tirado da legenda sem conferir
- **correção:** conferir a frase contra os cards; se não bate, fica de fora e o motivo vai pro README

### L008 · pen.dev: Visit não existe
- **área:** pen · **origem:** china_nordeste · **data:** 2026-12-06
- **sintoma:** ReferenceError: Visit is not defined
- **causa:** função inventada
- **correção:** Get(id, (node, ctx) => ...), que visita os descendentes; ler o execute.md antes de função nova

### L009 · Flow: abrir item pela imagem
- **área:** flow · **origem:** china_nordeste · **data:** 2026-12-06
- **sintoma:** clicar no nome do arquivo só abre um tooltip
- **causa:** o nome não é link
- **correção:** clicar em img[alt="Bloco mostrando a imagem de um usuário"]

### L010 · Flow pediu confirmação de login
- **área:** processo · **origem:** china_nordeste · **data:** 2026-12-06
- **sintoma:** redireciona pra /about e o Google pede "Confirme que é você"
- **causa:** sessão do perfil do MCP expirada
- **correção:** parar e pedir pro dono da skill confirmar no Chrome do MCP; nunca digitar credencial

### L011 · Card de vídeo
- **área:** coleta · **origem:** china_nordeste · **data:** 2026-12-06
- **sintoma:** o slide baixado era só a capa do vídeo
- **causa:** image_versions2 de card de vídeo é o pôster
- **correção:** ig_coletar.js devolve video_versions e baixar_slides.py grava video/NN.mp4; olhar os quadros antes de decidir a foto

### L012 · Cards em 1080x1080
- **área:** pen · **origem:** 10 posts V4 dez/2026 · **data:** 2026-12-07
- **sintoma:** o dono da skill pediu os posts em 1080x1080, inclusive os ja feitos (Muse, China)
- **causa:** o grid nasceu em 1080x1440 copiado do Alfredo
- **correção:** gerar_build v2: card quadrado, cabecalho 124, paragrafos separados com respiro 18, fonte 34 que desce ate 28 por card (--ajustar) pra foto ter >= 260 px; card so de texto em 44 px

### L013 · Foto vertical entra contida
- **área:** imagens · **origem:** CazeTV, Cimed, Virginia · **data:** 2026-12-07
- **sintoma:** janela de celular/video (313 px de largura) virava tira ampliada 3x no card largo
- **causa:** cover na proporcao do card corta 80% da foto vertical
- **correção:** foto.contain: foto inteira centralizada, sem ampliar, fundo = a propria foto borrada e escurecida (recortar.py)

### L014 · CTA = card final do proprio post da V4
- **área:** imagens · **origem:** 10 posts V4 dez/2026 · **data:** 2026-12-07
- **sintoma:** o dono da skill pediu que a ultima pagina seja o CTA da V4
- **causa:** o CTA era reescrito em texto
- **correção:** foto.cheio: arte inteira no card quadrado (provisorio com laterais borradas; final com outpaint no Flow); CTA de video usa quadro final nitido do mp4

### L015 · JSON do IG sem width/height
- **área:** coleta · **origem:** 10 posts V4 dez/2026 · **data:** 2026-12-07
- **sintoma:** baixar_slides quebrava em KeyError 'w'
- **causa:** o IG deixou de mandar width/height nos candidatos de imagem
- **correção:** medida lida do arquivo baixado

### L016 · CTA no formato tweet
- **área:** texto · **origem:** muse · **data:** 2026-12-07
- **sintoma:** card de CTA cheio (arte inteira da V4 com o texto 'comente X') não parecia tweet
- **causa:** a chamada ficava na arte, fora da estrutura do card
- **correção:** CTA vira card tweet comum: a chamada vai no corpo ('Clique no link fixado na descrição para receber o <X>.') e a foto é a arte do CTA da V4 limpa no Flow, sem nenhum texto nem logo

### L017 · Foto mínima 380 px
- **área:** pen · **origem:** muse · **data:** 2026-12-07
- **sintoma:** foto pequena no card 7, pescoço cortado; caixa apertada nos cards 3, 4 e 7
- **causa:** mínimo de 260 px deixava a foto como faixa
- **correção:** --ajustar --min 380: baixa o corpo até 28 px e, se não bastar, compacta os respiros (gap 10, topo 24, foto 20); se ainda não couber, trocar a imagem por uma que funcione em faixa

### L018 · flow_box: usar só o miolo da saída do Flow
- **área:** flow · **origem:** muse · **data:** 2026-12-07
- **sintoma:** outpaint do CTA com emendas fracas nas laterais
- **causa:** recorte pegava a área inventada pelo Flow
- **correção:** flow_box [x0,y0,x1,y1] no carrossel.json recorta a saída do Flow antes do enquadramento; flow_cx/flow_cy ajustam

### L019 · Quebrar em até 10 cards antes de encolher a letra
- **área:** texto · **origem:** muse · **data:** 2026-12-07
- **sintoma:** cards com 4 a 5 parágrafos ficavam com letra 28 px e texto amontoado
- **causa:** o carrossel da V4 tinha 8 cards e o texto inteiro de cada um cabia num card só
- **correção:** pode ir até 10 cards: dividir os cards mais densos no fim de um parágrafo (primeira metade com foto e ' >' no fim, segunda metade só texto ou com foto); letra mínima 32 com foto (--fmin), respiro entre parágrafos 24

### L020 · Nenhuma foto mole fica pendente; foto ilustra o exemplo do card
- **área:** imagem · **origem:** Muse (DglSpH7EcFP) · **data:** 2026-12-07
- **sintoma:** Muse: card 5 ficou no board com 'Flow pendente' (1,64x) e o dono da skill achou a resolução ruim; não gostou das fotos dos cards 3 e 9
- **causa:** upscale deixado pra depois; foto escolhida por tema geral (inscrição em corrida, painel Top 50 de 1079 px) e não pelo exemplo do texto
- **correção:** Flow em toda foto acima de 1,0x antes de mostrar (conferir_upscale.py ganhou --so); fotos novas = quadros 1920 dos vídeos oficiais da Meta que mostram o exemplo do texto (lista de compras com preço; dono pedindo mais receita e o Muse achando os 50 clientes)

### L021 · Margem 80 nos 4 lados do card tweet
- **área:** grid · **origem:** os 11 tweet (07/12/2026) · **data:** 2026-12-07
- **sintoma:** o dono da skill pediu melhorar as margens dos cards (64/62/72/62 apertado)
- **causa:** grid herdado do Alfredo em 1440, mantido no quadrado
- **correção:** comum.MARGEM = 80 (foto 920, export 1840); gerar_build.py --margens aplica em board pronto; recortar.py --de auto; card cuja foto cai abaixo de ~220 vira só texto (--sem-foto), nunca faixa com miniatura

### L022 · Recorte do Flow volta à região da foto original
- **área:** imagem · **origem:** Carnaval 2026 e outros (07/12/2026) · **data:** 2026-12-07
- **sintoma:** depois do upscale, a Bridgerton mostrou a borda inclinada do print e o dirigível a moldura escura
- **causa:** recortar.py --de flow usava a saída inteira (com o outpaint) e mudava o enquadramento aprovado
- **correção:** canvas_flow.py grava flow_area; recortar.py --de flow recorta só essa região (flow_outpaint: true libera o resto); prompt de print inclinado pede pra não endireitar nem reenquadrar

### L023 · Negrito do post original nos cards tweet
- **área:** texto · **origem:** Muse e V2 Dener (07/12/2026) · **data:** 2026-12-07
- **sintoma:** o dono da skill pediu os mesmos negritos do carrossel da V4 (títulos, trechos e chamadas)
- **causa:** o pen.dev não tem negrito em parte de um texto
- **correção:** marcação **trecho** no carrossel.json; negrito.py: parágrafo inteiro = peso 700, negrito no meio = linhas montadas com a Inter medida (±3 px do pen.dev)

### L024 · CTA com a chamada em caixa vermelha
- **área:** texto · **origem:** Muse (DglSpH7EcFP) · **data:** 2026-12-07
- **sintoma:** No CTA a chamada ficava em texto corrido de 34 px e a foto dominava o card; o dono da skill pediu destaque
- **causa:** O CTA usava o mesmo estilo do corpo dos outros cards
- **correção:** Chamada dentro de caixa #E50915 (cantos 20, padding 30/40/34/40), Inter 700 46 px branca, NBSP nas 2 últimas palavras; foto encolhe e é recortada de novo na altura medida

### L025 · Capa com o personagem grande e centralizado
- **área:** imagem · **origem:** Muse (DglSpH7EcFP) · **data:** 2026-12-07
- **sintoma:** Capa com a tela de chat; depois, foto da praia com o boneco puxado pra esquerda
- **causa:** Foto da capa escolhida pelo tema e recorte centrado no conjunto boneco+bandeira
- **correção:** Capa = protagonista grande, da fonte em maior resolução; box centrado no centro do corpo (cabeça), não no conjunto com objetos

### L026 · Foto com tamanho fixo escapa da margem nova
- **área:** pen · **origem:** Muse (DglSpH7EcFP) · **data:** 2026-12-07
- **sintoma:** Card 5 do Muse com a foto passando da margem direita e de baixo no export
- **causa:** A foto ficou com width/height fixos (956×392) da margem antiga de 62; a troca de margem pra 80 não a alcançou
- **correção:** Foto sempre width e height fill_container; antes de exportar, conferir por Get que toda Foto termina em x=1000 e y=1000

### L027 · Regras gerais de design consolidadas (00_DESIGN.md)
- **área:** processo · **origem:** Muse (DglSpH7EcFP) e China Nordeste (DgLmxdaEY9T) · **data:** 2026-12-08
- **sintoma:** Ajustes do dono da skill espalhados em lições e no ERROS; o build ainda saía com cabeçalho do Instagram, capa 44 e CTA de arte inteira
- **causa:** Cada ajuste virou lição solta e o gerar_build não acompanhou
- **correção:** references/00_DESIGN.md junta as regras que valem pra qualquer carrossel (grid, cabeçalho YT, texto, tamanho/enquadramento das fotos, abrir imagem no Flow, CTA tweet com caixa só na ação, fluxo, export); gerar_build: --cabecalho yt (padrão), --titulo-capa 70, cta_destaque; 01_GRID/02_TEXTO/04_PEN/05_FLOW/09_DOD atualizados

### L028 · Foto em máscara: o dono da skill reenquadra no pen.dev
- **área:** pen · **origem:** China Nordeste (DgLmxdaEY9T) · **data:** 2026-12-08
- **sintoma:** Ele sentiu falta de mexer nas imagens dentro das caixas pra reenquadrar quando quiser
- **causa:** A foto era um preenchimento já recortado no Python: no pen.dev não dava pra mover
- **correção:** mascara.py: Foto vira moldura com clip e a imagem inteira vai num frame 'Imagem' solto, no mesmo enquadramento do recortar.py; aplicado na China V1 e V2

### L029 · Processo fixo de foto, card por card
- **área:** processo · **origem:** Muse e China Nordeste · **data:** 2026-12-08
- **sintoma:** O dono da skill apontava card a card: foto sem a ver com o texto (guindaste, ZPE no lugar do data center), cortes, imagem fechada, detalhe da borda sumindo
- **causa:** A escolha da foto não tinha uma checagem fixa contra o texto de cada card
- **correção:** 06_PROCESSO_POR_CARD.md: mood do carrossel + etapas A a I (texto x foto, busca post/oficial/matéria/Commons, upscale ou geração no Flow no mood, enquadrar da imagem inteira, máscara, auditoria); auditar_fotos.py gera a folha texto x foto e o esqueleto da tabela do README

### L030 · Teste do processo por card na CazéTV
- **área:** processo · **origem:** CazéTV (DMGlq_OxOjl) · **data:** 2026-12-08
- **sintoma:** Quadros de vídeo de 200 a 330 px com o Casimiro; CTA longo demais pra uma linha; download baixava o item errado; negrito com espaço antes da vírgula
- **causa:** Rosto real minúsculo não se amplia no Flow; flow_baixar_2k pega pela posição da faixa; negrito.py punha espaço entre todos os pedaços
- **correção:** Fotos de divulgação das matérias (og:image 1200-1280) no lugar dos quadros; build empilha o destaque do CTA quando passa de ~50 letras; flow_baixar_por_nome.mjs e flow_baixar_historico.mjs; negrito.py só põe espaço onde o texto tinha

### L031 · Resolução efetiva, não largura em pixels
- **área:** imagem · **origem:** CazéTV (DMGlq_OxOjl) · **data:** 2026-12-08
- **sintoma:** Card 3 da CazéTV pixelado com uma og:image de 1280 px; o dono da skill apontou que a skill devia ter previsto
- **causa:** recortar.py só olhava a largura; a imagem era uma foto pequena ampliada e recomprimida
- **correção:** nitidez.py mede a escala efetiva (reduz e amplia de volta, PSNR >= 40 dB) e a ampliação efetiva no card; acima de 1,0 = Flow obrigatório com prompt de restauração; rodar antes da auditoria

### L032 · Colagem inteira com fundo estendido
- **área:** imagem · **origem:** CazéTV (DMGlq_OxOjl) · **data:** 2026-12-08
- **sintoma:** Card 6 da CazéTV com os perfis cortados; eu tinha dito que a arte já vinha cortada
- **causa:** Box do recorte menor que a colagem e conferência sem abrir o slide original
- **correção:** Compor no Python: colagem inteira centralizada + fundo da própria arte borrado e estendido, bordas misturadas; sem Flow em print com números

### L033 · Texto atemporal
- **área:** texto · **origem:** CazéTV (DMGlq_OxOjl) · **data:** 2026-12-08
- **sintoma:** CazéTV com 'acabou de', 'irá transmitir a Copa 2026', 38 mi de seguidores e 62%: o carrossel envelheceu
- **causa:** Texto da V4 escrito como notícia do dia
- **correção:** checar_datado.py + regra Atemporal no 02_TEXTO: passado com ano, número que muda vira ordem de grandeza, recorde com data, print com números trocado; proposta com ok do dono da skill

### L034 · Cena gerada crível
- **área:** flow · **origem:** CazéTV (DMGlq_OxOjl) · **data:** 2026-12-08
- **sintoma:** Jovens vendo o jogo: todos de frente pra câmera e de costas pra TV, mesa abarrotada; o dono da skill achou a disposição estranha
- **causa:** Prompt descrevia as pessoas e os objetos mas não a posição da câmera e dos olhares
- **correção:** Prompt diz de onde a câmera olha e pra onde as pessoas olham, poucos objetos no lugar, 'candid documentary', 'nothing crowded or stacked'; conferir credibilidade ao escolher

### L035 · Teste do processo no Ferrari MCs
- **área:** processo · **origem:** Ferrari MCs (DXNQZcNkeVq) · **data:** 2026-12-08
- **sintoma:** checar_datado não pegava 'ontem' nem 'valor de mercado'; negrito punha espaço antes do ponto ('3 anos .'); recorte do slide trouxe texto da arte; fato do card 3 sem confirmação
- **causa:** regex curta; a colagem das 2 últimas palavras marcava NBSP onde não havia espaço; recorte começando rente ao texto do slide
- **correção:** checar_datado com ontem/semana/mês e valores (US$, R$, valor de mercado); negrito só cola onde havia espaço e só quebra em espaço comum; apagar resto de texto no fundo da arte; anotar fato não confirmado pro dono da skill; reaproveitar up_cta de CTA igual

### L036 · Frame de vídeo vai pro Flow mesmo com px de sobra
- **área:** IMAGEM · **origem:** Ferrari MCs v2.6 · **data:** 2026-12-08
- **sintoma:** Card 3 do Ferrari (Chrys Dias, og:image de 1392 px) parecia ruim no board; dono da skill: qualidade muito ruim
- **causa:** a foto da matéria era um frame de vídeo com borrão de movimento e compressão; nitidez.py mede só resolução efetiva (x0,85 passou)
- **correção:** foto que é frame de vídeo (og de matéria sobre vídeo viral, print de Reels) vai sempre pro Flow com restauro idêntico + laterais abertas, independentemente do nitidez.py; abrir a foto em 100% e olhar borrão antes de aprovar

### L037 · Nenhuma foto crua no board: Flow padrão, colagem remontada, objeto exato, texto inventado
- **área:** IMAGEM · **origem:** Ferrari MCs v2.6 · **data:** 2026-12-08
- **sintoma:** Ferrari v2.6: dono da skill apontou um por um os cards 2, 3, 5, 7 e 8 (resolução ruim, colagem estranha, carro errado) e a linha estourada no card 2
- **causa:** nitidez.py só media resolução; colagem do slide entrava como veio; foto não era conferida contra o objeto exato; texto trocado direto no pen sem print
- **correção:** nitidez.py marca FLOW PADRÃO (< 2000 px efetivos sem Flow); colagem.py remonta painéis; etapa C pergunta o objeto exato e D5 busca no Google Imagens; checagem de texto inventado do Flow; revisar_board.py no fim

### L038 · Config sem negrito: revisar_board avisa
- **área:** TEXTO · **origem:** Virginia x Defante v2.7 · **data:** 2026-12-08
- **sintoma:** Teste v2.7 no Virginia: o carrossel.json do v1 não tinha nenhum ** e o board saiu sem negrito
- **causa:** negrito era passo separado (8b) e nada checava se tinha sido feito
- **correção:** revisar_board.py avisa quando o config não tem nenhum **; marcar pelos slides e rodar negrito.py

### L039 · Foto de slide é ponto de partida; card longo vira dois
- **área:** IMAGEM · **origem:** Virginia x Defante v2.7 · **data:** 2026-12-08
- **sintoma:** Virginia v2.7: card 2 só microfone, card 4 Virginia posando sem contexto, card 5 cabeça do Defante cortada; fotos de 234 px
- **causa:** fotos tiradas só dos recortes dos slides, que mostram pedaço de pessoa; card com texto longo deixava a foto minúscula
- **correção:** etapa A2: se o recorte não mostra a pessoa inteira fazendo o que o texto diz, buscar no Google Imagens; A3: caixa < 300 px divide o card (até 10); colagem vertical inteira com fundo da cor da arte

### L040 · CTA mudado: medir a linha contra 920
- **área:** TEXTO · **origem:** Muse V4 · **data:** 2026-12-08
- **sintoma:** Muse: CTA trocado pra 'link dos comentários' passou da margem (954 px)
- **causa:** texto do CTA editado sem medir a largura da linha (texto + caixa vermelha)
- **correção:** depois de editar o CTA, medir texto+gap+caixa por Get bounds; se passar de 920, baixar a fonte do CTA (36 -> 34) nos dois textos

### L041 · CTA aponta pro link dos comentários
- **área:** TEXTO · **origem:** China Nordeste V2 (qmOzY) · **data:** 2026-12-09
- **sintoma:** China e Muse: CTA dizia 'link da descrição'; o dono da skill pediu 'link dos comentários'
- **causa:** texto do CTA copiado do padrão antigo (descrição)
- **correção:** CTA = 'Clique no link dos comentários e/para' + caixa vermelha com a ação; em 36 costuma passar de 920 px, usar 34 nas duas partes

### L042 · Card de vídeo: quadro 4K da fonte no YouTube
- **área:** imagens · **origem:** cimed_toguro · **data:** 2026-12-10
- **sintoma:** cards 2 e 8 eram vídeo com janela de 540 px; a regra mandava procurar foto de divulgação
- **causa:** o recorte do vídeo do IG é pequeno e o Flow redesenha rosto
- **correção:** procurar o vídeo original (yt-dlp ytsearch + canal da pessoa), folha em 360p, baixar só o trecho em 2160p (--download-sections) e escolher o quadro mais nítido; sem Flow em rosto real

### L043 · Respiro na capa, pessoas juntas, conversa de verdade
- **área:** imagens · **origem:** cimed_toguro · **data:** 2026-12-10
- **sintoma:** capa fechada, figuras nas pontas do card, gráfico distante, foto apagada, pessoa olhando pra câmera
- **causa:** enquadrar só o que o slide tinha, sem abrir no Flow na primeira versão
- **correção:** capa já aberta no Flow com folga; aproximar as figuras antes do outpaint; gráfico desenhado por fora e colado ao lado da pessoa; restaurar luz e cor; quadro de conversa com os dois se olhando

### L044 · Caixa baixa: pessoa inteira, abrir os lados
- **área:** imagens · **origem:** virginia_defante · **data:** 2026-12-12
- **sintoma:** fotos de pessoa ampliadas em caixa de 234 a 302 px cortavam testa e queixo
- **causa:** a máscara encaixa a foto 16:9 pela largura; numa caixa 3:1 sobra só uma faixa do rosto
- **correção:** estender a foto para a proporção da caixa (fundo liso no Python, cena no Flow) e encaixar pela altura; a pessoa aparece da cabeça ao peito

### L045 · Flow: conferir mãos e braços
- **área:** flow · **origem:** cimed_canetinha · **data:** 2026-12-12
- **sintoma:** a mulher da academia ficou com o braço apoiado na máquina e sem a mão
- **causa:** conferi só o rosto; o Flow completou o corpo e engoliu a mão
- **correção:** olhar mãos e braços de toda pessoa completada; se faltar, pedir no Flow só a mão, mantendo tudo idêntico

### L046 · Um parágrafo por caixa de texto
- **área:** pen · **origem:** virginia_defante · **data:** 2026-12-12
- **sintoma:** o negrito.py montava parágrafos com negrito parcial em linhas separadas; o dono da skill não conseguia editar o parágrafo
- **causa:** o pen.dev só aplica um estilo por caixa, então o negrito no meio da frase exigia uma caixa por linha
- **correção:** não usar o modo misto do negrito.py: só parágrafo inteiro em negrito vira 700; negrito parcial sai; listas com quebra antes de cada •

### L047 · Máscara só depois do Flow (nenhuma foto crua, nem provisória)
- **área:** IMAGEM · **origem:** Neymar x Santos · **data:** 2026-12-13
- **sintoma:** Board Neymar x Santos montado com os recortes do post da V4 (texto R$ 678,5, logo, texto do card ao lado) como foto provisória
- **causa:** Rodei mascara.py antes do Flow porque o Chrome do MCP estava ocupado; o script aceitava a fonte crua
- **correção:** mascara.py para (P54) se faltar flow_2k/up_<nome>.jpg; --sem-flow só com ok do dono da skill. Ordem: recortar -> Flow (todas) -> mascara

### L048 · Etapas travadas pelo etapas.py (nenhum passo pulado)
- **área:** PROCESSO · **origem:** Neymar x Santos · **data:** 2026-12-13
- **sintoma:** Neymar x Santos: máscara antes do Flow (foto crua no board), cabeça cortada, nitidez/auditoria/revisão/README pulados; dono da skill: seguir sempre todos os passos
- **causa:** Pipeline só descrito em texto; nada conferia a ordem nem impedia mostrar o board com etapa faltando
- **correção:** etapas.py (22 etapas por arquivo ou marca em etapas.json, --ate mostrar/entregar, --manual pras de olho); scripts gravam a marca; mascara.py exige Flow em todas + previa_recortes.py; canvas_abrir.py; flow_cdp/flow.mjs; build cola R$ e número+unidade; ?v= novo a cada máscara; CTA padrão tm1TG; pipeline reescrito em 10 passos com a etapa de cada um

### L049 · Imagens em qualquer provedor (Flow, MCP, API ou manual)
- **área:** IMAGEM · **origem:** Neymar x Santos · **data:** 2026-12-13
- **sintoma:** dono da skill: deixar a skill aberta pra gerar/tratar as imagens em outro lugar, via MCP ou API
- **causa:** Passo 6 amarrado ao Google Flow pelo navegador
- **correção:** Contrato de entrada (in<n> + flow_prompts.json) e saída (up_<nome>.jpg); importar_imagens.py acha a foto pelo nome ou imagem, grava sem esticar, marca flow_outpaint quando não alinha; 11_PROVEDORES_IMAGEM.md com Flow, Higgsfield, Gemini API, Firefly, Magnific (só se pedir) e manual

### L050 · 1ª execução pergunta onde gerar e fazer upscale
- **área:** PROCESSO · **origem:** Neymar x Santos · **data:** 2026-12-13
- **sintoma:** Skill vai pra outro computador; dono da skill: perguntar na primeira execução onde gerar as imagens ou fazer o upscale
- **causa:** Provedor de imagem assumido (Flow da conta do dono da skill)
- **correção:** configurar.py grava a escolha por computador em ~/.config/poetic_carrossel_yt_v4/config.json; etapas.py tem a etapa configuracao; SKILL §0b passo 0 manda perguntar com AskUserQuestion (gerar x upscale, crédito) e nunca escolher sozinho

### L051 · Skill portátil: não supor que nenhuma pasta existe
- **área:** PROCESSO · **origem:** teste de computador novo · **data:** 2026-12-13
- **sintoma:** A skill só funcionava neste computador: caminhos fixos (<pasta do dono da skill> <projeto de vídeo>, <pasta de estudos>), avatar, CTA e fontes fora da skill, build que exigia board âncora. O npm dentro da pasta da skill no Google Drive travou e corrompeu o node_modules.
- **causa:** Feita em cima das pastas do dono da skill; dependências externas não iam junto; npm em pasta sincronizada.
- **correção:** configurar.py com config por computador (~/.config/poetic_carrossel_yt_v4/config.json), --instalar (cria pasta de trabalho, .pen vazio, avatares, pip e playwright-core em ~/.config/poetic_carrossel_yt_v4/node, fora da skill) e --verificar; assets/ com avatar, cta_padrao.jpg e Inter; comum.py lê as pastas do config; flow.mjs acha o playwright-core local; gerar_build --ancora nenhum; CTA padrão no novo_carrossel; erros_md opcional; INSTALAR.md; empacotar.py; checar_skill com seção de portabilidade; etapa texto exige card além do CTA. Testado com config vazio em pasta nova: verificar acusa tudo, instalar resolve, novo_carrossel + build + etapas rodam.
