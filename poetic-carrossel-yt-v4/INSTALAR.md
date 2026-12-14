# Instalar a skill POETIC - Carrossel YT V4 num computador novo

A skill transforma um carrossel do Instagram da V4 no formato "tweet com foto" pra post do YouTube,
montando os cards no pen.dev. Ela não depende de nenhuma pasta do computador de quem a criou: tudo o
que ela precisa vem junto (`assets/`) e o resto é criado na primeira execução.

## 1. O que instalar antes (uma vez)
| programa | pra quê | onde |
|---|---|---|
| Claude Code | roda a skill | claude.com/claude-code |
| Python 3 | scripts de recorte, prévia, conferência | python.org (marcar "Add to PATH"); no Windows o comando é `py -3` |
| Node.js LTS | Chrome automatizado (Instagram e Google Flow) | nodejs.org |
| Google Chrome | coletar o post e tratar as imagens no Flow | google.com/chrome |
| **Um** destino pras artes: | | |
| · Pen (pen.dev) | o app liga o MCP `pencil` no Claude | `winget install --id Pencil.Desktop -e` (ou o site do pen.dev) |
| · Figma desktop | qualquer plano; a skill gera um plugin local (POETIC montar) | figma.com/downloads |
| · Artlab | app interno da V4, com a ponte do MCP em `%LOCALAPPDATA%\ArtlabBridge` | com o time da V4 |

Contas (cada pessoa usa a sua): Instagram (pra ver o post) e Google com acesso ao Flow (padrão de
imagem, 0 crédito). Se preferir outro lugar pra gerar/upscale (Higgsfield, Gemini API, Adobe Firefly,
manual), a skill pergunta na primeira execução.

## 2. Copiar a skill
Descompactar a pasta `PoeticCarrosselYTV4` em `%USERPROFILE%\.claude\skills\poetic-carrossel-yt-v4`
(o nome da pasta final tem que ser `poetic-carrossel-yt-v4`). Abrir uma sessão nova do Claude Code.

## 3. Primeira execução
Mandar pro Claude um link de carrossel da V4 e pedir "/poetic-carrossel-yt-v4". Antes de qualquer coisa,
a skill:
1. roda `configurar.py --verificar` e mostra o que falta;
2. pergunta onde criar a pasta de trabalho (padrão `Documentos\POETIC Carrossel YT V4`) e roda
   `configurar.py --instalar`: cria `carrosseis\`, `pen\Post YT V4.pen` (vazio) com o avatar do canal,
   `entradas_flow\`, e instala Pillow, numpy e o playwright-core (este em `~/.config/poetic_carrossel_yt_v4/node`,
   fora da skill, então pode deixar a skill numa pasta sincronizada do Drive/OneDrive);
3. pergunta onde montar as artes (pen.dev, Figma ou Artlab: `configurar.py --pasta destino=...`). pen.dev: pede pra
   abrir o `Post YT V4.pen` no app Pen (se o Claude não enxergar: `/mcp` → pencil → Reconnect). Figma, 1ª vez: depois
   do primeiro build, no Figma desktop, Plugins → Development → Import plugin from manifest →
   `<trabalho>\figma_plugin\manifest.json`. Artlab: documento aberto (`artlab_doc`);
4. pergunta onde gerar imagens novas e onde fazer o upscale/limpeza das fotos;
5. abre um Chrome só dela (`flow.mjs chrome`): na primeira vez, a pessoa entra no Instagram e no Google
   nessa janela. O login fica salvo nesse perfil.

A configuração fica em `%USERPROFILE%\.config\poetic_carrossel_yt_v4\config.json` (fora da skill).
Pra conferir a qualquer momento: `py -3 -I scripts\configurar.py --verificar`.

## 4. Atualizar
Trocar a pasta da skill pela versão nova. A configuração e os carrosséis feitos ficam onde estão.
Depois de atualizar: `py -3 scripts\checar_skill.py` tem que terminar em `SKILL OK`.
