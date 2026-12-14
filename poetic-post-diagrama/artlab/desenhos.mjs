// Biblioteca de desenhos e materiais pros specs do Artlab (veio de specs/_lib.mjs do Cientista 2024, 10/12/2026).
// Num spec: const { b, tag, CTA, fim, barras, COR } = await import(<file URL deste arquivo>); ver templates/artlab_post_exemplo.mjs
// Materiais (textos conferidos no site em 10/12/2026) e desenhos da série D
import { fileURLToPath } from "node:url";
// capa do material: a que vem com a skill (assets/materiais/<slug>.png)
const IMG = s => fileURLToPath(new URL(`../assets/materiais/${s}.png`, import.meta.url));
const U = s => `https://www.v4company.com/recursos/materiais-ricos/${s}`;
export const MAT = {
  roi: { slug: "plano-de-roi", titulo: "Plano de ROI", tag: "Estratégia", tipo: "GUIA", tempo: "5 MIN", desc: "Calcule e comprove o retorno sobre investimento das suas ações de marketing com uma metodologia prática e direta." },
  mapa: { slug: "o-mapa-da-atencao-2026", titulo: "O Mapa da Atenção 2026", tag: "Conteúdo", tipo: "GUIA", tempo: "6 MIN", desc: "Descubra os canais e formatos que vão dominar a atenção do seu público em 2026 e monte sua estratégia com antecedência." },
  publico: { slug: "venda-para-o-publico-certo", titulo: "Venda para o Público Certo", tag: "Produto", tipo: "GUIA", tempo: "3 MIN", desc: "Metodologia para identificar, qualificar e comunicar com o cliente ideal do seu produto ou serviço." },
  digital: { slug: "domine-o-digital", titulo: "Domine o Digital", tag: "Digital", tipo: "GUIA", tempo: "4 MIN", desc: "Os 5 passos para vender no digital: um guia prático pra estruturar sua presença online e começar a gerar vendas." } };
for (const k in MAT) { MAT[k].img = IMG(MAT[k].slug); MAT[k].url = U(MAT[k].slug); }
export const b = t => ({ t }), tag = t => ({ t, tag: true }), red = t => ({ t, red: true });
export const CTA = (pergunta, m) => [{ tipo: "cta", rotulo: "material rico", pergunta, material: MAT[m] }, { tipo: "cta_v2", rotulo: "material rico", alt: true, pergunta, material: MAT[m] }];
export const fim = m => `${MAT[m].url}\nO link também está fixado no primeiro comentário.`;
const K = "#280000", R = "#E50914", TX = "#050505", AX = "#606060", OFF = "#0505051F", GR = "#606060";
export const COR = { K, R, TX, AX, OFF, GR };
export const pess = (H, cx, yb, e = 1, cor = TX) => H.icone("person-rounded", cx - 48 * e, yb - 80 * e, 96 * e, cor);
const tri = (H, x, y, dir, cor) => { const s = 15, p = { up: [[x, y - s], [x - s, y + s], [x + s, y + s]], right: [[x + s, y], [x - s, y - s], [x - s, y + s]], left: [[x - s, y], [x + s, y - s], [x + s, y + s]], down: [[x, y + s], [x - s, y - s], [x + s, y - s]] }[dir]; return H.path("M" + p.map(q => q.join(" ")).join(" L ") + " Z", 920, 560, { stroke: cor, fill: cor, sw: 2 }); };
// barras: [{x,w,h,cor,top,bot,c}] sobre a linha base
export const barras = (H, base, L) => H.rect(0, base, 920, 4, TX) + L.map(q => H.rect(q.x, base - q.h, q.w, q.h, q.cor) + (q.top ? H.lbl(q.top, q.x + q.w / 2, base - q.h - (q.fs || 46) * 1.35, { al: "center", w: q.lw || 460, fs: q.fs || 46, b: true, c: q.c || TX }) : "") + (q.bot ? H.lbl(q.bot, q.x + q.w / 2, base + 18, { al: "center", w: 460, fs: 34, c: AX }) : "")).join("");
// tabela: [[rótulo, valor, vermelho?]]
export const tabela = (H, L, o = {}) => { const h = o.h || 128, D = o.dark; return L.map((q, i) => (i ? H.rect(0, i * h, 920, 2, D ? "#FFFFFF33" : "#0505051F") : "") + H.lbl(q[0], 0, i * h + h / 2 - 24, { w: 480, fs: 38, c: D ? "#FFFFFF" : TX }) + H.lbl(q[1], 920, i * h + h / 2 - (o.fs || 72) * 0.62, { al: "right", w: 620, fj: true, fs: o.fs || 72, c: q[2] ? R : D ? "#FFFFFF" : TX })).join(""); };
// régua hábito x esquecimento: pts [[x, rótulo, cor]]
export const REG = { dia: 75, sem: 240, mes: 460, ano: 670, mais: 850 };
export const regua = (H, pts = [], o = {}) => { const y = o.y || 190; return H.rect(0, y, 460, 120, K) + H.vazio(460, y, 460, 120) + H.lbl(o.e || "hábito", 230, y + 36, { al: "center", w: 440, fs: 38, b: true, c: "#FFFFFF" }) + H.lbl(o.d || "esquecimento", 690, y + 36, { al: "center", w: 440, fs: 38, b: true, c: AX })
  + [["todo dia", REG.dia], ["toda semana", REG.sem], ["todo mês", REG.mes], ["todo ano", REG.ano], ["mais raro", REG.mais]].map(t => H.rect(t[1] - 2, y + 120, 4, 18, TX) + H.lbl(t[0], t[1], y + 148, { al: "center", w: 190, fs: 28, c: AX })).join("")
  + pts.map(p => H.rect(p[0] - 2, y - 56, 4, 56, p[2] || TX) + H.dot(p[0], y - 60, 13, p[2] || TX) + p[1].split("\n").map((l, i, a) => H.lbl(l, p[0], y - 122 - (a.length - 1 - i) * 42, { al: "center", w: 320, fs: 34, b: true, c: p[2] || TX })).join("")).join("") + (o.extra || ""); };
// painel: visor em cima, botões embaixo
export const painel = (H, o) => { const vis = o.visor, bot = o.botoes, cv = vis === "red" ? R : K, tv = vis === "off" ? GR : "#FFFFFF", ln = AX; const xs = [115, 345, 575, 805];
  return H.rect(458, 220, 4, 66, ln) + H.rect(115, 284, 690, 4, ln) + xs.map(x => H.rect(x - 2, 284, 4, 66, ln)).join("") + (vis === "off" ? H.vazio(210, 0, 500, 220, AX, { rounded: 16 }) : H.rect(210, 0, 500, 220, cv, { rounded: 16 })) + H.lbl("ROAS", 460, 22, { al: "center", w: 400, fs: 32, b: true, c: tv }) + H.lbl(o.num || "1,24", 460, 62, { al: "center", w: 480, fj: true, fs: 116, c: tv })
    + xs.map((x, i) => { const cor = bot === "on" ? K : bot === "red" ? R : bot === i ? R : K; return (bot === "off" ? H.dot(x, 420, 72, undefined, { fills: [], stroke: AX, strokeWidth: 3 }) : H.dot(x, 420, 72, cor)) + H.rect(x - 5, 358, 10, 46, bot === "off" ? GR : "#FFFFFF", { rounded: 5 }) + H.lbl(["Verba", "Público", "Anúncio", "Página"][i], x, 508, { al: "center", w: 220, fs: 36, b: true, c: bot === "off" ? GR : TX }); }).join(""); };
// grade 4x3: st = função(l,c) -> "off" | "on" | "red"; o.col / o.lin acendem rótulos
export const grade = (H, st, o = {}) => { const L = ["Homens", "Mulheres", "Jovens", "Idosos"], C = ["Emagrecer", "Ganhar massa", "Vida saudável"]; let s = "";
  if (o.col !== false) C.forEach((c, j) => { s += H.lbl(c, 200 + j * 240 + 113, 0, { al: "center", w: 240, fs: 32, b: true, c: TX }); });
  L.forEach((l, i) => { const y = 64 + i * 122; s += H.lbl(l, 0, y + 32, { w: 190, fs: 36, b: true, c: TX }); for (let j = 0; j < 3; j++) { const e = st(i, j), x = 200 + j * 240; s += e === "off" ? H.dash(x, y, 226, 106, "#606060") : H.rect(x, y, 226, 106, e === "red" ? R : K); } }); return s; };
// curvas A (1 mi, 85%) e B (2 mi, 65%)
export const curvas = (H, o) => { const f = (a, r, n) => a * (1 - r ** n) / (1 - r), X0 = 20, Y0 = 470, sx = (o.larg || 660) / o.ate, sy = 440 / 7; const p = (a, r) => { let d = ""; for (let n = 0; n <= o.ate + .001; n += o.ate / 72) d += (d ? " L " : "M ") + (X0 + n * sx).toFixed(1) + " " + (Y0 - f(a, r, n) * sy).toFixed(1); return d; };
  const xf = X0 + o.ate * sx, ya = Y0 - f(1, .85, o.ate) * sy, yb = Y0 - f(2, .65, o.ate) * sy, ca = o.ca || TX, cb = o.cb || TX;
  return H.rect(X0, 20, 4, 452, GR) + H.rect(X0, 470, 880, 4, GR) + H.path(p(2, .65), 920, 560, { stroke: cb, sw: 9 }) + H.path(p(1, .85), 920, 560, { stroke: ca, sw: 9 }) + H.dot(xf, ya, 15, ca) + H.dot(xf, yb, 15, cb) + H.lbl(o.la, xf + 32, ya - 24 + (o.da || 0), { w: 340, fs: o.fl || 36, b: true, c: ca }) + H.lbl(o.lb, xf + 32, yb - 24 + (o.db || 0), { w: 340, fs: o.fl || 36, b: true, c: cb }) + (o.eixo || []).map(e => H.lbl(e[0], X0 + e[1] * sx, 486, { al: "center", w: 220, fs: 30, c: AX })).join(""); };
// matriz atenção x intenção: on = índice aceso (0 TL,1 TR,2 BL,3 BR)
export const matriz = (H, on, o = {}) => { const D = o.dark, T4 = [["Instagram", "e TV"], ["Busca", "no Google"], ["Outdoor", "e panfleto"], ["Carrinho", "abandonado"]]; const pos = [[150, 0], [541, 0], [150, 234], [541, 234]]; const ax = D ? "#F2F2F2" : AX;
  return pos.map((p, i) => { const l = i === on; return (l ? H.rect(p[0], p[1], 377, 220, R) : H.vazio(p[0], p[1], 377, 220, D ? "#F2F2F2" : AX)) + T4[i].map((t, k) => H.lbl(t, p[0] + 188, p[1] + 58 + k * 52, { al: "center", w: 370, fs: 42, b: true, c: l ? "#FFFFFF" : D ? "#F2F2F2" : AX })).join(""); }).join("")
    + ["muita", "pouca"].map((t, i) => H.lbl(t, 130, 70 + i * 234, { al: "right", w: 130, fs: 32, b: true, c: D ? "#FFFFFF" : TX }) + H.lbl("atenção", 130, 110 + i * 234, { al: "right", w: 130, fs: 30, c: ax })).join("")
    + [["pouca intenção", 338], ["muita intenção", 729]].map(t => H.lbl(t[0], t[1], 474, { al: "center", w: 377, fs: 32, c: ax })).join(""); };
// loop: on = lista de nós acesos (0 atrair,1 envolver,2 vender,3 voltar)
export const loop = (H, on) => { const N = [["Atrair", 205, 448], ["Envolver", 205, 92], ["Vender", 460, 270], ["Voltar", 836, 270]], lin = AX; const E = (cx) => H.dot(cx, 270, 188, undefined, { fills: [], stroke: lin, strokeWidth: 5, strokeDash: [12, 12] });
  return E(272) + E(648) + tri(H, 84, 270, "up", lin) + tri(H, 395, 130, "down", lin) + tri(H, 395, 412, "left", lin) + tri(H, 648, 458, "right", lin) + tri(H, 648, 82, "left", lin)
    + N.map((n, i) => H.dot(n[1], n[2], 80, on.includes(i) ? R : K) + H.lbl(n[0], n[1], n[2] - 20, { al: "center", w: 160, fs: 30, b: true, c: "#FFFFFF" })).join(""); };
