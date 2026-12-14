# CHANGELOG · POETIC - Carrossel YT V4

## v2.11.0 · 2026-12-14 · minor
- Destino das artes: pen.dev, Figma ou Artlab, escolhido na 1ª execução (`configurar.py --pasta destino=...`). O mesmo JS do pen.dev roda nos três pela pasta `destinos/` (cópia de `_SKILL YT/_POETIC_DESTINOS`): Figma por um plugin local (POETIC montar, qualquer plano; o MCP do Figma no Starter trava por limite de chamadas), Artlab pelo MCP com estado entre os passos e medidas reais. `destinos/DESTINOS.md`.
- `checar_skill.py` testa os destinos: pen.dev simulado e o plugin num Figma falso que imita as regras da Plugin API.
- SKILL.md §1b: todo JS de montagem (build, ajustar, medir, negrito, máscara, revisão) roda por `destinos/destino.py rodar`; export e PDF por `destino.py exportar --pdf-de-pngs`.
- 04_PEN e 05_FLOW sem caminho deste computador; `scripts/sedaAZ0ZM` (sobra de sed) apagado.

## v2.10.0 · 2026-12-13 · minor
- L051 Skill portátil: não supor que nenhuma pasta existe (teste de computador novo, área PROCESSO); DoD: D0: configurar.py --verificar dá PRONTO antes do 1º carrossel; checar_skill sem caminho fixo

## v2.9.2 · 2026-12-13 · patch
- L050 1ª execução pergunta onde gerar e fazer upscale (Neymar x Santos, área PROCESSO); DoD: D0 configuracao

## v2.9.1 · 2026-12-13 · patch
- L049 Imagens em qualquer provedor (Flow, MCP, API ou manual) (Neymar x Santos, área IMAGEM); DoD: D6 provedor

## v2.9.0 · 2026-12-13 · minor
- L048 Etapas travadas pelo etapas.py (nenhum passo pulado) (Neymar x Santos, área PROCESSO); DoD: D0 etapas

## v2.8.8 · 2026-12-13 · patch
- L047 Máscara só depois do Flow (nenhuma foto crua, nem provisória) (Neymar x Santos, área IMAGEM); DoD: Nenhuma foto do board sem up_<nome>.jpg

## v2.8.7 · 2026-12-12 · patch
- L046 Um parágrafo por caixa de texto (virginia_defante, área pen)

## v2.8.6 · 2026-12-12 · patch
- L045 Flow: conferir mãos e braços (cimed_canetinha, área flow)

## v2.8.5 · 2026-12-12 · patch
- L044 Caixa baixa: pessoa inteira, abrir os lados (virginia_defante, área imagens); DoD: D|Caixa abaixo de 350 px com pessoa: cabeça inteira e ombros visíveis

## v2.8.4 · 2026-12-10 · patch
- L043 Respiro na capa, pessoas juntas, conversa de verdade (cimed_toguro, área imagens)

## v2.8.3 · 2026-12-10 · patch
- L042 Card de vídeo: quadro 4K da fonte no YouTube (cimed_toguro, área imagens)

## v2.8.2 · 2026-12-09 · patch
- L041 CTA aponta pro link dos comentários (China Nordeste V2 (qmOzY), área TEXTO); DoD: CTA diz 'link dos comentários' e a linha mede <= 920 px

## v2.8.1 · 2026-12-08 · patch
- L040 CTA mudado: medir a linha contra 920 (Muse V4, área TEXTO)

## v2.8.0 · 2026-12-08 · minor
- L039 Foto de slide é ponto de partida; card longo vira dois (Virginia x Defante v2.7, área IMAGEM)

## v2.7.1 · 2026-12-08 · patch
- L038 Config sem negrito: revisar_board avisa (Virginia x Defante v2.7, área TEXTO)

## v2.7.0 · 2026-12-08 · minor
- L037 Nenhuma foto crua no board: Flow padrão, colagem remontada, objeto exato, texto inventado (Ferrari MCs v2.6, área IMAGEM)

## v2.6.7 · 2026-12-08 · patch
- L036 Frame de vídeo vai pro Flow mesmo com px de sobra (Ferrari MCs v2.6, área IMAGEM); DoD: card com foto vinda de vídeo: restaurada no Flow (up_*.jpg) e olhada em 100%

## v2.6.6 · 2026-12-08 · patch
- L035 Teste do processo no Ferrari MCs (Ferrari MCs (DXNQZcNkeVq), área processo); DoD: Bordas das fotos conferidas no print depois de mover; fato não confirmado avisado

## v2.6.5 · 2026-12-08 · patch
- L034 Cena gerada crível (CazéTV (DMGlq_OxOjl), área flow); DoD: Imagem gerada com cena crível

## v2.6.4 · 2026-12-08 · patch
- L033 Texto atemporal (CazéTV (DMGlq_OxOjl), área texto); DoD: checar_datado rodado e proposta atemporal aprovada

## v2.6.3 · 2026-12-08 · patch
- L032 Colagem inteira com fundo estendido (CazéTV (DMGlq_OxOjl), área imagem); DoD: Colagens inteiras; cortes conferidos contra o slide original

## v2.6.2 · 2026-12-08 · patch
- L031 Resolução efetiva, não largura em pixels (CazéTV (DMGlq_OxOjl), área imagem); DoD: nitidez.py --cfg sem nenhuma foto acima de 1,0 efetivo

## v2.6.1 · 2026-12-08 · patch
- L030 Teste do processo por card na CazéTV (CazéTV (DMGlq_OxOjl), área processo); DoD: Nenhum rosto real reconstruído no Flow a partir de quadro minúsculo

## v2.6.0 · 2026-12-08 · minor
- L029 Processo fixo de foto, card por card (Muse e China Nordeste, área processo); DoD: auditoria_fotos.jpg olhada card por card antes de mostrar o board

## v2.5.1 · 2026-12-08 · patch
- L028 Foto em máscara: o dono da skill reenquadra no pen.dev (China Nordeste (DgLmxdaEY9T), área pen); DoD: Toda Foto em máscara (frame Imagem dentro, clip), enquadramento inicial igual ao do recortar

## v2.5.0 · 2026-12-08 · minor
- L027 Regras gerais de design consolidadas (00_DESIGN.md) (Muse (DglSpH7EcFP) e China Nordeste (DgLmxdaEY9T), área processo)

## v2.4.3 · 2026-12-07 · patch
- L026 Foto com tamanho fixo escapa da margem nova (Muse (DglSpH7EcFP), área pen); DoD: Antes do export: toda Foto com bounds 920 de largura e terminando em y=1000

## v2.4.2 · 2026-12-07 · patch
- L025 Capa com o personagem grande e centralizado (Muse (DglSpH7EcFP), área imagem); DoD: Capa: protagonista ocupa a caixa e está centralizado pelo corpo

## v2.4.1 · 2026-12-07 · patch
- L024 CTA com a chamada em caixa vermelha (Muse (DglSpH7EcFP), área texto); DoD: Card de CTA: chamada em caixa vermelha e maior que o corpo

## v2.4.0 · 2026-12-07 · minor
- L023 Negrito do post original nos cards tweet (Muse e V2 Dener (07/12/2026), área texto); DoD: negritos iguais aos do post da V4; nenhuma linha acima de 920 px

## v2.3.1 · 2026-12-07 · patch
- L022 Recorte do Flow volta à região da foto original (Carnaval 2026 e outros (07/12/2026), área imagem); DoD: foto depois do Flow com o mesmo enquadramento de antes

## v2.3.0 · 2026-12-07 · minor
- L021 Margem 80 nos 4 lados do card tweet (os 11 tweet (07/12/2026), área grid); DoD: margem 80 nos 4 lados; nenhuma foto abaixo de ~220 px; card sem espaço = só texto

## v2.2.1 · 2026-12-07 · patch
- L020 Nenhuma foto mole fica pendente; foto ilustra o exemplo do card (Muse (DglSpH7EcFP), área imagem); DoD: D? nenhuma foto acima de 1,0x no card sem Flow; cada foto conversa com o exemplo do texto

## v2.2.0 · 2026-12-07 · minor
- L019 Quebrar em até 10 cards antes de encolher a letra (muse, área texto); DoD: D4|Nenhum corpo de texto abaixo de 32 px; card com mais de ~380 caracteres é candidato a dividir

## v2.1.2 · 2026-12-07 · patch
- L018 flow_box: usar só o miolo da saída do Flow (muse, área flow)

## v2.1.1 · 2026-12-07 · patch
- L017 Foto mínima 380 px (muse, área pen); DoD: D4|Nenhuma foto abaixo de ~380 px de altura no card

## v2.1.0 · 2026-12-07 · minor
- L016 CTA no formato tweet (muse, área texto); DoD: D2|CTA em formato tweet: chamada no texto, arte da V4 sem texto como foto

## v2.0.3 · 2026-12-07 · patch
- L015 JSON do IG sem width/height (10 posts V4 dez/2026, área coleta)

## v2.0.2 · 2026-12-07 · patch
- L014 CTA = card final do proprio post da V4 (10 posts V4 dez/2026, área imagens)

## v2.0.1 · 2026-12-07 · patch
- L013 Foto vertical entra contida (CazeTV, Cimed, Virginia, área imagens)

## v2.0.0 · 2026-12-07 · major
- L012 Cards em 1080x1080 (10 posts V4 dez/2026, área pen); DoD: D9|Todo card 1080x1080; nenhuma foto abaixo de ~240 px; --medir depois de --ajustar

## v1.0.0 · 2026-12-06 · major
- Skill criada a pedido do dono da skill, a partir dos carrosséis Muse (DglSpH7EcFP) e China Nordeste (DgLmxdaEY9T).
- Pipeline em 9 passos; carrossel.json como fonte única; scripts de coleta, build do pen.dev, recorte, canvas e conferência do Flow.
- Lições L001 a L011 (inclui M37 e G28 do arquivo de erros).
