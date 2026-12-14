# 08 · Lições (cada regra veio de um ajuste real)

### L001 · Quebra de linha à mão, sem palavra sozinha
- **área:** CARD · **origem:** blocos Q01 a Q05 · **data:** 2026-12-06
- **sintoma:** texto quebrado automático parecia texto de slide, não post; palavra sozinha na última linha
- **correção:** `\n` à mão no ritmo da fala; `checar` acusa linha de uma palavra (G27)

### L002 · Descrição ao lado do bloco
- **área:** DESCRICAO · **origem:** blocos Q01 a Q05 · **data:** 2026-12-06
- **sintoma:** painel da descrição ficou em cima do bloco
- **correção:** painel 80 px à direita do bloco, mesmo y, com a largura real medida (P29)

### L003 · Descrição na ordem dos cards
- **área:** DESCRICAO · **origem:** blocos Q01 a Q05 · **data:** 2026-12-06
- **sintoma:** itens da descrição fora da ordem dos cards
- **correção:** item N explica o card N; `checar` confere a numeração (D13)

### L004 · Entrega com transcrição e índice de onde achar cada frase
- **área:** ENTREGA · **origem:** cards do Dener · **data:** 2026-12-08
- **sintoma:** só os PNGs não deixavam conferir de onde cada frase saiu
- **correção:** pasta de entrega com as transcrições completas e `00 - ONDE ACHAR CADA FRASE.txt` (card, tempo, fala
  original); `frase.py entregar` monta tudo

### L005 · Transcrição e régua viral vão junto
- **área:** PROCESSO · **origem:** criação da skill · **data:** 2026-12-14
- **sintoma:** a skill dependia da roi-transcrever e da roi-cortes-virais instaladas
- **correção:** a skill `roi-transcrever` inteira em `junto/roi-transcrever/` (SKILL.md + transcrever.py portátil) e
  `references/02_REGUA_VIRAL.md` (régua da roi-cortes-virais) dentro da skill

### L006 · roi-cortes-virais inteira vai junto
- **área:** processo · **origem:** pedido do dono da skill 14/12 · **data:** 2026-12-14
- **sintoma:** só a régua da roi-cortes-virais ia no pacote; a skill inteira dependia do PodcastCutter e da curadoria que só existem nesta máquina
- **causa:** eplib apontava pra 03_APP CORTES, 12_CORTES VIRAIS ROI e a pasta de trabalho do usuário
- **correção:** junto/roi-cortes-virais com os 7 módulos do PodcastCutter em vendor/ e as 3 checagens em curadoria/; eplib relativo à pasta da skill; trabalho em ~/podcast_cutter_work ou ROI_CORTES_WORK; testado no RH362 (resolved idêntico ao da original, força 95, 0 FATAL)
