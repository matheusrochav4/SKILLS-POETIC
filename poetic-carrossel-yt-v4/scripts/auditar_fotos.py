# -*- coding: utf-8 -*-
"""Etapa obrigatória do 06_PROCESSO_POR_CARD.md: o texto de cada card ao lado da foto que vai nele.

Uso: py -3 -I auditar_fotos.py CFG [--pasta mascara] [--saida auditoria_fotos.jpg]
Lê o carrossel.json; a foto de cada card é a final já recortada em cascata/images/<slug>/
(f<n>_<nome>.jpg, ou m<n>_<nome>.jpg da --pasta da máscara, ou a fonte se ainda não recortou).
Gera:
  - <pasta do carrossel>/auditoria_fotos.jpg: uma linha por card, texto à esquerda e foto à direita,
    com a origem e a ampliação no card embaixo; abrir e conferir se a foto mostra o que o texto diz;
  - imprime o esqueleto da tabela "Auditoria das fotos" pro README (preencher "o texto mostra",
    "a foto mostra" e "decisão" olhando a folha)."""
import argparse, os, sys, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, fotos, pasta_imagens, pasta_flow_out, fonte, nome_final
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser(); ap.add_argument("cfg"); ap.add_argument("--pasta", default="mascara"); ap.add_argument("--saida")
a = ap.parse_args()
cfg = carregar(a.cfg)
try:
    fnt = ImageFont.truetype("arial.ttf", 22); fntb = ImageFont.truetype("arialbd.ttf", 24)
except OSError:
    fnt = fntb = ImageFont.load_default()
LW, PW, PH, PAD = 760, 900, 420, 20
linhas = []
tabela = ["| card | o texto mostra | a foto mostra | decisão | origem |", "|---|---|---|---|---|"]
for n, c, f in fotos(cfg):
    img = pasta_imagens(cfg)
    cand = [img / a.pasta / f"m{n}_{f['nome']}.jpg", img / nome_final(n, f), pasta_flow_out(cfg) / f"up_{f['nome']}.jpg"]
    p = next((x for x in cand if x.exists()), None)
    try:
        im = Image.open(p if p else fonte(f)).convert("RGB")
    except Exception:
        im = Image.new("RGB", (PW, PH), (60, 60, 60))
    t = (c.get("h") or "") + ("\n\n" if c.get("h") else "") + c.get("t", "").replace("**", "")
    linhas.append((n, t, im, f.get("origem", "")[:140]))
    resumo = " ".join(t.split())[:70]
    tabela.append(f"| {n} | {resumo}... | (olhar a folha) | (post / oficial / matéria / Commons / upscale / gerada) | {f.get('origem','')[:60]} |")
S = Image.new("RGB", (LW + PW + 3 * PAD, len(linhas) * (PH + 70) + PAD), "white")
d = ImageDraw.Draw(S)
y = PAD
for n, t, im, orig in linhas:
    d.text((PAD, y), f"Card {n}", fill=(200, 0, 0), font=fntb)
    yy = y + 34
    for par in t.split("\n"):
        for l in (textwrap.wrap(par, 62) or [""]):
            if yy > y + PH + 30: break
            d.text((PAD, yy), l, fill=(0, 0, 0), font=fnt); yy += 26
    t2 = im.copy(); t2.thumbnail((PW, PH)); S.paste(t2, (LW + 2 * PAD, y))
    d.text((LW + 2 * PAD, y + PH + 6), ("origem: " + orig)[:110], fill=(90, 90, 90), font=fnt)
    d.line([(PAD, y + PH + 60), (S.width - PAD, y + PH + 60)], fill=(200, 200, 200), width=2)
    y += PH + 70
out = a.saida or (cfg["_dir"] / "auditoria_fotos.jpg")
S.save(out, quality=85)
print("folha:", out)
print("\n## Auditoria das fotos\n" + "\n".join(tabela))

# v2.9 (L048): registra a etapa pro etapas.py
from comum import marcar as _m; _m(cfg, "auditoria", str(out))
