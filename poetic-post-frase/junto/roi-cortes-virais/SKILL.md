---
name: roi-cortes-virais
description: ROI — Cortes Virais. Minera os cortes de um episódio do ROI Hunters pra bater 100k+ (Reels/Shorts 9:16, 60-90 s), no método hook-first com a régua dos Reels campeões do @roihuntersoficial — escolhe os melhores hooks (marca/número/dinheiro no bolso), busca o desenvolvimento em qualquer ponto do episódio (C-A-B), passa nos gates (força ≥70, montagem 0 FATAL, verbatim) e entrega XML FCP7 + SRT + briefing com 5 headlines, mais export 720p pra validação. Só entrega o que passa: se o episódio render 1, entrega 1. Acione quando o dono da skill pedir "puxa os cortes desse ep", "cortes pra bater 100k", "minerar cortes", "cortes virais do RH3xx", "corte sobre X desse ep" com a pasta do episódio.
---

# ROI — Cortes Virais (mineração hook-first)

## Quando ativar
- "quero puxar os cortes desse ep pensando em 100k", "minera os cortes do RH3xx", com a pasta `G:\...\ROI #3xx - NOME`.
- Corte temático: "um corte sobre Shark Tank / Flow / Copa do Mundo do marketing desse ep", "corte com o Fernando protagonista".
- Pedidos derivados: headlines de um corte, "esse ficou sem storytelling, ajusta", export de validação.
- **Não** acionar pra teaser 16:9 (`/roi-teaser`), extração por TC+fala já definida (`/roi-extrair-cortes-podcast`),
  nem finalização no Premiere (`/roi-edit-reels`).

## Antes de tudo
1. Ler `references/regua_100k.md` (o que faz um corte ROI bater 100k, método, exemplos, headlines, conteúdo sensível).
2. Ler `references/armadilhas.md` (gates, bordas, caminhos, export).
3. Abrir TodoWrite com os passos abaixo (pedido composto → checklist primeiro).
4. Scripts em `~/.claude/skills/roi-cortes-virais/scripts/` (abaixo `S=`); todos leem o `ep.json` da pasta de
   trabalho (`podcast_cutter_work/<code>/`), passado com `--ep`.
5. Se o dono da skill mandar links de Reels de referência: são os 7 já analisados (tabela na régua). Link novo → baixar
   com yt-dlp + um `cookies.txt` do Instagram exportado do navegador logado da pessoa, transcrever, ler a headline num frame e
   atualizar a régua.

## Instalar (cópia que vai junto na POETIC POST FRASE)
- Copiar esta pasta pra `~/.claude/skills/roi-cortes-virais`. Os módulos do PodcastCutter que ela usa vão em
  `vendor/podcastcutter_backend/` e as checagens em `curadoria/`; nada fora da pasta.
- Precisa: Python 3 com `numpy` e `requests`, ffmpeg (`winget install Gyan.FFmpeg`), a própria chave `sk_` do
  ElevenLabs e acesso às pastas dos episódios do ROI Hunters (XML base do Premiere, áudio de cada mic).
- Pasta de trabalho: `~/podcast_cutter_work` (ou a variável `ROI_CORTES_WORK`).

## Fluxo

**1. Setup** — `python $S/setup_ep.py "<pasta do episódio>"` (código, XML base com `%23`, offsets, mics, WAV 16k).

**2. Transcrição** — `EL_KEY=sk_... python $S/transcrever.py --ep <W>/ep.json` (reusa se existir) → `transcript_labeled.txt`.

**3. Leitura inteira** do transcript (ou do .txt de 07_FINALIZADOS: tempo de timeline → `palavras.py tl`).
Listar **hooks candidatos** pela régua: marca de massa, número grande, dinheiro do público, polêmica, previsão.

**4. Escolher hooks e desenvolver** — pra cada hook forte, buscar mecanismo + caso + fecho em qualquer ponto do
episódio (`palavras.py buscar`, `frases`). Descartar o que não tem lição/curiosidade concreta. Bordas:
`palavras.py palavras A-B` (cortar no vão); suspeita de fala atravessada → `mics.py A B`.

**5. Montagem** — escrever `cortes.json` (formato no topo de `montar.py`; exemplo real aprovado em
`references/exemplo_cortes_rh367.json`) e rodar `python $S/montar.py --ep <W>/ep.json <W>/cortes.json`.
Ler o texto de cada bloco e os avisos (truncado, dêitico no hook, 60-90 s, arquétipo, travessão).

**6. Gates pré-XML** — `python $S/gates.py --ep <W>/ep.json resolved_cortes.json` → força ≥70 com o hook lido certo,
montagem 0 FATAL, ler cada junção. Iterar 4-6 (reordenar C-A-B, trocar a borda, trocar o trecho).

**7. XML 9:16** — `python $S/gerar_xml.py --ep <W>/ep.json resolved_cortes.json` (CORTE <code> - <nome>, 2160×3840).

**8. Gate final** — `python $S/gates.py --ep <W>/ep.json resolved_cortes.json --final` (verbatim do SRT, mídia, duração).
Corte com fala colada na borda: acrescentar `--render` com `EL_KEY=sk_...`.

**9. Validação (se pedirem ou antes de entregar muitos)** — `python $S/exportar_validacao.py --ep <W>/ep.json --quadros`
(medir rosto → `crop_x` no ep.json) e depois `... resolved_cortes.json` → MP4 720×1280 crus em
`06_APOIO/_VALIDACAO 720p - <code>/`. Conferir 2-3 quadros de cada.

**10. Entrega** — padrão comum dos Reels de referência (curto, se pedido), tabela dos cortes (duração, força, headline
#1, fio em uma linha), o que ficou de fora e por quê, pendências (nomes que o Scribe errou, números ditos com
hesitação, bordas com fala colada). Briefings em `_XML CORTES/briefings/`. Oferecer `/roi-import-xml-corte`. Log.

## DoD
- [ ] Cada corte 60-90 s, hook com âncora nos 6 s iniciais, mecanismo + caso, fecho sem CTA.
- [ ] Força ≥70 (hook lido no lugar certo) · montagem 0 FATAL com junções lidas · verbatim OK.
- [ ] 5 headlines fiéis por corte, sem travessão.
- [ ] Nenhuma fala (sobretudo política) com sentido alterado; números hesitantes fora da headline.
- [ ] XML 9:16 com mídia encontrada; original do Drive intocado; chave nunca gravada.
- [ ] Só cortes que passaram — nada de volume.

## Depois
- O dono da skill pode reeditar um corte no Premiere: ler a sequência dele (clips do mic: inPoint/outPoint = tempo de
  fonte), comparar com o `resolved_*.json` e registrar o que mudou em `references/regua_100k.md`.
- Regressão: `montar.py` com `references/exemplo_cortes_rh367.json` no RH367 reconstrói os 4 cortes aprovados
  (Havan 67,0 s · Nubank 64,1 s · Valuation 63,1 s · Motu 65,6 s, força 87-95).

## Relacionadas
`/roi-import-xml-corte` (importar), `/roi-edit-reels` (finalizar), `/roi-teaser` (teaser 16:9), memórias
`padrao_reels_roi_100k`, `cortes_duracao_60_90s`, `pontuar_potencial_hook_locator_fuzzy`.
