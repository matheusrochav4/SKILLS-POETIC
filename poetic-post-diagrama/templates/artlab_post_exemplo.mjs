// Modelo de spec de post pro Artlab (era o D02 do Cientista do Marketing 2024). Copiar pra pasta de specs da fonte,
// renomear (<COD>.mjs) e trocar o conteúdo. Montar: node <skill>/artlab/montar.mjs post <spec.mjs> <prefixo do doc> <x> <y>
import { homedir } from "node:os"; import { join } from "node:path"; import { pathToFileURL } from "node:url";
const SKILL = process.env.POETIC_DIAGRAMA_SK || join(homedir(), ".claude", "skills", "poetic-post-diagrama");
const { b, tag, CTA, fim, barras, COR } = await import(pathToFileURL(join(SKILL, "artlab", "desenhos.mjs")));
const { K, R, OFF, GR } = COR;
export default { codigo: "D02", titulo: "O canal mais barato pode ser o pior", sub: "formato do miolo: duas colunas de barras (custo x o que o cliente deixa)", cards: [
 { tipo: "capa", rotulo: "capa", tfs: 64, title: ["O canal mais barato", ["pode ser", tag("o pior.")]], h: 580, desenho: H => barras(H, 450, [{ x: 70, w: 130, h: 22, cor: GR, top: "R$ 100", bot: "custa" }, { x: 240, w: 130, h: 84, cor: K, top: "R$ 380", bot: "deixa" }, { x: 550, w: 130, h: 44, cor: GR, top: "R$ 200", bot: "custa" }, { x: 720, w: 130, h: 400, cor: R, top: "R$ 2.000", bot: "deixa" }]) + H.lbl("canal barato", 220, 520, { al: "center", w: 400, fs: 36, b: true }) + H.lbl("canal caro", 700, 520, { al: "center", w: 400, fs: 36, b: true }) },
 { tipo: "frase", rotulo: "ideia", linhas: ["Custo por cliente", ["só mostra o que ", b("sai.")]], sub: ["Falta olhar o que esse cliente", "deixa no caixa depois."] },
 { tipo: "diagrama", rotulo: "o custo", title: [["Dois canais, ", b("dois custos.")]], h: 500, desenho: H => barras(H, 420, [{ x: 130, w: 220, h: 170, cor: K, top: "R$ 100", bot: "Canal A", fs: 60 }, { x: 570, w: 220, h: 340, cor: K, top: "R$ 200", bot: "Canal B", fs: 60 }]), rodape: [["Pelo custo, ", b("o canal A ganha.")], "Traz cada cliente pela metade do preço."] },
 { tipo: "diagrama", rotulo: "o que deixa", title: [["E o que cada cliente ", b("deixa?")]], h: 500, desenho: H => barras(H, 420, [{ x: 130, w: 220, h: 65, cor: K, top: "R$ 380", bot: "Canal A", fs: 60 }, { x: 570, w: 220, h: 342, cor: R, top: "R$ 2.000", bot: "Canal B", fs: 60 }]), rodape: [["O cliente do B deixa ", b("5 vezes mais.")], "O canal caro traz quem compra mais."] },
 { tipo: "bloco", rotulo: "a conta", modo: "metade", secoes: [{ rot: "Canal A, o barato", big: "3,8x", linhas: [["Cada R$ 1 vira ", b("R$ 3,80.")]] }, { rot: "Canal B, o caro", big: "10x", br: true, linhas: [["Cada R$ 1 vira ", b("R$ 10.")]] }] },
 { tipo: "frase", rotulo: "virada", dark: true, linhas: ["A média dos dois", [b("esconde isso.")]], sub: ["Ela mostra um cliente", "que não existe em canal nenhum."] },
 { tipo: "frase", rotulo: "o nome disso", linhas: ["Separar pra comparar", ["tem nome: ", b("cohort.")]], sub: ["Um grupo de clientes com algo em comum,", "acompanhado ao longo do tempo."] },
 { tipo: "lista", rotulo: "aplicação", title: [["Separe ", b("seus clientes")]], itens: [{ n: "1", t: "Por canal", d: "De onde cada um veio. É a primeira conta a fazer.", red: true }, { n: "2", t: "Por mês de entrada", d: "Quem entrou junto é acompanhado junto." }, { n: "3", t: "Por perfil", d: "Faixa de idade, por exemplo. Grupos diferentes compram diferente." }] },
 { tipo: "frase", rotulo: "síntese", linhas: ["Cliente bom não é", "o que custa menos.", ["É o que", tag("deixa mais.")]] },
 ...CTA(["Quer saber qual canal", [b("vale a pena pra você?")]], "roi")],
 checagem: ["OK · CAC de R$ 100 x R$ 200 e LTV de R$ 380 x R$ 2.000 (p. 205).", "NOTA · o livro usa Facebook e Google num exemplo hipotético ('pode descobrir que'). O card diz Canal A e Canal B pra não virar acusação contra uma plataforma.", "NOTA · conta nossa: 380 / 100 = 3,8; 2.000 / 200 = 10; 2.000 / 380 = 5,26 (card: '5 vezes mais', arredondado pra baixo).", "OK · médias podem esconder diferenças entre grupos e o cohort é o antídoto (p. 204).", "OK · cohort = agrupamento de clientes com uma característica em comum; tipos: safra, canal de mídia e perfil demográfico (p. 205 e 206)."],
 descricao: `O canal que traz o cliente mais barato pode ser o pior canal que você tem. Parece contradição, mas é só uma conta que ficou pela metade.

O custo por cliente mostra quanto dinheiro sai pra trazer cada pessoa. Ele não mostra quanto essa pessoa deixa depois.

Um exemplo. O canal A traz cada cliente por R$ 100. O canal B cobra R$ 200, o dobro. Olhando só o custo, qualquer um colocaria mais verba no A.

Agora veja o que cada cliente deixa durante o relacionamento: no canal A, R$ 380. No canal B, R$ 2.000. Na ponta do lápis, cada R$ 1 colocado no A vira R$ 3,80. No B, vira R$ 10.

O canal caro traz quem compra mais.

E por que tanta gente não percebe? Porque olha a média. Quando você junta os dois canais num número só, a diferença some. A média mostra um cliente que não existe em canal nenhum.

O jeito de resolver tem nome: cohort. É um grupo de clientes com algo em comum, acompanhado ao longo do tempo. Dá pra montar de três formas:
1. Por canal: de onde cada cliente veio.
2. Por mês de entrada: quem chegou junto é acompanhado junto.
3. Por perfil: faixa de idade, por exemplo.

Comece pelo canal. Pegue os clientes que entraram há alguns meses, separe pela origem e some quanto cada grupo já comprou. É bem provável que a ordem dos seus melhores canais mude.

Resumo: cliente bom não é o que custa menos. É o que deixa mais.

Quer fazer essa conta? O Plano de ROI é gratuito e traz os 5 indicadores essenciais (CAC, margem, LTV, ROAS e ROI) com a fórmula de cada um, além da Calculadora de ROI: ${fim("roi")}` };
