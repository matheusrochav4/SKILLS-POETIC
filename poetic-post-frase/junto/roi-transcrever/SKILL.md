---
name: roi-transcrever
description: ROI — Transcrever. Transcreve qualquer vídeo ou áudio (palestra na íntegra, aula, gravação de conteúdo, reunião, entrevista, podcast) e entrega um TXT no padrão ROI — timestamp [hh:mm:ss] por bloco, falantes identificados com tempo de fala, eventos de áudio inline e cabeçalho com duração e nº de palavras. Usa ElevenLabs Scribe com cache (re-rodar não gasta crédito) e, quando existem microfones isolados por pessoa, identifica o falante pelos mics em vez do reconhecimento de voz, o que acerta "uhum", interrupção curta e fala sobreposta. Opcionalmente gera SRT. Acione quando o dono da skill apontar um arquivo e pedir "transcreve isso", "transcrição dessa palestra/aula/gravação", "gera a transcrição desse vídeo", "o que foi falado aqui", "quero o texto desse áudio" — ou passar só o caminho de um vídeo/áudio.
---

# ROI — Transcrever (vídeo ou áudio → TXT no padrão ROI)

Aponte um arquivo e devolva a transcrição pronta. Serve pra **qualquer** material falado:
palestra na íntegra, aula, gravação de conteúdo, reunião, entrevista, podcast.

## Uso

```bash
export PYTHONIOENCODING=utf-8
T="$HOME/.claude/skills/roi-transcrever"      # a pasta desta skill (o transcrever.py fica aqui dentro)

py -3 "$T/transcrever.py" "<caminho do video ou audio>"
```
Requisitos: Python com `numpy` e `requests` (`py -3 -m pip install numpy requests`), ffmpeg no PATH ou instalado
pelo winget (`winget install Gyan.FFmpeg`) e uma chave `sk_` do ElevenLabs (ver Gotchas).

Aceita **vídeo** (mp4, mov, mkv, avi, m4v, webm, mxf) e **áudio** (wav, mp3, m4a, aac, flac, ogg).
Apontar uma **pasta** também funciona: ele pega o maior arquivo de mídia dela.
Saída: `Transcrição - <titulo>.txt`, **ao lado do arquivo de origem** (ou em `--out=<pasta>`).

## Os 3 modos de falante — escolher pelo material

O script decide pela presença dos argumentos; a escolha é sua, não dele.

| Situação | O que passar | Resultado |
|---|---|---|
| **Cada pessoa com mic próprio** (set de podcast) | `--mic="<arquivo sem extensão>=NOME (papel)"` por pessoa | `[00:12:30] FERNANDO: ...` — método preciso |
| **Várias vozes, um áudio só** (palestra com debate, reunião, entrevista gravada em 1 canal) | `--falantes=N` e, se souber, `--nomes="A,B"` | `[00:12:30] A: ...` via reconhecimento de voz |
| **Uma pessoa só** (palestra, aula, narração) | nada | `[00:12:30] texto corrido`, sem rótulo |

**Preferir sempre os mics isolados quando existirem.** O reconhecimento de voz do Scribe erra
em fala curta sobreposta ("uhum", "tá", interrupção), e o mic próprio resolve isso por construção:
o dono de cada palavra é quem está mais alto no próprio canal.

```bash
# mics isolados (os .wav ficam na mesma pasta do arquivo de origem, ou use --mics-dir)
py -3 "$T/transcrever.py" ".../Stereo Mix - RH376.wav" \
  --mic="AUDIO FERNANDO - RH376=FERNANDO (host)" \
  --mic="AUDIO MARCOS - RH376=MARCOS PELOZATO (convidado)"

# palestra com 2 debatedores, 1 canal só
py -3 "$T/transcrever.py" "C:/.../palestra.mp4" --falantes=2 --nomes="JOÃO,MARIA"

# aula, uma pessoa
py -3 "$T/transcrever.py" "C:/.../aula-03.mp4" --srt
```

## Opções

| Flag | Pra quê |
|---|---|
| `--out=<pasta>` | Destino (default: ao lado do arquivo de origem) |
| `--titulo="..."` | Nome no cabeçalho e no arquivo (default: nome do arquivo) |
| `--mic="LABEL=NOME (papel)"` | Um por pessoa. `LABEL` = nome do .wav sem extensão (casa por trecho se não for exato) |
| `--mics-dir=<pasta>` | Onde estão os .wav dos mics (default: pasta do arquivo de origem) |
| `--falantes=N` | Liga o diarize do Scribe com N vozes |
| `--nomes="A,B"` | Troca SPEAKER 1,2… por nomes, na ordem em que aparecem |
| `--idioma=pt` | Default `pt`. Usar `en`, `es`, `de`… conforme o material |
| `--srt` | Gera também o `.srt` (legenda) |
| `--force` | Ignora o cache e transcreve de novo |

## Antes de rodar

1. **Descobrir os nomes** quando houver falantes: procurar a apresentação nos primeiros minutos
   ("bem-vindo", "eu sou o/a", "meu nome é"). Se o material não disser, rodar sem nomes e
   renomear depois com `--nomes` (usa cache, não cobra de novo).
2. **Mic isolado disponível?** Em set de podcast quase sempre há. Procurar `AUDIO <NOME>*.wav`
   na pasta dos brutos antes de cair no `--falantes`.

## Depois de rodar — validar sempre

- **`gaps >3min: nenhum`** na saída. Gap grande = o Scribe engoliu um trecho; re-rodar com
  `--force` costuma preencher (ver memória `transcription_gaps_check`).
- **Tempo de fala por pessoa plausível** na ficha FALANTES. Se alguém que fala muito aparece com
  1 min, a atribuição está errada — ver o aviso de mics desbalanceados abaixo.
- Abrir e ler as primeiras linhas: nome certo, sem fala de um atribuída a outro.

## Gotchas

- **Chave do ElevenLabs**: resolvida sozinha. Ordem: env var `ELEVENLABS_API_KEY` → o `.env` apontado no config da
  POETIC POST FRASE (`configurar.py --pasta elevenlabs_env=...`) → `.env` ao lado deste script → `~/.env`. **Só aceita valor que comece com `sk_`** — a env var da máquina guarda o
  **ID hex de 64 chars**, que a API rejeita com 400, e por isso é pulada. Cada pessoa usa a
  própria chave: **nunca** copiar uma chave pra dentro da skill, pra um zip ou pra qualquer coisa compartilhada.
- **Cache por hash do arquivo** em `~/.cache/poetic_transcricao/` (disco local, fora da skill). Re-rodar pra trocar nomes, formato
  ou gerar SRT **não gasta crédito** nem pede chave. O cache leva em conta idioma e nº de falantes.
- **Vídeo e arquivo grande**: o Scribe recusa acima de ~500MB, então o script extrai o áudio e
  converte pra MP3 mono 128k antes de enviar (90 min ≈ 55MB). Transparente, não precisa fazer nada.
- **Rede com proxy TLS corporativo**: o upload grande quebra com
  `CERTIFICATE_VERIFY_FAILED: self-signed certificate in chain` (e só no POST, o GET passa).
  O script já chama `truststore.inject_into_ssl()`, que usa o repositório de certificados do
  Windows. **Nunca usar `verify=False`.**
- **Mics desbalanceados**: se um mic gravou muito abaixo dos outros, o script avisa
  (`[aviso] mics desbalanceados em XX dB`). Acima de ~15 dB o canal fraco vira vazamento
  amplificado e rouba fala dos vizinhos. Caso real: RH367, mic a -21 dB fez a convidada aparecer
  com 105 linhas que eram fala dos outros. O tratamento é silenciar o canal fraco fora dos trechos de fala própria antes de transcrever. A margem de dominância é **bimodal**: fala real fica em
  45-56 dB, vazamento abaixo de ~23 dB — o salto no meio é o divisor.
- **Scribe junta tokens adjacentes** sem pausa ("aceitar.Mas") e pode devolver `audio_event`
  longo englobando fala (risada): ler o trecho antes de citar.
- **Scribe sai da quota Pro** (1,5M créditos/mês), não gera fatura extra.

## Formato de saída

```
TRANSCRIÇÃO — <titulo>
Arquivo: <caminho da origem>
Duração 00:41:13  ·  9.669 palavras  ·  gerado em 07/10/2026  ·  ElevenLabs Scribe

FALANTES (tempo de fala aproximado)
  MARCOS PELOZATO (convidado): 22 min
  FERNANDO (host): 6 min

COMO LER
  - [hh:mm:ss] é o tempo no arquivo original: dá pra ir direto no ponto.
  - Falantes identificados pelos microfones isolados de cada um ...
  - (risos), (aplausos) etc. são eventos de áudio: bom indício de momento de corte.

==============================================================================

[00:00:04] FERNANDO: Ele falou que vai. Proposta dele que-
[00:00:07] MARCOS PELOZATO: Mas é político, né?

— fim (00:41:13) —
```

Quebra de linha: na troca de falante, em pausa > 1,2s, ou após 150 chars na próxima pontuação
(limite duro em 560). Eventos de áudio entram inline como `([riso])`.

## Relacionado

- Vai junto da skill **POETIC POST FRASE** (`frase.py transcrever` chama este script e registra o TXT no bloco).
- `roi-corte-multicam` (se instalada) — episódio ROI: gera o multicam **e** a transcrição.
