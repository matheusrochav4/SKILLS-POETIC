# Armadilhas (todas já aconteceram)

## Gates do projeto 12
- **pontuar_potencial** lê o rationale pra classificar tema e arquétipo: declarar "choque", "utilidade" ou
  "identidade" (montar.py prefixa ARQUETIPO:). A palavra **"proposito"** no rationale joga o tema pra TEMA_CHAO.
- O localizador do hook é **fuzzy**: bloco que começa com palavra curta (o, é, a) casa em outro ponto do episódio.
  Sempre ler a linha "hook lido" do gates.py; se estiver errada, começar o bloco numa palavra distintiva.
- Âncora só conta nos ~6 s iniciais do hook: número/nome tem que aparecer cedo (C-A-B).
- Lista de famosos (FAMOSOS no pontuar_potencial.py) não tinha "Flávio" sozinho (só Bolsonaro) — se um nome óbvio
  não pontuar, conferir a lista e acrescentar (commit no projeto 12).
- **DEITICO_ORFAO = FATAL**: hook começando com "Daí", "E", "Ele", "Isso" sem antecedente. montar.py avisa.
- WARN CONECTOR_ABERTURA (E/Mas/Porque/Tipo/Só no meio): ler a junção em voz alta; se ler bem, ok.

## Bordas e fala
- **Fala atravessada** (host comentando por cima): medir com `mics.py`; dois mics > 55 dB = os dois falando, sem
  corte limpo. Em Reel é mais tolerável que em teaser (ex.: "investido. Meu Deus!" ficou no hook do Motu), mas se
  for na borda, mover pro vão ou partir o bloco. `--render` no gates caça o que sobrar.
- **Autocorreção** ("Se fosse--", "cra-- cria"): partir o bloco pulando o truncado.
- **Colapso do Scribe**: palavras de duração 0 empilhadas → posição real desconhecida, não cortar ali.
- Arredondamento: cortar exatamente no fim da palavra pode tirar a palavra do texto (ex.: "parafuso" sumiu com
  2543.88; voltou com 2543.89). Conferir o texto impresso pelo montar.py.
- Risada longa (audio_event > 3 s) engole fala: resolve_block recusa o bloco.

## Caminhos e ambiente
- XML base com `#` cru ("ROI #371") → setup_ep cria base.xml com `%23`. Original do Drive intocado.
- Episódio renumerado (pasta #371, arquivos RH367): código vem da pasta 01_BRUTO.
- Chave ElevenLabs só `sk_...` (hex de 64 = ID). Se a do sistema não for `sk_`, pedir ao dono da skill e usar inline.
- Proxy corporativo: `truststore.inject_into_ssl()`. Heredoc estraga `\` e acento → escrever scripts com o Write.
- Transcrição .txt do 07_FINALIZADOS usa tempo de TIMELINE; scripts usam FONTE (`palavras.py tl`).
- Scribe erra nome próprio ("Kanoopa da Fit" = Kanui pra Dafiti; conferir "David Vélez", "Roy Hunters") → avisar.

## Export de validação
- Proxies em `01_BRUTO/_proxy*/proxy_CAM ...`; tempo da câmera vem dos clipitems do base.xml (não do Stereo Mix).
- Recorte central falha quando a pessoa não está no meio do quadro (Franklin a 64%, Fernando a 77% no RH367):
  rodar `--quadros`, medir e gravar `crop_x` no ep.json.
- Concat de planos acrescenta 0,1-0,5 s (padding de áudio): normal.

## Hook montado de pedaços não pontua (palestra Tallis, M&GA, 2026-10-09)
- O `pontuar_potencial` acha o hook pelas ~6 primeiras palavras do **bloco 1** e depois lê os 6 s seguintes da
  **fonte contínua**, não da montagem. Por isso um hook C-A-B feito de micro-blocos sempre perde a âncora.
  - Exemplo: "Ashton Kutcher," + "foi investidor do Facebook," + "...dezenas de bilhões" deu âncora 0 e força 52.
  - O scorer leu "Ashton Kutcher, sei lá. Kutcher, né? É, ele".
- Bloco 1 com 1-2 palavras ainda casa errado por substring: "Ashton Kutcher" casou "A e B" em outro minuto.
- **Regra:** o hook tem que ser um trecho **contínuo** com a âncora nos 6 s.
  - O nome famoso picotado vai para PROVA, mais adiante.
  - No caso do Tallis, o hook virou a pergunta com números (milhões de seguidores, 237 shows, 6 milhões) e a força subiu para 87.

## Fonte que não é podcast ROI (palestra, evento)
A skill roda sem `setup_ep.py`, criando à mão na pasta de trabalho:
- `ep.json` com `out_dir`;
- `transcription.json` com a saída do Scribe com `words`;
- `offset_map.json` identidade (`[{srcIn:0, srcOut:dur, tlStart:0, tlEnd:dur}]`).

`montar.py` e `gates.py` funcionam. `gerar_xml.py` não, porque depende do XML base multicam.

Montagem 9:16 nesse caso: direto no Premiere a partir do `resolved_*.json`, como feito em
`18_PREMIERE MCP/_outputs/TALLIS_sync/corte_pergunta/` (`reels_rostos.py` + JSX, legenda por `legenda_reels.py`).


## Mineração da palestra inteira do Tallis (2026-10-09, 13 cortes aprovados)
- FAMOSOS tem `' flavio'` e `' lula'` com espaço na frente: hook que COMEÇA no nome ("Flávio já falou") não pontua âncora
  (deu 60). Abrir com uma palavra antes ("o Flávio já falou") subiu pra 100.
- O check DEITICO_ORFAO acusa "ele" em "o Instagram, ele tem..." (sujeito na mesma frase): abrir o hook em outra frase
  ("Não, não desabona, não. Na verdade, ... o Instagram, ele tem").
- Hook curto e genérico ("O que que é o throttle", "Na verdade, é o seguinte") casa em outro minuto do evento: o
  "hook lido" sai errado mesmo com força alta. Começar o bloco numa frase com palavra rara ("desabona").
- Diarização de evento muda o rótulo do palestrante no meio (Tallis = speaker_2 até ~6 min, speaker_3 depois).
- Montagem 9:16 de palestra multicâmera: `18_PREMIERE MCP/_outputs/TALLIS_sync/cortes_virais/` (camadas_virais.py +
  montar_cortes_virais.jsx). Câmera aberta demais (Tallis pequeno sob o telão) não serve de base: usar a câmera mais
  fechada que cobre o trecho (lista ABERTAS no script).
