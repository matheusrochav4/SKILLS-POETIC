# -*- coding: utf-8 -*-
"""Passo 1. Cria as pastas de um carrossel novo e imprime o JS de coleta pro Playwright MCP.

Uso: py -3 novo_carrossel.py <link do post> <slug>
  ex.: py -3 novo_carrossel.py https://www.instagram.com/p/DgLmxdaEY9T/ china_nordeste

Cria:
  carrosseis/ref_<codigo>/            (slides, meta.json, video/)
  carrosseis/v4_<slug>_tweet/         (carrossel.json, README.md, fontes/)
Depois: abrir o post no Chrome do MCP (logado), rodar o JS impresso em browser_evaluate com
filename = _playwright_mcp_out/ig_<codigo>.json e chamar baixar_slides.py."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import CARROSSEIS, PLAYWRIGHT_OUT, ASSETS
import shutil
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit(__doc__)
url, slug = sys.argv[1], sys.argv[2]
m = re.search(r"/p/([A-Za-z0-9_-]+)", url)
if not m:
    sys.exit("link sem /p/<codigo>")
cod = m.group(1)
if not re.fullmatch(r"[a-z0-9_]+", slug):
    sys.exit("slug só com minúsculas, números e _")

CTA_PADRAO = {
    "t": "Quer ajuda para fazer o Marketing da sua empresa se destacar?\n\n**Clique no link dos comentários e agende uma demonstração gratuita.**",
    "cta_destaque": "demonstração gratuita.",
    "foto": {"nome": "cta", "src": f"v4_{slug}_tweet/fontes/cta_padrao.jpg", "flow_box": [550, 0, 2203, 1536], "flow_cy": 0.33,
             "origem": "CTA padrão da skill (assets/cta_padrao.jpg, arte do CTA da V4 já limpa)", "motivo": "CTA padrão"}}
ref = CARROSSEIS / f"ref_{cod}"
proj = CARROSSEIS / f"v4_{slug}_tweet"
for p in (ref / "slides", ref / "video", proj / "fontes", proj / "flow_2k"):
    p.mkdir(parents=True, exist_ok=True)

cfg = proj / "carrossel.json"
if not cfg.exists():
    cfg.write_text(json.dumps({
        "slug": slug, "codigo": cod, "post": f"https://www.instagram.com/p/{cod}/",
        "titulo_board": f"{slug} V4 · formato tweet",
        # v2.10: o CTA PADRÃO já entra como último card (texto + foto limpa que vem na skill, assets/cta_padrao.jpg).
        # Os cards do post entram ANTES dele.
        "cards": [CTA_PADRAO]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
# a foto do CTA padrão já está tratada: vai direto como saída "do Flow"
for alvo in (proj / "fontes" / "cta_padrao.jpg", proj / "flow_2k" / "up_cta.jpg"):
    if not alvo.exists():
        shutil.copy2(ASSETS / "cta_padrao.jpg", alvo)
tpl = Path(__file__).resolve().parent.parent / "templates" / "README_modelo.md"
readme = proj / "README.md"
if not readme.exists():
    readme.write_text(tpl.read_text(encoding="utf-8").replace("{CODIGO}", cod).replace("{SLUG}", slug), encoding="utf-8")

js = Path(__file__).resolve().parent / "ig_coletar.js"
print("pastas:", ref, "|", proj)
saida = PLAYWRIGHT_OUT / f"ig_{cod}.json"
PLAYWRIGHT_OUT.mkdir(parents=True, exist_ok=True)
print("\nColeta (um dos dois):")
print(f"  A) Chrome próprio: node \"{Path(__file__).resolve().parent / 'flow_cdp' / 'flow.mjs'}\" ig {cod} \"{saida}\"")
print("     (antes: node flow.mjs chrome; se pedir login do Instagram, a pessoa entra na janela)")
print(f"  B) Chrome do Playwright MCP logado: browser_evaluate com o JS abaixo e filename = {saida}")
print(f"Depois: py -3 -I baixar_slides.py \"{saida}\"\n")
print(js.read_text(encoding="utf-8").replace("__CODIGO__", cod))
