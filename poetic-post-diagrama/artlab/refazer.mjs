// node refazer.mjs <prefixo doc> <pasta specs> <COD...>  -> apaga o board do post e monta de novo no mesmo lugar
import { abrir } from "./mcp.mjs"; import { execFileSync } from "node:child_process"; const [pref, dir, ...cods] = process.argv.slice(2);
for (const c of cods) { const m = await abrir(); const d = (await m.call("list_documents")).documents.find(x => x.name.startsWith(pref)), q = { document_id: d.id, page_id: d.pages[0].id }; const t = await m.call("get_page_tree", { ...q, depth: 1 }); const bd = t.children.find(k => k.name.startsWith("Post " + c + " ")); let x = 0, y = 0;
  if (bd) { const b = await m.call("node_bounds", { ...q, id: bd.id }); const B = b.bounds || b; x = B.x; y = B.y; await m.call("delete_node", { ...q, id: bd.id }); } await m.fechar();
  console.log(c, x, y, execFileSync(process.execPath, ["montar.mjs", "post", `${dir}/${c}.mjs`, pref, String(x), String(y)]).toString().split("\n")[0]); }
