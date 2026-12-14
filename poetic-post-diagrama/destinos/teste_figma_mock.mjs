// POETIC destinos · teste do plugin do Figma SEM o Figma: roda o code.js gerado num "figma" falso que imita a
// Plugin API e as regras que mais quebram (FILL só em filho de auto-layout, HUG só em frame com auto-layout ou
// texto, fonte carregada antes de mexer em texto, cor 0–1 sem alfa). Pega erro de código; NÃO confere o visual.
//   node teste_figma_mock.mjs <pasta do plugin>     → imprime o resultado que a janela do plugin mostraria
import { readFileSync } from "node:fs";
import { join } from "node:path";
import vm from "node:vm";

const pasta = process.argv[2];
let seq = 0, saida = null, fechou = false;
const carregadas = new Set();
const FONTES = [["Inter", ["Regular", "Medium", "Semi Bold", "Bold", "Italic"]], ["Roboto", ["Regular", "Medium", "Bold"]],
  ["IBM Plex Sans", ["Regular", "Medium", "SemiBold", "Bold", "Italic"]], ["IBM Plex Mono", ["Regular", "Medium", "SemiBold"]], ["Fjalla One", ["Regular"]]];
const erro = m => { throw new Error("[mock Figma] " + m); };
const nos = new Map();
function base(tipo) {
  const n = { id: "1:" + (++seq), type: tipo, name: tipo, parent: null, removed: false, visible: true, opacity: 1, x: 0, y: 0, _w: 100, _h: 100, rotation: 0,
    get width() { return this._w; }, get height() { return this._h; },
    resize(w, h) { if (!(w > 0 && h > 0)) erro("resize inválido " + w + "x" + h); this._w = w; this._h = h; if (this.type === "FRAME") { this._lsh = "FIXED"; this._lsv = "FIXED"; } },
    remove() { if (this.parent) this.parent.children.splice(this.parent.children.indexOf(this), 1); this.removed = true; },
    _fills: [], get fills() { return this._fills; }, set fills(v) { if (!Array.isArray(v)) erro("fills tem que ser array"); for (const p of v) { if (p.type === "SOLID" && (p.color.a !== undefined || [p.color.r, p.color.g, p.color.b].some(x => x < 0 || x > 1))) erro("cor SOLID inválida " + JSON.stringify(p.color)); if (p.type === "IMAGE" && !p.imageHash) erro("IMAGE sem imageHash"); } this._fills = v; },
    strokes: [], strokeWeight: 1, strokeAlign: "INSIDE", layoutPositioning: "AUTO",
    _lsh: "FIXED", _lsv: "FIXED",
    get layoutSizingHorizontal() { return this._lsh; }, set layoutSizingHorizontal(v) { regraSizing(this, v, "H"); this._lsh = v; },
    get layoutSizingVertical() { return this._lsv; }, set layoutSizingVertical(v) { regraSizing(this, v, "V"); this._lsv = v; },
  };
  nos.set(n.id, n); return n;
}
function regraSizing(n, v, eixo) {
  if (!["FIXED", "HUG", "FILL"].includes(v)) erro("layoutSizing inválido: " + v);
  const paiAuto = n.parent && n.parent.layoutMode && n.parent.layoutMode !== "NONE" && n.layoutPositioning !== "ABSOLUTE";
  if (v === "FILL" && !paiAuto) erro(`FILL em "${n.name}" sem pai com auto-layout`);
  if (v === "HUG" && !((n.type === "FRAME" && n.layoutMode && n.layoutMode !== "NONE") || (n.type === "TEXT" && paiAuto))) erro(`HUG em "${n.name}" que não é frame com auto-layout nem texto em auto-layout`);
  if (v === "FILL" && n.type === "TEXT" && eixo === "H" && n.textAutoResize === "WIDTH_AND_HEIGHT") erro(`texto "${n.name}" com FILL e WIDTH_AND_HEIGHT (vira fio)`);
}
function container(n) { n.children = []; n.appendChild = k => { if (k.parent) k.parent.children.splice(k.parent.children.indexOf(k), 1); k.parent = n; n.children.push(k); }; return n; }
function frame() { const n = container(base("FRAME")); Object.assign(n, { layoutMode: "NONE", itemSpacing: 0, paddingTop: 0, paddingRight: 0, paddingBottom: 0, paddingLeft: 0, primaryAxisAlignItems: "MIN", counterAxisAlignItems: "MIN", primaryAxisSizingMode: "AUTO", counterAxisSizingMode: "AUTO", clipsContent: true, cornerRadius: 0 });
  const lm = Object.getOwnPropertyDescriptor(n, "layoutMode"); let modo = "NONE"; Object.defineProperty(n, "layoutMode", { get: () => modo, set: v => { if (!["NONE", "HORIZONTAL", "VERTICAL"].includes(v)) erro("layoutMode " + v); modo = v; } }); return n; }
function texto() { const n = base("TEXT"); let fn = { family: "Inter", style: "Regular" }, chars = "";
  Object.defineProperty(n, "fontName", { get: () => fn, set: v => { if (!carregadas.has(v.family + "|" + v.style)) erro("fonte não carregada " + v.family + " " + v.style); fn = v; } });
  Object.defineProperty(n, "characters", { get: () => chars, set: v => { if (!carregadas.has(fn.family + "|" + fn.style)) erro("characters com fonte não carregada " + fn.family + " " + fn.style); if (typeof v !== "string") erro("characters não-string"); chars = v; } });
  for (const k of ["fontSize", "textAlignHorizontal", "textAlignVertical"]) n[k] = undefined;
  let ar = "WIDTH_AND_HEIGHT"; Object.defineProperty(n, "textAutoResize", { get: () => ar, set: v => { if (!["NONE", "WIDTH_AND_HEIGHT", "HEIGHT", "TRUNCATE"].includes(v)) erro("textAutoResize " + v); ar = v; } });
  let lh, ls; Object.defineProperty(n, "lineHeight", { get: () => lh, set: v => { if (typeof v !== "object") erro("lineHeight tem que ser {unit,value}"); lh = v; } });
  Object.defineProperty(n, "letterSpacing", { get: () => ls, set: v => { if (typeof v !== "object") erro("letterSpacing tem que ser {unit,value}"); ls = v; } });
  return n; }
const pagina = container({ id: "0:1", type: "PAGE", name: "Página 1", selection: [] });
const figma = {
  currentPage: pagina,
  listAvailableFontsAsync: async () => FONTES.flatMap(([f, ss]) => ss.map(s => ({ fontName: { family: f, style: s } }))),
  loadFontAsync: async f => { if (!FONTES.some(([a, ss]) => a === f.family && ss.includes(f.style))) erro("loadFontAsync de fonte inexistente " + f.family + " " + f.style); carregadas.add(f.family + "|" + f.style); },
  createFrame: frame, createText: texto,
  createRectangle: () => { const n = base("RECTANGLE"); n.cornerRadius = 0; return n; }, createEllipse: () => base("ELLIPSE"),
  createNodeFromSvg: svg => { if (!/^<svg/.test(svg) || !/<path d="[^"]+"/.test(svg)) erro("svg inválido: " + svg.slice(0, 80)); const f = frame(); f.name = "svg"; const v = base("VECTOR"); f.appendChild(v); return f; },
  getNodeByIdAsync: async id => nos.get(id) || null,
  getNodeById: () => erro("getNodeById síncrono não existe com documentAccess dynamic-page"),
  createImage: b => { if (!(b instanceof Uint8Array) || !b.length) erro("createImage sem bytes"); return { hash: "h" + b.length }; },
  base64Decode: s => Uint8Array.from(Buffer.from(s, "base64")),
  showUI: () => {}, ui: { postMessage: m => { saida = m; }, set onmessage(f) {} },
  closePlugin: m => { fechou = true; if (m) saida = m; },
  viewport: { scrollAndZoomIntoView: () => {} },
  notify: () => erro("notify não implementado"),
};
const code = readFileSync(join(pasta, "code.js"), "utf8");
await vm.runInNewContext(code + "\n;0", { figma, console, Promise, setTimeout, Uint8Array, Buffer, Math, JSON, Object, Array, String, Number, RegExp, Error, Map, Set });
for (let i = 0; i < 200 && saida === null; i++) await new Promise(r => setTimeout(r, 10));
console.log(String(saida).slice(0, 3000));
const conta = {}; for (const n of nos.values()) if (!n.removed) conta[n.type] = (conta[n.type] || 0) + 1;
console.log("nós:", JSON.stringify(conta), "· topo:", pagina.children.map(k => k.name).join(" | "));
process.exit(/^ERRO/.test(String(saida)) ? 1 : 0);
