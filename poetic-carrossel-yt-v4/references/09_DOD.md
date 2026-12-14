# 09 · Definition of Done

Só dizer "pronto" com todas marcadas. Item que não se aplica: escrever por quê no relatório.
As regras por trás de cada item estão em `00_DESIGN.md`.

## D0 · Etapas (v2.9, L048)
- [ ] `configurar.py --mostrar` configurado neste computador (1ª execução: perguntado à pessoa, não escolhido)
- [ ] `etapas.py CFG` rodado no início e as etapas copiadas pro TodoWrite
- [ ] `etapas.py CFG --ate mostrar` sem pendência antes de mostrar o board
- [ ] `etapas.py CFG --ate entregar` = "TUDO OK pra entregar" antes do relatório (linha colada nele)

## D1 · Coleta
- [ ] Slides, vídeos de card e meta.json em `ref_<codigo>/`
- [ ] Cada slide aberto e lido (texto, faixa, nota à mão, texto dentro da arte)

## D2 · Texto
- [ ] Mesmos textos da V4, card por card; nenhum fato ou número mudado; mudanças no README
- [ ] Negritos iguais aos do post original (títulos, trechos, chamadas da faixa) (M40)
- [ ] Capa com h + subtítulo da legenda conferido contra o conteúdo
- [ ] Todo card com foto termina em " >", menos o CTA
- [ ] Sem travessão, aspas curvas, crase e maiúsculas certas
- [ ] Nenhuma palavra sozinha na última linha no screenshot
- [ ] Corpo ≥ 32 px em todos os cards; card com mais de ~380 caracteres foi dividido (até 10 cards) (P34)

- [ ] `checar_datado.py` rodado; o que envelhece foi proposto ao dono da skill em versão atemporal

## D3 · Grid e cabeçalho
- [ ] Todo card 1080×1080, margem 80 nos 4 lados (P32, L021)
- [ ] Cabeçalho do canal no YouTube (avatar sem anel, nome Roboto, selo do YouTube, @ conferido), sem contadores (M41)
- [ ] Título da capa grande (70 px, como o Muse)
- [ ] Nenhuma linha passa de 920 px

## D4 · Fotos
- [ ] Ordem M37 seguida; externa só com motivo no README
- [ ] Toda "Foto" com fill_container: 920 de largura, termina em y = 1000 (L026)
- [ ] Toda foto com ~380 px de altura ou mais (G29)
- [ ] Nenhuma foto ampliada mais de 1,0x no card sem Flow; nada "Flow pendente" (G28, G30)
- [ ] Cada foto mostra o exemplo do texto do card, não o tema geral (G30)
- [ ] Capa: protagonista grande e centralizado pelo corpo, fonte de maior resolução (G31)
- [ ] Assunto inteiro: nenhuma cabeça, rosto, pescoço, tela ou topo de produto cortado; folga em cima (G29, G32, G34)
- [ ] Nada encostando na borda da foto (logo, palavra, personagem) (G32)
- [ ] Sem logo, texto, faixa ou canto escuro do card original dentro da foto
- [ ] `previa_recortes.jpg` aberta antes da máscara: cabeça inteira com folga em todo card (G54)
- [ ] Nenhuma foto crua no board em momento nenhum (moldura cinza até o Flow sair) (P54)
- [ ] Post panorâmico: sem emenda dura de fundo entre slides
- [ ] Caixa abaixo de 350 px com pessoa: cabeça inteira com folga e ombros visíveis; se não couber, abrir as laterais da foto (L044).

## D4b · Processo por card (06_PROCESSO_POR_CARD.md)
- [ ] "mood" do carrossel escrito no carrossel.json antes de escolher fotos
- [ ] Todo card: o que o texto mostra x o que a foto mostra, e bate (objeto específico, não só o tema ou o lugar) (G37, G38)
- [ ] Foto que não batia: procurada no post, oficial, matéria e Commons, nessa ordem; o que foi achado e por que não serviu está no README
- [ ] Achada em baixa: upscale no Flow; não achada: gerada no Flow no mood, 2 opções, sem rosto real e sem texto
- [ ] Recorte a partir da imagem inteira, com a lista de elementos conferida (G36)
- [ ] Fotos em máscara (mascara.py)
- [ ] auditoria_fotos.jpg aberta card por card; tabela "Auditoria das fotos" no README
- [ ] `nitidez.py --cfg` rodado: nenhuma foto com ampliação EFETIVA acima de 1,0 sem Flow (og:image de 1280 px pode estar pixelada)
- [ ] Foto que é frame de vídeo (og de matéria sobre vídeo viral, print de Reels): restaurada no Flow mesmo que o nitidez.py passe, e olhada em 100% (sem borrão de movimento nem blocos de compressão) (L036/G43)
- [ ] `nitidez.py --cfg` sem nenhum "FLOW PADRÃO" sobrando (foto < 2000 px efetivos que não passou pelo Flow)
- [ ] Cada resultado do Flow olhado procurando texto/logo inventado; se houver, fora do recorte e anotado no README
- [ ] Foto mostra o objeto EXATO da frase (modelo, pessoa, momento), não um parecido (Ferrari card 3: Purosangue, não 488)
- [ ] Colagem do slide remontada (`colagem.py`): sem canto arredondado nem borda branca dentro da caixa, nenhum painel cortado
- [ ] Depois de qualquer troca de texto no board: print do card, nenhuma linha passando da margem
- [ ] Nenhum rosto real ampliado ou aberto no Flow a partir de quadro minúsculo; foto de divulgação no lugar
- [ ] Depois do negrito: nenhum espaço antes de vírgula ou ponto (o negrito.py corrigido não faz mais isso; conferir no print)

## D5 · CTA
- [ ] CTA padrão da skill no último card ("link dos comentários" + "demonstração gratuita." na caixa vermelha, foto `assets/cta_padrao.jpg`), salvo pedido em contrário
- [ ] CTA é card tweet: cabeçalho, texto, foto (P33)
- [ ] Foto = arte do CTA da V4 sem nenhuma letra (limpa no Flow), rostos e marcas iguais
- [ ] Frase de apoio do CTA no texto; linha de ação numa linha só, "link da descrição" (G33)
- [ ] Caixa vermelha #E50915 só no trecho da ação/oferta (P35, P36)
- [ ] Pessoa e personagem da foto do CTA inteiros o bastante (personagem inteiro, pessoa até o peito) (G33)

## D6 · Flow ou outro provedor (`11_PROVEDORES_IMAGEM.md`)
- [ ] Provedor de cada foto anotado no README; provedor que cobra só com ok e custo dito antes; Magnific só se ele pediu
- [ ] Saída de outro provedor importada com `importar_imagens.py` (sem esticar; flow_outpaint quando não alinha)
- [ ] conferir_upscale.py: escala 1,0, dx 0, dy 0, corr ≥ 0,90 em todas (ou conferência no olho, quando a entrada foi reduzida no canvas)
- [ ] Rostos olhados par por par (comparacao_rostos.jpg)
- [ ] Outpaint sem gente, texto, logo ou bandeira nova; recorte dentro da área da arte original (L018, L022)
- [ ] Recorte final com fator ≤ 1 em todas
- [ ] Flow deixado no padrão (Agente desligado, Imagem 16:9, Nano Banana 2.1; o 3 dá limite de uso)
- [ ] Foto aberta no Flow: `canvas_abrir.py --aplicar` rodado (flow_outpaint), senão a máscara recorta só a área antiga

## D7 · pen.dev
- [ ] Board "<tema> V4 · formato tweet" abaixo do último board POETIC; ids no `carrossel.json` e no `10_CASOS.md`
- [ ] Screenshot de TODOS os cards olhado (layout inteiro, nada vazando, foto certa no card certo)
- [ ] Salvo (`mcp__pencil__save`)

## D8 · Entrega
- [ ] README completo (textos, mudanças, tabela de imagens, upscale)
- [ ] Export só com ok; se exportou: PNG 1080 + PDF na pasta do Desktop, conferidos (`04_PEN.md`)
- [ ] Memória + log da wiki
- [ ] Linha "Conferência de erros: ..." no relatório (09_DOD + o `erros_md` do config, se houver)
- [ ] Ajuste novo do dono da skill registrado (registrar_erro.py + registrar_licao.py)
