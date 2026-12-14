// node kit_v4.mjs <prefixo doc>  -> cadastra o brand book V4 2026 como kit do documento (pra rodar brand_lint)
import { abrir } from "./mcp.mjs"; const m = await abrir(); const d = (await m.call("list_documents")).documents.find(x => x.name.startsWith(process.argv[2]));
const c = (name, hex, ...uses) => ({ name, hex, uses });
const kit = { id: "v4-brand-book-2026", name: "V4 Brand Book 2026", level: "brand",
  palette: { tolerance: 2, colors: [c("v4-vermelho", "#E50914", "acento", "faixa", "fundo"), c("branco", "#FFFFFF", "texto", "fundo"), c("cinza-claro", "#F2F2F2", "fundo", "texto"), c("grafite", "#312D2D", "texto", "fundo"), c("marrom", "#280000", "fundo", "texto"), c("amarelo", "#FFDD00", "acento", "cta"), c("verde-cta", "#0E8420", "cta"), c("preto", "#050505", "texto", "fundo"), c("cinza-escuro", "#1E2124", "texto", "fundo"), c("cinza", "#606060", "texto"), c("fundo-secao", "#FAF9F7", "fundo")] },
  fonts: [{ family: "IBM Plex Sans", role: "text", source: "system" }, { family: "Fjalla One", role: "display", maxLetterSpacing: 0, source: "system" }],
  principles: [
    { id: "vermelho", title: "Vermelho V4 é a cor principal", text: "#E50914 é sempre a primeira opção. No carrossel, o dono da skill pediu 1 ideia vermelha por card (M22)." },
    { id: "contraste", title: "Contraste aprovado", text: "Sobre #280000: texto corrido só branco, #F2F2F2 ou amarelo; vermelho só em texto grande. Sobre vermelho: texto corrido só branco. Vermelho sobre #F2F2F2: só gráfico e texto grande." },
    { id: "tipografia", title: "Tipografia", text: "IBM Plex Sans é a fonte de sistema. Título de impacto: Morganite; Fjalla One quando a Morganite não estiver disponível. Pontual." },
    { id: "tracejado", title: "Traço pontilhado", text: "Dash sempre com o mesmo valor do Gap." },
    { id: "icones", title: "Ícones", text: "Google Material Symbols Rounded." },
    { id: "gradiente", title: "Gradiente", text: "Só em grande superfície. Nunca em card pequeno, botão ou área de texto." }] };
console.log(JSON.stringify(await m.call("set_campaign_kit", { document_id: d.id, kit })).slice(0, 600)); await m.fechar();
