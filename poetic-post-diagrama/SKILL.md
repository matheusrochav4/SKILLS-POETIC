---
name: poetic-post-diagrama
description: POETIC - POST DIAGRAMA. Cria posts de carrossel "conceito em diagrama" da V4 (post do YouTube / Instagram), 8 a 10 cards 1080×1080 montados no pen.dev, no Figma ou no Artlab (a pessoa escolhe; mesmo spec nos três), a partir de uma fonte (livro, material, aula, base de conhecimento). Cobre o processo inteiro: dissecar a fonte (texto por página, figuras com página, fórmulas recortadas, índice) e montar as folhas de estudo no pen.dev (capa e mapa, figuras por tema, pautas), extrair os conceitos e diagramas da fonte com página, escolher a pauta e o material rico do CTA, escrever o arco de aprendizado (capa com diagrama, ideia, desdobramento, exemplo, curiosidade/virada, aplicação, síntese, CTA), checar cada número contra a fonte e contra a base de conhecimento da V4, escrever a descrição completa, montar os cards com o construtor nativo 1080 (frase, duas colunas, bloco com rótulo, lista, fase, barras, diagrama livre, CTA texto e CTA visual do material), auditar, revisar como designer sênior e, só com ok, exportar e organizar a pasta de aprovação (cards, descrição, checagem, visão geral). Acionar quando o dono da skill pedir "post de diagrama", "carrossel conceito em diagrama", "POETIC post diagrama", "faz posts como os do Cientista do Marketing", "transforma esse conceito/livro em post", "estuda esse livro", "folhas de estudo do livro", ou pedir pra atualizar/melhorar esta skill.
---

# POETIC - POST DIAGRAMA

> **Antes de tudo: ler `LEIA_PRIMEIRO.md`** (contexto completo da skill) e olhar `exemplos/` (posts reais aprovados).

> Versão: ver `VERSION` · histórico: `CHANGELOG.md` · atualizar: §7.
> Nasceu em 07/12/2026 dos 10 posts do livro "O Cientista do Marketing Digital" (Dener Lippert),
> feitos de 05 a 07/12/2026 com o dono da skill. Cada regra veio de um ajuste dele (M17 a M35, D12, P30, P31
> no arquivo de erros). Objetivo: o dono da skill abrir o board e só escolher o CTA.

## 0. Regras de ouro (ler sempre)
1. **Peça única, sem citar a fonte no card.** Nada de "segundo o livro", página ou rodapé. A fonte fica
   só na checagem ao lado (M17).
2. **Todo número tem fonte e conta refeita.** Se a fonte erra a conta, o card usa a conta certa e a
   checagem registra (ex.: CAC R$ 47,80 impresso, conta dá 47,87).
   - Toda afirmação sobre a V4 é cruzada com a base de conhecimento mais recente (M33).
3. **Arco de aprendizado em 8 a 10 cards.**
   - Ordem: capa (afirmação + diagrama), ideia, desdobramento, exemplo, curiosidade/virada,
     aplicação, síntese, CTA do material rico.
   - O CTA sai em duas versões (texto e V2 visual) pro dono da skill escolher.
4. **Sistema visual fixo** (`references/01_SISTEMA.md`):
   - card 1080×1080, margens de 80 px, título de 54 px, nada abaixo de 24 px;
   - 1 ideia vermelha por card, etiqueta vermelha só na capa, na síntese e no CTA;
   - card escuro #280000 nunca sozinho;
   - números em Fjalla One.
5. **Cada post com um formato de miolo diferente do vizinho** (M21): duas colunas, bloco, lista,
   fase, diagrama repetido.
6. **Montar no pen.dev já em 1080×1080** (P30). Nunca converter imagem exportada.
7. **Revisar como designer sênior antes de mostrar** (P31): rótulo junto do conteúdo, metades
   equilibradas, nada colado em borda nem miúdo. Olhar card por card no print e no PNG exportado (o
   export pode recortar imagem diferente do print).
8. **Exportar só com ok.** Texto publicado sem travessão e sem palavra sozinha na última linha. HTML só
   local.
9. **Arquivo de erros (opcional) antes de entregar:** se o config tiver `erros_md` (no computador do dono da skill é o
   arquivo de erros (erros_md): seções 0, 9 e 10, mais M17 a M35, P30 e P31), ler e pôr a linha
   `Conferência de erros: ...` no relatório.
   - Ajuste novo pedido: `registrar_erro` do config (se houver) no mesmo dia e `registrar_licao.py` aqui.

## 0b. Primeira execução neste computador
1. `py -3 -I SC/configurar.py --verificar` (SC = pasta `scripts` desta skill). Faltou algo:
   `configurar.py --instalar [--trabalho "<pasta>"]` (cria `pen\Post YT V4.pen` vazio com o construtor e as capas
   dos materiais ao lado, `estudos\` e `aprovacao\`; instala pymupdf, Pillow e numpy).
2. Perguntar à pessoa (AskUserQuestion), só na primeira vez:
   - **onde montar as artes: pen.dev, Figma ou Artlab** (`--pasta destino=pen|figma|artlab`; Artlab também
     `artlab_doc="<início do nome do documento>"`). Ver `destinos/DESTINOS.md`;
   - se já tem um `.pen`, uma pasta de estudos ou de aprovação (`--pasta pen_arquivo=... estudos=... aprovacao=...`).
3. pen.dev: MCP `pencil` conectado (`get_app_state`). Figma: Figma desktop, qualquer plano (plugin local
   POETIC montar). Artlab: app aberto com o documento.

## 1. Onde tudo mora
As pastas vêm do config deste computador (`configurar.py --mostrar`, arquivo
`~/.config/poetic_post_diagrama/config.json`).

| Item | Caminho |
|---|---|
| Esta skill (`SK`) | a pasta da skill (`~/.claude/skills/poetic-post-diagrama`) |
| Construtor e materiais (fonte) | `SK/builder/builder_1080.js`, `SK/builder/materiais.json`, capas em `SK/assets/materiais/` |
| Cópia ao lado do .pen | `<pasta do .pen>/poetic_diagrama/` e `<pasta do .pen>/images/materiais/` (o `sync_builder.py` copia) |
| Specs dos posts | `<pasta do .pen>/poetic_diagrama/<serie>/<COD>.json` (um por post) |
| Arquivo do pen.dev | `pen_arquivo` do config (a pasta dele é a pasta de trabalho dos specs, em qualquer destino) |
| Destino das artes | `destino` do config: pen, figma ou artlab (`destinos/DESTINOS.md`) |
| Estudo da fonte | `<estudos>/<fonte>/` (INDICE.md, dados/, figuras/, paginas/) |
| Construtor das folhas de estudo | `SK/builder/estudo_folhas.js` (specs em `<pasta do .pen>/poetic_diagrama/estudo/<fonte>/`) |
| Pasta de aprovação | `<aprovacao>/<nome que a pessoa pedir>` |
| Caso de referência | `references/10_CASOS.md` (Cientista do Marketing, 105 cards) |

Referências:
- `references/00_ESTUDO.md`: dissecar a fonte e montar as folhas de estudo.
- `references/01_SISTEMA.md`: grid, tipografia, cores, regras de cor e composição.
- `02_ROTEIRO.md`: da fonte à pauta, arco, checagem, descrição.
- `03_FORMATOS.md`: o spec JSON e cada tipo de card.
- `04_PEN.md`: pen.dev e gotchas.
- `05_EXPORT.md`: export e pasta de aprovação.
- `06_ARTLAB.md`: Artlab (pelo spec JSON ou pelo construtor nativo `.mjs`).
- `destinos/DESTINOS.md`: pen.dev, Figma ou Artlab.
- `08_LICOES.md`, `09_DOD.md`, `10_CASOS.md`.

## 2. Pipeline
`SC = SK\scripts`. Rodar Python com `py -3` (`-I` quando ler arquivo exportado).

**Passo 1. Fonte** (`00_ESTUDO.md`), uma vez por fonte:
1. `py -3 SC/estudar_fonte.py extrair "<livro.pdf>" "<pasta do estudo>"`: texto por página, figuras
   com o nome da página, página inteira de cada figura e `INDICE_rascunho.md`.
2. Fórmula e tabela que são texto: `estudar_fonte.py recortar "<pdf>" <pág> "<início>" --ate "<fim>" <png>`.
3. Completar o índice à mão (conceito de cada figura, conceitos só em texto, armadilhas) e salvar como
   `INDICE.md`.
4. Folhas de estudo no pen.dev: um spec por folha (capa, figuras por tema, pautas) e
   `FOLHA(ancora, ReadAsset(spec))` do `estudo_folhas.js`, uma por execute; screenshot depois.

**Passo 2. Pautas.** 10 pautas, cada uma com:
- o conceito (1 diagrama forte);
- a pergunta que a capa responde em afirmação;
- o material rico do CTA, só de `v4company.com/recursos/materiais-ricos`, nunca ferramenta.

Material novo entra em `builder/materiais.json` com os textos copiados do site (M18).

**Passo 3. Roteiro + checagem + descrição** de cada post (`02_ROTEIRO.md` §2 a §4):
1. `py -3 SC/novo_post.py <serie> <COD> "<capa>" <material>` cria o spec com o arco.
2. Preencher card por card (`03_FORMATOS.md`), a checagem (OK / CORRIGIDO / NOTA, com página) e a
   descrição completa (D12).
3. `py -3 SC/validar_post.py <spec>` tem que dar OK em todos.

**Passo 4. Montar** (no destino do config):
- **Figma ou Artlab:** `py -3 -I SC/montar.py post <spec.json>`. Artlab: monta, roda FINALIZE e AUDIT e imprime
  a auditoria (tem que ser `[]`). Figma: grava o plugin; rodar POETIC montar no Figma desktop e conferir o
  `AUDIT []` na janela. Depois, Passo 5 com o export do card (o print do destino).
- **pen.dev** (o mesmo `montar.py post` imprime estes passos):
1. `py -3 SC/sync_builder.py`.
2. `get_app_state` pra confirmar que o .pen do config está aberto.
3. Um `execute` por post:
   ```js
   eval(ReadAsset("poetic_diagrama/builder_1080.js"));
   var r=POST("<id do board anterior ou da página>",ReadAsset("poetic_diagrama/<serie>/<COD>.json"));Print(r.board,r.row);
   ```
4. **Num execute separado** (o layout só calcula depois que o anterior termina):
   ```js
   eval(ReadAsset("poetic_diagrama/builder_1080.js"));FINALIZE("<board>");Print(AUDIT("<board>"));
   ```
   A auditoria tem que voltar vazia: nada abaixo de 24 px e nada fora de 80 a 1000 px.

**Passo 5. Revisão de designer** (P31): screenshot de todos os cards, 4 ou 5 por vez, e checklist do
`09_DOD.md` D4. Corrigir no spec e remontar o board: apagar o antigo e chamar `POST` de novo. Não
remendar à mão. Exceção: ajuste fino de um diagrama no código `desenho` do spec.

**Passo 6. Entregar pra revisão no destino** (sem exportar):
- onde estão os boards;
- formato de cada post;
- o que mudou;
- o que falta ele decidir (CTA texto ou V2).

**Passo 7. Export, só com ok** (`05_EXPORT.md`):
1. pen.dev: `EXPORT([boards], "<dest>/_raw")`. Figma ou Artlab: `py -3 -I SC/montar.py exportar ...` (`05_EXPORT.md`).
2. `py -3 -I SC/organizar_aprovacao.py "<dest>/_raw" "<dest>" "<pasta dos specs>"`.
3. Abrir a visão geral de cada post antes de dizer pronto.

## 3. Relatório (pt-br)
1. Destino (pen.dev, Figma ou Artlab), boards (página e posição) e se está salvo.
2. Posts: título, formato do miolo, material do CTA.
3. Checagem: o que foi corrigido em relação à fonte.
4. Decisões pendentes (CTA texto ou V2, alternativas de card).
5. Se exportou: pasta, quantos PNG 1080×1080, e o lembrete de que a pasta só vale pra versão
   exportada.
6. A linha `Conferência de erros: ...`.

## 7. Atualizar esta skill
- Ajuste do dono da skill vira lição: `py -3 SC/registrar_licao.py` (numera, sobe versão, escreve CHANGELOG)
  e o `registrar_erro` do config, se houver.
- Mandar pra outra pessoa: `py -3 -I SC/empacotar.py` (zip na Área de Trabalho, sem `artlab/casos`).
- Mudou algo em `destinos/`: editar a cópia mestra (`_SKILL YT/_POETIC_DESTINOS`) e rodar o `sincronizar.py` dela.
- Mudou builder, script ou referência:
  1. `py -3 SC/sync_builder.py`;
  2. `py -3 SC/checar_skill.py`, até dar SKILL OK.
- Tipo de card novo:
  1. `T.<tipo>` no builder;
  2. campos no `validar_post.py` (REQ);
  3. seção em `03_FORMATOS.md`;
  4. card no `templates/post_exemplo.json`, montado e olhado no pen.dev.
