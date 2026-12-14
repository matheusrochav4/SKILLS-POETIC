# -*- coding: utf-8 -*-
"""Passos 5 e 7. Recorta a foto de cada card na proporção EXATA do card (956 × altura da foto).
O cover do pen.dev corta o centro: por isso o enquadramento é decidido aqui (cx, cy), não lá.

Uso:
  py -3 -I recortar.py <carrossel.json> [--alturas 739,404,...] [--de flow] [--so 3,5]
    --alturas  grava no carrossel.json as alturas que o build imprimiu (na ordem dos cards com foto)
    --de flow  usa flow_2k/up_<nome>.jpg (saída do Flow) em vez da fonte + box
    --de auto  por foto: a saída do Flow quando up_<nome>.jpg existe, senão a fonte (refazer recorte de board misto)
    --saida    pasta de saída (padrão cascata/images/<slug>/); prefixo do arquivo: f<n>_<nome>.jpg

Por foto no carrossel.json: src (relativo a carrosseis/), box [x0,y0,x1,y1] opcional (tira logo, texto
e faixa do card da V4), cx/cy (0 a 1: onde o recorte fica dentro da área útil).
Saída 1912 px de largura (FATOR = ampliação até 1912). O que vale pra nitidez é a ampliação no card 1x
(956 / largura do recorte): acima de 1,0 recomenda Flow, acima de 1,3 o Flow é obrigatório (G28)."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, salvar, fotos, pasta_imagens, pasta_flow_out, fonte, nome_final, FOTO_W, FOTO_EXPORT_W, FLOW_W, FLOW_H
from pathlib import Path
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("cfg"); ap.add_argument("--alturas"); ap.add_argument("--de", default="fonte", choices=["fonte", "flow", "auto"])
ap.add_argument("--so"); ap.add_argument("--saida")
a = ap.parse_args()
cfg = carregar(a.cfg)
fs = fotos(cfg)
if a.alturas:
    fs_alt = fotos(cfg, cheio=False)
    hs = [int(x) for x in a.alturas.split(",")]
    if len(hs) != len(fs_alt):
        sys.exit(f"{len(hs)} alturas para {len(fs_alt)} cards com foto")
    for (_, _, f), h in zip(fs_alt, hs):
        f["altura"] = h
    salvar(cfg)
    print("alturas gravadas no carrossel.json")
so = {int(x) for x in a.so.split(",")} if a.so else None
out = Path(a.saida) if a.saida else pasta_imagens(cfg)
out.mkdir(parents=True, exist_ok=True)
moles = []
for n, c, f in fs:
    if so and n not in so:
        continue
    if f.get("cheio"):
        f["altura"] = FOTO_W  # card cheio: quadrado
    if not f.get("altura"):
        sys.exit(f"card {n}: sem altura (rodar o build e passar --alturas)")
    de = a.de
    if de == "auto":
        de = "flow" if (pasta_flow_out(cfg) / f"up_{f['nome']}.jpg").exists() else "fonte"
    if de == "flow":
        im = Image.open(pasta_flow_out(cfg) / f"up_{f['nome']}.jpg").convert("RGB")
        if f.get("flow_box"):  # parte da saída do Flow a usar (ex.: só o miolo, sem a emenda do outpaint)
            im = im.crop(tuple(f["flow_box"]))
        elif f.get("flow_area") and not f.get("flow_outpaint"):
            # só a região que era foto no canvas: mesmo enquadramento de antes do Flow, sem o que ele completou
            sx, sy = im.width / FLOW_W, im.height / FLOW_H
            x0, y0, x1, y1 = f["flow_area"]
            im = im.crop((round(x0 * sx), round(y0 * sy), round(x1 * sx), round(y1 * sy)))
        cx, cy = f.get("flow_cx", f.get("cx", 0.5)), f.get("flow_cy", f.get("cy", 0.5))
    else:
        im = Image.open(fonte(f)).convert("RGB")
        if f.get("box"):
            im = im.crop(tuple(f["box"]))
        cx, cy = f.get("cx", 0.5), f.get("cy", 0.5)
    if f.get("cheio") and de == "fonte":
        # sem Flow ainda: arte inteira contida no quadrado, laterais com a própria borda borrada (provisório)
        from PIL import ImageFilter
        Q = 2160; base = im.resize((Q, Q)).filter(ImageFilter.GaussianBlur(40))
        k = Q / im.height; fg = im.resize((round(im.width * k), Q), Image.LANCZOS)
        base.paste(fg, ((Q - fg.width) // 2, 0)); base.save(out / nome_final(n, f), quality=92)
        print(f"card {n:2d} {nome_final(n, f):24s} CTA cheio provisório (laterais borradas): passar no Flow"); continue
    W, H = im.size
    asp = FOTO_W / f["altura"]
    if f.get("contain") and de != "flow":
        # foto vertical (janela de celular/vídeo): inteira e centralizada, sem ampliar; fundo = a própria foto
        # em cover, borrada e escurecida (P32). Nada inventado, nada cortado.
        from PIL import ImageFilter, ImageEnhance
        OW, OH = FOTO_EXPORT_W, round(FOTO_EXPORT_W / asp)
        k = max(OW / W, OH / H); bg = im.resize((round(W * k), round(H * k)), Image.LANCZOS)
        bg = bg.crop(((bg.width - OW) // 2, (bg.height - OH) // 2, (bg.width - OW) // 2 + OW, (bg.height - OH) // 2 + OH))
        bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(OW // 40))).enhance(0.55)
        kf = min(OH * 0.92 / H, OW * 0.9 / W); fg = im.resize((round(W * kf), round(H * kf)), Image.LANCZOS)
        bg.paste(fg, ((OW - fg.width) // 2, (OH - fg.height) // 2)); bg.save(out / nome_final(n, f), quality=92)
        tela = kf * FOTO_W / FOTO_EXPORT_W
        aviso = "  << MOLE: Flow" if tela > 1.3 else ""
        if tela > 1.3: moles.append(n)
        print(f"card {n:2d} {nome_final(n, f):24s} contida {W}x{H} -> {fg.width}x{fg.height} em {OW}x{OH}  ampliação no card {tela:.2f}{aviso}")
        continue
    if W / H > asp:
        ch = H; cw = round(H * asp)
    else:
        cw = W; ch = round(W / asp)
    x0 = min(max(0, round(cx * W - cw / 2)), W - cw)
    y0 = min(max(0, round(cy * H - ch / 2)), H - ch)
    OW = 2160 if f.get("cheio") else FOTO_EXPORT_W
    rec = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((OW, round(OW / asp)), Image.LANCZOS)
    nome = nome_final(n, f)
    rec.save(out / nome, quality=92)
    fator = FOTO_EXPORT_W / cw  # quanto a foto foi ampliada pra FOTO_EXPORT_W (export 2x)
    tela = FOTO_W / cw          # quanto foi ampliada no card 1x
    aviso = ""
    if tela > 1.3:
        aviso = "  << MOLE: ampliada %.2fx no card, Flow obrigatório (G28)" % tela
        moles.append(n)
    elif tela > 1.0 and de == "fonte":
        aviso = "  < ampliada %.2fx no card: Flow recomendado" % tela
    print(f"card {n:2d} {nome:24s} recorte {cw}x{ch} de {W}x{H} -> {rec.size[0]}x{rec.size[1]}  fator {fator:.2f}{aviso}")
print("\nmoles:", moles or "nenhuma")

# v2.9 (L048): registra a etapa pro etapas.py
from comum import marcar as _m; _m(cfg, "recorte_" + a.de, a.alturas or "")
