// node apagar.mjs <prefixo do documento> <página> <id...>  -> apaga os nós
import { abrir } from "./mcp.mjs"; const [pref, pg, ...ids] = process.argv.slice(2); const m = await abrir(); const d = (await m.call("list_documents")).documents.find(x => x.name.startsWith(pref)); const p = d.pages.find(x => x.name === pg);
for (const id of ids) await m.call("delete_node", { document_id: d.id, page_id: p.id, id }); await m.fechar();
