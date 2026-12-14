# SKILLS POETIC

Três skills do [Claude Code](https://claude.com/claude-code) pra produzir posts no padrão da V4 Company, do
material bruto até os PNGs prontos pra aprovação.

| skill | versão | entrada | saída |
|---|---|---|---|
| [`poetic-post-frase`](poetic-post-frase/) | 1.2.0 | palestra, aula ou entrevista gravada | 5 cards de frase estilo tweet (1080×1350), descrição, índice "onde achar cada frase" |
| [`poetic-carrossel-yt-v4`](poetic-carrossel-yt-v4/) | 2.11.0 | link de um carrossel do Instagram da V4 | carrossel "tweet com foto" (1080×1080) pro YouTube, com fotos tratadas, descrição e comentário fixado |
| [`poetic-post-diagrama`](poetic-post-diagrama/) | 1.4.0 | livro, material ou aula | carrossel "conceito em diagrama" (8 a 10 cards 1080×1080), descrição e checagem contra a fonte |

As três montam as artes no **pen.dev, no Figma (qualquer plano) ou no Artlab**. Quem usa escolhe na
primeira execução; o mesmo construtor monta igual nos três (veja `destinos/DESTINOS.md` em cada skill).

## Instalar
1. Clonar ou baixar este repositório.
2. Copiar as pastas das skills pra `%USERPROFILE%\.claude\skills\` (Windows) ou `~/.claude/skills/`, sem mudar
   os nomes das pastas.
3. Seguir o `INSTALAR.md` de cada skill (Python 3, Node.js e o app do destino escolhido).
4. Abrir uma sessão nova do Claude Code e pedir, por exemplo:
   - "cards de frase dessa palestra" (Frase);
   - "adapta esse carrossel da V4 pro formato tweet" + link (Carrossel);
   - "post de diagrama desse livro" (Diagrama).

Na primeira vez, cada skill roda `scripts/configurar.py --verificar`. Depois pergunta o que faltar: pastas,
destino das artes e provedor de imagem.

## Como cada skill é organizada
```
poetic-.../
├── LEIA_PRIMEIRO.md   contexto completo (o Claude lê antes de tudo)
├── SKILL.md           o pipeline passo a passo
├── INSTALAR.md        instalar num computador novo
├── VERSION · CHANGELOG.md
├── references/        regras de design, roteiro, lições (08), definição de pronto (09), casos (10)
├── scripts/           configurar.py, checar_skill.py, empacotar.py e os scripts do pipeline
├── destinos/          pen.dev, Figma (plugin local) ou Artlab
├── assets/            fontes, avatares, capas, CTA
├── templates/         modelos de spec/config
└── exemplos/          posts reais aprovados, pra referência visual
```

## Testar
Em cada skill, `py -3 -I scripts/checar_skill.py` tem que terminar em `SKILL OK`. Ele confere:
- sintaxe;
- portabilidade (nenhum caminho fixo);
- versão;
- um teste de ponta a ponta;
- os três destinos: pen.dev simulado e o plugin do Figma rodado num Figma falso.

## Notas
- Nas regras e lições, "o dono da skill" é quem criou e aprovou os padrões. No seu computador, leia como "você".
- Chaves de API (ElevenLabs, pra transcrever) e logins (Instagram, Google Flow) são de cada pessoa. Nada disso
  está neste repositório.
- Figma: o Claude gera um plugin local ("POETIC montar"). Na primeira vez: Figma desktop → Plugins → Development →
  Import plugin from manifest. O MCP do Figma no plano Starter tem poucas chamadas por mês; por isso o plugin.
