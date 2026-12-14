// POETIC destinos · pen.dev simulado em Node. Roda o MESMO JS que monta os cards no pen.dev e devolve a árvore
// (no formato do Get do pen.dev), pra converter em JSX do Artlab (pen2jsx.mjs). O layout é estimado (bounds
// aproximados): serve pra posicionar boards; medida fina se faz no destino depois de montar.
// estado: { seq, topos } de uma execução anterior (passos seguidos no mesmo board: medir, ajustar, trocar...).
// medidas: { id: {x,y,width,height} } medidas REAIS lidas do destino (Artlab), que valem no lugar da estimativa.
export function rodar(codigo, { assets = {}, estado = null, medidas = {} } = {}) {
  const PAGE = "pagina";
  const nos = new Map([[PAGE, { id: PAGE, type: "page", name: "Página", children: [] }]]);
  const out = { prints: [], imagens: [], assets: {}, avisos: [], mudou: false };
  let seq = estado ? estado.seq || 0 : 0;
  const no = id => { const n = nos.get(id); if (!n) throw new Error("nó não existe: " + id); return n; };
  const pai = new Map();
  if (estado) { const reg = (n, p) => { nos.set(n.id, n); pai.set(n.id, p); (n.children = n.children || []).forEach(k => reg(k, n.id)); }; for (const t of estado.topos) { nos.get(PAGE).children.push(t); reg(t, PAGE); } }
  function Insert(paiId, P) { out.mudou = true; const p = no(paiId); const id = "s" + (++seq); const n = { ...P, id, type: P.type || "frame", children: [] };
    nos.set(id, n); pai.set(id, paiId); p.children.push(n); return id; }
  function Update(id, P) { out.mudou = true; Object.assign(no(id), P); }
  function Delete(id) { out.mudou = true; const p = no(pai.get(id)); p.children = p.children.filter(k => k.id !== id); nos.delete(id); }
  // ---- layout estimado ----
  const W = (n, larg) => medida(n, larg)[0], H = (n, larg) => medida(n, larg)[1];
  function medida(n, larguraPai) {
    const num = v => typeof v === "number" ? v : undefined;
    if (n.type === "text") { const fs = n.fontSize || 14, lh = (n.lineHeight || 1.2) * fs, txt = String(n.content ?? "");
      const larg = num(n.width) ?? (/^fill/.test(n.width || "") ? larguraPai : undefined);
      const linhas = txt.split("\n"); const lw = s => s.length * fs * 0.52 + (n.letterSpacing || 0) * s.length;
      if (n.textGrowth && n.textGrowth !== "auto" && larg) { const q = linhas.reduce((a, s) => a + Math.max(1, Math.ceil(lw(s) / larg)), 0); return [larg, num(n.height) ?? q * lh]; }
      return [Math.max(...linhas.map(lw)), linhas.length * lh]; }
    if (n.type !== "frame") return [num(n.width) ?? 0, num(n.height) ?? 0];
    const pad = n.padding === undefined ? [0, 0, 0, 0] : Array.isArray(n.padding) ? (n.padding.length === 2 ? [n.padding[0], n.padding[1], n.padding[0], n.padding[1]] : n.padding) : [n.padding, n.padding, n.padding, n.padding];
    const wFix = num(n.width) ?? (/^fill/.test(n.width || "") ? larguraPai : undefined), inner = wFix !== undefined ? wFix - pad[1] - pad[3] : undefined;
    const kids = (n.children || []).filter(k => k.enabled !== false && k.layoutPosition !== "absolute"), g = n.gap || 0;
    if (n.layout === "none") { const b = (n.children || []).map(k => [(k.x || 0) + W(k, inner), (k.y || 0) + H(k, inner)]);
      return [wFix ?? Math.max(0, ...b.map(x => x[0])), num(n.height) ?? Math.max(0, ...b.map(x => x[1]))]; }
    const m = kids.map(k => medida(k, inner));
    let w, h; if (n.layout === "vertical") { w = Math.max(0, ...m.map(x => x[0])) + pad[1] + pad[3]; h = m.reduce((a, x) => a + x[1], 0) + g * Math.max(0, m.length - 1) + pad[0] + pad[2]; }
    else { w = m.reduce((a, x) => a + x[0], 0) + g * Math.max(0, m.length - 1) + pad[1] + pad[3]; h = Math.max(0, ...m.map(x => x[1])) + pad[0] + pad[2]; }
    return [wFix ?? w, num(n.height) ?? h];
  }
  function bounds(n) { if (medidas[n.id]) return medidas[n.id]; const p = pai.get(n.id) && nos.get(pai.get(n.id)); const [w, h] = medida(n, p && typeof p.width === "number" ? p.width : undefined);
    let x = n.x || 0, y = n.y || 0;
    if (p && p.type === "frame" && p.layout !== "none" && n.layoutPosition !== "absolute") { const pad = p.padding === undefined ? [0, 0, 0, 0] : Array.isArray(p.padding) ? (p.padding.length === 2 ? [p.padding[0], p.padding[1], p.padding[0], p.padding[1]] : p.padding) : [p.padding, p.padding, p.padding, p.padding];
      x = pad[3]; y = pad[0]; for (const k of p.children) { if (k.id === n.id) break; if (k.enabled === false || k.layoutPosition === "absolute") continue; const [kw, kh] = medida(k); if (p.layout === "vertical") y += kh + (p.gap || 0); else x += kw + (p.gap || 0); } }
    return { x, y, width: w, height: h }; }
  // a árvore sai com as props que o JS passou (frame sem largura continua "se ajusta ao conteúdo"); a medida estimada vai só no mapa de bounds
  const snap = (n, prof = 99, d = 0) => { const o = { ...n }; o.children = d < prof ? (n.children || []).map(k => snap(k, prof, d + 1)) : undefined; return o; };
  function Get(id, cb) { const raiz = no(id);
    if (typeof cb !== "function") return snap(raiz, cb && cb.depth !== undefined ? cb.depth : 99);
    const res = []; const anda = (n, d, pc) => { let pula = false; const c = { depth: d, parentCtx: pc, bounds: n.type === "page" ? { x: 0, y: 0, width: 0, height: 0 } : bounds(n), skipChildren() { pula = true; } };
      const r = cb({ ...n, children: undefined }, c); c.node = n; if (r !== undefined) res.push(r); if (!pula) for (const k of n.children || []) anda(k, d + 1, c); };
    anda(raiz, 0, null); return res; }
  const Pages = () => [{ id: PAGE, name: "Página", isActive: true }];
  function FindEmptySpace(ancora, o = {}) { const pad = o.padding ?? 200, kids = no(PAGE).children;
    if (!nos.has(ancora) || ancora === PAGE) { if (!kids.length) return { parentId: PAGE, x: 0, y: 0 };
      const bb = kids.map(k => ({ x: k.x || 0, y: k.y || 0, w: W(k), h: H(k) }));
      return o.direction === "bottom" ? { parentId: PAGE, x: Math.min(...bb.map(b => b.x)), y: Math.max(...bb.map(b => b.y + b.h)) + pad } : { parentId: PAGE, x: Math.max(...bb.map(b => b.x + b.w)) + pad, y: Math.min(...bb.map(b => b.y)) }; }
    const a = no(ancora), x = a.x || 0, y = a.y || 0; return o.direction === "bottom" ? { parentId: PAGE, x, y: y + H(a) + pad } : { parentId: PAGE, x: x + W(a) + pad, y }; }
  const ReadAsset = nome => { if (nome in out.assets) return out.assets[nome]; if (nome in assets) return assets[nome]; throw new Error("ReadAsset: falta --asset " + nome + "=<arquivo>"); };
  const WriteAsset = (nome, txt) => { out.assets[nome] = txt; };
  const Print = (...a) => out.prints.push(a.map(x => typeof x === "string" ? x : JSON.stringify(x)).join(" "));
  const TakeScreenshot = () => {}, Export = () => { throw new Error("Export do pen.dev não existe no Artlab: usar exportar.mjs"); };
  new Function("Insert", "Update", "Delete", "Get", "Pages", "FindEmptySpace", "ReadAsset", "WriteAsset", "Print", "TakeScreenshot", "Export", codigo)
    (Insert, Update, Delete, Get, Pages, FindEmptySpace, ReadAsset, WriteAsset, Print, TakeScreenshot, Export);
  const topos = no(PAGE).children.map(n => snap(n));
  const bmap = {}; for (const [id, n] of nos) if (n.type === "frame") { const b = bounds(n); bmap[id] = [b.x, b.y, b.width, b.height]; }
  const dfs = (n, f) => { f(n); (n.children || []).forEach(k => dfs(k, f)); };
  for (const t of topos) dfs(t, n => { if (n.fill && typeof n.fill === "object" && n.fill.type === "image" && n.enabled !== false) out.imagens.push({ id: n.id, url: n.fill.url, mode: n.fill.mode || "cover", nome: n.name }); });
  return { topos, bounds: bmap, estado: { seq, topos: no(PAGE).children }, ...out };
}
