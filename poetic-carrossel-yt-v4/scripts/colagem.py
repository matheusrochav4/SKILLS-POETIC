# -*- coding: utf-8 -*-
"""Remonta uma colagem do slide da V4 (08/12/2026, Ferrari cards 5 e 7).

Problema: a colagem vem com cantos arredondados, fundo branco e painéis que o recorte do card corta.
Solução: achar os painéis (faixas escuras ou claras entre eles), cortar cada um por dentro (tira o canto
arredondado e a borda) e montar de novo, lado a lado, com faixa preta (#000, some no fundo do card) e
cantos retos, na proporção EXATA da caixa do card. Depois passar no Flow (restauro idêntico).

Uso:
  py -3 -I colagem.py <imagem> <saida.jpg> --caixa 920x326 [--paineis x0-x1,x0-x1,...] [--y y0-y1]
                     [--so 1,3] [--inset 30] [--gap 24] [--altura 1000]
  Sem --paineis: detecta pelas colunas com gutter (mudança forte de brilho constante na vertical).
  --so: usa só esses painéis (ex.: o painel principal quando não cabem todos inteiros).
Imprime os painéis achados e a proporção de cada um; se a soma não couber na caixa sem cortar mais de 15%
de um painel, avisa pra usar --so (ficar com o painel principal) ou abrir no Flow."""
import argparse
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("img"); ap.add_argument("saida"); ap.add_argument("--caixa", required=True)
ap.add_argument("--paineis"); ap.add_argument("--y"); ap.add_argument("--so")
ap.add_argument("--inset", type=int, default=30); ap.add_argument("--gap", type=int, default=24)
ap.add_argument("--altura", type=int, default=1000)
a = ap.parse_args()
im = Image.open(a.img).convert("RGB")
cw, ch = [int(v) for v in a.caixa.lower().split("x")]
L = np.asarray(im.convert("L")).astype(float)
H, W = L.shape


def gutters(perfil, limiar):
    gut = perfil < limiar
    trocas = [i for i in range(1, len(gut)) if gut[i] != gut[i - 1]]
    return gut, trocas


if a.paineis:
    xs = [tuple(int(v) for v in p.split("-")) for p in a.paineis.split(",")]
else:
    faixa = L[H // 4: 3 * H // 4]
    col, sd = faixa.mean(0), faixa.std(0)
    # gutter = coluna uniforme (desvio baixo) e bem escura ou bem clara
    gut = (sd < 6) & (col < 15)
    if gut.sum() < W * 0.01:  # sem faixa escura: tenta faixa clara (colagem em fundo branco)
        gut = (sd < 6) & (col > 240)
    # faixa larga demais (cabelo escuro, fundo liso) não é divisão: só vale run estreito (< 4% da largura)
    g2, i = gut.copy(), 0
    while i < W:
        if gut[i]:
            j = i
            while j < W and gut[j]:
                j += 1
            if j - i > W * 0.04 and i > 0 and j < W:
                g2[i:j] = False
            i = j
        else:
            i += 1
    gut = g2
    xs, ini = [], None
    for i in range(W):
        if not gut[i] and ini is None:
            ini = i
        if (gut[i] or i == W - 1) and ini is not None:
            if i - ini > W * 0.12:
                xs.append((ini, i))
            ini = None
y0, y1 = (tuple(int(v) for v in a.y.split("-")) if a.y else (0, H))
if a.so:
    xs = [xs[int(k) - 1] for k in a.so.split(",")]
k = a.inset
ps = [im.crop((x0 + k, y0 + k, x1 - k, y1 - k)) for x0, x1 in xs]
for i, p in enumerate(ps, 1):
    print(f"painel {i}: {p.width}x{p.height} (proporção {p.width / p.height:.2f})")
alt = a.altura
larg = round(alt * cw / ch)
n = len(ps)
pw = (larg - a.gap * (n - 1)) / n
out = Image.new("RGB", (larg, alt), (0, 0, 0))
x = 0
for i, p in enumerate(ps, 1):
    w = round(pw)
    r = w / alt
    if p.width / p.height > r:
        nw = round(p.height * r); cx = (p.width - nw) // 2; q = p.crop((cx, 0, cx + nw, p.height))
        perda = 1 - nw / p.width
    else:
        nh = round(p.width / r); q = p.crop((0, 0, p.width, nh)); perda = 1 - nh / p.height
    if perda > 0.15:
        print(f"  AVISO painel {i}: corta {perda:.0%}; usar --so (painel principal) ou abrir no Flow")
    out.paste(q.resize((w, alt), Image.LANCZOS), (x, 0))
    x += w + a.gap
out.save(a.saida, quality=93)
print(f"salvo {a.saida} {larg}x{alt} (caixa {cw}x{ch}); próximo passo: restauro idêntico no Flow")
