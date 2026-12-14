# CHANGELOG · POETIC POST FRASE

## v1.2.0 · 2026-12-14 · minor
- Destino das artes: pen.dev, Figma ou Artlab, escolhido na 1ª execução (`configurar.py --pasta destino=...`). O mesmo JS do pen.dev roda nos três pela pasta `destinos/` (cópia de `_SKILL YT/_POETIC_DESTINOS`): Figma por um plugin local (POETIC montar, qualquer plano; o MCP do Figma no Starter trava por limite de chamadas), Artlab pelo MCP com estado entre os passos e medidas reais. `destinos/DESTINOS.md`.
- `checar_skill.py` testa os destinos: pen.dev simulado e o plugin num Figma falso que imita as regras da Plugin API.
- `frase.py build` manda pro destino (Artlab grava os ids sozinho); `ids` aceita o JSON da janela do plugin; `export-js` exporta no Artlab e prepara a seleção no Figma; `entregar` aceita o id do Figma com "-".

## v1.1.0 · 2026-12-14 · minor
- L006 roi-cortes-virais inteira vai junto (pedido do dono da skill 14/12, área processo)

## 1.0.0 · 2026-12-14 · nascimento
- Skill criada a partir dos blocos Q01 a Q05 (Dener Lippert e Flávio Augusto) e da entrega de 08/12 em CARDS FRASE\DENER.
- `frase.py`: novo, transcrever, usar-transcricao, localizar (tempo + fala original + fidelidade), checar (largura com a
  Inter, palavra sozinha, travessão, descrição), build (bloco + descrição no pen.dev do zero), ids, export-js, entregar
  (PNGs, transcrições, 00 - ONDE ACHAR CADA FRASE.txt, descrição), etapas.
- Portátil: `configurar.py` com config por computador; nenhuma pasta suposta.
- Vai junto: a skill `roi-transcrever` inteira (`junto/roi-transcrever`) e a régua viral da `roi-cortes-virais`
  (`references/02_REGUA_VIRAL.md`). Lições L001 a L005.
