# Instalar a POETIC - POST DIAGRAMA num computador novo

A skill transforma uma fonte (livro, material, aula) em posts de carrossel "conceito em diagrama" da V4,
cards 1080×1080. Monta no **pen.dev, no Figma ou no Artlab**: a pessoa escolhe. Nenhuma pasta do
computador de quem criou é suposta: o que é da máquina fica em `~/.config/poetic_post_diagrama/config.json`.

## 1. O que instalar antes (uma vez)
| programa | pra quê |
|---|---|
| Claude Code | roda a skill |
| Python 3 (`py -3`) | scripts (pymupdf, Pillow e numpy: o `configurar.py --instalar` instala) |
| Node.js LTS | autoteste do construtor e destinos Figma/Artlab |
| **Um** destino: | |
| · Pen (pen.dev) | `winget install --id Pencil.Desktop -e`; liga o MCP `pencil` no Claude |
| · Figma desktop | qualquer plano; a skill gera um plugin local (POETIC montar) |
| · Artlab | app interno da V4, com a ponte do MCP em `%LOCALAPPDATA%\ArtlabBridge` |

Fontes dos cards: IBM Plex Sans e Fjalla One (Google Fonts). No Figma e no Artlab, se faltar alguma, instalar
no Windows; o plugin do Figma avisa "fonte ausente".

## 2. Copiar a skill
Descompactar em `%USERPROFILE%\.claude\skills\poetic-post-diagrama` (o nome da pasta final tem que ser esse).
Abrir uma sessão nova do Claude Code.

## 3. Primeira execução
```
py -3 -I "%USERPROFILE%\.claude\skills\poetic-post-diagrama\scripts\configurar.py" --instalar
py -3 -I "%USERPROFILE%\.claude\skills\poetic-post-diagrama\scripts\configurar.py" --pasta destino=figma
py -3 -I "%USERPROFILE%\.claude\skills\poetic-post-diagrama\scripts\configurar.py" --verificar
```
(`destino=pen`, `destino=figma` ou `destino=artlab artlab_doc="<início do nome do documento>"`.) Ou só pedir
ao Claude "post de diagrama desse livro": a skill roda o `--verificar` e pergunta o que faltar.

**Figma, 1ª vez:** depois do primeiro `montar.py post`, no Figma desktop: Plugins → Development → Import plugin
from manifest → `<trabalho>\figma_plugin\manifest.json`. Daí em diante: Plugins → Development → POETIC montar.

## 4. Atualizar
Substituir a pasta da skill pela nova. O config e os specs ficam.
