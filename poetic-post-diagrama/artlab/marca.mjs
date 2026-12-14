// node marca.mjs <prefixo doc>  -> brand_lint de todos os quadros + fontes usadas
import { abrir } from "./mcp.mjs"; const m = await abrir(); const d = (await m.call("list_documents")).documents.find(x => x.name.startsWith(process.argv[2])), q = { document_id: d.id, page_id: d.pages[0].id };
const t = await m.call("get_page_tree", { ...q, depth: 1 }); const tot = {};
for (const k of t.children) { const r = await m.call("brand_lint", { ...q, ids: [k.id], limit: 200 }); const L = r.findings || r.results || r.messages || []; console.log(k.name, "|", JSON.stringify(r).slice(0, 160)); for (const f of L) { const ch = (f.rule || f.ruleId) + " · " + (f.message || "").replace(/"[^"]*"/, "").slice(0, 110); tot[ch] = (tot[ch] || 0) + 1; } }
console.log(tot); console.log(JSON.stringify(await m.call("list_fonts", q)).slice(0, 500)); await m.fechar();
