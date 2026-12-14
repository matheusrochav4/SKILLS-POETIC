# -*- coding: utf-8 -*-
"""Passo 3 (ajuda). Acha a área da foto em cada slide do post da V4 e desenha numa folha pra conferir.

Uso: py -3 -I detectar_fotos.py <codigo> [<codigo> ...]
Como acha: cor de fundo = cor mais comum do slide; máscara = pixels longe do fundo; fecha (junta letras)
e abre com kernel grande (apaga linhas de texto, que são mais baixas que uma foto); o maior bloco é a foto.
Recua 14 px por causa do canto arredondado. Capa sangrada (foto no slide inteiro) sai como o slide todo:
nesse caso o box se decide no olho (tirar logo e título).
Saída: ref_<codigo>/fotos_detectadas.json ({"01": [x0,y0,x1,y1] | null}) e ref_<codigo>/folha_fotos.jpg
(cada slide com o box em verde). SEMPRE abrir a folha e corrigir no carrossel.json o que estiver errado."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import CARROSSEIS
import cv2, numpy as np
from PIL import Image, ImageDraw

for cod in sys.argv[1:]:
    ref = CARROSSEIS / f"ref_{cod}"
    out, thumbs = {}, []
    for p in sorted((ref / "slides").glob("*.jpg")):
        im = cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_COLOR)
        h, w = im.shape[:2]
        q = (im // 16).reshape(-1, 3)
        vals, cnt = np.unique(q, axis=0, return_counts=True)
        bg = vals[cnt.argmax()].astype(int) * 16 + 8
        d = np.abs(im.astype(int) - bg).sum(axis=2)
        m = (d > 60).astype(np.uint8) * 255
        k = max(9, w // 120)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
        K = max(41, w // 18)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((K, K), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        box = None
        if n > 1:
            i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
            x, y, bw, bh, area = st[i]
            if area > 0.04 * w * h:
                ins = 14 * w / 1080
                box = [int(x + ins), int(y + ins), int(x + bw - ins), int(y + bh - ins)]
                # normaliza pra escala 1080 de largura (slides de vídeo vêm em 720)
                s = 1080 / w
                box = [round(v * s) for v in box]
        out[p.stem] = box
        t = Image.open(p).convert("RGB")
        dr = ImageDraw.Draw(t)
        if box:
            s = w / 1080
            dr.rectangle([v * s for v in box], outline=(0, 255, 0), width=max(4, w // 150))
        dr.text((10, 10), p.stem, fill=(0, 255, 0))
        t.thumbnail((360, 480)); thumbs.append(t)
    json.dump(out, open(ref / "fotos_detectadas.json", "w"), indent=0)
    cols = 5
    S = Image.new("RGB", (cols * 368, ((len(thumbs) + cols - 1) // cols) * 488), "white")
    for i, t in enumerate(thumbs):
        S.paste(t, ((i % cols) * 368, (i // cols) * 488))
    S.save(ref / "folha_fotos.jpg", quality=85)
    print(cod, {k: v for k, v in out.items()})
