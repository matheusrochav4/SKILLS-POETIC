// node lint.mjs <prefixo do documento> [COD...] [-id]  -> erros e avisos (brand_lint + lint) por quadro, e o total
import { abrir } from "./mcp.mjs"; const m = await abrir(); const d = (await m.call("list_documents")).documents.find(x => x.name.startsWith(process.argv[2])), q = { document_id: d.id, page_id: d.pages[0].id };
const t = await m.call("get_page_tree", { ...q, depth: 1 }); const tot = [0, 0];
for (const k of t.children) for (const T of ["brand_lint", "lint"]) { const r = await m.call(T, { ...q, ids: [k.id], limit: 400 }); tot[0] += r.errors; tot[1] += r.warnings; if (process.argv.slice(3).some(c => k.name.includes(c))) { const s = {}; for (const i of (r.issues || []).filter(i => i.severity !== "info")) { const key = i.message + " < " + i.path.split(" / ").slice(2).join("/") + " " + (process.argv.includes("-id") ? i.node_id : ""); s[key] = (s[key] || 0) + 1; } console.log(k.name, T, r.errors, r.warnings, s); } }
console.log("TOTAL erros, avisos:", tot); await m.fechar();
