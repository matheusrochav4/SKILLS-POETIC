# 00 · Regras gerais de design (valem para QUALQUER carrossel)

Tiradas dos ajustes do dono da skill no Muse e no China Nordeste (06 a 08/12/2026). O Muse V4 (board n81x5)
é a referência visual aprovada: na dúvida, abrir o Muse e fazer igual. Cada regra tem o id do
arquivo de erros (erros_md) ou da lição (`08_LICOES.md`) de onde veio.

Ler antes de montar o board e de novo antes de entregar.

## 1. Formato e espaço
- Card 1080×1080, fundo preto, **margem 80 nos 4 lados** (área útil 920). (P32, L021)
- **Até 10 cards.** Card denso se divide no fim de um parágrafo; nunca encolher a letra para caber. (P34, L019)
- Corpo em Inter 34, **mínimo 32**; entrelinha 1,3; **24 px entre parágrafos**. Card com mais de
  ~380 caracteres é candidato a dividir. (P34)
- Título da capa grande: Inter 700 **70 px**, entrelinha 1,2 (como no Muse aprovado).
- Nada passa da margem: toda linha cabe em 920 px; toda foto termina em x = 1000 e y = 1000. (L026)

## 2. Cabeçalho
- Carrossel para post do YouTube usa o **cabeçalho do canal no YouTube**. (M41)
  - Avatar redondo de 124 px, sem anel de story, com a foto do canal.
  - Nome em Roboto 700 36, branco.
  - Selo verificado do YouTube: círculo #F1F1F1 de 30 px com "✓" #0F0F0F.
  - @ do canal em Roboto 500 26, #F1F1F1.
- Nunca mostrar contadores (inscritos, vídeos).
- Conferir o @ na página do canal.

## 3. Texto
- Mesmo texto do post original, card por card. Só muda a forma; toda mudança vai para o README. (regra de ouro 1)
- **Negrito igual ao do post original:** títulos dos slides, trechos destacados e chamadas da faixa. (M40)
- Sem travessão, sem palavra sozinha na última linha (NBSP nas 2 últimas palavras), aspas curvas.
- Todo card com foto termina em " >", menos o CTA.

## 4. Fotos: tamanho e qualidade
- A foto é sempre `width` e `height` **fill_container** (nunca tamanho fixo). Quem varia é a altura.
- Altura da foto de **~380 px ou mais**. Se não cabe, dividir o card ou trocar por uma imagem que funcione em faixa. (G29, L017)
- **Nenhuma foto ampliada mais de 1,0x no card sem Flow**, e nada fica "Flow pendente" no board. (G28, G30)
- Fonte de **maior resolução** sempre. Se o dono da skill manda imagem pequena (print), procurar o original e,
  se não houver, upscale idêntico no Flow. (G31)

- **Foto em máscara** (08/12): a imagem inteira solta dentro da caixa, pro dono da skill reenquadrar no
  pen.dev quando quiser (`mascara.py`). O enquadramento inicial continua sendo o melhor que dá.

## 5. Fotos: o que mostrar
- A foto ilustra o **exemplo do próprio texto** do card (a lista de compras, o dono pedindo receita), e
  não o tema em geral. De preferência um quadro em 1920 do vídeo oficial. (G30)
- **Nada no post nem fora dele conversa com o texto?** Gerar no Flow, no mood do carrossel (mesma luz,
  paleta e símbolos das outras fotos), mostrando a ação do texto. Ex.: China card 8, "três movimentos":
  mesa de estratégia com o mapa do Nordeste e a mão pondo a bandeirinha. Sem rosto de pessoa real, sem
  texto; pedir 2 opções. A foto que só tem a ver com o tema (o guindaste) não serve. (G37)
- Evitar print de interface solto (tela de aprovação, painel). Preferir a arte do próprio post. (P34)
- **Capa:** o protagonista grande, preenchendo a caixa, **centralizado pelo corpo** (centro da cabeça e
  do tronco, não do conjunto com os objetos que ele segura). (G31, L025)
- **Capa com protagonista + símbolo** (os MCs e o escudo da Ferrari): símbolo inteiro E protagonista
  grande. Abrir no Flow só o necessário pro símbolo caber e recortar apertado: pode cortar peito e ombros,
  nunca cabeça nem o símbolo. Conferir o tamanho dos rostos NO CARD, não na imagem solta. (G42)

## 6. Fotos: enquadramento
- **Assunto inteiro:** nunca cortar cabeça, pescoço, rosto, tela de celular ou o topo de um
  produto/aparelho. Deixar **folga em cima**. (G29, G32, G34)
- **Nada encostando na borda da foto** (logo, palavra, personagem). Se a arte termina rente à borda:
  diminuir a arte dentro da caixa e completar o fundo no Flow (canvas com cinza nos 4 lados). (G32)
- Quando a cena é de pessoas com o personagem, mostrar **o personagem inteiro e a pessoa pelo menos até
  o peito**, não só o rosto. (G33)
- **Imagem fechada demais para a caixa** (arte vertical numa caixa larga, rosto colado no topo): abrir
  no Flow "como se a câmera se afastasse". A arte vai menor no canvas (~65% da altura), com cinza nos 4
  lados, e o prompt pede para continuar o fundo e os ombros, com as mesmas pessoas e sem gente nova.
  Depois, enquadrar com folga. (G35, China 08/12)
  **Sempre a partir da arte INTEIRA** (a fonte ou o `up_` completo), nunca do recorte já fechado do card:
  o detalhe da borda some (o banquinho com o segundo chapéu da capa da China). Antes de mostrar, listar
  os elementos da arte original e conferir que todos estão no recorte. Caixa alta e estreita pede abrir
  mais do que caixa larga. (G36)
- **Colagem ou print com vários elementos** (perfis de redes, telas, cards): mostrar a colagem INTEIRA,
  centralizada na caixa, com o fundo da própria arte borrado e estendido em volta (bordas misturadas).
  Não recortar elementos pra encher a caixa e não passar no Flow (ele troca números e letras). (G40, CazéTV card 6)
- **Recorte de slide que pega texto da arte** (a linha de cima, a faixa): apagar o resto de texto no fundo
  da própria arte (retângulo da cor do fundo) ou começar o recorte depois dele. Conferir a borda de cima e a
  de baixo da foto no print depois de mover a imagem. (Ferrari card 2, 08/12)
- **Nunca dizer "o original já vem cortado" sem abrir o slide original** e conferir. (G40)
- Recorte de saída do Flow fica **dentro da área da arte original** (`flow_area`/`flow_box`). O outpaint
  das laterais deixa emendas verticais e às vezes inventa figuras: abrir mais exige limpar no Flow antes. (L018, L022)

## 7. CTA (último card)
- **Padrão desde 12/12/2026 (vai pronto na skill, v2.10: o novo_carrossel.py cria o card):** sócios de jaqueta vermelha (`assets/cta_padrao.jpg`),
  "Quer ajuda para fazer o Marketing da sua empresa se destacar?", "Clique no link dos comentários e agende uma"
  e "demonstração gratuita." sozinho na caixa vermelha, na linha de baixo (SKILL.md §2b). O resto desta seção
  vale quando ele pedir o CTA do próprio post.
- O CTA é um **card tweet comum**: cabeçalho, texto, foto. (P33, L016)
- **Foto = arte do CTA do próprio post, com TODO o texto tirado no Flow** (caixas, chamada, "link da
  bio", logo), sem mudar rosto, roupa, fundo nem marcas que já existiam (ex.: rabiscos nos olhos). (P33, China 08/12)
- **Texto vai para o card:**
  - frase de apoio do CTA original em parágrafo normal (Inter 34), quando houver ("Em 30 dias, a V4
    estrutura seu comercial para os próximos 4 anos.");
  - linha de ação **numa linha só**: "Clique no link da descrição para/e ..." (post do YouTube: "link da
    descrição", não "link da bio"). Inter 700 36, branca; baixar até 34 se passar de 920 px. (G33)
- **Frase de ação longa demais pra uma linha** (mais de ~50 letras, ex.: "Clique no link da descrição e
  agende uma demonstração gratuita."): o trecho em destaque desce pra linha de baixo, alinhado à
  esquerda. Nunca letra abaixo de 32 nem cortar a frase da V4. O build faz isso sozinho. (CazéTV 08/12)
- **Caixa vermelha só no trecho da ação ou da oferta** ("receber o Muse.", "blinde suas vendas."), não
  na frase inteira. Caixa #E50915, cantos 12, padding 4/14/7/14. (P35, P36)
- **CTA igual ao de outro carrossel** (mesma oferta e mesma arte dos sócios): reaproveitar o `up_cta.jpg` já
  limpo (copiar pra `flow_2k/` do carrossel novo). (Ferrari 08/12, reaproveitou o da CazéTV)
- Foto do CTA fica maior que nos outros cards (o texto é curto) e segue as regras de enquadramento.
  Arte do CTA da V4 costuma ser vertical: tirar o texto e já abrir no Flow (§6) para caber na caixa larga
  com folga.

## 7b. Cabeça inteira e foto sem resto da arte (v2.9, G54 + P54, Neymar x Santos)
- Toda pessoa principal entra com a cabeça inteira e folga acima (cabelo, boné, lenço, coroa dentro da
  caixa). Caixa larga e baixa que não comporta: abrir a foto pra cima no Flow (`canvas_abrir.py`), nunca
  cortar o topo da cabeça. Conferir na `previa_recortes.jpg` ANTES da máscara e no screenshot depois.
- Nenhuma foto do slide vai crua pro board, nem como provisória enquanto o Flow não sai: a moldura fica
  cinza até a máscara. Número grande, título, logo, etiqueta e faixa da arte da V4 saem no Flow.
- Post panorâmico (foto atravessando dois slides): a emenda entre os fundos dos slides vira linha dura.
  Pedir no prompt pra unificar o fundo ("remove the hard vertical line where two tones meet").

## 8. Fluxo com o dono da skill
- **Processo fixo card por card** (`06_PROCESSO_POR_CARD.md`) antes de mostrar qualquer board: o dono da skill
  não deveria ter que apontar foto que não bate com o texto, cabeça cortada ou imagem fechada.
- **Um post por vez**; aplicar ajuste só quando ele mandar.
- **Antes de aplicar ajuste, listar os boards do arquivo**: ele apaga e duplica boards (a V1 da China e a
  V2 do Muse sumiram). Aplicar no que existe e dizer o que não existe mais.
- Ajuste num card: re-rodar só aquele card (`--so`), pra não desfazer o que ele reenquadrou nos outros.
- Ajuste pedido num board vale para a cópia dele (ex.: V2 com outro perfil), se ela existir.
- Imagem que ele cola no chat **não chega como arquivo**. Procurar em `Pictures\Screenshots` e
  `Downloads` pelo horário (o print costuma estar lá) antes de dizer que não tem.
- Sempre conferir no **screenshot do card** (e no arquivo exportado), não só nos números.
- Exportar só quando ele pedir (ver `04_PEN.md`); depois de qualquer ajuste, o export antigo fica
  desatualizado e isso tem que ser dito.
