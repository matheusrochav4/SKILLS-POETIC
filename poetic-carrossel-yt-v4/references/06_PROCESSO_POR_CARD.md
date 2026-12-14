# 06 · Processo fixo, card por card (obrigatório em todo carrossel)

Nasceu dos ajustes do dono da skill no Muse e no China Nordeste (06 a 08/12/2026). Em vez de esperar ele
apontar card a card ("essa imagem não tem a ver", "cortou a cabeça", "tá fechada", "cortou esse
detalhe"), a skill faz a mesma checagem em TODOS os cards, na mesma ordem, antes de mostrar o board.
Regras de design por trás de cada etapa: `00_DESIGN.md`.

## 0. Antes do primeiro card: o mood do carrossel
Olhar todas as artes do post (`folha.py` ou os slides) e escrever em `carrossel.json` → `"mood"`:
- **estilo:** foto realista, composição editorial, ilustração 3D, print de interface...;
- **luz e paleta:** ex.: "fim de tarde dourado, vermelho da China, verde e amarelo do Brasil, sertão seco";
- **símbolos recorrentes:** ex.: bandeiras da China, do Brasil e de Pernambuco, chapéu de couro, mapa do Nordeste;
- **o que nunca entra:** rosto de pessoa real gerado do zero, texto, logo.

É esse texto que vai nos prompts do Flow de imagem gerada (§3, passo F), pra imagem nova parecer do
mesmo carrossel.

## 0b. Texto atemporal
Antes das fotos: `checar_datado.py CFG`. O que envelhece ("acabou de", números que mudam, fato sem ano)
vira proposta "hoje x atemporal" pro dono da skill aprovar (`02_TEXTO.md`, "Atemporal").

## 1. Para cada card, nesta ordem (A a I)

**A. O que o texto mostra.** Uma linha com o objeto, ação, pessoa ou lugar ESPECÍFICO do card. Não o tema.
- Certo: "o data center da ByteDance em obra no Pecém, movido a eólica".
- Errado: "investimento chinês no Nordeste".

**A2. Foto do slide é só ponto de partida (v2.7, Virginia).** Recorte de slide da V4 quase sempre mostra
pedaço de pessoa (rosto cortado pelo título, só um microfone, cabeça dentro de outra moldura). Se o recorte não
mostra a pessoa INTEIRA fazendo o que o texto diz, ir direto pro D5 (Google Imagens pelo Chrome) com o fato
do card: "Virginia repórter Globo Copa", "Virginia Domingão", "Defante CazéTV torcedores".

**A3. Caixa da foto abaixo de ~300 px:** o texto está longo demais pra foto respirar. Se o carrossel tem
menos de 10 cards, dividir o card em dois no ponto natural (antes de uma lista ou de "pergunta:"), com " >"
no fim do primeiro. O texto continua o da V4, só repartido. Colagem vertical em caixa baixa: mostrar
inteira na altura da caixa e preencher a sobra com a cor do fundo da arte.

**B. O que a foto candidata mostra.** Uma linha, olhando a imagem (Read), não o nome do arquivo.

**C. Bate?** Só passa se a foto mostra o que está em A:
- o objeto específico, e não só o lugar ou o tema (a ZPE do Pecém não é o data center, G38; o
  guindaste não é "três movimentos", G37);
- o exemplo do texto, não o assunto geral (lista de compras, dono pedindo receita, G30);
- sem print de interface solto (P34);
- **o objeto EXATO do fato** (v2.7, Ferrari card 3): se o texto fala do carro que a Ferrari pediu de volta,
  a foto é a Purosangue, não a 488 que ele comprou depois. Pergunta obrigatória: "é a mesma coisa que a
  frase cita (modelo, pessoa, lugar, momento)?".

Bateu: pular pra G. Não bateu: D.

**D. Procurar imagem do que é falado**, nesta ordem:
1. outro card ou quadro de vídeo do próprio post (M37);
2. material OFICIAL: newsroom, site ou assessoria da empresa, memorial do projeto, quadro em 1920 do vídeo oficial;
3. a matéria que é fonte do fato: og:image e as imagens do corpo, na maior versão (tirar o `/750x500/` etc. da url);
4. Wikimedia Commons com licença livre.
5. **Google Imagens pelo Chrome do MCP** com as palavras do fato, do jeito que uma pessoa buscaria
   ("funkeiro ostentando puro sangue na favela"). Abrir a matéria do resultado (UOL etc.) e pegar a imagem
   do corpo na MAIOR versão (no imguol, `_v2_4x3.jpg` dá 1000 px). Se o download direto for bloqueado,
   abrir a imagem no Chrome e salvar pelo screenshot no tamanho natural.

Guardar o que achou em `fontes/busca_<tema>/` e abrir tudo numa folha (`folha.py`) antes de escolher.

**D2. Fato que as fontes não confirmam:** se, ao buscar imagem, as matérias contam o caso diferente do texto
da V4 (Ferrari card 3: nenhuma fala em "funk" nem em "pagar 3x"), não mexer no texto: anotar no README em
"A conferir com o dono da skill" e avisar no relatório.

**E. Achou algo que mostra o que é falado?**
- **Pessoa real em quadro de vídeo minúsculo** (~200 a 330 px, janela vertical): NÃO passar no Flow pra
  ampliar ou abrir, porque ele redesenha o rosto. Procurar foto de divulgação da pessoa nas matérias
  (og:image de 1200 a 1280 px costuma ter). Na CazéTV, todas as fotos do Casimiro vieram assim.
- Resolução boa (ampliação no card ≤ 1,0, dita pelo `recortar.py`): usar.
- Baixa, mas a imagem é nítida e serve: **upscale idêntico no Flow** (`03_IMAGENS.md` §4).
- Borrada demais, ou só um pedaço sem graça (o render da fachada do data center): conta como "não achou". Ir pra F.

**F. Não achou nada que mostre o que é falado: gerar no Flow**, no mood do carrossel (§0):
- prompt = o que A diz, em cena concreta e fotografável + o `mood` + "no text, no letters, no logos";
- pessoa: sem rosto de pessoa real gerado do zero (mãos, costas, silhueta);
- pedir 2 opções (x2) e escolher a que mostra a AÇÃO do texto; a outra fica como `alt_<nome>.jpg`;
- conferir se a cena é crível: pessoas olhando pro que fazem, objetos poucos e no lugar (G41, `05_FLOW.md`);
- no README, escrever que é ilustração gerada, não foto real.
- Receitas: `05_FLOW.md` ("Gerar do zero").

**G. Enquadrar** (`00_DESIGN.md` §6):
1. listar os elementos da imagem (pessoas, objetos, bandeiras, detalhes da borda);
2. recortar a partir da imagem INTEIRA; conferir que todos os elementos estão dentro;
3. nada cortado (cabeça, topo de produto) e nada encostando na borda; folga em cima;
4. imagem fechada demais pra caixa: abrir no Flow "câmera se afastando" (ver `05_FLOW.md`);
5. capa: protagonista grande e centralizado pelo corpo;
6. colagem/print com vários elementos: inteira, centralizada, fundo da própria arte estendido em volta;
   **colagem do slide da V4** (painéis com canto arredondado, fundo branco): remontar com
   `colagem.py <img> <saida> --caixa 920x<h>` (painéis inteiros, cantos retos, faixa preta, proporção da
   caixa). Se avisar "corta X%": `--so` com o painel principal (Ferrari card 7 ficou só a Casa Lalá) ou
   abrir no Flow. Depois, restauro no Flow (G44);
7. qualquer corte: abrir o slide original e conferir se o corte vem de lá antes de aceitar.

**H. Resolução final: medir a resolução EFETIVA, não a largura.** Uma og:image de 1280 px pode ser uma
foto de 600 px ampliada e recomprimida (o Casimiro do card 3 da CazéTV estava pixelado com "1280 px").
- `py -3 -I nitidez.py --cfg CFG` mede cada foto (reduz e amplia de volta: o que não perde nada não tinha
  detalhe) e diz a ampliação EFETIVA no card.
- Acima de 1,0 = mole = **Flow obrigatório**, mesmo com a largura "boa".
- **Flow padrão (v2.7):** toda foto que ainda não passou pelo Flow e tem menos de 2000 px efetivos vai pro
  Flow, mesmo com ampliação ≤ 1,0 (o script marca "FLOW PADRÃO"). Frame de vídeo, og de matéria e slide
  da V4 têm borrão e compressão que a medida de resolução não pega (Ferrari cards 2, 3, 5 e 8, G43).
  Borrão não se mede bem por número: a regra é pela origem.
- **Depois de todo resultado do Flow: caçar texto e logo inventados** (placa, van, camiseta, letreiro).
  Ferrari card 3: o Flow escreveu "NOANSPORT TRANSPORT" numa van. Se aparecer: deixar fora do recorte e
  anotar no README "não arrastar pra X", ou refazer pedindo "no text on vehicles/signs".
- No Flow, o prompt pede "restore as a clean, sharp, high-resolution photo ... remove the JPEG blockiness
  and pixelation", com rostos e letras iguais. Se precisar de folga, abrir no mesmo passo.

**I. Máscara e anotação.**
- Aplicar a foto em máscara (`mascara.py`, só o card mexido com `--so`), pra ele poder reenquadrar.
- Preencher a linha do card na tabela "Auditoria das fotos" do README (o `auditar_fotos.py` gera o
  esqueleto): card | o texto mostra | a foto mostra | decisão (post / oficial / matéria / Commons /
  upscale / gerada) | origem.

## 2. CTA (último card): o mesmo processo, mais
- Arte do CTA da V4 com TODO o texto tirado no Flow; texto vai pro card; caixa vermelha só na ação
  (`00_DESIGN.md` §7).
- A arte é vertical: abrir no Flow pra caixa larga.

## 3. Antes de mostrar o board
- `auditar_fotos.py CFG --alturas ...`: folha com o texto de cada card ao lado da foto (`auditoria_fotos.jpg`). Abrir e reler card por card: A bate com B?
- Screenshot de todos os cards (`09_DOD.md`): `revisar_board.py CFG` gera o JS que tira o print de cada
  card; olhar cada um procurando linha estourada (texto passando da margem), foto mole, borda interna,
  texto inventado.
- **Texto mudado depois do build** (atemporal, correção): as linhas são frames separados, então a frase nova
  pode estourar a linha (Ferrari card 2). Depois de qualquer troca de texto, print do card; se estourou,
  quebrar a linha em duas (novo frame "Linha" com o resto) ou regenerar o card pelo `gerar_build.py`.
- Só então mostrar ao dono da skill, com a tabela da auditoria no relatório quando houve troca.

## 4. Quando o dono da skill apontar um problema num card
- Corrigir a causa no `carrossel.json`/script e re-rodar SÓ aquele card (`--so`), sem desfazer o que ele
  reenquadrou nos outros.
- Conferir se o mesmo problema existe nos outros cards e nas cópias do board (V2) e avisar.
- Registrar no mesmo dia (`registrar_erro.py` + `registrar_licao.py`) e, se valer pra qualquer carrossel,
  pôr aqui ou no `00_DESIGN.md`.
