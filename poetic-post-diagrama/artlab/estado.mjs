// node estado.mjs -> documentos, páginas e quadros de cada página
import { abrir } from "./mcp.mjs"; const m = await abrir(); const L = await m.call("list_documents");
for (const d of L.documents) { console.log(d.active ? "*" : " ", d.id, d.name, d.path || "", "| atual:", d.current_page_name);
  if (!/Dener/.test(d.name)) continue; for (const p of d.pages) { const t = await m.call("get_page_tree", { document_id: d.id, page_id: p.id, depth: 1 }); console.log("   ", p.id, p.name, JSON.stringify(t).slice(0, 1500)); const b = await m.call("page_bounds", { document_id: d.id, page_id: p.id }).catch(e => e.message); console.log("    bounds", JSON.stringify(b)); } }
await m.fechar();
