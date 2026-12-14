// POETIC destinos · árvore do pen.dev (Get com includePathGeometry, ou a árvore do pen_sim.mjs) → JSX do Artlab.
// conv.marca = true liga as conversões do brand book da V4 (cinza fora da paleta, Mono → Sans, sem gradiente);
// desligado (padrão) mantém as cores e fontes exatamente como o construtor pediu.
const s = v => "{" + JSON.stringify(v) + "}";
const attr = o => Object.entries(o).filter(([, v]) => v !== undefined && v !== null).map(([k, v]) => `${k}=${s(v)}`).join(" ");
const J = { start: "start", center: "center", end: "end", space_between: "between", space_around: "between" };
const pad = p => p === undefined ? {} : Array.isArray(p) ? (p.length === 2 ? { pt: p[0], pb: p[0], pr: p[1], pl: p[1] } : { pt: p[0], pr: p[1], pb: p[2], pl: p[3] }) : { p };
const cor = f => typeof f === "string" && !/^#[0-9a-fA-F]{6}00$/.test(f) ? f : undefined;
const raio = r => r === undefined ? {} : Array.isArray(r) ? { roundedTL: r[0], roundedTR: r[1], roundedBR: r[2], roundedBL: r[3] } : { rounded: r };
const dim = (v, flexPai) => v === undefined ? undefined : typeof v === "number" ? v : /^fill_container/.test(v) ? "fill" : /^fit_content/.test(v) ? "hug" : undefined;
const contorno = n => n.stroke ? { stroke: tinta(n.stroke), strokeWidth: n.strokeWidth ?? 1, strokeAlign: "center" } : {};
// --- brand book: cinza fora da paleta vira tinta transparente do preto da marca (mesma aparência), texto apagado vira #606060, Mono vira Sans
const TX_ESC = "#F2F2F29E"; const cinza = h => { const m = typeof h === "string" && h.match(/^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i); if (!m) return null; const v = m.slice(1).map(x => parseInt(x, 16)); return v[0] === v[1] && v[1] === v[2] && v[0] >= 0x80 && v[0] < 0xF2 ? v[0] : null; };
const tinta = h => { if (!conv.marca) return h; const g = cinza(h); return g === null ? h : "#050505" + Math.round((0xF2 - g) / (0xF2 - 5) * 255).toString(16).padStart(2, "0").toUpperCase(); };
const corTexto = h => !conv.marca ? h : h === "#9C9C9C" ? TX_ESC : cinza(h) !== null ? "#606060" : h;
const fundo = h => !conv.marca ? (h ? { bg: h } : {}) : h === "#F2E8E6" ? { bg: "#F2F2F2" } : cinza(h) === null ? (h ? { bg: h } : {}) : { fills: ["#F2F2F2", tinta(h)] };
// escala a geometria de um path (viewBox -> px), comando a comando
export function escala(d, kx, ky, ox = 0, oy = 0) {
  const tk = d.match(/[a-zA-Z]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?/g); let i = 0, out = "", cmd = ""; const N = () => parseFloat(tk[i++]); const X = (v, rel) => ((v - (rel ? 0 : ox)) * kx).toFixed(3), Y = (v, rel) => ((v - (rel ? 0 : oy)) * ky).toFixed(3);
  while (i < tk.length) { if (/[a-zA-Z]/.test(tk[i])) cmd = tk[i++]; const u = cmd.toUpperCase(), r = cmd !== u; out += " " + cmd;
    if (u === "Z") continue;
    if (u === "H") { out += X(N(), r); } else if (u === "V") { out += Y(N(), r); }
    else if (u === "A") { const rx = N() * kx, ry = N() * ky, rot = N(), f1 = N(), f2 = N(); out += [rx.toFixed(3), ry.toFixed(3), rot, f1, f2, X(N(), r), Y(N(), r)].join(" "); }
    else { const q = { M: 1, L: 1, T: 1, S: 2, Q: 2, C: 3 }[u]; const a = []; for (let k = 0; k < q; k++) a.push(X(N(), r), Y(N(), r)); out += a.join(" "); if (cmd === "M") cmd = "L"; if (cmd === "m") cmd = "l"; } }
  return out.trim();
}
export function conv(n, pai, troca = {}, bounds = {}) {
  if (n.enabled === false) return "";
  const livre = !pai || pai.layout === "none" || n.layoutPosition === "absolute"; const pos = pai && livre ? { x: n.x ?? 0, y: n.y ?? 0 } : {}; if (pai && pai.layout !== "none" && n.layoutPosition === "absolute") pos.position = "absolute";
  const e = troca[n.id] || {}; if (e.remove) return ""; const N = { ...n, ...(e.set || {}) };
  if (e.set && pai && livre) { if (e.set.x !== undefined) pos.x = e.set.x; if (e.set.y !== undefined) pos.y = e.set.y; }
  const ls = k => k.type === "text" ? (k.letterSpacing || 0) : ((k.children || []).length ? ls(k.children[k.children.length - 1]) : 0);
  if (pai && livre && pos.x !== undefined && ((N.type === "text" && N.textAlign === "center") || (N.type === "frame" && N.layout !== "none" && N.layout !== "vertical" && N.justifyContent === "center"))) pos.x -= ls(N) / 2;
  if (pai && livre && N.type === "text" && N.textAlign === "right") pos.x -= ls(N);
  const aj = conv.ajuste?.[N.id]; if (aj && pai && livre) { pos.x -= aj[0] * 0.6; pos.y -= aj[1] * 0.6; }
  if (N.type === "text") { const fs = N.fontSize, fixo = N.textGrowth && N.textGrowth !== "auto"; const t = String(e.t !== undefined ? e.t : N.content).replace(/^ +| +$/g, x => "\u00a0".repeat(x.length)); // o Artlab corta espaço nas pontas do texto
    return `<Text ${attr({ name: N.name || "Texto", ...pos, font: conv.marca && N.fontFamily === "IBM Plex Mono" ? "IBM Plex Sans" : N.fontFamily, size: fs, weight: N.fontWeight === "normal" || !N.fontWeight ? 400 : +N.fontWeight || N.fontWeight, color: corTexto(cor(N.fill)), letterSpacing: N.letterSpacing, lineHeight: N.lineHeight ? N.lineHeight * fs : undefined, textAlign: N.textAlign, w: fixo ? dim(N.width) : undefined, textAutoResize: fixo ? "height" : undefined, italic: N.fontStyle === "italic" || undefined, opacity: N.opacity })}>${s(t)}</Text>`; }
  if (N.type === "rectangle" || N.type === "ellipse") { const f = cor(N.fill);
    return `<${N.type === "ellipse" ? "Ellipse" : "Rectangle"} ${attr({ name: N.name || "Forma", ...pos, w: dim(N.width), h: dim(N.height), ...(f ? fundo(f) : { fills: [] }), ...raio(N.cornerRadius), ...contorno(N), opacity: N.opacity })}/>`; }
  if (N.type === "path") { const vb = N.viewBox, kx = N.width / vb[2], ky = N.height / vb[3], S = Math.max(N.width, N.height); const d = escala(N.geometry, kx, ky, vb[0], vb[1]); const f = cor(N.fill) && cor(N.fill) !== "#00000000" ? cor(N.fill) : "none";
    const P = (fl, st) => `<path d="${d}" fill="${fl}"${st ? ` stroke="${st}" strokeWidth={${N.strokeWidth ?? 1}} strokeLinecap="${N.strokeLinecap || "butt"}" strokeLinejoin="${N.strokeLinejoin || "miter"}"` : ""}/>`;
    const F = (o, dentro) => `<Frame ${attr({ name: N.name || "Traco", ...pos, w: S, h: S, ...o })}><svg viewBox="0 0 ${S} ${S}" w={${S}} h={${S}}>${dentro}</svg></Frame>`;
    const cf = conv.marca ? cinza(f) : null, cs = conv.marca ? cinza(N.stroke) : null; if (cf === null && cs === null) return F({}, P(f, N.stroke));
    const A = g => +((0xF2 - g) / (0xF2 - 5)).toFixed(3); // vetor não aceita cor com alfa: base #F2F2F2 + preto com opacidade na camada
    let out = F({ name: "Traco base" }, P(f === "none" ? f : "#F2F2F2", N.stroke && "#F2F2F2"));
    if (f !== "none") out += F(cf !== null ? { opacity: A(cf) } : {}, P(cf !== null ? "#050505" : f));
    if (N.stroke) out += F(cs !== null ? { opacity: A(cs) } : {}, P("none", cs !== null ? "#050505" : N.stroke));
    return out; }
  if (N.type === "frame" || N.type === "group") { const none = N.layout === "none"; const img = N.fill && typeof N.fill === "object" && N.fill.type === "image", gr = N.fill && typeof N.fill === "object" && N.fill.type === "gradient"; const b = bounds[N.id] || [];
    const w = dim(N.width) ?? (none ? b[2] : undefined), h = dim(N.height) ?? (none ? b[3] : undefined);
    const base = { name: img ? "IMG " + (N.name || "imagem") : N.name || "Grupo", ...pos, w: w ?? "hug", h: h ?? "hug", ...(none ? {} : { flex: N.layout === "vertical" ? "col" : "row", gap: N.layout !== "vertical" && N.gap && !N.justifyContent && (N.children || []).length === 2 && N.children[0].type === "rectangle" && N.children[1].type === "text" ? N.gap - ls(N) / 2 : N.gap, justify: J[N.justifyContent], items: J[N.alignItems] ?? "start", ...pad(N.padding) }), ...(cor(N.fill) && cor(N.fill) !== "#00000000" ? fundo(cor(N.fill)) : gr ? { bg: conv.marca ? "#E50914" : ((N.fill.colors || [])[0] || {}).color || "#E50914" } : {}), ...raio(N.cornerRadius), ...contorno(N), overflow: N.clip ? "hidden" : undefined, opacity: N.opacity };
    if (w === undefined && !none) delete base.w; if (h === undefined && !none) delete base.h; if (w === undefined && !none) base.w = "hug"; if (h === undefined && !none) base.h = "hug";
    if (img) return `<Rectangle ${attr({ name: base.name, ...pos, w: dim(N.width) ?? b[2], h: dim(N.height) ?? b[3], bg: "#F2F2F2", ...raio(N.cornerRadius) })}/>`;
    const grad = ""; // brand book: sem gradiente em card
    const kids = (e.filhos || N.children || []).map(k => conv(k, N, troca, bounds)).join("") + (e.extra || "");
    return `<Frame ${attr(base)}${grad}>${kids}</Frame>`; }
  throw new Error("tipo " + N.type);
}
export function slides(no) { const L = []; (function v(n, lam) { if (n.name === "Slide") { L.push({ lam, slide: n }); return; } (n.children || []).forEach(k => v(k, /^Lamina/.test(n.name || "") ? n.name : lam)); })(no, ""); return L; }

// ajuste fino medido (desl.py): desvio de arredondamento de 1 px entre os dois renderizadores, por id de texto livre
try { const { readFileSync } = await import("node:fs"); conv.ajuste = JSON.parse(readFileSync(process.env.PEN2JSX_AJUSTE, "utf8")); } catch { conv.ajuste = {}; }
