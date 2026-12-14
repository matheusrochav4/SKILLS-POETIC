# 04 · pen.dev neste fluxo

- **Documento ativo:** o `execute` age no .pen aberto. Confirmar com `get_app_state` antes de montar.
  O caminho do .pen tem espaço: na uri, trocar por `%20`.
- **ReadAsset** só lê arquivo ao lado do .pen. Por isso o builder e os specs moram em
  `<pasta do .pen>/poetic_diagrama/`; o `sync_builder.py` copia da skill.
- **Cada execute tem escopo próprio.** Recarregar o builder com
  `eval(ReadAsset("poetic_diagrama/builder_1080.js"))` em toda chamada. Variável sem const/let vira
  global, mas não confiar: guardar os ids no relatório.
- **Layout calcula depois do execute.** Bounds, `problems` e alturas de frame `fit_content` lidos na
  mesma chamada da montagem vêm errados. Por isso `FINALIZE` e `AUDIT` rodam num execute separado.
- **Lugar no canvas:** `POST(ancora, ...)` usa `FindEmptySpace` abaixo da âncora. A âncora é o board
  anterior da série ou a página. Os 10 do Cientista estão na Página 1 em x 15432 a partir de y 14000.
- **Refazer:** `Delete(board)` e `POST` de novo a partir do spec corrigido. Remendo à mão some na
  próxima montagem.
- **Screenshot** sai com ~400 px. Serve pra composição. Nitidez, corte de imagem e tamanho real se
  conferem no PNG exportado (P31: o export recortou a capa do material diferente do print).
- **Imagem:** fill `{type:"image",url:"./images/...",mode:"cover"}`. Pra imagem não cortar, o frame
  tem que ter a proporção da imagem (capa do material 1200×630).
- **Visitor pesado** dentro de execute pode dar "InternalError: interrupted" e reverter tudo. Manter
  os visitors simples (1 post por execute).
- **Texto com `\n`:** dentro do builder usar `PD.NL`. Literal `\n` em template string do pen vira
  barra-n.
- **Salvar** (`mcp__pencil__save`) no fim de cada passo que mexe no .pen.
- **Página de teste:** pra testar formato novo, criar a página "Teste POETIC (apagar)" e apagar no fim.
