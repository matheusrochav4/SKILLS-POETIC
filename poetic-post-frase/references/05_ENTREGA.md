# 05 · Export e entrega (só com o ok da pessoa)

Pedido do dono da skill em 08/12/2026: um PNG por frase, as transcrições completas de onde as frases saíram e um TXT que
aponta onde cada frase está na transcrição.

## Passos
1. `frase.py export-js <bloco.json>` imprime o `Export(...)`: colar no execute do pen.dev. Sai um `<id>.png` de
   1080×1350 por Slide tweet em `<bloco>/_export/`.
2. `frase.py entregar <bloco.json> --de <bloco>/_export` grava em `<entrega>/<PASTA DA PESSOA>/`:
   - `<Nome> - <Evento> - NN.png` (RGB, 1080×1350, na ordem dos cards);
   - as transcrições do bloco (`Transcrição - ....txt`);
   - `00 - ONDE ACHAR CADA FRASE.txt`: por card, o texto do card, `Onde: [hh:mm:ss]` (+ até quando, se a fala
     atravessa linhas) com o nome da transcrição, e a **fala original** literal. Se o arquivo já existe (outras
     palestras da mesma pessoa), só a seção deste bloco (`### BLOCO <slug>`) é trocada ou acrescentada;
   - `<Nome> - <Evento> - descricao.txt`.
3. Abrir a pasta e conferir: número de PNGs, um PNG aberto, o índice com os tempos.

## Pasta de entrega
- `configurar.py --pasta entrega=<pasta>` (a do dono da skill: `<pasta de entrega>`).
- Subpasta da pessoa: `pessoa.pasta_entrega` no bloco.json (padrão: primeiro nome em maiúsculas, ex.: `DENER`).

## Exemplo de entrada do índice
```
Dener Lippert - MGA Day 05-10 - 02.png
  Card: Receita e nada é a mesma coisa. Preciso produzir margem.
  Onde: [00:23:23]  ·  Transcrição - Dener - MGA 05.10 - parte 1 (C4137).txt
  Fala original: "Dado que esse é o objetivo, eu não posso só produzir receita. Receita e nada, tanto faz, né?
  Receita e nada é a mesma coisa. Preciso produzir margem."
```
