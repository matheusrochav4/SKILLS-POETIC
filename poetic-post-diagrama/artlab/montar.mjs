// node montar.mjs folhas <specs/folhas.mjs> <pastaFiguras> <docPrefixo>   |   node montar.mjs post <spec.mjs> <docPrefixo> <x> <y>
import { abrir } from "./mcp.mjs"; import { FOLHA, POST } from "./builder.mjs";
import { readFileSync, existsSync, writeFileSync } from "node:fs"; import { pathToFileURL } from "node:url";
const [modo, spec, ...r] = process.argv.slice(2); const M = await import(pathToFileURL(spec));
const m = await abrir(); const docs = (await m.call("list_documents")).documents;
const pref = modo === "folhas" ? r[1] : r[0]; const d = docs.find(x => x.name.startsWith(pref)); if (!d) throw new Error("abra o documento no Artlab: " + pref);
const pag = async (nome) => { let L = (await m.call("list_documents")).documents.find(x => x.id === d.id).pages; let p = L.find(x => x.name === nome);
  if (!p) { if (L.length === 1 && L[0].name === "Página 1") { await m.call("rename_node", { document_id: d.id, id: L[0].id, name: nome }).catch(() => 0); } else await m.call("create_page", { document_id: d.id, name: nome });
    L = (await m.call("list_documents")).documents.find(x => x.id === d.id).pages; p = L.find(x => x.name === nome); if (!p) { await m.call("create_page", { document_id: d.id, name: nome }); p = (await m.call("list_documents")).documents.find(x => x.id === d.id).pages.find(x => x.name === nome); } } return p.id; };
const imagem = async (pg, id, arq, modoImg) => m.call("set_image_fill", { document_id: d.id, page_id: pg, id, image_data: readFileSync(arq).toString("base64"), scale_mode: modoImg });
const filhos = async (pg, id) => m.call("node_tree", { document_id: d.id, page_id: pg, id, depth: 12 });
const achaImg = (n, out = []) => { if (!n) return out; if (Array.isArray(n)) { n.forEach(x => achaImg(x, out)); return out; } if (typeof n === "object") { if (typeof n.name === "string" && n.name.startsWith("IMG ")) out.push([n.id, n.name.slice(4)]); achaImg(n.children, out); } return out; };
const saida = {};
if (modo === "folhas") { const pg = d.pages[0].id; let x = 0;
  for (const f of M.FOLHAS) { if (r[2] && r[2] !== f.codigo) { x += 2648 + 256; continue; } const o = await m.call("render", { document_id: d.id, page_id: pg, x, y: 0, jsx: FOLHA(f) }); saida[f.codigo] = o.id; x += 2648 + 256;
    const t = await filhos(pg, o.id); for (const [id, nome] of achaImg(t.tree ?? t.root ?? t)) { const a = `${r[0]}/${nome}.png`; if (existsSync(a)) await imagem(pg, id, a, "FIT"); else console.log("sem imagem", a); } console.log(f.codigo, o.id); } }
if (modo === "post") { const pg = d.pages[0].id; const sp = M.default; const o = await m.call("render", { document_id: d.id, page_id: pg, x: +r[1] || 0, y: +r[2] || 0, jsx: POST(sp) }); saida[sp.codigo] = o.id;
  const t = await filhos(pg, o.id); for (const [id] of achaImg(t.tree ?? t.root ?? t)) await imagem(pg, id, sp.capaMaterial || sp.cards.find(k => k.tipo === "cta_v2").material.img, "FILL"); console.log(sp.codigo, o.id); }
await m.call("save_file", { document_id: d.id }).catch(e => console.log("save:", e.message.slice(0, 120)));
console.log(JSON.stringify(saida)); await m.fechar();
