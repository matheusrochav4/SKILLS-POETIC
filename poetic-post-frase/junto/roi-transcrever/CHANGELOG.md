# Changelog — skill ROI Transcrever (roi-transcrever)

## 2026-12-14 — vai junto na POETIC POST FRASE (cópia portátil)
- `transcrever.py` passa a morar dentro da pasta da skill; cache em `~/.cache/poetic_transcricao`; ffmpeg pelo PATH ou
  pelo winget de qualquer usuário; chave também pelo `.env` apontado no config da POETIC POST FRASE.
- Nenhum caminho do computador de origem. Cada pessoa usa a própria chave do ElevenLabs.

Padrão pra próximas edições: o que mudou, por que, e o caso real que ensinou.

## 2026-10-08 — nascimento (renomeada pra roi-transcrever, padrao das skills ROI)
Destilada do fluxo de transcrição que amadureceu nos episódios ROI (RH367 a RH376) e
generalizada pra qualquer material falado: palestra, aula, gravação de conteúdo, reunião.

- Motor no workspace de origem (hoje vai dentro desta pasta: `transcrever.py`). Aceita vídeo ou áudio (extrai e
  converte sozinho), ou uma pasta (pega o maior arquivo de mídia).
- **3 modos de falante**, escolhidos pelo material:
  `--mic` (mics isolados, método preciso) · `--falantes=N` (diarize do Scribe) · nada (texto corrido).
- Formato ROI: cabeçalho + FALANTES com tempo de fala + COMO LER + `[hh:mm:ss] NOME:` +
  `— fim —`, UTF-8 com BOM. `--srt` gera legenda junto.
- Cache por hash (arquivo + idioma + nº de falantes): trocar nomes ou gerar SRT não gasta crédito.
- `load_api_key()` aceita **só** valor `sk_`, porque a env var da máquina guarda o ID hex que a
  API rejeita com 400 e mascarava o `.env` correto.
- `truststore.inject_into_ssl()` embutido: o proxy TLS corporativo quebra upload grande
  (`CERTIFICATE_VERIFY_FAILED`, só no POST). Nunca `verify=False`.
- Aviso de **mics desbalanceados** acima de 15 dB. Caso RH367: mic a -21 dB fez a convidada
  aparecer com 105 linhas que eram fala dos outros, e inflou a câmera geral de ~4% pra 19,4%.
  A margem de dominância é bimodal (fala real 45-56 dB, vazamento < 23 dB).
- Chave guardada num `.env` com `.gitignore` — fora da pasta versionada da
  skill, pra não vazar em commit nem em pacote compartilhado.
- Testado nos 3 modos: mics (RH376, bate com a entrega oficial), diarize 2 vozes + SRT, e corrido.
