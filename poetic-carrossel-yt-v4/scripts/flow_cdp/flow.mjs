// Google Flow por um Chrome próprio controlado via CDP (v2.9, 13/12/2026).
// Por quê: o Chrome do Playwright MCP vive ocupado por outra sessão do Claude ("Browser is already in use"),
// e fechar o de outra sessão é proibido. Este caminho usa um Chrome separado, com login do dono da skill.
//
// 0. node flow.mjs chrome      -> abre o Chrome com a porta 9334 e um perfil só da skill
//    (%LOCALAPPDATA%\chrome_poetic). Se cair na tela de login do Google ou do Instagram, PARAR e pedir pra
//    pessoa entrar nessa janela (login é dela). O login fica salvo no perfil.
// Dependência: playwright-core em ~/.config/poetic_carrossel_yt_v4/node (configurar.py --instalar roda o npm
// install lá, fora da skill, porque npm em pasta do Google Drive trava). Também aceita node_modules nesta pasta.
//    node flow.mjs ig <codigo> <saida.json>             -> coleta o post do Instagram (mesmo JS do ig_coletar.js)
//    node flow.mjs estado <png>                         -> print da aba do Flow e url
//    node flow.mjs projeto                              -> cria projeto novo e imprime a url
//    node flow.mjs enviar <url projeto> <arq1> <arq2>   -> "Menu para adicionar arquivos" > "Enviar"
//    node flow.mjs editar <url projeto> <prompts.json> <nome1> <nome2> ...
//         abre cada item pela faixa (aria-label = nome do arquivo), "Editar", digita o prompt do json,
//         garante Nano Banana 2.1 (o 3 dá "limite de uso" na conta), "Iniciar geração", espera 80 s.
//         Imprime "<nome> <url /edit/...>" e se apareceu "Falha".
//    node flow.mjs baixar <pasta> <url /edit/>=<nome_saida> ...   -> 2K pelo menu "Baixar mídia"
// Depois: conferir_upscale.py, previa_recortes.py (olhar!) e só então mascara.py.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
const AQUI = path.dirname(fileURLToPath(import.meta.url));
const NODE_DIR = process.env.POETIC_NODE || path.join(os.homedir(), ".config", "poetic_carrossel_yt_v4", "node");
let chromium;
for (const base of [path.join(NODE_DIR, "package.json"), import.meta.url]) {
  for (const mod of ["playwright-core", "playwright"]) {
    if (chromium) break;
    try { ({ chromium } = createRequire(base)(mod)); } catch {}
  }
}
if (!chromium) { console.log("FALTA playwright-core: rodar  py -3 -I configurar.py --instalar  (instala em " + NODE_DIR + ")"); process.exit(1); }

const [cmd, ...args] = process.argv.slice(2);
if (cmd === "chrome") {
  const cands = [process.env.ProgramFiles + "\\Google\\Chrome\\Application\\chrome.exe",
    process.env["ProgramFiles(x86)"] + "\\Google\\Chrome\\Application\\chrome.exe",
    (process.env.LOCALAPPDATA || "") + "\\Google\\Chrome\\Application\\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"];
  const exe = cands.find((p) => p && fs.existsSync(p));
  if (!exe) { console.log("Chrome não achado: instalar o Google Chrome"); process.exit(1); }
  const perfil = path.join(process.env.LOCALAPPDATA || os.homedir(), "chrome_poetic");
  spawn(exe, ["--remote-debugging-port=9334", "--user-data-dir=" + perfil, "https://flow.google.com/"], { detached: true, stdio: "ignore" }).unref();
  console.log("Chrome aberto (porta 9334, perfil " + perfil + "). Se pedir login, a pessoa entra nessa janela.");
  process.exit(0);
}
let b;
try { b = await chromium.connectOverCDP("http://127.0.0.1:9334"); }
catch { console.log("Chrome da skill não está aberto: rodar  node flow.mjs chrome"); process.exit(1); }
const ctx = b.contexts()[0];
let page = ctx.pages().find((p) => p.url().includes("flow.google.com")) || (await ctx.newPage());
const espera = (ms) => page.waitForTimeout(ms);

async function abrirItem(projUrl, nome) {
  // a grade do projeto é virtualizada; a faixa de cima da página de edição lista todos os itens
  await page.goto(projUrl, { waitUntil: "domcontentloaded" }); await espera(5000);
  const tile = page.locator(`[aria-label="${nome}"] img[alt="Bloco mostrando a imagem de um usuário"]`).first();
  if (await tile.count()) { await tile.scrollIntoViewIfNeeded(); await tile.click(); await espera(4000); return; }
  const qualquer = page.locator('img[alt="Bloco mostrando a imagem de um usuário"]').first();
  await qualquer.click(); await espera(4000);
  const bt = page.locator(`button[aria-label="${nome}"]`).first();
  if (!(await bt.count())) throw new Error("item não achado: " + nome);
  await bt.click(); await espera(4000);
}

try {
  if (cmd === "ig") {
    const [cod, saida] = args;
    const js = fs.readFileSync(path.join(AQUI, "..", "ig_coletar.js"), "utf8").replace("__CODIGO__", cod);
    const sess = async () => (await ctx.cookies("https://www.instagram.com")).some((c) => c.name === "sessionid" && c.value);
    if (!(await sess())) {
      await page.goto("https://www.instagram.com/accounts/login/"); await page.bringToFront();
      console.log("ESPERANDO LOGIN do Instagram na janela do Chrome (até 15 min)");
      for (let i = 0; i < 180 && !(await sess()); i++) await espera(5000);
      if (!(await sess())) throw new Error("sem login do Instagram");
    }
    const p = await ctx.newPage();
    await p.goto("https://www.instagram.com/p/" + cod + "/", { waitUntil: "domcontentloaded" }); await p.waitForTimeout(8000);
    const r = await p.evaluate(eval(js)); fs.writeFileSync(saida, JSON.stringify(r)); await p.close();
    console.log("salvo", saida, JSON.stringify(r).length, "bytes  -> agora: baixar_slides.py", saida);
  } else if (cmd === "estado") {
    await page.goto("https://flow.google.com/", { waitUntil: "domcontentloaded" }); await espera(5000);
    await page.screenshot({ path: args[0] }); console.log(page.url());
    if (/about|accounts\.google/.test(page.url())) console.log("SEM LOGIN: pedir pro dono da skill entrar nesta janela");
  } else if (cmd === "projeto") {
    await page.goto("https://flow.google.com/", { waitUntil: "domcontentloaded" }); await espera(5000);
    await page.getByText("Novo projeto").click(); await espera(6000); console.log(page.url());
  } else if (cmd === "enviar") {
    const [proj, ...arqs] = args;
    await page.goto(proj, { waitUntil: "domcontentloaded" }); await espera(5000);
    let inp = page.locator("input[type=file]");
    if (await inp.count()) await inp.first().setInputFiles(arqs);
    else {
      await page.locator('button[aria-label="Menu para adicionar arquivos"]').click(); await espera(1200);
      const [fc] = await Promise.all([page.waitForEvent("filechooser", { timeout: 10000 }),
        page.getByRole("menuitem").filter({ hasText: "Enviar" }).first().click()]);
      await fc.setFiles(arqs);
    }
    await espera(20000); console.log(arqs.length + " enviados");
  } else if (cmd === "editar") {
    const [proj, pj, ...nomes] = args;
    const P = JSON.parse(fs.readFileSync(pj, "utf8"));
    for (const nome of nomes) {
      try {
        if (!P[nome]) throw new Error("sem prompt no json");
        await abrirItem(proj, nome);
        const url = page.url();
        await page.getByText("Editar", { exact: true }).click(); await espera(1500);
        const trig = page.locator('button[aria-label="Gatilho de configurações"]');
        if (!(await trig.innerText()).includes("2.1")) {
          await trig.click(); await espera(900);
          await page.locator("text=Nano Banana 3").last().click(); await espera(900);
          await page.getByText("Nano Banana 2.1").first().click(); await espera(600);
          await page.keyboard.press("Escape"); await espera(400);
        }
        await page.locator(".ProseMirror").last().click(); await page.keyboard.insertText(P[nome]); await espera(600);
        await page.locator('button[aria-label="Iniciar geração"]').click();
        await espera(80000);
        const falha = await page.getByText("Falha").count();
        console.log(nome, url, falha ? "FALHA (ver o painel: limite de uso? trocar modelo)" : "ok");
      } catch (e) { console.log(nome, "ERRO", e.message.slice(0, 160)); }
    }
  } else if (cmd === "baixar") {
    const [destino, ...pares] = args; fs.mkdirSync(destino, { recursive: true });
    await ctx.addInitScript(() => {
      const o = HTMLAnchorElement.prototype.click;
      HTMLAnchorElement.prototype.click = function () {
        if (this.download && String(this.href).startsWith("blob:")) { window.__flowBlob = { href: this.href, nome: this.download }; return; }
        return o.call(this);
      };
    });
    for (const par of pares) {
      const i = par.lastIndexOf("="); const url = par.slice(0, i), nome = par.slice(i + 1);
      try {
        await page.goto(url, { waitUntil: "domcontentloaded" }); await espera(6000);
        await page.evaluate(() => (window.__flowBlob = null));
        await page.getByRole("button", { name: "Baixar mídia" }).click();
        const op = page.getByRole("menuitem").filter({ hasText: "2K" }); await op.waitFor({ timeout: 8000 }); await op.click();
        await page.waitForFunction(() => window.__flowBlob, null, { timeout: 300000 });
        const { b64, nf } = await page.evaluate(async () => {
          const r = await fetch(window.__flowBlob.href); const by = new Uint8Array(await (await r.blob()).arrayBuffer());
          let s = ""; for (let i = 0; i < by.length; i += 0x8000) s += String.fromCharCode(...by.subarray(i, i + 0x8000));
          return { b64: btoa(s), nf: window.__flowBlob.nome };
        });
        const alvo = path.join(destino, nome + (path.extname(nf) || ".jpg"));
        fs.writeFileSync(alvo, Buffer.from(b64, "base64"));
        console.log("OK", nome, fs.statSync(alvo).size, nf);
      } catch (e) { console.log("FALHA", nome, e.message.slice(0, 140)); await page.keyboard.press("Escape").catch(() => {}); }
    }
  } else {
    console.log("comandos: estado | projeto | enviar | editar | baixar (ver o topo do arquivo)");
  }
} catch (e) { console.log("ERRO", e.message); }
process.exit(0);
