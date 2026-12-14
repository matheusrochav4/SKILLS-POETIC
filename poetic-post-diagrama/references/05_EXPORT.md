# 05 · Export e pasta de aprovação (só com ok do dono da skill)

`<aprovacao>` = pasta `aprovacao` do config (`configurar.py --mostrar`; no computador do dono da skill, a Área de
Trabalho). `<specs da série>` = `<pasta do .pen>/poetic_diagrama/<serie>`.

1. **Destino pen.dev**, num execute:
   ```js
   eval(ReadAsset("poetic_diagrama/builder_1080.js"));
   Print(EXPORT(["<board C01>","<board C02>"], "<aprovacao>/<pasta>/_raw"));
   ```
   Isso grava `cascata/poetic_diagrama/export_map.json` (id do card → post e lâmina) e os PNG
   1080×1080 (scale 1) com nome = id.
   **No máximo 3 boards por execute:** 10 de uma vez estourou o tempo do pen.dev ("timed out after
   55000ms", 07/12/2026). O 1º lote sem o 3º argumento; os seguintes com `EXPORT([...], dir, true)`,
   que soma ao mapa do lote anterior.
   **Destino Artlab:** `py -3 -I scripts/montar.py exportar <board> --estado <COD> --pasta "<aprovacao>/<pasta>/_raw"`
   (um post por vez; grava o `export_map.json` e os PNG).
   **Destino Figma:** `montar.py exportar <board,board> --pasta "<aprovacao>/<pasta>/_raw"` grava o plugin; no Figma,
   rodar POETIC montar (seleciona os Slides e renomeia pro id), exportar a seleção em PNG 1x pra `_raw` e colar o
   resultado da janela em `montar.py mapa '<JSON>'`.
2. Organizar:
   ```
   py -3 -I scripts/organizar_aprovacao.py "<aprovacao>/<pasta>/_raw" "<aprovacao>/<pasta>" "<specs da série>"
   ```
   Uma pasta por post, `<COD> - <título>`, com:
   - `cards/<COD>_NN - rotulo.png` (a V2 como `_NN_V2`);
   - `descricao do post.txt` e `checagem dos cards.txt`;
   - `visao geral.jpg`.

   Na raiz, `00 - LEIA PARA APROVAR.md`. O script recusa PNG fora de 1080×1080 e só apaga o `_raw` se
   tudo bateu.
3. **Abrir a visão geral de cada post** e pelo menos 1 card inteiro por formato antes de dizer pronto.
4. **A pasta vale pra versão exportada.** Se o board mudar depois, avisar que a pasta ficou
   desatualizada e exportar de novo quando ele pedir.
