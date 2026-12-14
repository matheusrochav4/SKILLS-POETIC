# 02 · Da fonte ao post: estudo, pauta, arco, checagem, descrição

## 1. Estudo da fonte
Pasta: `<estudos>\<fonte>\` (pasta estudos do config; modelo no computador do dono da skill: `cientista_do_marketing\`).
- `dados/<fonte>.pdf` e `dados/texto_paginas.json` (texto por página, pymupdf).
- `figuras/<página>.png`: cada diagrama com o nome = página do PDF. Ebook sem número impresso usa a
  página do PDF.
- Fórmula e tabela que são texto no PDF: recortar com pymupdf `page.get_pixmap(clip=...)`, achando a
  linha com `page.search_for("...")`.
- `INDICE.md`:
  - tabela de figuras (página, capítulo, conceito);
  - conceitos que estão só em texto;
  - pautas com o material do CTA;
  - armadilhas achadas (erro de conta, typo, termo trocado).

## 2. Pauta
- 1 conceito com 1 diagrama forte por post.
- Capa: afirmação que o diagrama prova ("Seu CAC é maior do que parece", "Todo cliente começa dando
  prejuízo"). Nunca pergunta (M33).
- Material rico do CTA: só os de `v4company.com/recursos/materiais-ricos`, o mais próximo do tema.
  Nunca ferramenta. Lacuna (não existe material do tema) fica anotada no INDICE.md.
- Série: cada post com um formato de miolo diferente do vizinho (M21). Opções:
  - **colunas**: comparação;
  - **bloco**: antes x agora, hoje x amanhã;
  - **lista**: passos, ganchos, critérios;
  - **fase**: etapas numeradas;
  - **diagrama repetido**: o mesmo desenho acendendo uma parte por card (ex.: matriz RFV, corpo do
    marketing, curva do cliente);
  - **barras**: dados por setor.

## 3. Arco (8 a 10 cards, M17)
| # | função | formato comum |
|---|---|---|
| 1 | capa: afirmação + diagrama | capa (desenho) |
| 2 | ideia: o conceito numa frase | frase |
| 3-5 | desdobramento e exemplo com número | o formato de miolo do post (colunas, bloco, lista, fase, diagrama repetido) |
| 6 | curiosidade ou virada (o que surpreende) | frase escura, em par com o vizinho |
| 7 | aplicação: o que fazer amanhã | lista ou bloco |
| 8 | síntese: a frase que fica (etiqueta vermelha) | frase |
| 9 | CTA: pergunta + material + "Link no primeiro comentário" | cta |
| 9 V2 | a mesma chamada com o cartão do material | cta_v2 (alt) |

O que a pessoa leva: algo novo (curiosidade, ótica nova sobre o que já sabia). Card sem aprendizado sai.

## 4. Checagem (vai no spec, campo `checagem`, e no board ao lado dos cards)
Uma linha por afirmação com número ou nome próprio:
- `OK · <o que o card diz> (p. N)`.
- `CORRIGIDO · <o que a fonte imprime> x <a conta certa> (p. N). Card usa <valor>`.
- `NOTA · <conta nossa ou leitura nossa sobre o exemplo da fonte>`.

Também conferir:
- **Conta refeita:** toda divisão, porcentagem e "X% a mais" refeita à mão (ex.: 47,87 / 26,60 =
  1,80).
- **Base da V4** (M33): dado sobre a V4 que a base de conhecimento mais recente não confirma vira regra
  sem número. Dado que ela contradiz sai. Hoje:
  - V1 a V4 é a grade do portfólio, então as fases do livro viram "Fase 1 a 4";
  - a sigla da casa é RFV;
  - nunca dizer que o cliente deve montar time interno.
- **Exemplos de gancho:** sem verbo no futuro e sem promessa.
- **Material do CTA:** o link existe em `v4company.com/recursos/materiais-ricos`.

## 5. Descrição (D12)
- Completa: ensina tudo o que o carrossel ensina, com a sensação de material rico. Mínimo de 400
  letras; os 10 do Cientista ficaram entre 1.400 e 1.900.
- As primeiras ~280 letras aparecem antes do "Ler mais": abrir com a afirmação da capa e o porquê.
- Termina com o link real do material (que também vai fixado no 1º comentário).
- Sem travessão. A nota de tamanho vai em `nota_descricao`.
