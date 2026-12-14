# -*- coding: utf-8 -*-
"""Prévia dos recortes finais, ANTES da máscara (v2.9, G54 + L048).

Mostra, card por card, exatamente o que a máscara vai pôr na caixa (mesmo cálculo: comum.enquadrar),
com uma régua vermelha no topo. Abrir a folha (Read) e conferir em TODO card:
  - cabeça inteira de cada pessoa principal, com folga acima (cabelo, boné, lenço dentro da caixa) (G54);
  - nenhum texto, logo, faixa ou emenda dura de slide sobrando (P54);
  - o objeto da frase visível e grande o bastante.
Se algo falhar: mudar flow_cy (CENTRO do recorte, 0 a 1) ou abrir a foto pra cima no Flow
(canvas_abrir.py) e gerar a prévia de novo. Só depois rodar o mascara.py (ele exige esta etapa).

Uso: py -3 -I previa_recortes.py CFG --alturas a1,a2,...   (as mesmas do --medir)
Saída: flow_2k/previa_recortes.jpg"""
import argparse, sys
from PIL import Image, ImageDraw, ImageFont
import os as _os
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from comum import carregar, fotos, pasta_flow_out, FOTO_W, enquadrar, marcar

ap = argparse.ArgumentParser(); ap.add_argument("cfg"); ap.add_argument("--alturas", required=True)
a = ap.parse_args()
cfg = carregar(a.cfg)
fs = [x for x in fotos(cfg) if not x[2].get("cheio")]
hs = [int(x) for x in a.alturas.split(",")]
if len(hs) != len(fs):
    sys.exit(f"{len(hs)} alturas para {len(fs)} cards com foto")
L = 460
tiles, sem_flow = [], []
for (n, c, f), h in zip(fs, hs):
    base, x0, y0, cw, ch, de_flow = enquadrar(cfg, n, f, h)
    if not de_flow:
        sem_flow.append(n)
    t = base.crop((x0, y0, x0 + cw, y0 + ch)).resize((L, round(L * h / FOTO_W)), Image.LANCZOS)
    d = ImageDraw.Draw(t); d.line((0, 0, L, 0), fill=(255, 0, 0), width=2)
    d.rectangle((0, 0, 70, 22), fill=(0, 0, 0)); d.text((5, 4), f"card {n}" + ("" if de_flow else " CRU"), fill=(255, 80, 80))
    tiles.append(t)
col = [0, 0]; pos = []
for t in tiles:
    k = 0 if col[0] <= col[1] else 1; pos.append((k * (L + 20), col[k])); col[k] += t.height + 16
folha = Image.new("RGB", (2 * L + 20, max(col)), (20, 20, 20))
for t, p in zip(tiles, pos):
    folha.paste(t, p)
out = pasta_flow_out(cfg) / "previa_recortes.jpg"
folha.save(out, quality=88)
print("folha:", out)
if sem_flow:
    print("ATENÇÃO: cards sem saída do Flow (foto crua):", sem_flow, "→ a máscara vai parar (P54)")
print("ABRIR A FOLHA e conferir cabeça inteira com folga, nada de texto/logo/emenda, em todos os cards.")
marcar(cfg, "previa", a.alturas)
