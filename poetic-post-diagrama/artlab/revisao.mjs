// node revisao.mjs <prefixo doc> <dir em Documents\Artlab> <COD...|todos>  -> exporta cada lâmina 540 px: <dir>\<COD>_<nn>.png
import { abrir } from "./mcp.mjs"; const [pref, dir, ...cods] = process.argv.slice(2); const m = await abrir(); const d = (await m.call("list_documents")).documents.find(x => x.name.startsWith(pref)); const p = d.pages[0], q = { document_id: d.id, page_id: p.id };
const t = await m.call("get_page_tree", { ...q, depth: 1 });
for (const bd of t.children) { const c = (bd.name.match(/^Post (\S+)/) || [])[1]; if (!c || (cods[0] !== "todos" && !cods.includes(c))) continue; const k = await m.call("node_tree", { ...q, id: bd.id, depth: 6 }); const S = []; const ac = n => { (Array.isArray(n) ? n : [n]).forEach(z => { if (!z) return; if (z.name === "Slide") S.push(z.id); else ac(z.children); }); }; ac(k.tree ?? k.root ?? k);
  for (let i = 0; i < S.length; i++) await m.call("export_image", { ...q, ids: [S[i]], scale: 0.5, path: `${dir}\\${c}_${String(i + 1).padStart(2, "0")}.png` }); console.log(c, bd.id, S.length); }
await m.fechar();
