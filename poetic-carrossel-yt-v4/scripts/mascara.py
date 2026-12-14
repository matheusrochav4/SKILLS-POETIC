# -*- coding: utf-8 -*-
"""Foto em máscara: o dono da skill reenquadra no pen.dev quando quiser (08/12/2026).

Em vez de a "Foto" ser um preenchimento já recortado (não dá pra mexer), a "Foto" vira uma moldura com
clip (cantos 20) e dentro dela vai um frame "Imagem" com a imagem INTEIRA, solto (layout none). No
pen.dev: clicar na Imagem (duplo clique entra na moldura), arrastar e redimensionar com Shift pra manter
a proporção. O ponto de partida é o mesmo enquadramento do recortar.py.

Uso:
  py -3 -I mascara.py CFG --linha <id da linha "Cards"> --alturas 731,524,... [--pasta v1] [--so 1,3] [--js saida.js]
    --alturas  altura atual de cada Foto no board (na ordem dos cards com foto; medir com gerar_build --medir)
    --pasta    subpasta de cascata/images/<slug>/ pras imagens inteiras (padrão "mascara")
Imagem inteira: a saída do Flow (flow_2k/up_<nome>.jpg) quando existe; senão a fonte com o "box"
(o box tira logo, texto e faixa do slide da V4). Gravada com até 2752 px de largura.
Imprime o JS (ou grava em --js) pra rodar no mcp__pencil__execute."""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, fotos, pasta_imagens, pasta_flow_out, fonte, FOTO_W, FLOW_W, FLOW_H, enquadrar, marcar, marcas
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("cfg"); ap.add_argument("--linha", required=True); ap.add_argument("--alturas", required=True)
ap.add_argument("--pasta", default="mascara"); ap.add_argument("--so"); ap.add_argument("--js")
ap.add_argument("--sem-flow", action="store_true", help="aceita foto sem up_<nome>.jpg (só com ok do dono da skill; P54)")
a = ap.parse_args()
cfg = carregar(a.cfg)
fs = [x for x in fotos(cfg) if not x[2].get("cheio")]
hs = [int(x) for x in a.alturas.split(",")]
if len(hs) != len(fs):
    sys.exit(f"{len(hs)} alturas para {len(fs)} cards com foto")
so = {int(x) for x in a.so.split(",")} if a.so else None
out = pasta_imagens(cfg) / a.pasta
out.mkdir(parents=True, exist_ok=True)
# P54 (13/12/2026): nenhuma foto crua do post vai pro board, nem como provisória.
faltam = [f"card {n} ({f['nome']})" for (n, c, f) in fs if (not so or n in so)
          and not (pasta_flow_out(cfg) / f"up_{f['nome']}.jpg").exists() and not f.get("sem_flow")]
if faltam and not a.sem_flow:
    sys.exit("PARADO (P54): sem saída do Flow (flow_2k/up_<nome>.jpg) em " + ", ".join(faltam) +
             ". Recriar no Flow (tirar texto/logo/faixa, estender) antes da máscara.")
# v2.9: a prévia dos recortes (previa_recortes.py) tem que ter sido gerada e OLHADA depois da última
# mudança no carrossel.json e nas fotos do Flow (G54: cabeça inteira com folga; L048: nada de pular etapa).
mk = marcas(cfg).get("previa")
ult = max([cfg["_path"].stat().st_mtime] + [p.stat().st_mtime for p in pasta_flow_out(cfg).glob("up_*.jpg")])
if not a.sem_flow and (not mk or mk["t"] < ult - 1):
    sys.exit("PARADO (G54/L048): rodar previa_recortes.py e abrir a folha (cabeça inteira com folga em todo card) antes da máscara.")
import time as _t
VER = int(_t.time())
M = {}
for (n, c, f), h in zip(fs, hs):
    if so and n not in so:
        continue
    base, x0, y0, cw, ch, _ = enquadrar(cfg, n, f, h)
    s = FOTO_W / cw
    k = min(1.0, 2752 / base.width)
    arq = f"m{n}_{f['nome']}.jpg"
    (base.resize((round(base.width * k), round(base.height * k)), Image.LANCZOS) if k < 1 else base).save(out / arq, quality=90)
    M[f"Card {n}"] = {"url": f"./images/{cfg['slug']}/{a.pasta}/{arq}?v={VER}", "x": round(-x0 * s, 1), "y": round(-y0 * s, 1),
                      "w": round(base.width * s, 1), "h": round(base.height * s, 1)}
    print(f"card {n:2d} {arq:28s} imagem {base.width}x{base.height} -> {M[f'Card {n}']['w']}x{M[f'Card {n}']['h']} em ({M[f'Card {n}']['x']},{M[f'Card {n}']['y']}) na caixa 920x{h}", file=sys.stderr)
js = f"""const M={json.dumps(M, ensure_ascii=False)};const feitos=[];
Get("{a.linha}",(n,c)=>{{if(n.name==="Foto"&&c.depth===2&&M[c.parentCtx.node.name]){{const m=M[c.parentCtx.node.name];
 Get(n.id,{{depth:1}}).children&&Get(n.id,{{depth:1}}).children.forEach(k=>Delete(k.id));
 Update(n.id,{{layout:"none",clip:true,fill:"#1A1A1A",cornerRadius:20}});
 Insert(n.id,{{type:"frame",name:"Imagem",x:m.x,y:m.y,width:m.w,height:m.h,fill:{{type:"image",url:m.url,mode:"cover"}}}});
 feitos.push(c.parentCtx.node.name);}}}});
Print("mascara em",feitos.join(", "));"""
marcar(cfg, "mascara", a.linha)
if a.js:
    open(a.js, "w", encoding="utf-8").write(js); print("js gravado em", a.js, file=sys.stderr)
else:
    print(js)
