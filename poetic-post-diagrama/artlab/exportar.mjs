// node exportar.mjs <docPrefixo> <pagina> <dir em Documents\Artlab> <escala> id[=nome] ...
import { abrir } from "./mcp.mjs";
const [pref, pagina, dir, esc, ...ids] = process.argv.slice(2);
const m = await abrir(); const d = (await m.call("list_documents")).documents.find(x => x.name.startsWith(pref));
const p = d.pages.find(x => x.name === pagina);
for (const it of ids) { const [id, nome] = it.split("="); const r = await m.call("export_image", { document_id: d.id, page_id: p.id, ids: [id], scale: +esc, maxEdge: 4096, path: `${dir}\\${nome || id.replace(/:/g, "_")}.png` }); if (/error/i.test(JSON.stringify(r))) console.log(id, JSON.stringify(r).slice(0, 200)); }
await m.fechar(); console.log("ok", ids.length);
