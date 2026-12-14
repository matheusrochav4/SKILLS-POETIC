# LEIA PRIMEIRO · POETIC POST FRASE

> Para o Claude: este arquivo dá o contexto inteiro antes de abrir o `SKILL.md`. Leia tudo, olhe os
> `exemplos/` e só então siga o `SKILL.md`. As etapas são controladas por `frase.py etapas`.

## 1. O que esta skill entrega
Transforma uma **palestra, aula ou entrevista gravada** num **bloco de 5 cards de frase estilo tweet**:
- cards **1080×1350**, fundo branco;
- avatar redondo, nome, selo azul e @ da pessoa;
- a frase em texto normal + o **fecho em negrito** em linha nova;
- a **descrição do post** num painel ao lado (na ordem dos cards);
- na entrega: um PNG por frase, as transcrições e o `00 - ONDE ACHAR CADA FRASE.txt` (o tempo exato e a fala
  original de cada card).

## 2. Olhe os exemplos antes de começar
`exemplos/DENER/` traz dois blocos reais entregues (Dener Lippert):
- `Dener Lippert - G4 Valley 2026 - 01.png` a `05`;
- `Dener Lippert - MGA Day 05-10 - 01.png` a `05`;
- `00 - ONDE ACHAR CADA FRASE.txt`: como cada card aponta pro tempo e pra fala original;
- as transcrições ficam fora do pacote; o `00 - ONDE ACHAR` mostra o formato (tempo e fala original).

**O padrão é o destes cards:**
- a frase é dele, só enxugada;
- quebra de linha à mão, sem palavra sozinha;
- o negrito fecha a ideia.

## 3. Como funciona (o modelo mental)
```
vídeo/áudio ─► transcrição (junto/roi-transcrever, ElevenLabs Scribe) ou TXT/SRT pronto
     │  ler INTEIRA
     ▼
minerar 5 frases (régua viral, references/01 e 02) ─► bloco.json (fonte única)
     │  frase.py localizar: tempo + fala original + fidelidade (cobertura ≥ 90%, ≤ 2 palavras novas)
     │  contexto (1 min antes e depois) ─► descrição ─► frase.py checar (0 erro)
     ▼
frase.py build ─► JS na API do pen.dev ─► destino (§4) ─► ids
     │  olhar card por card ─► ok
     ▼
export-js ─► entregar (PNGs + transcrições + ONDE ACHAR + descrição)
```
- **O bloco.json é a fonte única.** Corrige-se lá e refaz-se o `build`. Nunca remendar só no board.
- `frase.py etapas <bloco> --ate mostrar` / `--ate entregar` diz o que falta. As etapas manuais (leitura,
  mineração, contexto, prints) são marcadas só depois de feitas.

## 4. Onde a arte é montada (escolha da pessoa)
**pen.dev, Figma ou Artlab**, escolhido na primeira vez (`configurar.py --pasta destino=...`). O `frase.py build`
já manda pro destino (`destinos/DESTINOS.md`).
- **pen.dev:** `eval(ReadAsset("poetic_frase/<slug>.js"))` no execute, depois `frase.py ids`.
- **Figma:** plugin local "POETIC montar", qualquer plano. A pessoa roda e cola o resultado em `frase.py ids`.
- **Artlab:** monta e grava os ids sozinho. O `export-js` exporta os PNG direto.

## 5. Primeira execução neste computador
1. `py -3 -I scripts/configurar.py --verificar`. Faltou algo: `--instalar`.
2. Perguntar (AskUserQuestion):
   - onde montar as artes;
   - onde entregar os PNG;
   - qual `.pen` usar, se for pen.dev;
   - a chave do ElevenLabs pra transcrever (cada pessoa usa a sua, num `.env`). Sem chave, a transcrição tem que vir pronta.
3. Vão junto, em `junto/`, as skills `roi-transcrever` e `roi-cortes-virais` (`INSTALAR.md`).

## 6. Regras que não se quebram
1. **A frase é dele, não nossa.** Pode enxugar ("né", repetição). Nunca acrescentar palavra, trocar número ou
   mudar o sentido. Toda frase tem tempo e fala original achados na transcrição.
2. Ler a transcrição inteira antes de escolher. É melhor ter menos de 5 frases, com motivo, do que 5 fracas.
3. Conferir o contexto: a frase não pode ser ironia nem citação de outra pessoa. Fala de mediador ou da plateia não entra.
4. Quebra de linha à mão, sem palavra sozinha; o negrito é o fecho, em linha nova.
5. Texto publicado sem travessão, em pt-br, com os números iguais aos da transcrição.
6. Exportar e entregar só com o ok da pessoa.

## 7. Mapa dos arquivos
| arquivo | pra quê |
|---|---|
| `SKILL.md` | o pipeline (11 passos) |
| `references/01_MINERACAO.md` · `02_REGUA_VIRAL.md` | critério das frases |
| `references/03_CARD.md` · `04_DESCRICAO.md` · `05_ENTREGA.md` | card, descrição, entrega |
| `references/08_LICOES.md` · `09_DOD.md` · `10_CASOS.md` | lições, definição de pronto, casos |
| `scripts/frase.py` | novo, transcrever, usar-transcricao, localizar, checar, build, ids, export-js, entregar, etapas |
| `destinos/` | pen.dev, Figma, Artlab (`DESTINOS.md`) |
| `assets/` | fontes Inter, avatares que já vêm (Dener, Flávio Augusto) |
| `junto/` | roi-transcrever e roi-cortes-virais |
| `INSTALAR.md` | instalar em outro computador |
| `exemplos/` | blocos reais entregues (Dener) |

## 8. Antes de dizer "pronto"
- `frase.py etapas <bloco> --ate mostrar` sem pendência, antes de mostrar o bloco.
- `--ate entregar` sem pendência, antes de exportar.
- `references/09_DOD.md` item por item. Se o config tiver `erros_md`, a linha `Conferência de erros: ...`.
