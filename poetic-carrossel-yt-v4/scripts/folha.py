# -*- coding: utf-8 -*-
"""Folha de contato pra olhar várias imagens de uma vez (opções de foto, recortes, slides).
Uso: py -3 -I folha.py <saida.jpg> <img1> <img2> ...   (4 colunas, nome e tamanho embaixo)"""
import sys
from PIL import Image, ImageDraw
sys.stdout.reconfigure(encoding="utf-8")
out, fs = sys.argv[1], sys.argv[2:]
W, Hh, cols = 480, 320, 4
rows = (len(fs) + cols - 1) // cols
S = Image.new("RGB", (cols * W, rows * (Hh + 24)), "white"); d = ImageDraw.Draw(S)
for i, f in enumerate(fs):
    try:
        im = Image.open(f).convert("RGB"); tam = im.size; im.thumbnail((W - 8, Hh - 8))
        x, y = (i % cols) * W, (i // cols) * (Hh + 24)
        S.paste(im, (x + 4, y + 4)); d.text((x + 6, y + Hh + 4), f"{f.replace(chr(92), '/').split('/')[-1]} {tam[0]}x{tam[1]}", fill="black")
    except Exception as e:
        print(f, "ERRO", e)
S.save(out, quality=85); print(out)
