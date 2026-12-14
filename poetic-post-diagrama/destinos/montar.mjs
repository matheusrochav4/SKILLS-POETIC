// POETIC destinos · monta o MESMO JS do pen.dev no Figma ou no Artlab. Ver DESTINOS.md.
//
//   node montar.mjs figma  <js> [--asset nome=arquivo ...] [--saida <arq>]
//        grava o código do use_figma (camada pen.dev→Figma + o JS da skill) em <js>.figma.js e diz se cabe
//        no limite de 50.000 caracteres. O Claude passa o conteúdo do arquivo no `code` do use_figma.
//        O retorno traz prints, criados (ids no Figma) e imagens [{id,url,mode}] pra subir com subir-figma.
//   node montar.mjs figma-plugin <js> --plugin <pasta do plugin> [--asset ...] [--base <pasta das imagens>]
//        (Figma de QUALQUER plano, sem MCP) grava <pasta>/manifest.json + code.js com a camada, o JS da skill e as
//        imagens embutidas. Na 1ª vez: Figma desktop → Plugins → Development → Import plugin from manifest.
//        Depois, a cada montagem: abrir o arquivo → Plugins → Development → POETIC montar. A janela do plugin
//        mostra o resultado (prints, ids) pra copiar e colar no Claude.
//   node montar.mjs subir-figma <retorno.json> <urls.json> --base <pasta das imagens> [--modo cover|contain]
//        depois do upload_assets(count, nodeIds): POST de cada imagem na URL dela (mesma ordem de retorno.imagens).
//        retorno.json = o JSON que o use_figma devolveu; urls.json = o JSON que o upload_assets devolveu.
//   node montar.mjs artlab <js> --doc <prefixo do documento> --estado <arq.json> [--asset ...] [--base <pasta das imagens>] [--marca] [--x N --y N]
//        roda o JS no pen.dev simulado, converte em JSX (pen2jsx) e renderiza no Artlab (app aberto), abaixo do
//        que já existe na página; põe as imagens; salva. Imprime IDS {topos, prints}.
//        --estado guarda a árvore entre os passos: o passo seguinte (medir, ajustar, trocar, negrito...) roda sobre
//        ela com as medidas REAIS lidas do Artlab e o board é renderizado de novo no mesmo lugar. Os ids que os
//        passos usam são os do estado (s1, s4...), impressos no IDS do passo anterior.
//   node montar.mjs artlab-exportar --estado <arq.json> --ids s5,s20 --pasta <dir> [--escala 1]
//        exporta cada nó (ids do estado) em PNG pra <dir>/<id>.png
//   node montar.mjs arvore <js> [--asset ...]      só roda no simulador e imprime a árvore (teste)
//
// --asset nome=arquivo: o que o JS lê com ReadAsset("nome") (ex.: poetic_diagrama/materiais.json=<arquivo>).
// --base: pasta a partir da qual as urls relativas das imagens (./images/...) são resolvidas (a pasta do .pen).
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { resolve, dirname, isAbsolute, join, extname } from "node:path";
import { fileURLToPath } from "node:url";
import { rodar } from "./pen_sim.mjs";
import { conv } from "./pen2jsx.mjs";

const AQUI = dirname(fileURLToPath(import.meta.url));
const [modo, ...resto] = process.argv.slice(2);
const pos = [], op = { asset: [] };
for (let i = 0; i < resto.length; i++) { const a = resto[i]; if (a.startsWith("--")) { const k = a.slice(2); if (k === "marca") op.marca = true; else if (k === "asset") op.asset.push(resto[++i]); else op[k] = resto[++i]; } else pos.push(a); }
const assets = {}; for (const kv of op.asset) { const i = kv.indexOf("="); assets[kv.slice(0, i)] = readFileSync(kv.slice(i + 1), "utf8"); }
const LIMITE = 50000;
const arqImagem = (url, base) => { const u = String(url).replace(/^file:\/\/\/?/, ""); return isAbsolute(u) ? u : resolve(base || ".", u); };

function camadaFigma(js) {
  const literais = [...new Set([...js.matchAll(/"([A-Z][A-Za-z0-9 ]{1,40})"/g)].map(m => m[1]).concat(["Inter", "Roboto", "IBM Plex Sans", "IBM Plex Mono", "Fjalla One"]))];
  const ids = [...new Set([...js.matchAll(/"(\d+:\d+)"/g)].map(m => m[1]))];
  const enxuto = Object.fromEntries(Object.entries(assets).map(([k, v]) => { try { return [k, JSON.stringify(JSON.parse(v))]; } catch { return [k, v]; } }));
  return readFileSync(join(AQUI, "pen_figma.js"), "utf8").split("\n").filter(l => !/^\s*\/\//.test(l)).join("\n")
    .replace("__FAMILIAS__", JSON.stringify(literais)).replace("__ASSETS__", JSON.stringify(enxuto)).replace("__IDS__", JSON.stringify(ids));
}
const FIM = "return { prints: __OUT.prints, criados: __OUT.criados, imagens: __OUT.imagens, avisos: __OUT.avisos, assets: __OUT.assets };";
if (modo === "figma-plugin") {
  const js = readFileSync(pos[0], "utf8"); if (!op.plugin) throw new Error("--plugin <pasta> obrigatório");
  const { mkdirSync } = await import("node:fs"); mkdirSync(op.plugin, { recursive: true });
  let usadas = null; try { usadas = [...new Set(rodar(js, { assets }).imagens.map(i => i.url))]; } catch { usadas = null; }
  const urls = usadas || [...new Set([...js.matchAll(/["'](\.?\.?\/?images\/[^"']+\.(?:png|jpe?g|webp|gif))["']/gi)].map(m => m[1]).concat(Object.values(assets).flatMap(v => [...v.matchAll(/(\.\/images\/[^"\\]+\.(?:png|jpe?g|webp|gif))/gi)].map(m => m[1]))))];
  const extra = op.imagens ? op.imagens.split(",") : [];
  const IMG = {}; let faltam = [];
  for (const u of [...urls, ...extra]) { const f = arqImagem(u, op.base); if (existsSync(f)) IMG[u] = readFileSync(f).toString("base64"); else faltam.push(f); }
  const code = `(async () => { const __UI = (txt) => { figma.showUI('<style>body{font:12px sans-serif;margin:8px}textarea{width:100%;height:280px}</style><b>POETIC montar</b><textarea id=t readonly></textarea><button onclick="t.select();document.execCommand(\\'copy\\')">copiar</button> <button onclick="parent.postMessage({pluginMessage:1},\\'*\\')">fechar</button><script>onmessage=e=>{t.value=e.data.pluginMessage}</script>', { width: 520, height: 360 }); figma.ui.postMessage(txt); figma.ui.onmessage = () => figma.closePlugin(); };
try {
const __IMG = ${JSON.stringify(IMG)};
${camadaFigma(js)}
{
${js}
}
let __postas = 0; for (const im of __OUT.imagens) { const b = __IMG[im.url]; const n = __REG.get(im.id); if (!b || !n) { __OUT.avisos.push("imagem não embutida: " + im.url); continue; }
  const h = figma.createImage(figma.base64Decode(b)).hash; n.fills = [{ type: "IMAGE", imageHash: h, scaleMode: /contain|fit/.test(im.mode) ? "FIT" : "FILL" }]; __postas++; }
if (__OUT.criados.length) { const ns = __OUT.criados.map(id => __REG.get(id)).filter(Boolean); figma.currentPage.selection = ns; figma.viewport.scrollAndZoomIntoView(ns); }
__UI(JSON.stringify({ prints: __OUT.prints, criados: __OUT.criados, imagens: __postas, avisos: __OUT.avisos, assets: __OUT.assets }, null, 1));
} catch (e) { __UI("ERRO: " + (e && e.stack || e)); } })();
`;
  writeFileSync(join(op.plugin, "code.js"), code, "utf8");
  writeFileSync(join(op.plugin, "manifest.json"), JSON.stringify({ name: "POETIC montar", id: "poetic-montar-local", api: "1.0.0", main: "code.js", editorType: ["figma"], documentAccess: "dynamic-page", networkAccess: { allowedDomains: ["none"] } }, null, 1), "utf8");
  console.log(`figma-plugin: ${join(op.plugin, "code.js")} (${(code.length / 1e6).toFixed(2)} MB, ${Object.keys(IMG).length} imagem(ns)${faltam.length ? ", FALTAM: " + faltam.join("; ") : ""})`);
  console.log("No Figma desktop: Plugins → Development → POETIC montar (1ª vez: Import plugin from manifest → " + join(op.plugin, "manifest.json") + ")");
} else if (modo === "figma") {
  const js = readFileSync(pos[0], "utf8");
  const codigo = camadaFigma(js) + "\n{\n" + js + "\n}\n" + FIM + "\n";
  const saida = op.saida || pos[0].replace(/\.js$/, "") + ".figma.js";
  writeFileSync(saida, codigo, "utf8");
  console.log(`figma: ${saida} (${codigo.length} caracteres${codigo.length > LIMITE ? ` · PASSA do limite de ${LIMITE}: dividir o JS (um post/bloco por vez)` : " · cabe"})`);
  if (codigo.length > LIMITE) process.exit(2);
} else if (modo === "subir-figma") {
  const ret = JSON.parse(readFileSync(pos[0], "utf8")), urls = JSON.parse(readFileSync(pos[1], "utf8"));
  const L = (ret.imagens || []).filter(x => !op.modo || (op.modo === "contain") === /contain|fit/.test(x.mode));
  const U = (urls.uploads || urls.uploadUrls || urls.urls || urls).map(u => typeof u === "string" ? u : u.uploadUrl || u.url);
  if (U.length !== L.length) { console.error(`imagens ${L.length} x urls ${U.length}: pedir o upload_assets com count=${L.length} e nodeIds na ordem de retorno.imagens`); process.exit(1); }
  const tipo = { ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif" };
  for (let i = 0; i < L.length; i++) { const f = arqImagem(L[i].url, op.base); if (!existsSync(f)) { console.error("falta imagem:", f); process.exitCode = 1; continue; }
    const r = await fetch(U[i], { method: "POST", headers: { "Content-Type": tipo[extname(f).toLowerCase()] || "image/png" }, body: readFileSync(f) });
    console.log(r.ok ? "ok" : "ERRO " + r.status, L[i].id, L[i].nome, f); if (!r.ok) process.exitCode = 1; }
} else if (modo === "artlab-exportar") {
  const est = JSON.parse(readFileSync(op.estado, "utf8")); const { abrir } = await import("./mcp_artlab.mjs"); const m = await abrir();
  const d = (await m.call("list_documents")).documents.find(x => x.name === est.doc); if (!d) throw new Error("abra no Artlab: " + est.doc);
  const q = { document_id: d.id, page_id: est.page || d.pages[0].id }; const mapa = {}; const nome = s => String(s || "").replace(/^IMG /, "");
  const casar = (s, a) => { mapa[s.id] = a.id; let i = 0; for (const k of (s.children || []).filter(k => k.enabled !== false)) { const ak = a.children || []; while (i < ak.length && nome(ak[i].name) !== nome(k.name)) i++; if (i < ak.length) { casar(k, ak[i]); i++; } else i = 0; } };
  for (const t of est.topos) if (est.artlab[t.id]) casar(t, await m.call("get_node", { ...q, id: est.artlab[t.id] }));
  const { mkdirSync } = await import("node:fs"); mkdirSync(op.pasta, { recursive: true });
  for (const sid of String(op.ids).split(",").filter(Boolean)) { const aid = mapa[sid]; if (!aid) { console.log("não achei no Artlab:", sid); process.exitCode = 1; continue; }
    const r = await m.call("export_image", { ...q, ids: [aid], format: "PNG", scale: +(op.escala || 1), maxEdge: 4096 });
    const b64 = typeof r === "string" ? r : r.image_data || r.data || r.base64 || (r.images && r.images[0] && (r.images[0].data || r.images[0].image_data));
    if (!b64) { console.log("export sem dados:", sid, JSON.stringify(r).slice(0, 200)); process.exitCode = 1; continue; }
    writeFileSync(join(op.pasta, sid + ".png"), Buffer.from(b64, "base64")); console.log("png:", join(op.pasta, sid + ".png")); }
  await m.fechar();
} else if (modo === "arvore" || modo === "artlab") {
  const js = readFileSync(pos[0], "utf8");
  const estArq = op.estado, est = estArq && existsSync(estArq) ? JSON.parse(readFileSync(estArq, "utf8")) : null;
  let medidas = {}, mm = null, qq = null;
  if (modo === "artlab" && est && est.artlab) {
    const { abrir } = await import("./mcp_artlab.mjs"); mm = await abrir();
    const docs = (await mm.call("list_documents")).documents; const d = docs.find(x => x.name === est.doc) || (op.doc && docs.find(x => x.name.startsWith(op.doc)));
    if (!d) throw new Error("abra no Artlab o documento do estado: " + est.doc);
    qq = { document_id: d.id, page_id: est.page || d.current_page_id || d.pages[0].id };
    const nome = s => String(s || "").replace(/^IMG /, "");
    const casar = (s, a) => { medidas[s.id] = { x: a.x, y: a.y, width: a.width, height: a.height }; const usados = new Set(); let i = 0;
      for (const k of (s.children || []).filter(k => k.enabled !== false)) { const ak = (a.children || []); while (i < ak.length && (usados.has(i) || nome(ak[i].name) !== nome(k.name))) i++;
        if (i < ak.length) { usados.add(i); casar(k, ak[i]); i++; } else i = 0; } };
    for (const t of est.topos) { const aid = est.artlab[t.id]; if (!aid) continue; const a = await mm.call("get_node", { ...qq, id: aid }).catch(() => null); if (a) casar(t, a); }
  }
  const R = rodar(js, { assets, estado: est ? { seq: est.seq, topos: est.topos } : null, medidas });
  if (modo === "arvore") { console.log(JSON.stringify({ prints: R.prints, imagens: R.imagens, topos: R.topos }, null, 1)); process.exit(0); }
  const { abrir } = await import("./mcp_artlab.mjs");
  conv.marca = !!op.marca;
  const m = mm || await abrir();
  const docs = (await m.call("list_documents")).documents;
  const d = est && est.doc ? docs.find(x => x.name === est.doc) : op.doc ? docs.find(x => x.name.startsWith(op.doc)) : docs.find(x => x.active);
  if (!d) throw new Error("abra o documento no Artlab" + (op.doc ? ": " + op.doc : ""));
  const q = qq || { document_id: d.id, page_id: d.current_page_id || d.pages[0].id };
  const artlab = (est && est.artlab) || {};
  let ox = 0, oy = 0;
  if (op.x !== undefined) { ox = +op.x; oy = +(op.y || 0); }
  else { const pb = await m.call("page_bounds", q).catch(() => null); if (pb && pb.width > 0) { ox = pb.x; oy = pb.y + pb.height + 400; } }
  const minX = Math.min(...R.topos.map(t => t.x || 0)), minY = Math.min(...R.topos.map(t => t.y || 0));
  const criados = [];
  let k = 0;
  for (const t of R.topos) {
    const velho = artlab[t.id];
    if (velho && !R.mudou) { criados.push({ id: velho, sim: t.id, nome: t.name }); continue; } // passo só de leitura (medir): não renderiza de novo
    const jsx = conv(t, null, {}, R.bounds);
    const r = velho ? await m.call("render", { ...q, replace_id: velho, jsx }).catch(() => m.call("render", { ...q, x: ox, y: oy, jsx }))
      : await m.call("render", { ...q, x: ox + (t.x || 0) - minX, y: oy + (t.y || 0) - minY, jsx });
    artlab[t.id] = r.id; criados.push({ id: r.id, sim: t.id, nome: t.name });
    const tr = await m.call("node_tree", { ...q, id: r.id });
    const img = []; (function v(n) { (Array.isArray(n) ? n : [n]).forEach(x => { if (!x) return; if (/^IMG /.test(x.name || "")) img.push(x.id); v(x.children || []); }); })(tr.tree ?? tr.root ?? tr);
    const minhas = []; (function v(n) { if (n.fill && typeof n.fill === "object" && n.fill.type === "image" && n.enabled !== false) minhas.push(n); (n.children || []).forEach(v); })(t);
    if (img.length !== minhas.length) console.log(`aviso: ${img.length} lugares de imagem no Artlab x ${minhas.length} no JS (${t.name})`);
    for (let i = 0; i < Math.min(img.length, minhas.length); i++) { const f = arqImagem(minhas[i].fill.url, op.base);
      if (!existsSync(f)) { console.log("falta imagem:", f); continue; }
      await m.call("set_image_fill", { ...q, id: img[i], image_data: readFileSync(f).toString("base64"), scale_mode: /contain|fit/.test(minhas[i].fill.mode || "") ? "FIT" : "FILL" }); k++; }
  }
  for (const sid of Object.keys(artlab)) if (!R.topos.some(t => t.id === sid)) { await m.call("delete_node", { ...q, id: artlab[sid] }).catch(() => 0); delete artlab[sid]; }
  for (const [nome, txt] of Object.entries(R.assets || {})) { const f = resolve(op.base || ".", nome); const { mkdirSync } = await import("node:fs"); mkdirSync(dirname(f), { recursive: true }); writeFileSync(f, txt, "utf8"); console.log("asset gravado:", f); }
  if (estArq) writeFileSync(estArq, JSON.stringify({ doc: d.name, page: q.page_id, seq: R.estado.seq, topos: R.estado.topos, artlab }), "utf8");
  await m.call("save_file", { document_id: d.id }).catch(e => console.log("save:", e.message.slice(0, 160)));
  await m.fechar();
  console.log(`artlab: ${criados.length} board(s) em "${d.name}"${R.mudou ? "" : " (só leitura, nada renderizado)"}, ${k} imagem(ns)`);
  console.log("IDS " + JSON.stringify({ topos: criados, prints: R.prints }));
} else {
  console.log(readFileSync(fileURLToPath(import.meta.url), "utf8").split("\n").filter(l => l.startsWith("//")).join("\n"));
}
