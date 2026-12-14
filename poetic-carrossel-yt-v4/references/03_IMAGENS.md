# 03 · Imagens: de onde vêm, como recortar, como subir a resolução

## 1. Ordem das fontes (M37, pedido do dono da skill em 06/12/2026)
1. **Arte do próprio card** da V4, recortada sem o logo, o texto e a faixa vermelha.
2. **Arte de outro card do mesmo post**, se o card não tiver arte aproveitável.
3. **og:image da matéria** que é a fonte do fato. Usar `buscar_imagens.py og` e anotar "conferir uso"
   no README.
4. **Wikimedia Commons** com licença livre. Usar `buscar_imagens.py commons`; ex.: Planalto/Stuckert
   CC BY 2.0. Escrever autor e licença no README.

Card que ficou com busca externa: escrever o MOTIVO na tabela do README. Casos já vistos:
- O card é vídeo. Ex.: corte do Fernando numa janela vertical de ~330 px, nada cobre o quadro largo.
  Baixar o vídeo (vai junto no `baixar_slides.py`) e olhar os quadros antes de desistir.
- A arte fica atrás dos cartões de texto. Ex.: card 8 do China, com só ~280 px livres.

## 2. Configurar a foto no `carrossel.json`
```json
"foto": {"nome": "binoculo", "src": "ref_DgLmxdaEY9T/slides/03.jpg", "box": [595,380,1080,800],
         "valign": "center", "cx": 0.5, "cy": 0.55, "altura": 404,
         "origem": "v4: card 3", "rostos": [[580,360,1120,874,"cabeça"]]}
```
- `src`: relativo a `carrosseis/`. Slides da V4 em `ref_<codigo>/slides/NN.jpg`; externas em
  `v4_<slug>_tweet/fontes/`.
- `box`: [x0, y0, x1, y1] no slide. Tirar logo (capa: o logo fica em cima, então y0 ≥ 150), texto,
  faixa e cantos escuros.
- `cx`/`cy`: onde o recorte cai dentro do box (0 = esquerda/topo, 1 = direita/base). Usar `cy` 1,0
  quando o assunto está embaixo (navios, sertão).
- `valign`: só pro canvas do Flow; "bottom" deixa a faixa cinza em cima pro Flow completar o céu.
- `altura`: vem do build (`recortar.py --alturas`).
- `rostos`: caixas em coordenadas do canvas 1920×1080 do Flow, pra conferência lado a lado.

Armadilhas de recorte já vistas:
- A capa pegou o logo da V4: box abaixo do logo.
- O recorte cortou a vela da jangada: ajustar `cy`.
- O card 9 ficou com canto escuro e o aperto de mão cortado: box (150,0,1080,575) e `cy` 0,5.

Conferir sempre no screenshot do card, não só no arquivo.

## 3. Quando a foto está mole
O `recortar.py` mede quanto a foto foi ampliada no card 1x (920 / largura do recorte; era 956 até a margem 80):
- até 1,0: ok;
- de 1,0 a 1,3: Flow recomendado;
- acima de 1,3: MOLE, Flow obrigatório (G28).

Slide do IG já vem comprimido em 1080, então qualquer ampliação aparece. Padrão: passar todas no Flow.

## 4. Upscale idêntico no Flow (G28)
Entrada (`canvas_flow.py`): a foto com o box, encaixada em 1920×1080, cinza #808080 onde falta quadro.
O Flow (Nano Banana 2.1) devolve 2752×1536 alinhado com a entrada: o cinza vira outpaint e o resto
fica igual, só mais nítido.

**Prompt base:** preencher os colchetes e listar o que há na imagem. Quanto mais itens listados, menos
o modelo inventa.
```
Upscale this exact image to high resolution. Keep it IDENTICAL: same composition, framing, colors,
lighting, textures, [same faces and expressions / the same two men with exactly the same faces,
expressions, hair, suits ...], [objetos principais] and every detail exactly where they are.
Do not add, remove, restyle or reinterpret anything[, do not change any face].
[FRASE DO CINZA impressa pelo canvas_flow.py]: fill them by naturally continuing the scene
([o que continua em cada lado]), with no new people, text or logos.
Only increase resolution and sharpness.
```
- Sem cinza: tirar a frase do cinza e fechar com "Only increase resolution and sharpness, like a clean
  high-quality aerial photograph".
- Mapa ou gráfico: "same position, size and shape of every state ... Do not add, remove, move ...
  with crisp clean borders".
- Navio com letreiro: "keep any lettering on the ship as it is".

**Conferência** (`conferir_upscale.py`, obrigatória):
- Alinhamento: escala 1,0, dx 0, dy 0 e corr ≥ 0,90 (China: 0,90 a 0,985).
  - De 0,85 a 0,90: olhar com lupa.
  - Abaixo de 0,85: refazer com prompt mais fechado.
- Rostos: abrir `comparacao_rostos.jpg` e olhar par por par: traço, olhos, boca, cabelo.
- Outpaint: nada de gente, texto, logo ou bandeira nova. A bandeira tem que continuar a mesma.
- Recorte final (`recortar.py --de flow`): fator ≤ 1 em todas.

**Não vale para pintura ou obra de arte** (G08 do arquivo de erros: scan original, nunca IA). Fotos de
imprensa e artes da V4 podem.

## 7. Post panorâmico e foto pequena dentro de moldura (v2.9, Neymar x Santos)
- Alguns posts da V4 são panorâmicos: a foto passa da borda de um slide pro próximo (Neymar entre os
  cards 2 e 3 e entre 4 e 5). Juntar os dois slides em 2160×1440 (`fontes/pan_NN_MM.jpg`, cada slide
  redimensionado pra 1080×1440 antes) e recortar a foto dali, inteira. A emenda dos fundos vira linha
  dura: tirar no Flow.
- Slide que é vídeo (card 2) ou foto miúda dentro de outra moldura: a mesma foto quase sempre está na
  matéria do fato em 1200 px ou mais (og:image). Buscar antes de ampliar.
- Toda foto passa pelo Flow (P54) e pela prévia dos recortes (G54) antes da máscara.
