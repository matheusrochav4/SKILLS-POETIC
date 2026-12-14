# -*- coding: utf-8 -*-
"""Abrir a foto pra cima/lados no Flow ("câmera se afastando"), depois do 1º Flow (v2.9, G54/L044).

Quando: a prévia (previa_recortes.py) mostra cabeça encostando no topo, pessoa fechada no rosto, ou a
caixa é baixa demais pra pessoa caber da cabeça ao peito. Também serve pra unificar emenda dura de fundo
(post panorâmico, foto que atravessa dois slides: dizer no prompt onde está a linha).

1. py -3 -I canvas_abrir.py CFG --cards 2,5 [--lados]
   pega flow_2k/up_<nome>.jpg, reduz a 1548x864 e põe embaixo no centro de um canvas 1920x1080 cinza
   (cinza em cima e nos lados; --lados = centralizado, cinza nos 4 lados). Grava
   _playwright_mcp_out/flow_<slug>/ab<n>_<nome>.jpg e imprime o prompt (completar o que tem na cena).
2. Enviar e editar no Flow (flow_cdp/ ou Chrome do MCP), baixar em 2K como flow_2k/ab_<nome>.jpg.
3. py -3 -I canvas_abrir.py CFG --aplicar 2,5
   guarda a versão anterior em flow_2k/v1_up_<nome>.jpg, troca o up_<nome>.jpg pela aberta e marca
   flow_outpaint=true (a máscara usa a imagem INTEIRA, senão recortaria só a área antiga). Depois:
   previa_recortes.py de novo, ajustar flow_cy (centro do recorte) e só então mascara.py."""
import argparse, shutil, sys
from PIL import Image
import os as _os
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from comum import carregar, salvar, fotos, pasta_flow_in, pasta_flow_out, marcar

ap = argparse.ArgumentParser(); ap.add_argument("cfg")
g = ap.add_mutually_exclusive_group(required=True); g.add_argument("--cards"); g.add_argument("--aplicar")
ap.add_argument("--lados", action="store_true")
a = ap.parse_args()
cfg = carregar(a.cfg)
quais = {int(x) for x in (a.cards or a.aplicar).split(",")}
F = {n: f for n, c, f in fotos(cfg) if n in quais}
if set(F) != quais:
    sys.exit(f"cards sem foto: {sorted(quais - set(F))}")
PROMPT = ("Keep the photo in the center IDENTICAL: [quem está na foto, roupa, expressão, objetos]. Do not change, move or "
          "restyle anything inside it and do not change any face. [Se houver emenda: Remove the hard vertical line in the "
          "background (where two tones meet) and make the background one continuous scene.] The flat gray bands {onde} are "
          "empty canvas: fill them by naturally continuing the same scene outward, as if the camera zoomed out: [o que "
          "continua acima das cabeças e nos lados]. Keep the same people at the same size and position; no new people, "
          "faces, text or logos. Increase resolution and sharpness.")
for n, f in sorted(F.items()):
    up = pasta_flow_out(cfg) / f"up_{f['nome']}.jpg"
    if a.cards:
        if not up.exists():
            sys.exit(f"card {n}: falta {up.name} (fazer o 1º Flow antes)")
        im = Image.open(up).convert("RGB").resize((1548, 864), Image.LANCZOS)
        c = Image.new("RGB", (1920, 1080), (128, 128, 128))
        c.paste(im, (186, 108 if a.lados else 216))
        dst = pasta_flow_in(cfg) / f"ab{n}_{f['nome']}.jpg"; c.save(dst, quality=95)
        print(f"card {n}: {dst}")
    else:
        ab = pasta_flow_out(cfg) / f"ab_{f['nome']}.jpg"
        if not ab.exists():
            sys.exit(f"card {n}: falta {ab.name} (baixar a edição do Flow em 2K com esse nome)")
        v1 = pasta_flow_out(cfg) / f"v1_up_{f['nome']}.jpg"
        if not v1.exists():
            shutil.copy2(up, v1)
        shutil.copy2(ab, up)
        f["flow_outpaint"] = True; f.pop("flow_box", None)
        f["origem"] = f.get("origem", "") + "; aberta no Flow (câmera se afastando) pra ter folga (G54)"
        print(f"card {n}: up_{f['nome']}.jpg = versão aberta (anterior em {v1.name})")
if a.cards:
    print("\nPrompt (um por card, completar):\n" + PROMPT.format(onde="around it on all four sides" if a.lados else "at the top and on the left and right"))
else:
    salvar(cfg); marcar(cfg, "abrir", a.aplicar)
    print("\nAgora: previa_recortes.py, ajustar flow_cy (CENTRO do recorte) e mascara.py.")
