# 01 · Minerar as frases (critério hook-first)

Base: a régua viral dos cortes ROI (`02_REGUA_VIRAL.md`), traduzida pra uma frase que vive sozinha num card.
Padrão: **5 frases por palestra** (um bloco). Se a palestra render menos com qualidade, entregar menos e dizer por quê.

## Antes de escolher
- Ler a transcrição **inteira** (etapa `leitura`). Escolher só pelo começo da palestra é o erro mais comum.
- Saber quem é o palestrante na transcrição: com vários falantes, anotar o rótulo dele em
  `pessoa.rotulo_transcricao` (ex.: `SPEAKER 2`). Apresentador, mediador e plateia não entram.

## O que faz uma frase entrar (pelo menos 2 destes)
1. **Se sustenta sozinha.** Quem nunca viu a palestra entende. Sem "isso", "ele", "aquele caso", "como eu falei".
2. **Contraste ou virada.** "Não é X, é Y"; "A e B é a mesma coisa"; a segunda metade derruba a primeira.
3. **Imagem concreta.** "Mídia é carne de vaca", "commodity", "guerra x batalha". Metáfora que gruda.
4. **Verdade contraintuitiva com uso pro público** (empresário, gestor, quem faz marketing). Dá vontade de mandar
   pra alguém.
5. **Número ou marca** quando ajuda ("Blockbuster tinha 5 bilhões de dólares"; "1% a mais").

## O que derruba
- Frase motivacional genérica ("acredite no seu sonho"), que qualquer um diria.
- Piada ou ironia que só funciona no tom de voz.
- Número dito com hesitação ou corrigido logo depois.
- Fala de outra pessoa, ou citação que o palestrante faz pra discordar.
- Polêmica fora do tema (política, religião) e ataque a pessoa ou empresa.
- Frase que muda de sentido sem o contexto (etapa `contexto`: ler 1 min antes e depois).

## Do falado pro card
- **Normal = a preparação; negrito = o fecho** (a frase que pega). O negrito começa sempre numa linha nova.
- Pode: tirar muleta ("né", "tipo", "assim"), repetição, começo hesitante; juntar duas frases vizinhas da mesma ideia.
- Pode manter o registro falado ("tá", "pra", "a gente"): é a voz da pessoa.
- **Não pode:** palavra que ele não disse (fora conectivo mínimo), trocar número, mudar o sentido, juntar trechos
  distantes como se fossem uma fala só.
- O `frase.py localizar` mede isso: cobertura (quanto do card está na fala) e as palavras novas. Abaixo de 90% ou com
  mais de 2 palavras novas, ler e justificar ou corrigir.

## Como anotar no bloco.json
```json
{"normal": "O papel do marketing\nnão é fazer posts bonitos.",
 "negrito": "É entregar mais retorno\nsobre o capital investido.",
 "dica": "00:17:40", "transcricao": "t1"}
```
`dica` (opcional) é o tempo aproximado que você viu na leitura; o localizar procura ±5 min em volta dele.
`transcricao` (opcional) fixa em qual transcrição procurar quando há mais de uma (parte 1, parte 2).
