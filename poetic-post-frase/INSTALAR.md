# Instalar a POETIC POST FRASE num computador novo

## Pré-requisitos
- Claude Code e **um** destino pras artes (a pessoa escolhe):
  - pen.dev: app Pen + MCP `pencil` conectado;
  - Figma desktop (qualquer plano): a skill gera um plugin local, POETIC montar;
  - Artlab (app interno da V4) aberto, com a ponte do MCP em `%LOCALAPPDATA%\ArtlabBridge`.
- Node.js LTS (nodejs.org) se o destino for Figma ou Artlab.
- Python 3 (`py -3`, com `numpy` e `requests`: o `configurar.py --instalar` instala) e ffmpeg (`winget install Gyan.FFmpeg`; só pra transcrever vídeo/áudio).
- Uma chave do ElevenLabs (`sk_...`) se for transcrever. Cada pessoa usa a sua; nunca vem no pacote.

## Copiar
1. Descompactar `poetic-post-frase/` em `~/.claude/skills/poetic-post-frase`.
2. As duas skills que vão junto, cada uma pra sua pasta (assim funcionam sozinhas também):
   - `poetic-post-frase/junto/roi-transcrever` → `~/.claude/skills/roi-transcrever` (`/roi-transcrever`);
   - `poetic-post-frase/junto/roi-cortes-virais` → `~/.claude/skills/roi-cortes-virais` (`/roi-cortes-virais`).
     Essa é dos episódios do ROI Hunters: precisa de acesso às pastas dos episódios (XML base, áudio de cada mic).
     Leva dentro os módulos do PodcastCutter que usa (`vendor/`) e as checagens (`curadoria/`).

## Primeira execução
```
py -3 -I "%USERPROFILE%\.claude\skills\poetic-post-frase\scripts\configurar.py" --instalar
py -3 -I "%USERPROFILE%\.claude\skills\poetic-post-frase\scripts\configurar.py" --pasta entrega="<pasta de entrega>" elevenlabs_env="<arquivo .env com ELEVENLABS_API_KEY=sk_...>"
py -3 -I "%USERPROFILE%\.claude\skills\poetic-post-frase\scripts\configurar.py" --verificar
```
Destino: `configurar.py --pasta destino=figma` (ou `pen`, ou `artlab artlab_doc="<documento>"`).
**Figma, 1ª vez:** depois do primeiro `frase.py build`, no Figma desktop: Plugins → Development → Import plugin from
manifest → `<trabalho>\figma_plugin\manifest.json`. Daí em diante: Plugins → Development → POETIC montar.
Ou só peça ao Claude "cards de frase dessa palestra": a skill roda o `--verificar` e pergunta o que faltar.

## Atualizar
Substituir a pasta da skill pela nova. O config (`~/.config/poetic_post_frase/config.json`) e os blocos ficam.
