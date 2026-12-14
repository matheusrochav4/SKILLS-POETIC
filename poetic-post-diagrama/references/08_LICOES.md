# 08 · Lições (catálogo vivo)

Nova lição: `scripts/registrar_licao.py`. As de origem já estão no arquivo de erros (M17 a M35, D12,
P30, P31); aqui fica o resumo de como cada uma virou regra da skill.

### L001 · Peça única, fonte só na checagem
- **área:** roteiro · **origem:** Cientista C01-C10 · **data:** 2026-12-05 · **ERROS:** M17
- **sintoma:** slides com "segundo o livro" e página; 5 lâminas rasas
- **causa:** o carrossel tratado como resumo do livro
- **correção:** validar_post.py barra livro/página/fonte no card; arco de 8 a 10 cards com curiosidade e aplicação

### L002 · Conta da fonte refeita
- **área:** checagem · **origem:** C01 · **data:** 2026-12-05
- **sintoma:** o livro imprime CAC R$ 47,80
- **causa:** 18.000 / 376 = 47,87; a fonte arredondou errado
- **correção:** toda conta refeita; CORRIGIDO na checagem; o card usa o valor certo

### L003 · Base da V4 manda sobre o livro
- **área:** checagem · **origem:** C09 · **data:** 2026-12-06 · **ERROS:** M33
- **sintoma:** fases do livro chamadas de V1 a V4
- **causa:** V1 a V4 hoje é a grade do portfólio
- **correção:** "Fase 1 a 4"; RFV (não RFM); capa em afirmação

### L004 · Vermelho é sinal
- **área:** design · **origem:** C01-C10 · **data:** 2026-12-05 · **ERROS:** M20, M22, M34
- **sintoma:** vermelho cansativo, etiqueta em tudo; marca-texto ilegível
- **causa:** destaque sem hierarquia
- **correção:** 1 ideia vermelha por card; etiqueta só capa/síntese/CTA (validador barra); #FF481F só em gradiente

### L005 · Série com formatos diferentes
- **área:** design · **origem:** C01-C10 · **data:** 2026-12-05 · **ERROS:** M21
- **sintoma:** "os 10 estão todos iguais"
- **causa:** cartão chave/valor como miolo de todos
- **correção:** cada post com um tipo de miolo (colunas, bloco, lista, fase, diagrama repetido, barras)

### L006 · Montar em 1080 no pen.dev
- **área:** export · **origem:** C01-C10 · **data:** 2026-12-07 · **ERROS:** P30
- **sintoma:** cards exportados em 4:5; o pedido era 1080×1080
- **causa:** desenho original em 360×450
- **correção:** construtor nativo 1080 (esta skill); nunca converter imagem exportada

### L007 · Revisão de designer sênior
- **área:** design · **origem:** C01-C10 · **data:** 2026-12-07 · **ERROS:** P31
- **sintoma:** textos pequenos, rótulo à esquerda com conteúdo centralizado, metades mal distribuídas
- **causa:** reescala uniforme na conversão de formato
- **correção:** sistema do 01_SISTEMA.md embutido no builder; AUDIT (piso 24 px, margens 80); revisão card a card

### L008 · Export recorta imagem diferente do print
- **área:** pen · **origem:** C01-C10 V2 · **data:** 2026-12-07
- **sintoma:** a capa do material cortava "DE ROI" no PNG e não no print
- **causa:** o cover do export não é igual ao do editor
- **correção:** frame da imagem com a proporção exata (600 × 315 pra 1200×630); conferir no PNG

### L009 · Auditoria no mesmo execute dá falso alarme
- **área:** pen · **origem:** teste da skill · **data:** 2026-12-07
- **sintoma:** 189 avisos "clipped" e "fora da área" logo depois de montar
- **causa:** o layout só calcula depois do execute terminar
- **correção:** FINALIZE e AUDIT sempre num execute separado

### L010 · Montagem no Artlab + livro em vetor
- **área:** MONTAGEM · **origem:** D01 (Cientista do Marketing 2024) · **data:** 2026-12-10
- **sintoma:** dono da skill pediu o processo do livro do Dener no Artlab, em documento separado; o PDF novo só tem 1 imagem
- **causa:** a skill só montava no pen.dev e o estudar_fonte.py só acha figura que é imagem
- **correção:** artlab/ (builder.mjs, montar.mjs) gera JSX pro render; recorte das figuras pela moldura vetorial; ver references/06_ARTLAB.md

### L011 · Brand book V4 no construtor + série D completa
- **área:** MARCA · **origem:** D01 a D10 · **data:** 2026-12-10
- **sintoma:** Cards com cinzas fora da paleta, Inter nas folhas e tracejado irregular
- **causa:** cores herdadas do construtor do pen.dev, sem reler o brand book
- **correção:** builder só com a paleta oficial, kit_v4.mjs + marca.mjs (brand_lint) e desenhos em _lib.mjs; svg do Artlab é sempre quadrado

### L012 · Série antiga refeita com a edição nova
- **área:** ROTEIRO · **origem:** C01 a C10 (2024) · **data:** 2026-12-10
- **sintoma:** dono da skill pediu os mesmos cards das 10 pautas antigas, só com informação do livro novo
- **causa:** nem toda frase da 1ª edição existe na 2ª (Bolsa, novo CAC, R$ 500 por semana, 30/70)
- **correção:** conferir frase a frase na fonte nova, trocar o que sumiu e marcar ATUALIZADO na checagem; tipos colunas, fase e series no builder do Artlab

### L013 · Cópia fiel do pen.dev no Artlab
- **área:** ARTLAB · **origem:** C01 a C10 (Dener 2024) · **data:** 2026-12-10
- **sintoma:** redesenho no construtor do Artlab saiu mais pobre que o original do pen.dev
- **causa:** refiz os cards do zero em vez de copiar a estrutura pronta
- **correção:** dump do pen.dev com includePathGeometry + pen2jsx.mjs, troca de texto por id do nó (_troca_serie_c.mjs), montar_c.mjs e comparação de pixels até sobrar só suavização de borda

### L014 · Zerar o lint do Artlab sem mudar o visual
- **área:** ARTLAB · **origem:** C01 a C10, D06 · **data:** 2026-12-10
- **sintoma:** 593 erros e 3 avisos no contador do Artlab depois da cópia fiel do pen.dev
- **causa:** cinzas e IBM Plex Mono do pen.dev fora do brand book e rótulos apagados com contraste baixo
- **correção:** pen2jsx.mjs troca cinza por #F2F2F2 + preto da marca transparente (vetor: camada com opacidade, porque svg ignora alfa), texto apagado por #606060, Mono por Sans, gradiente por vermelho; caixa de texto não pode invadir a barra vizinha
