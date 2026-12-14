# -*- coding: utf-8 -*-
"""Passo 6c. Confere o upscale do Flow contra a entrada. Nada passa sem isto (G28).

Uso:
  py -3 -I conferir_upscale.py <carrossel.json> --identificar
      renomeia os arquivos que o flow_baixar_2k.mjs gravou em flow_2k/ (p1.jpg, p2.jpg...) para
      up_<nome>.jpg, achando cada um pela IMAGEM (correlação com as entradas), nunca pela ordem
      da faixa (G07). Mostra a correlação de cada par.
  py -3 -I conferir_upscale.py <carrossel.json> [--so 5,6]
      (--so vale nos dois modos: Flow rodado só em parte das fotos)
      1. alinhamento: busca escala (0,97 a 1,03) e deslocamento (±12 px) que melhor casam saída e
         entrada, fora do cinza. Tem que dar escala 1,0, dx 0, dy 0 e corr >= 0,90 (0,85 a 0,90 =
         olhar com lupa; < 0,85 = o Flow reinterpretou, refazer com o prompt mais fechado).
      2. rostos: se a foto tem "rostos" [[x0,y0,x1,y1,"rótulo"],...] em coordenadas do canvas 1920×1080,
         monta flow_2k/comparacao_rostos.jpg (original | Flow lado a lado). ABRIR e olhar.
      3. folha flow_2k/contato_up.jpg com todas as saídas."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, fotos, pasta_flow_in, pasta_flow_out, nome_in
import numpy as np
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser(); ap.add_argument("cfg"); ap.add_argument("--identificar", action="store_true")
ap.add_argument("--so", help="só estes cards (ex.: 5,6), quando o Flow rodou só em parte das fotos")
a = ap.parse_args()
cfg = carregar(a.cfg)
IN, UP = pasta_flow_in(cfg), pasta_flow_out(cfg)
fs = fotos(cfg)
if a.so:
    _so = {int(x) for x in a.so.split(",")}
    fs = [t for t in fs if t[0] in _so]


def cinza(p, size=(192, 108)):
    return np.asarray(Image.open(p).convert("L").resize(size, Image.LANCZOS), float).ravel()


if a.identificar:
    novos = [p for p in sorted(UP.iterdir()) if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
             and not p.name.startswith(("up_", "contato", "comparacao"))]
    ent = {f["nome"]: cinza(IN / nome_in(n, f)) for n, c, f in fs}
    usados = set()
    for p in novos:
        if Image.open(p).width < 2000:  # entrada 1920 baixada junto (a faixa mistura upload e edição)
            print(f"{p.name}: {Image.open(p).size} parece ENTRADA, não saída do Flow; ignorado"); continue
        v = cinza(p)
        nota = sorted(((np.corrcoef(v, e)[0, 1], k) for k, e in ent.items()), reverse=True)
        corr, nome = nota[0]
        if nome in usados:
            print(f"{p.name}: casou com {nome} de novo (corr {corr:.3f}); conferir no olho"); continue
        usados.add(nome)
        alvo = UP / f"up_{nome}.jpg"
        if p.suffix.lower() in (".jpg", ".jpeg"):
            os.replace(p, alvo)  # mesmo arquivo do Flow, sem recomprimir
        else:
            Image.open(p).convert("RGB").save(alvo, quality=95); p.unlink()
        print(f"{p.name} -> {alvo.name}  corr {corr:.3f}  (2º: {nota[1][1]} {nota[1][0]:.3f})" if len(nota) > 1 else f"{p.name} -> {alvo.name}")
    falta = [f["nome"] for n, c, f in fs if not (UP / f"up_{f['nome']}.jpg").exists()]
    print("faltando:", falta or "nenhuma")
    sys.exit(0)

ok = True
for n, c, f in fs:
    pin, pup = IN / nome_in(n, f), UP / f"up_{f['nome']}.jpg"
    if not pup.exists():
        print(f"card {n}: sem {pup.name}"); ok = False; continue
    A = np.asarray(Image.open(pin).convert("L"), float)
    b = Image.open(pup)
    W, H = b.size
    B = np.asarray(b.convert("L").resize((A.shape[1], A.shape[0]), Image.LANCZOS), float)
    m = np.abs(A - 128) > 6
    h, w = A.shape
    yy, xx = np.mgrid[0:h:4, 0:w:4]
    best = None
    for s in (0.97, 0.985, 1.0, 1.015, 1.03):
        for dx in (-12, -6, 0, 6, 12):
            for dy in (-12, -6, 0, 6, 12):
                xs = ((xx - w / 2) * s + w / 2 + dx).astype(int); ys = ((yy - h / 2) * s + h / 2 + dy).astype(int)
                k = (xs >= 0) & (xs < w) & (ys >= 0) & (ys < h) & m[yy, xx]
                cc = np.corrcoef(A[yy, xx][k], B[ys[k], xs[k]])[0, 1]
                if best is None or cc > best[0]:
                    best = (cc, s, dx, dy)
    cc, s, dx, dy = best
    alinhado = s == 1.0 and dx == 0 and dy == 0
    veredito = "OK" if alinhado and cc >= 0.90 else ("OLHAR" if alinhado and cc >= 0.85 else "REFAZER")
    ok &= veredito != "REFAZER"
    print(f"card {n:2d} {f['nome']:12s} {W}x{H} corr={cc:.3f} escala={s} dx={dx} dy={dy}  {veredito}")

# rostos
T = 360; rows = []
for n, c, f in fs:
    for r in f.get("rostos", []):
        x0, y0, x1, y1, lab = r
        pin, pup = IN / nome_in(n, f), UP / f"up_{f['nome']}.jpg"
        if not pup.exists():
            continue
        A = Image.open(pin).convert("RGB"); B = Image.open(pup).convert("RGB")
        sx, sy = B.width / A.width, B.height / A.height
        ca = A.crop((x0, y0, x1, y1)); cb = B.crop((round(x0 * sx), round(y0 * sy), round(x1 * sx), round(y1 * sy)))
        k = T / max(ca.size); sz = (round(ca.width * k), round(ca.height * k))
        row = Image.new("RGB", (2 * T + 30, T + 24), "white")
        row.paste(ca.resize(sz, Image.LANCZOS), (0, 24)); row.paste(cb.resize(sz, Image.LANCZOS), (T + 30, 24))
        ImageDraw.Draw(row).text((4, 4), f"card {n} {lab}: original | Flow", fill="black"); rows.append(row)
if rows:
    lin = (len(rows) + 1) // 2
    S = Image.new("RGB", (2 * (2 * T + 30) + 20, lin * (T + 24)), "white")
    for k, r in enumerate(rows):
        S.paste(r, ((k % 2) * (2 * T + 50), (k // 2) * (T + 24)))
    S.save(UP / "comparacao_rostos.jpg", quality=88)
    print("rostos:", UP / "comparacao_rostos.jpg", f"({len(rows)} pares): ABRIR e olhar")

# folha
ups = [UP / f"up_{f['nome']}.jpg" for n, c, f in fs if (UP / f"up_{f['nome']}.jpg").exists()]
if ups:
    cols = 3; tw, th = 640, 360
    S = Image.new("RGB", (cols * tw, ((len(ups) + cols - 1) // cols) * (th + 22)), "white"); d = ImageDraw.Draw(S)
    for i, p in enumerate(ups):
        im = Image.open(p).convert("RGB"); im.thumbnail((tw - 8, th - 8))
        x, y = (i % cols) * tw, (i // cols) * (th + 22); S.paste(im, (x + 4, y + 4)); d.text((x + 6, y + th + 4), p.name, fill="black")
    S.save(UP / "contato_up.jpg", quality=85)
    print("folha:", UP / "contato_up.jpg")
from comum import marcar as _m
_m(cfg, "flow_conferido", "OK" if ok else "refazer (ver se é só texto tirado)")
print("\nRESULTADO:", "OK" if ok else "TEM FOTO PRA REFAZER")
sys.exit(0 if ok else 1)
