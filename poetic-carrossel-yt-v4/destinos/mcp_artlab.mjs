// POETIC destinos · cliente do MCP do Artlab (pela ponte em %LOCALAPPDATA%\ArtlabBridge). O app precisa estar aberto.
import { createRequire } from "node:module";
const BR = process.env.LOCALAPPDATA + "\\ArtlabBridge";
const req = createRequire(BR + "\\x.js");
const { Client } = req("@modelcontextprotocol/sdk/client/index.js");
const { StdioClientTransport } = req("@modelcontextprotocol/sdk/client/stdio.js");
export async function abrir() {
  const c = new Client({ name: "poetic", version: "1.0.0" });
  await c.connect(new StdioClientTransport({ command: process.execPath, args: ["ponte.mjs"], cwd: BR }));
  return {
    async call(name, args = {}) {
      const r = await c.callTool({ name, arguments: args }, undefined, { timeout: 300000 });
      const im = (r.content || []).find(x => x.type === "image"); if (im && !r.isError) return { image_data: im.data, mime: im.mimeType };
      const t = r.content?.[0]?.text ?? "";
      if (r.isError) throw new Error(name + ": " + t.slice(0, 600));
      try { return JSON.parse(t); } catch { return t; }
    },
    fechar: () => c.close(),
  };
}
