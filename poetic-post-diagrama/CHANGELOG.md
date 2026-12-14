# CHANGELOG · POETIC - POST DIAGRAMA

## v1.4.0 · 2026-12-14 · minor
- Destino das artes: pen.dev, Figma ou Artlab, escolhido na 1ª execução (`configurar.py --pasta destino=...`). O mesmo JS do pen.dev roda nos três pela pasta `destinos/` (cópia de `_SKILL YT/_POETIC_DESTINOS`): Figma por um plugin local (POETIC montar, qualquer plano; o MCP do Figma no Starter trava por limite de chamadas), Artlab pelo MCP com estado entre os passos e medidas reais. `destinos/DESTINOS.md`.
- `checar_skill.py` testa os destinos: pen.dev simulado e o plugin num Figma falso que imita as regras da Plugin API.
- Portátil: `configurar.py` (config em ~/.config/poetic_post_diagrama), `sync_builder`, `novo_post` e `organizar_aprovacao` sem caminho fixo; capas dos materiais em `assets/materiais`; `INSTALAR.md`; `empacotar.py` (sem `artlab/casos`); arquivo de erros opcional (`erros_md`).
- `scripts/montar.py post|exportar|mapa`: o mesmo spec JSON monta no pen.dev, no Figma ou no Artlab (brand book ligado), com FINALIZE e AUDIT.
- `artlab/`: scripts da série C e da Valley 26 foram pra `artlab/casos/` (não vão no pacote); `apagar.mjs` e `lint.mjs` recebem o documento; `artlab/desenhos.mjs` (biblioteca de desenhos) e `templates/artlab_post_exemplo.mjs` entram na skill.
- `checar_skill.py`: portabilidade e ponta a ponta num config temporário.

## v1.3.3 · 2026-12-10 · patch
- L014 Zerar o lint do Artlab sem mudar o visual (C01 a C10, D06, área ARTLAB)

## v1.3.2 · 2026-12-10 · patch
- L013 Cópia fiel do pen.dev no Artlab (C01 a C10 (Dener 2024), área ARTLAB); DoD: lâmina copiada do pen.dev comparada pixel a pixel com a original

## v1.3.1 · 2026-12-10 · patch
- L012 Série antiga refeita com a edição nova (C01 a C10 (2024), área ROTEIRO)

## v1.3.0 · 2026-12-10 · minor
- L011 Brand book V4 no construtor + série D completa (D01 a D10, área MARCA)

## v1.2.0 · 2026-12-10 · minor
- L010 Montagem no Artlab + livro em vetor (D01 (Cientista do Marketing 2024), área MONTAGEM)

## v1.1.1 · 2026-12-07 · patch
- EXPORT em lotes (até 3 boards por execute) com `juntar` somando ao mapa; 10 boards de uma vez estourou o tempo do pen.dev no export do pacote do Cientista.

## v1.1.0 · 2026-12-07 · minor
- Etapa de estudo da fonte virou parte da skill (pedido do dono da skill: documentar o processo inteiro, do livro aos posts).
- `scripts/estudar_fonte.py` (extrair: texto por página, figuras com página, páginas, índice rascunho; recortar: fórmula em texto). Testado no Cientista: 28 figuras, fórmula do CAC recortada.
- `builder/estudo_folhas.js` (FOLHA: capa, figuras, pautas) no visual das folhas Livro 00 a 06; testado no pen.dev contra a folha Livro 01 (igual).
- `references/00_ESTUDO.md`, modelos `templates/estudo_exemplo_*.json`, sync e autoteste cobrindo o construtor novo.
- Framework para o time em `<pasta de estudos> - Do livro ao carrossel em diagrama (POETIC).md`.

## v1.0.0 · 2026-12-07 · major
- Skill criada a pedido do dono da skill a partir dos 10 posts do Cientista do Marketing (C01 a C10).
- Construtor nativo 1080×1080 (10 tipos de card), spec JSON por post, validador, auditoria, export e pasta de aprovação.
- Lições L001 a L009 (M17 a M35, P30, P31).
