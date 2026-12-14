# 11 · Tratar as imagens em qualquer ferramenta (Flow, MCP, API ou manual)

Pedido do dono da skill (13/12/2026): "deixar a skill aberta para fazer esse processo de imagens em outro
lugar, via MCP ou API". O Flow pelo navegador continua sendo o padrão (0 crédito), mas o passo 6 da
skill não depende dele: qualquer ferramenta serve se cumprir o contrato abaixo.

## 1. O contrato (igual pra todo provedor)
**Entrada** (gerada pela skill, não muda):
- `_playwright_mcp_out/flow_<slug>/in<n>_<nome>.jpg`: canvas 1920×1080 do `canvas_flow.py`, com a foto
  no centro e cinza #808080 onde falta quadro (o cinza é "canvas vazio" a completar);
- `<projeto>/flow_prompts.json`: `{"in<n>_<nome>.jpg": "<prompt>"}`. O prompt é texto puro, serve pra
  qualquer modelo (moldes em `03_IMAGENS.md` §4 e `05_FLOW.md` "Receitas").
- 2ª passada (abrir pra cima/lados, G54): `ab<n>_<nome>.jpg` do `canvas_abrir.py`.

**Saída** (o que o provedor tem que devolver):
- uma imagem por entrada, com a MESMA cena: mesmos rostos, roupas, marcas e posição; texto/logo/etiqueta
  pedidos tirados; o cinza preenchido continuando a cena; nada inventado (gente, letra, logo);
- de preferência 16:9 e com 2000 px de largura ou mais (o Flow devolve 2752×1536);
- nunca esticada (upscale que muda a proporção estraga o rosto).

**Importar:** `py -3 -I SC/importar_imagens.py CFG <pasta ou arquivos> --provedor <nome> [--abertas]`.
Ele acha a foto pelo nome do arquivo (ou pela imagem), grava `flow_2k/up_<nome>.jpg` sem esticar, marca
`flow_outpaint` quando a saída não é 16:9 ou não bate com a entrada, anota `"provedor"` na foto e grava a
etapa. Daí em diante tudo é igual: `conferir_upscale.py`, olhar rostos, `previa_recortes.py`, `mascara.py`.

**Regras que valem em qualquer provedor:**
- Custo: Flow = 0 crédito. Qualquer provedor que cobra (Higgsfield, Magnific, API paga): dizer ao dono da skill
  o custo estimado ANTES e só rodar com o ok dele.
- Magnific só se o dono da skill pedir pelo nome (G10); se usar por engano, apagar o que foi gerado.
- Rosto real não pode ser redesenhado: comparar rosto por rosto com a entrada, como no Flow.
- Todo resultado é olhado atrás de texto e logo inventados (placa, camiseta, van).
- Login, chave e conta são do dono da skill: nunca digitar senha; chave só de variável de ambiente ou arquivo
  que ele indicar, nunca escrita na skill.

## 2. Provedores já mapeados
| provedor | como chamar | serve pra | observação |
|---|---|---|---|
| **Google Flow (padrão)** | Chrome do MCP ou `SC/flow_cdp/flow.mjs` | upscale idêntico, tirar texto, abrir (outpaint), gerar no mood | 0 crédito; Nano Banana 2.1 quando o 3 dá limite (`05_FLOW.md`) |
| **Higgsfield** | skill `higgsfield-generate` / CLI `higgsfield` / MCP `claude_ai_Higgsfield` | edição com imagem de referência (`generate_image` com a entrada como referência), `outpaint_image` (abrir), `upscale_image`, `remove_background` | cobra crédito: `estimate_image_cost` antes; baixar o resultado e importar |
| **Gemini API (Nano Banana)** | `google-genai` (`pip install google-genai`), chave em `GEMINI_API_KEY`; `client.models.generate_content(model=<modelo de imagem>, contents=[prompt, imagem])` | o mesmo do Flow (é o mesmo modelo) | listar os modelos de imagem disponíveis na chave antes; 429: ver memória `gemini_429_limit_zero_vs_cota` (limit 0 = trocar modelo) |
| **Adobe Firefly (MCP Adobe for creativity)** | `adobe_mandatory_init` e depois `image_generative_expand` (abrir), `image_fill_area` (tirar texto/logo de uma área), `image_crop_and_resize` | abrir e limpar áreas | bom pra remover texto de área marcada; não faz upscale idêntico |
| **Magnific (MCP)** | `images_upscale`, `images_expand` | upscale e outpaint | SÓ com pedido explícito do dono da skill (G10) |
| **Manual / outra ferramenta** | Photoshop (preenchimento generativo), ChatGPT, Midjourney, o que for | qualquer etapa | salvar com o nome `in<n>_<nome>` (ou só `<nome>`) numa pasta e importar |

Provedor novo que der certo: acrescentar uma linha nesta tabela (comando exato, o que funcionou, custo) e
uma lição (`registrar_licao.py`).

## 3. Como escolher no carrossel
- **Por computador (1ª execução):** `configurar.py --mostrar`; se "NÃO CONFIGURADO", perguntar à pessoa
  (AskUserQuestion) onde GERAR imagem nova e onde fazer UPSCALE/limpeza, e gravar com
  `configurar.py --gerar <x> --upscale <y> [--credito sim]`. Fica em `%USERPROFILE%\.config\poetic_carrossel_yt_v4\config.json`,
  fora da pasta da skill, então copiar a skill pra outro computador não leva a escolha junto.
- `carrossel.json` → `"provedor_imagem": "flow"` (padrão) ou outro nome da tabela. Pode variar por foto
  (`foto.provedor`, o importador grava). O README diz qual provedor tratou cada foto.
- Misturar é permitido (ex.: Flow pra 8 fotos e Firefly pra limpar uma área difícil); cada foto passa
  pelas mesmas conferências.
- Se o provedor escolhido travar (limite, fora do ar, login), parar e dizer qual etapa travou; propor
  outro provedor da tabela, sem trocar sozinho por um que cobra.
