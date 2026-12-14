# -*- coding: utf-8 -*-
"""Resolução EFETIVA de uma imagem (08/12/2026, CazéTV card 3).

Uma og:image de 1280 px pode ser uma foto de 500 px ampliada e recomprimida: a largura engana.
Teste: reduzir a imagem a uma fração s e ampliar de volta; se quase nada se perde (PSNR alto), a imagem
não tinha detalhe acima daquela escala. Resolução efetiva = largura × menor s que ainda preserva a imagem.

Uso: py -3 -I nitidez.py <imagem> [<imagem> ...]
     py -3 -I nitidez.py --cfg CFG [--pasta mascara] [--alturas ...]
       (mede a foto de cada card e diz a ampliação EFETIVA no card: largura do recorte em pixels de verdade
        × escala efetiva; acima de 1,0 = mole, passar no Flow)
Limite usado: PSNR ≥ 40 dB entre a imagem e a versão reduzida e ampliada."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image

ESCALAS = [0.85, 0.7, 0.6, 0.5, 0.4, 0.3]


def psnr(a, b):
    m = np.mean((a.astype(np.float32) - b.astype(np.float32)) ** 2)
    return 99.0 if m == 0 else 10 * np.log10(255 ** 2 / m)


def escala_efetiva(im, limite=40.0):
    g = im.convert("L")
    if g.width > 2000:  # acelera: mede numa versão de 2000 px (a proporção vale igual)
        k = 2000 / g.width; g = g.resize((2000, round(g.height * k)), Image.LANCZOS)
    a = np.asarray(g)
    ok = 1.0
    for s in ESCALAS:
        w, h = max(8, round(g.width * s)), max(8, round(g.height * s))
        b = np.asarray(g.resize((w, h), Image.LANCZOS).resize(g.size, Image.BICUBIC))
        if psnr(a, b) >= limite:
            ok = s
        else:
            break
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("imgs", nargs="*"); ap.add_argument("--cfg")
    a = ap.parse_args()
    if a.cfg:
        from comum import carregar, fotos, pasta_flow_out, fonte, FOTO_W
        cfg = carregar(a.cfg)
        for n, c, f in fotos(cfg):
            up = pasta_flow_out(cfg) / f"up_{f['nome']}.jpg"
            p = up if up.exists() else fonte(f)
            im = Image.open(p).convert("RGB")
            if f.get("box") and not up.exists():
                im = im.crop(tuple(f["box"]))
            s = escala_efetiva(im)
            ef = im.width * s
            h = f.get("altura") or 400
            # recorte que vai pro card: largura limitada pela proporção 920×h
            cw = min(im.width, im.height * FOTO_W / h)
            amp = FOTO_W / (cw * s)
            # v2.7 (08/12, Ferrari cards 2, 3, 5, 8): resolução passou e a foto estava ruim (frame de vídeo,
            # compressão). Borrão não se mede bem por número (depende do conteúdo), então a regra é pela
            # origem: foto que não passou pelo Flow vai pro Flow, salvo foto grande de verdade (efetiva ≥ 2000).
            motivo = ""
            if amp > 1.0:
                motivo = "MOLE"
            elif not up.exists() and ef < 2000 and not f.get("cheio"):
                motivo = "FLOW PADRÃO (foto de matéria/vídeo/slide sem restauro)"
            print(f"card {n:2d} {p.name:32s} {im.width}x{im.height}  efetiva ~{ef:.0f} px (x{s})  ampliação efetiva no card {amp:.2f}" + (f"  << {motivo}: Flow" if motivo else ""))
        from comum import marcar as _m; _m(cfg, "nitidez")
    for p in a.imgs:
        im = Image.open(p).convert("RGB"); s = escala_efetiva(im)
        print(f"{os.path.basename(p):40s} {im.width}x{im.height}  efetiva ~{im.width*s:.0f} px (x{s})")
