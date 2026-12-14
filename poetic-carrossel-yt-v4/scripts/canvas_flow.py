# -*- coding: utf-8 -*-
"""Passo 6a. Monta a entrada do upscale no Flow: cada foto (já com o box aplicado) encaixada num
canvas 1920 × 1080, com cinza #808080 onde falta quadro. O Flow devolve 16:9 (2752 × 1536) alinhado
com a entrada, então o cinza vira área pra ele completar a cena (outpaint) e o resto fica igual.

Uso: py -3 -I canvas_flow.py <carrossel.json> [--so 1,3]
Por foto (opcional): valign "center" | "top" | "bottom" (onde a foto encosta quando sobra cinza em
cima/embaixo; "bottom" deixa o céu pro Flow completar).
Saída: _playwright_mcp_out/flow_<slug>/in<n>_<nome>.jpg (o upload do Flow só aceita arquivo dentro
do workspace CLAUDE) e a frase do cinza pra colar no prompt (references/03_IMAGENS.md).
Grava no carrossel.json, por foto, "flow_area" (a região da foto no canvas 1920×1080): o recortar.py --de flow
recorta só essa região da saída, com o mesmo enquadramento de antes do Flow (o cinza completado fica fora,
salvo "flow_outpaint": true na foto)."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, salvar, fotos, pasta_flow_in, fonte, nome_in, FLOW_W, FLOW_H
from PIL import Image

ap = argparse.ArgumentParser(); ap.add_argument("cfg"); ap.add_argument("--so"); a = ap.parse_args()
cfg = carregar(a.cfg)
so = {int(x) for x in a.so.split(",")} if a.so else None
out = pasta_flow_in(cfg)
for n, c, f in fotos(cfg):
    if so and n not in so:
        continue
    im = Image.open(fonte(f)).convert("RGB")
    if f.get("box"):
        im = im.crop(tuple(f["box"]))
    w, h = im.size
    s = min(FLOW_W / w, FLOW_H / h)
    im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    cv = Image.new("RGB", (FLOW_W, FLOW_H), (128, 128, 128))
    x = (FLOW_W - im.width) // 2
    y = {"center": (FLOW_H - im.height) // 2, "bottom": FLOW_H - im.height, "top": 0}[f.get("valign", "center")]
    cv.paste(im, (x, y))
    cv.save(out / nome_in(n, f), quality=95)
    # onde a foto ficou no canvas: o recortar.py --de flow volta pra esta região (mesmo enquadramento aprovado)
    f["flow_area"] = [x, y, x + im.width, y + im.height]
    lados = im.width < FLOW_W - 4
    topo = y > 4
    base = y + im.height < FLOW_H - 4
    partes = []
    if lados:
        partes.append("the thin flat gray strips on the left and right edges")
    if topo and base:
        partes.append("the flat gray bands at the top and bottom")
    elif topo:
        partes.append("the flat gray band at the top")
    elif base:
        partes.append("the flat gray band at the bottom")
    verbo = "are" if (lados or (topo and base) or len(partes) > 1) else "is"
    frase = (" and ".join(partes)[0].upper() + " and ".join(partes)[1:] + f" {verbo} empty canvas") if partes else "sem cinza"
    print(f"card {n:2d} {nome_in(n, f):22s} foto {im.width}x{im.height} em ({x},{y}) escala {s:.2f} | {frase}")
salvar(cfg)
print("\npasta:", out)

# v2.9 (L048): registra a etapa pro etapas.py
from comum import marcar as _m; _m(cfg, "canvas_flow")
