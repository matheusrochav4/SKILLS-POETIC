// POETIC - POST DIAGRAMA no ARTLAB: gera JSX (ferramenta render) das folhas de estudo e dos posts 1080x1080.
// Sistema igual ao references/01_SISTEMA.md. Uso: ver references/06_ARTLAB.md.
const F = "IBM Plex Sans", FJ = "Fjalla One", NB = "\u00a0";
// Cores e fontes: só as do brand book V4 2026 (v4-company-brand-book-2026.vercel.app). Conferir com brand_lint.
export const PAL = {
  claro: { bg: "#F2F2F2", tx: "#050505", aux: "#606060", ln: "#0505051F", r: "#E50914" },
  escuro: { bg: "#280000", tx: "#FFFFFF", aux: "#F2F2F2", ln: "#FFFFFF33", r: "#E50914" } };
const s = v => "{" + JSON.stringify(v) + "}";
export const GL = t => String(t).split("\n").map(p => { const i = p.lastIndexOf(" "); return i > 0 ? p.slice(0, i) + NB + p.slice(i + 1) : p; }).join("\n");
const attr = o => Object.entries(o).filter(([, v]) => v !== undefined).map(([k, v]) => `${k}=${s(v)}`).join(" ");
export const T = (t, o = {}) => `<Text ${attr({ font: F, size: 30, color: "#050505", name: "Texto", ...o })}>${s(String(t))}</Text>`;
export const FR = (o, ...ch) => `<Frame ${attr({ name: "Grupo", ...o })}>${ch.flat().join("")}</Frame>`;
export const RC = o => `<Rectangle ${attr({ name: "Forma", ...o })}/>`;
export const EL = o => `<Ellipse ${attr({ name: "Ponto", ...o })}/>`;
// segmento: "txt" | {t, b(padrao true), red, tag, aux, fj}
export function LINE(segs, fs, C, o = {}) {
  segs = Array.isArray(segs) ? segs : [segs];
  const lh = Math.round(fs * (o.lh || 1.2));
  if (segs.some(x => x.tag)) return FR({ name: "Linha", flex: "row", gap: Math.round(fs * 0.26), items: "center" }, segs.map(x => typeof x === "string" ? T(x, { size: fs, color: o.c || C.tx, lineHeight: lh })
    : x.tag ? FR({ name: "Etiqueta", flex: "row", px: Math.round(fs * 0.2), py: Math.round(fs * 0.02), bg: C.r }, T(x.t, { size: fs, weight: "bold", color: "#FFFFFF", lineHeight: lh }))
    : T(x.t, { size: fs, weight: "bold", color: x.red ? C.r : C.tx, lineHeight: lh })));
  const sp = segs.map(x => typeof x === "string" ? s(x) : `<Span ${attr({ weight: x.b === false || x.fj ? "normal" : "bold", color: x.red ? C.r : x.aux ? C.aux : (o.c || C.tx), font: x.fj ? FJ : F })}>${s(x.t)}</Span>`).join("");
  return `<Text ${attr({ name: "Linha", font: F, size: fs, color: o.c || C.tx, weight: o.w || "normal", textAlign: "center", w: o.wd || 920, lineHeight: lh })}>${sp}</Text>`;
}
export const LINES = (ls, fs, C, o = {}) => FR({ name: o.name || "Linhas", flex: "col", items: "center", gap: Math.round(fs * (o.lg ?? 0.06)) }, ls.map(l => l === "" ? FR({ name: "Respiro", w: 10, h: Math.round(fs * 0.55) }) : LINE(l, fs, C, o)));
const P = (t, fs, o = {}) => T(GL(t), { size: fs, lineHeight: Math.round(fs * 1.35), w: 920, textAlign: "center", ...o });
const ROT = (t, C) => FR({ name: "Rotulo", flex: "row", gap: 16, items: "center" }, RC({ w: 36, h: 5, bg: C.tx }), T(t.toUpperCase(), { size: 26, weight: "semibold", letterSpacing: 3.4, color: C.aux }));

// ---- helpers de desenho (coordenadas do frame "Desenho")
export const H = {
  rect: (x, y, w, h, bg, o = {}) => RC({ x, y, w, h, bg, ...o }),
  dash: (x, y, w, h, cor, o = {}) => RC({ x, y, w, h, fills: [], stroke: cor, strokeWidth: 3, strokeDash: [8, 8], ...o }),
  vazio: (x, y, w, h, cor = "#606060", o = {}) => RC({ x, y, w, h, fills: [], stroke: cor, strokeWidth: 3, ...o }),
  icone: (nome, x, y, size, cor) => `<Icon name="material-symbols:${nome}" x={${x}} y={${y}} size={${size}} color="${cor}"/>`,
  dot: (cx, cy, r, bg, o = {}) => EL({ x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, bg, ...o }),
  // o Artlab desenha o svg sempre quadrado: viewBox quadrado (lado = w), senão estica
  path: (d, w, h, o = {}) => `<Frame name="Traco" x={0} y={0} w={${w}} h={${w}}><svg viewBox="0 0 ${w} ${w}" w={${w}} h={${w}}><path d="${d}" stroke="${o.stroke || "#050505"}" strokeWidth={${o.sw || 5}} fill="${o.fill || "none"}"/></svg></Frame>`,
  lbl: (t, x, y, o = {}) => { const w = o.w || 300, al = o.al || "left"; return T(t, { x: al === "left" ? x : al === "right" ? x - w : x - w / 2, y, w, textAlign: al, size: o.fs || 30, weight: o.b ? "bold" : "normal", font: o.fj ? FJ : F, color: o.c || "#050505", lineHeight: Math.round((o.fs || 30) * 1.25) }); } };

const CHIPS = (L, C, seta = true) => FR({ name: "Fluxo", flex: "row", gap: 14, items: "center" }, L.map((x, i) => { const q = typeof x === "string" ? { t: x } : x, esc = C === PAL.escuro;
  return (i && seta ? T("→", { size: 32, color: C.aux }) : "") + FR({ name: "Etapa", flex: "row", px: 22, py: 10, rounded: 40, ...(q.off ? { fills: [], stroke: esc ? "#F2F2F2" : "#606060", strokeWidth: 2 } : { bg: q.red ? C.r : esc ? "#F2F2F2" : "#280000" }) }, T(q.t, { size: 30, weight: "semibold", color: q.off ? C.aux : q.red || !esc ? "#FFFFFF" : "#280000" })); }));
// ---- tipos de card
const TP = {
  frase: (o, C) => [o.big ? T(o.big, { font: FJ, size: 220, lineHeight: 250, color: C.tx, name: "Numero" }) : "", LINES(o.linhas, o.fs || 68, C, { lg: 0.02 }), ...(o.sub ? [LINES(o.sub, o.sfs || 40, C, { c: C.aux })] : [])],
  diagrama: (o, C) => [FR({ name: "Desenho", w: 920, h: o.h || 560 }, o.desenho(H, C))],
  bloco: (o, C0) => o.secoes.map((z, i) => { const met = o.modo === "metade", C = met && i === 1 ? PAL.escuro : C0;
    return (i && !met ? RC({ name: "Divisoria", w: 920, h: 2, bg: C.ln }) : "") + FR({ name: "Secao", w: met ? 1080 : 920, h: "fill", grow: 1, flex: "col", items: "center", justify: "center", gap: 26, px: met ? 80 : 0, bg: met ? C.bg : undefined }, z.rot ? ROT(z.rot, C) : "", z.big ? T(z.big, { font: FJ, size: z.bs || 150, lineHeight: Math.round((z.bs || 150) * 1.12), color: z.br ? C.r : C.tx, name: "Numero" }) : "", z.linhas ? LINES(z.linhas, z.fs || 46, C) : "", z.chips ? CHIPS(z.chips, C, z.seta) : "", z.sub ? LINES(z.sub, 34, C, { c: C.aux }) : ""); }),
  lista: (o, C) => { const nw = o.nw || 84, tw = 920 - nw - 36; return [FR({ name: "Lista", flex: "col", w: 920 }, o.itens.map((it, i) => [i ? RC({ name: "Linha lista", w: 920, h: 2, bg: C.ln }) : "", FR({ name: "Item", flex: "row", w: 920, gap: 36, items: "center", py: o.pad ?? 28 }, T(it.n, { font: FJ, size: o.ns || 84, w: nw, color: it.red ? C.r : C.tx, lineHeight: Math.round((o.ns || 84) * 1.15), name: "Numero" }), FR({ name: "Item texto", flex: "col", gap: 6, w: tw }, T(GL(it.t), { size: 40, weight: o.leve ? "normal" : "bold", color: C.tx, w: tw, lineHeight: 50 }), it.d ? T(GL(it.d), { size: 32, color: C.aux, w: tw, lineHeight: 43 }) : ""))].join("")))]; },
  // duas colunas em grade: cada linha na mesma altura dos dois lados
  colunas: (o, C) => { const div = () => RC({ name: "Divisoria", w: 2, h: "fill", bg: C === PAL.escuro ? "#FFFFFF33" : "#05050533" }), K = [o.L, o.R], cel = (...c) => FR({ name: "Celula", flex: "col", items: "center", justify: "start", w: 449, gap: 4, py: 14 }, ...c), row = (nm, f, d = true) => FR({ name: nm, flex: "row", w: 920, gap: 10, items: "stretch" }, cel(f(K[0])), d ? div() : FR({ w: 2, h: 10 }), cel(f(K[1]))), p = (s0, fs, x) => T(GL(s0), { size: fs, w: 420, textAlign: "center", lineHeight: Math.round(fs * 1.28), ...x });
    const dk = C === PAL.escuro, vh = Math.max(0, ...K.map(k => (k.bar || []).reduce((a, q) => a + q[1], 0))), n = Math.max(...K.map(k => (k.rows || []).length)); let s0 = row("Cabecas", k => p(k.h, 40, { weight: "bold", color: C.tx }) + (k.sub ? p(k.sub, 30, { color: C.aux }) : ""), false);
    if (vh) s0 += row("Barras", k => FR({ name: "Barra", flex: "col", w: 190, h: vh, justify: "end" }, [...(k.bar || [])].reverse().map(q => FR({ name: "Trecho", flex: "col", w: 190, h: q[1], bg: q[2] === "r" ? C.r : dk ? "#F2F2F2" : "#280000", items: "center", justify: "center" }, q[0] ? T(q[0], { size: 30, weight: "semibold", color: dk && q[2] !== "r" ? "#280000" : "#FFFFFF" }) : ""))));
    if (K.some(k => k.ic)) s0 += row("Icones", k => T(k.ic, { font: FJ, size: o.is || 120, lineHeight: Math.round((o.is || 120) * 1.2), color: k.ir ? C.r : C.tx, name: "Numero" }));
    for (let i = 0; i < n; i++) s0 += row("Dado", k => { const q = (k.rows || [])[i]; return q ? p(q[0], 30, { color: C.aux }) + p(q[1], 38, { weight: "semibold", color: q[2] ? C.r : C.tx }) : ""; });
    if (K.some(k => k.big)) s0 += row("Numeros", k => (k.bigsub ? p(k.bigsub, 30, { color: C.aux }) : "") + T(k.big, { font: FJ, size: o.bs || 104, lineHeight: Math.round((o.bs || 104) * 1.18), color: k.br ? C.r : C.tx, name: "Numero" }));
    return [FR({ name: "Colunas", flex: "col", w: 920 }, s0)]; },
  fase: (o, C) => [FR({ name: "Fase", flex: "col", w: 920, gap: 20 }, FR({ name: "Segmentos", flex: "row", gap: 16 }, Array.from({ length: o.total }, (_, i) => FR({ name: "Segmento", flex: "col", gap: 12, items: "center", w: Math.round((920 - 16 * (o.total - 1)) / o.total) }, RC({ name: "Barra", w: Math.round((920 - 16 * (o.total - 1)) / o.total), h: 18, rounded: 9, ...(i + 1 === o.ativa ? { bg: C.r } : i + 1 < o.ativa ? { bg: "#280000" } : { fills: [], stroke: "#606060", strokeWidth: 2 }) }), T("Fase " + (i + 1), { size: 30, weight: i + 1 === o.ativa ? "bold" : "normal", color: i + 1 === o.ativa ? C.tx : C.aux })))),
    T(String(o.ativa), { font: FJ, size: 250, lineHeight: 290, color: C.tx, name: "Numero" }), ROT(o.rot, C), T(o.texto.join("\n"), { size: 44, w: 920, lineHeight: 58, color: C.tx }), T(o.sub.join("\n"), { size: 34, w: 920, lineHeight: 46, color: C.aux }))],
  // barras horizontais por grupo: grupos [{t, v:[..]}], o ultimo valor do grupo com red fica vermelho
  series: (o, C) => [FR({ name: "Series", flex: "col", w: 920, gap: 30 }, o.grupos.map(g => FR({ name: "Grupo", flex: "col", gap: 10, w: 920 }, T(g.t, { size: 36, weight: "bold", color: C.tx }), g.v.map((v, i) => FR({ name: "Barra linha", flex: "row", gap: 20, items: "center", w: 920 }, T(o.series[i], { size: 30, color: C.aux, w: 110 }), FR({ name: "Trilho", w: 660, h: 34 }, RC({ name: "Valor", x: 0, y: 0, w: Math.round(660 * v / o.max), h: 34, bg: g.red && i === g.v.length - 1 ? C.r : "#280000" })), T(v + "%", { font: FJ, size: 44, w: 100, textAlign: "right", lineHeight: 52, color: g.red && i === g.v.length - 1 ? C.r : C.tx }))))))],
  cta: (o, C) => [LINES(o.pergunta, 50, C), FR({ name: "Material", flex: "col", items: "center", gap: 18 }, P("Material gratuito:", 36, { color: C.aux }), LINE([{ t: o.material.titulo, tag: true }], 66, C)), P("Link no primeiro comentário", 34, { color: C.aux })],
  cta_v2: (o, C) => { const M = o.material; return [LINES(o.pergunta, 46, C), FR({ name: "Card material", flex: "col", w: 600, bg: "#FFFFFF", rounded: 26, overflow: "hidden" },
    RC({ name: "IMG material", w: 600, h: 315, bg: "#F2F2F2" }),
    FR({ name: "Info", flex: "col", w: 600, gap: 14, px: 32, py: 26 }, FR({ flex: "row", gap: 16, items: "center" }, FR({ name: "Tag", flex: "row", px: 18, py: 6, rounded: 30, bg: "#E50914" }, T(M.tag, { size: 26, weight: "bold", color: "#FFFFFF" })), T(M.tipo + " · " + M.tempo, { size: 24, letterSpacing: 2, color: "#606060" })),
      T(M.titulo, { size: 38, weight: "bold" }), T(GL(M.desc), { size: 28, color: "#606060", w: 536, lineHeight: 38 }))), P("Link no primeiro comentário", 30, { color: C.aux })]; } };
TP.capa = TP.diagrama;

export function CARD(k, n, total) {
  const C = k.dark ? PAL.escuro : PAL.claro, met = k.tipo === "bloco" && k.modo === "metade", body = TP[k.tipo](k, C);
  return FR({ name: "Slide", w: 1080, h: 1080, flex: "col", bg: C.bg, overflow: "hidden", pt: 56, pb: met ? 0 : 72 },
    FR({ name: "Contador", w: 1080, h: 52, flex: "row", justify: "end", items: "center", gap: 18, px: 80 }, T(`${n} de ${total}`, { size: 32, color: C.aux }), n < total ? T("→", { size: 38, weight: "semibold", color: C.tx }) : ""),
    k.title ? FR({ name: "Titulo", w: 1080, flex: "col", items: "center", pt: 28, px: 80 }, LINES(k.title, k.tfs || 54, C, { name: "Titulo linhas" })) : "",
    FR({ name: "Corpo", w: 1080, h: "fill", grow: 1, flex: "col", items: "center", justify: "center", gap: met ? 0 : (k.gap || 40), px: met ? 0 : 80, pt: met ? (k.title ? 40 : 0) : (k.title ? 40 : 0) }, body),
    k.rodape ? FR({ name: "Rodape", w: 1080, flex: "col", items: "center", gap: 8, pt: 24, px: 80 }, k.rodape.map((l, i) => LINE(l, i ? 32 : 38, C, { c: i ? C.aux : C.tx }))) : "");
}
export function POST(sp) {
  const total = sp.cards.filter(k => !k.alt).length; let n = 0;
  const sl = sp.cards.map((k, i) => { if (!k.alt) n++; const nm = `${k.alt ? n + " V2" : n} · ${k.rotulo}`; return FR({ name: `Lamina ${sp.codigo} ${nm}`, flex: "col", gap: 24 }, sp.slides ? sp.slides[i] : CARD(k, n, total), T(nm, { size: 36, color: "#F2F2F2" })); });
  return FR({ name: `Post ${sp.codigo} · 1080 quadrado`, flex: "col", gap: 72, p: 120, bg: "#1E2124" }, T(`${sp.codigo} · ${sp.titulo}`, { size: 72, weight: "bold", color: "#FFFFFF" }), T(sp.sub, { size: 36, color: "#F2F2F2" }), FR({ name: "Laminas", flex: "row", gap: 60 }, sl),
    FR({ name: "Checagem e descricao", flex: "row", gap: 100 },
      FR({ name: "Checagem", flex: "col", gap: 18, w: 4200, p: 48, bg: "#FFFFFF" }, T(sp.checagemTitulo || "CHECAGEM CONTRA O LIVRO (2024)", { size: 32, weight: "bold", letterSpacing: 3 }), sp.checagem.map(c => T(c, { size: 32, color: "#050505", w: 4100, lineHeight: 46 }))),
      FR({ name: "Descricao", flex: "col", gap: 18, w: 2200, p: 48, bg: "#FFFFFF" }, T(`DESCRIÇÃO DO POST ${sp.codigo} · ${sp.descricao.length} caracteres`, { size: 32, weight: "bold", letterSpacing: 3 }), T(sp.descricao, { size: 32, color: "#050505", w: 2100, lineHeight: 46 }))));
}

// ---- folhas de estudo
const CAB = sp => FR({ name: "Cabecalho", flex: "col", gap: 16 }, FR({ flex: "row", gap: 22, items: "center" }, FR({ name: "Selo", flex: "row", px: 18, py: 8, rounded: 8, bg: "#E50914" }, T(sp.selo || "LIVRO 2024", { size: 40, weight: "bold", color: "#FFFFFF" })), T(sp.codigo, { size: 56, color: "#606060" }), T(sp.titulo, { size: 64, weight: "bold" })), T(sp.sub, { size: 28, color: "#606060", w: 2460, lineHeight: 40 }));
const par = (r, t, w, cor) => [T(r, { font: F, size: 17, weight: "semibold", letterSpacing: 1.5, color: "#606060" }), T(GL(t), { size: 22, color: cor || "#1E2124", w, lineHeight: 31 })].join("");
export function FOLHA(sp) {
  let corpo = "";
  if (sp.tipo === "figuras") { const W = 596, L = []; for (let i = 0; i < sp.figuras.length; i += 4) L.push(sp.figuras.slice(i, i + 4));
    corpo = L.map(l => FR({ name: "Fileira", flex: "row", gap: 32, items: "stretch" }, l.map(f => FR({ name: "Figura " + f.img, flex: "col", gap: 12, w: W, p: 24, bg: "#FFFFFF", rounded: 18 }, RC({ name: "IMG " + f.img, w: W - 48, h: 330, bg: "#FFFFFF", rounded: 10 }), T(f.local, { size: 19, color: "#606060" }), T(GL(f.conceito), { size: 30, weight: "bold", w: W - 48, lineHeight: 37 }), par("O QUE MOSTRA", f.mostra, W - 48), par(sp.rotFonte || "NO LIVRO", f.livro, W - 48), par("COMO APROVEITAR", f.usar, W - 48, "#E50914"))))).join(""); }
  if (sp.tipo === "pautas") { const W = 1260, L = []; for (let i = 0; i < sp.pautas.length; i += 2) L.push(sp.pautas.slice(i, i + 2));
    corpo = L.map(l => FR({ name: "Fileira", flex: "row", gap: 32, items: "stretch" }, l.map(f => FR({ name: "Pauta " + f.cod, flex: "row", gap: 32, w: W, p: 28, bg: "#FFFFFF", rounded: 18 }, RC({ name: "IMG " + f.img, w: 480, h: 360, bg: "#FFFFFF", rounded: 10 }), FR({ flex: "col", gap: 14, w: 690 }, T(`${f.cod} · ${f.local}`, { size: 22, color: "#606060" }), T(GL(f.capa), { size: 42, weight: "bold", w: 690, lineHeight: 50 }), f.arco.map(a => T("• " + GL(a), { size: 23, color: "#1E2124", w: 690, lineHeight: 32 })), T("Formato: " + f.formato, { size: 22, color: "#606060", w: 690, lineHeight: 30 }), T("Material do CTA: " + f.material, { size: 23, weight: "bold", color: "#E50914", w: 690, lineHeight: 32 })))))).join(""); }
  if (sp.tipo === "capa") corpo = FR({ name: "Capa e ficha", flex: "row", gap: 48 }, RC({ name: "IMG " + sp.img, w: 760, h: 1130, bg: "#FFFFFF", rounded: 16 }), FR({ name: "Ficha", flex: "col", gap: 26, w: 1690 }, sp.ficha.map(f => FR({ flex: "col", gap: 10, w: 1690, p: 30, bg: "#FFFFFF", rounded: 18 }, T(f.rot, { size: 22, weight: "bold", letterSpacing: 2, color: f.red ? "#E50914" : "#050505" }), T(f.txt, { size: 25, color: "#1E2124", w: 1630, lineHeight: 36 })))));
  return FR({ name: `${sp.prefixo || "Livro 2024"} · ${sp.codigo} ${sp.titulo}`, flex: "col", gap: 48, p: 56, bg: "#F2F2F2" }, CAB(sp), corpo);
}
