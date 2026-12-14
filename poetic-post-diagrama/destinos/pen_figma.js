// ===== POETIC destinos · camada pen.dev → Figma (roda DENTRO do use_figma) =====
// Imita a API do execute do pen.dev (Insert, Update, Get, Delete, FindEmptySpace, Pages, ReadAsset, WriteAsset,
// Print, TakeScreenshot) por cima da Plugin API do Figma. Assim o MESMO JS que monta os cards no pen.dev monta
// no Figma, com o layout calculado pelo Figma (bounds reais pros passos de medir/ajustar).
// O montar.mjs gera o código final: __FAMILIAS__, __ASSETS__ e o JS da skill entram nos marcadores.
const __FAM = __FAMILIAS__, __AS = __ASSETS__, __OUT = { prints: [], imagens: [], criados: [], avisos: [], assets: {} };
const __PAGE = figma.currentPage;
const __REG = new Map(); // nós desta execução e os já existentes citados no JS (o use_figma não aceita getNodeById síncrono)
for (const id of __IDS__) { const n = await figma.getNodeByIdAsync(id); if (n && n.type !== "PAGE" && n.type !== "DOCUMENT") { const v = k => { __REG.set(k.id, k); if ("children" in k) k.children.forEach(v); }; v(n); } }
const __fontes = {}; {
  const todas = await figma.listAvailableFontsAsync(); const fams = new Set(__FAM);
  for (const f of todas) if (fams.has(f.fontName.family)) (__fontes[f.fontName.family] = __fontes[f.fontName.family] || []).push(f.fontName.style);
  const carregar = []; for (const fam in __fontes) for (const st of __fontes[fam]) carregar.push(figma.loadFontAsync({ family: fam, style: st }).catch(() => 0));
  carregar.push(figma.loadFontAsync({ family: "Inter", style: "Regular" }), figma.loadFontAsync({ family: "Inter", style: "Bold" }));
  await Promise.all(carregar);
}
const __semFonte = new Set();
const __PESO = { 100: ["Thin"], 200: ["ExtraLight", "Extra Light", "UltraLight"], 300: ["Light"], 400: ["Regular", "Normal", "Book"], 500: ["Medium"], 600: ["SemiBold", "Semi Bold", "DemiBold"], 700: ["Bold"], 800: ["ExtraBold", "Extra Bold", "Heavy"], 900: ["Black"] };
function __estilo(fam, peso, ital) {
  let p = peso === undefined || peso === "normal" ? 400 : peso === "bold" ? 700 : +peso || 400; const L = __fontes[fam];
  if (!L) { if (!__semFonte.has(fam)) { __semFonte.add(fam); __OUT.avisos.push("fonte ausente no Figma (usei Inter): " + fam); } fam = "Inter"; } const lista = __fontes[fam] || ["Regular", "Bold"];
  const tenta = [p, ...[100, 200, 300, 400, 500, 600, 700, 800, 900].sort((a, b) => Math.abs(a - p) - Math.abs(b - p))];
  for (const q of tenta) for (const nome of __PESO[q]) { const s = ital ? (q === 400 ? ["Italic", nome + " Italic"] : [nome + " Italic", nome + "Italic"]) : [nome]; for (const x of s) if (lista.includes(x)) return { family: fam, style: x }; }
  return { family: fam, style: lista.includes("Regular") ? "Regular" : lista[0] };
}
function __cor(h) { const m = /^#?([0-9a-f]{6})([0-9a-f]{2})?$/i.exec(String(h || "")); if (!m) return null; const v = parseInt(m[1], 16);
  return { color: { r: (v >> 16 & 255) / 255, g: (v >> 8 & 255) / 255, b: (v & 255) / 255 }, opacity: m[2] ? parseInt(m[2], 16) / 255 : 1 }; }
function __pinta(f, node) {
  if (f === undefined || f === null) return undefined; if (typeof f === "string") { const c = __cor(f); return c && c.opacity > 0 ? [{ type: "SOLID", color: c.color, opacity: c.opacity }] : []; }
  if (f.type === "image") { __OUT.imagens.push({ id: node.id, url: f.url, mode: f.mode || "cover", nome: node.name }); return [{ type: "SOLID", color: { r: .85, g: .85, b: .85 } }]; }
  if (f.type === "gradient") { const a = ((f.rotation || 0) - 90) * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
    return [{ type: "GRADIENT_LINEAR", gradientTransform: [[c, s, .5 - c / 2 - s / 2], [-s, c, .5 + s / 2 - c / 2]], gradientStops: (f.colors || []).map(k => { const q = __cor(k.color) || { color: { r: 0, g: 0, b: 0 }, opacity: 1 }; return { position: k.position || 0, color: { ...q.color, a: q.opacity } }; }) }]; }
  if (f.type === "color" || f.color) return __pinta(f.color, node); return undefined;
}
const __AL = { start: "MIN", center: "CENTER", end: "MAX", space_between: "SPACE_BETWEEN", space_around: "SPACE_BETWEEN", stretch: "MIN", baseline: "BASELINE" };
const __TA = { left: "LEFT", center: "CENTER", right: "RIGHT", justify: "JUSTIFIED" };
const __pen = new Map(); // id -> props pen (o que a skill passou), pra devolver no Get
function __dim(v) { return v === undefined ? undefined : typeof v === "number" ? ["F", v] : /^fill_container/.test(v) ? ["FILL"] : /^fit_content/.test(v) ? ["HUG"] : undefined; }
function __emAuto(n) { const p = n.parent; return p && "layoutMode" in p && p.layoutMode !== "NONE" && n.layoutPositioning !== "ABSOLUTE"; }
function __aplica(n, P, novo) {
  const pen = Object.assign(__pen.get(n.id) || {}, P); __pen.set(n.id, pen);
  if (P.name !== undefined) n.name = String(P.name);
  if (P.enabled !== undefined) n.visible = P.enabled !== false;
  if (P.opacity !== undefined) n.opacity = P.opacity;
  if (P.layoutPosition === "absolute" && n.parent && "layoutMode" in n.parent && n.parent.layoutMode !== "NONE") n.layoutPositioning = "ABSOLUTE";
  const ehTexto = n.type === "TEXT", ehFrame = n.type === "FRAME" && !pen.__svg;
  if (ehFrame && (P.layout !== undefined || novo)) { const L = P.layout || pen.layout || "horizontal"; n.layoutMode = L === "vertical" ? "VERTICAL" : L === "none" ? "NONE" : "HORIZONTAL";
    if (n.layoutMode !== "NONE") { n.primaryAxisSizingMode = "AUTO"; n.counterAxisSizingMode = "AUTO"; } }
  if (ehFrame && n.layoutMode !== "NONE") {
    if (P.gap !== undefined) n.itemSpacing = P.gap;
    if (P.padding !== undefined) { const p = P.padding, a = Array.isArray(p) ? (p.length === 2 ? [p[0], p[1], p[0], p[1]] : p.length === 4 ? p : [p[0], p[0], p[0], p[0]]) : [p, p, p, p]; n.paddingTop = a[0]; n.paddingRight = a[1]; n.paddingBottom = a[2]; n.paddingLeft = a[3]; }
    if (P.justifyContent !== undefined) n.primaryAxisAlignItems = __AL[P.justifyContent] || "MIN";
    if (P.alignItems !== undefined) n.counterAxisAlignItems = (__AL[P.alignItems] === "SPACE_BETWEEN" ? "MIN" : __AL[P.alignItems]) || "MIN";
  }
  if (ehFrame && (P.clip !== undefined || novo)) n.clipsContent = !!pen.clip;
  if (ehTexto) {
    if (P.fontFamily !== undefined || P.fontWeight !== undefined || P.fontStyle !== undefined || novo) n.fontName = __estilo(pen.fontFamily || "Inter", pen.fontWeight, pen.fontStyle === "italic");
    if (P.fontSize !== undefined || novo) n.fontSize = pen.fontSize || 14;
    if (P.content !== undefined) n.characters = String(P.content);
    if (P.lineHeight !== undefined) n.lineHeight = P.lineHeight ? { unit: "PERCENT", value: P.lineHeight * 100 } : { unit: "AUTO" };
    if (P.letterSpacing !== undefined) n.letterSpacing = { unit: "PIXELS", value: P.letterSpacing || 0 };
    if (P.textAlign !== undefined) n.textAlignHorizontal = __TA[P.textAlign] || "LEFT";
    if (P.textAlignVertical !== undefined) n.textAlignVertical = { top: "TOP", middle: "CENTER", center: "CENTER", bottom: "BOTTOM" }[P.textAlignVertical] || "TOP";
    if (P.textGrowth !== undefined || novo) n.textAutoResize = (pen.textGrowth || "auto") === "auto" ? "WIDTH_AND_HEIGHT" : pen.textGrowth === "fixed-width" ? "HEIGHT" : "NONE";
  }
  if (P.fill !== undefined && !pen.__svg) { const f = __pinta(P.fill, n); if (f) n.fills = f; }
  else if (novo && ehFrame) n.fills = [];
  if (P.stroke !== undefined && !pen.__svg) { const c = typeof P.stroke === "string" ? __cor(P.stroke) : null; n.strokes = c && c.opacity > 0 ? [{ type: "SOLID", color: c.color, opacity: c.opacity }] : []; n.strokeAlign = "CENTER"; }
  if (P.strokeWidth !== undefined && !pen.__svg) n.strokeWeight = P.strokeWidth;
  if (P.cornerRadius !== undefined && "cornerRadius" in n) { const r = P.cornerRadius; if (Array.isArray(r)) { n.topLeftRadius = r[0]; n.topRightRadius = r[1]; n.bottomRightRadius = r[2]; n.bottomLeftRadius = r[3]; } else n.cornerRadius = r; }
  // tamanho: número = fixo; fill_container = FILL (no pai com auto-layout); fit_content = HUG
  const W = __dim(P.width), H = __dim(P.height);
  if (W || H) { const w = W && W[0] === "F" ? W[1] : n.width, h = H && H[0] === "F" ? H[1] : n.height;
    if ((W && W[0] === "F") || (H && H[0] === "F")) { if (ehTexto && W && W[0] === "F" && !(H && H[0] === "F") && n.textAutoResize === "WIDTH_AND_HEIGHT") n.textAutoResize = "HEIGHT"; n.resize(Math.max(.01, w), Math.max(.01, h)); if (ehTexto && n.textAutoResize === "HEIGHT" && !(H && H[0] === "F")) n.textAutoResize = "HEIGHT"; }
    const auto = __emAuto(n), autoProprio = ehFrame && n.layoutMode !== "NONE";
    for (const [eixo, D] of [["Horizontal", W], ["Vertical", H]]) { if (!D) continue; const k = "layoutSizing" + eixo;
      if (D[0] === "F") { if (auto || autoProprio) n[k] = "FIXED"; }
      else if (D[0] === "FILL") { if (auto) { if (ehTexto && eixo === "Horizontal" && n.textAutoResize === "WIDTH_AND_HEIGHT") n.textAutoResize = "HEIGHT"; n[k] = "FILL"; } }
      else if (D[0] === "HUG") { if (autoProprio || (ehTexto && auto)) n[k] = "HUG"; } } }
  if (P.x !== undefined && (!__emAuto(n))) n.x = P.x;
  if (P.y !== undefined && (!__emAuto(n))) n.y = P.y;
  if (P.rotation !== undefined && !(P.fill && P.fill.type === "gradient")) n.rotation = -(P.rotation || 0);
}
function __no(id) { if (id === __PAGE.id) return __PAGE; const n = __REG.get(id); if (!n || n.removed) throw new Error("nó não existe nesta execução: " + id); return n; }
function Insert(paiId, P) {
  const pai = __no(paiId); let n; P = Object.assign({}, P);
  if (P.type === "text") { n = figma.createText(); n.fontName = __estilo(P.fontFamily || "Inter", P.fontWeight, P.fontStyle === "italic"); }
  else if (P.type === "rectangle") n = figma.createRectangle();
  else if (P.type === "ellipse") n = figma.createEllipse();
  else if (P.type === "path") { const vb = P.viewBox || [0, 0, P.width || 24, P.height || 24], w = P.width || vb[2], h = P.height || vb[3];
    const f = typeof P.fill === "string" && __cor(P.fill) && __cor(P.fill).opacity > 0 ? P.fill.slice(0, 7) : "none", fo = typeof P.fill === "string" && __cor(P.fill) ? __cor(P.fill).opacity : 1;
    const so = typeof P.stroke === "string" && __cor(P.stroke) ? __cor(P.stroke).opacity : 1;
    const st = P.stroke ? ` stroke="${P.stroke.slice(0, 7)}" stroke-opacity="${so}" stroke-width="${P.strokeWidth || 1}" stroke-linecap="${P.strokeLinecap || "butt"}" stroke-linejoin="${P.strokeLinejoin || "miter"}"` : "";
    n = figma.createNodeFromSvg(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="${vb.join(" ")}" preserveAspectRatio="none"><path d="${P.geometry}" fill="${f}" fill-opacity="${fo}"${st}/></svg>`);
    n.fills = []; n.clipsContent = false; __pen.set(n.id, { __svg: 1 }); delete P.width; delete P.height; delete P.fill; delete P.stroke; delete P.strokeWidth; P.layout = "none"; }
  else n = figma.createFrame();
  pai.appendChild(n); __REG.set(n.id, n); if (P.type === "path") { n.layoutMode = "NONE"; }
  __aplica(n, P, true); __pen.get(n.id).type = P.type || "frame";
  if (pai === __PAGE) __OUT.criados.push(n.id);
  return n.id;
}
function Update(id, P) { __aplica(__no(id), P || {}, false); }
function Delete(id) { const n = __no(id); if (n !== __PAGE) { __REG.delete(id); n.remove(); } }
const __TIPO = { FRAME: "frame", TEXT: "text", RECTANGLE: "rectangle", ELLIPSE: "ellipse", VECTOR: "path", GROUP: "frame", PAGE: "page" };
function __snap(n) { const p = __pen.get(n.id) || {}; const o = Object.assign({}, p, { id: n.id, name: n.name, type: p.__svg ? "path" : (__TIPO[n.type] || n.type.toLowerCase()) });
  if ("x" in n) { o.x = n.x; o.y = n.y; } if ("width" in n) { o.width = p.width !== undefined && typeof p.width === "string" ? p.width : n.width; o.height = p.height !== undefined && typeof p.height === "string" ? p.height : n.height; }
  if (n.type === "TEXT") { o.content = n.characters; o.fontSize = n.fontSize; } delete o.__svg; return o; }
function Get(id, cb, opt) {
  const raiz = __no(id);
  if (typeof cb !== "function") { const prof = cb && cb.depth !== undefined ? cb.depth : 99; const v = (n, d) => { const o = __snap(n); if ("children" in n && d < prof && !__pen.get(n.id)?.__svg) o.children = n.children.map(k => v(k, d + 1)); return o; }; return v(raiz, 0); }
  const res = [];
  const anda = (n, d, pai) => { let pula = false; const c = { depth: d, node: null, parentCtx: pai, bounds: { x: n.x || 0, y: n.y || 0, width: n.width || 0, height: n.height || 0 }, skipChildren() { pula = true; } };
    __REG.set(n.id, n); const s = __snap(n); c.node = s; const r = cb(s, c); if (r !== undefined) res.push(r);
    if (!pula && "children" in n && !__pen.get(n.id)?.__svg) for (const k of n.children) anda(k, d + 1, c); };
  anda(raiz, 0, null); return res;
}
function Pages() { return [{ id: __PAGE.id, name: __PAGE.name, isActive: true }]; }
function FindEmptySpace(ancora, o) { o = o || {}; const pad = o.padding ?? 200;
  const kids = __PAGE.children.filter(k => !__OUT.criados.includes(k.id));
  if (ancora === __PAGE.id || !__REG.has(ancora)) { if (!kids.length) return { parentId: __PAGE.id, x: 0, y: 0 };
    const x1 = Math.max(...kids.map(k => k.x + k.width)), y0 = Math.min(...kids.map(k => k.y)), y1 = Math.max(...kids.map(k => k.y + k.height)), x0 = Math.min(...kids.map(k => k.x));
    return o.direction === "bottom" ? { parentId: __PAGE.id, x: x0, y: y1 + pad } : { parentId: __PAGE.id, x: x1 + pad, y: y0 }; }
  const a = __REG.get(ancora); let ab = a.absoluteBoundingBox || { x: a.x, y: a.y, width: a.width, height: a.height };
  return o.direction === "bottom" ? { parentId: __PAGE.id, x: ab.x, y: ab.y + ab.height + pad } : o.direction === "top" ? { parentId: __PAGE.id, x: ab.x, y: ab.y - (o.height || 0) - pad } : o.direction === "left" ? { parentId: __PAGE.id, x: ab.x - (o.width || 0) - pad, y: ab.y } : { parentId: __PAGE.id, x: ab.x + ab.width + pad, y: ab.y };
}
function ReadAsset(nome) { if (nome in __OUT.assets) return __OUT.assets[nome]; if (nome in __AS) return __AS[nome]; throw new Error("ReadAsset: o montar.mjs não recebeu " + nome + " (--asset " + nome + "=<arquivo>)"); }
function WriteAsset(nome, txt) { __OUT.assets[nome] = txt; }
function Print(...a) { __OUT.prints.push(a.map(x => typeof x === "string" ? x : JSON.stringify(x)).join(" ")); }
function TakeScreenshot() {}
function Export() { throw new Error("Export do pen.dev não existe no Figma: exportar pelo download_assets"); }
// extra (não existe no pen.dev): seleciona os nós pra exportar pelo painel Export; renomear=true troca o nome pelo id
// (":" vira "-"), pra o arquivo exportado sair <id>.png
function Selecionar(ids, renomear) { const ns = ids.map(id => __no(id)); if (renomear) ns.forEach(n => { n.name = n.id.replace(/:/g, "-"); });
  __PAGE.selection = ns; figma.viewport.scrollAndZoomIntoView(ns); __OUT.prints.push("selecionados " + ns.length + (renomear ? " (renomeados pro id)" : "")); }
// ===== fim da camada; abaixo, o JS da skill =====
