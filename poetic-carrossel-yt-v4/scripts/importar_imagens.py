# -*- coding: utf-8 -*-
"""Importa imagens tratadas em QUALQUER ferramenta (v2.9.1, pedido do dono da skill: "deixar a skill aberta
para fazer esse processo de imagens em outro lugar, via MCP ou API"). Ver references/11_PROVEDORES_IMAGEM.md.

O contrato é o mesmo pra todo provedor:
  ENTRADA  _playwright_mcp_out/flow_<slug>/in<n>_<nome>.jpg (canvas 1920x1080 do canvas_flow.py, cinza onde
           falta quadro) + o prompt de cada uma em <projeto>/flow_prompts.json
  SAÍDA    <projeto>/flow_2k/up_<nome>.jpg (ou ab_<nome>.jpg na 2ª passada de abrir), de preferência 16:9 e
           com 2000 px de largura ou mais, mesma cena e mesmos rostos.

Este script pega o que a ferramenta devolveu (pasta ou arquivos, qualquer nome), descobre de qual foto é
(pelo nome: in<n>_<nome>, ab<n>_<nome>, up_<nome> ou só <nome>; se não der, pela imagem), e grava no lugar
certo SEM esticar:
  - 16:9: redimensiona pra 2752x1536 (só reduz ou mantém; se a saída for menor que 2000 px, avisa: mole);
  - outra proporção: grava como veio e marca flow_outpaint (a máscara usa a imagem inteira, sem supor
    alinhamento com o canvas);
  - confere o alinhamento com a entrada (correlação em miniatura); abaixo de 0,80 também marca
    flow_outpaint e avisa pra enquadrar pela prévia.
Grava "provedor" em cada foto e a marca "flow_importado" pro etapas.py.

Uso:
  py -3 -I importar_imagens.py CFG <pasta ou arquivos...> --provedor higgsfield|gemini|firefly|magnific|manual|flow [--abertas]
Depois: conferir_upscale.py CFG (escala/dx/dy só fazem sentido se alinhada), previa_recortes.py, mascara.py.
--abertas: grava como ab_<nome>.jpg (2ª passada de abrir); depois canvas_abrir.py CFG --aplicar <cards>."""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, salvar, fotos, pasta_flow_in, pasta_flow_out, nome_in, marcar
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser(); ap.add_argument("cfg"); ap.add_argument("origem", nargs="+")
ap.add_argument("--provedor", required=True); ap.add_argument("--abertas", action="store_true")
a = ap.parse_args()
cfg = carregar(a.cfg)
fs = {f["nome"]: (n, f) for n, c, f in fotos(cfg)}
EXT = (".jpg", ".jpeg", ".png", ".webp")
arqs = []
for o in a.origem:
    if os.path.isdir(o):
        arqs += [os.path.join(o, x) for x in sorted(os.listdir(o)) if x.lower().endswith(EXT)]
    elif o.lower().endswith(EXT):
        arqs.append(o)
if not arqs:
    sys.exit("nenhuma imagem encontrada")


def mini(im):
    return np.asarray(im.convert("L").resize((192, 108), Image.LANCZOS), float).ravel()


ent = {}
for nome, (n, f) in fs.items():
    p = pasta_flow_in(cfg) / (f"ab{n}_{nome}.jpg" if a.abertas else nome_in(n, f))
    if p.exists():
        ent[nome] = mini(Image.open(p))


def pelo_nome(arq):
    b = os.path.basename(arq).lower()
    for nome in sorted(fs, key=len, reverse=True):
        if re.search(rf"(^|[^a-z0-9])(in\d+_|ab\d+_|up_|ab_)?{re.escape(nome.lower())}([^a-z0-9]|$)", b):
            return nome
    return None


usados, mudou = set(), False
for arq in arqs:
    im = Image.open(arq).convert("RGB")
    nome = pelo_nome(arq)
    como = "nome"
    if not nome:
        if not ent:
            print(f"{arq}: sem nome reconhecível e sem entradas pra comparar; renomear pra in<n>_<nome>"); continue
        v = mini(im.resize((1920, 1080)) if abs(im.width / im.height - 16 / 9) < 0.02 else im)
        nome = max(ent, key=lambda k: np.corrcoef(v, ent[k])[0, 1]); como = "imagem"
    if nome in usados:
        print(f"{arq}: {nome} já importada nesta rodada; pulei"); continue
    usados.add(nome)
    n, f = fs[nome]
    r = im.width / im.height
    aviso = []
    if abs(r - 16 / 9) < 0.02:
        if im.width > 2752:
            im = im.resize((2752, 1536), Image.LANCZOS)
        elif im.width < 2000:
            aviso.append(f"MOLE: {im.width} px de largura (pedir saída maior ou upscale no provedor)")
        corr = np.corrcoef(mini(im), ent[nome])[0, 1] if nome in ent else None
        if corr is not None and corr < 0.80:
            f["flow_outpaint"] = True; f.pop("flow_box", None)
            aviso.append(f"não alinhada com a entrada (corr {corr:.2f}): flow_outpaint, enquadrar pela prévia")
    else:
        f["flow_outpaint"] = True; f.pop("flow_box", None)
        aviso.append(f"proporção {im.width}x{im.height} (não 16:9): gravada sem esticar, flow_outpaint")
        corr = None
    alvo = pasta_flow_out(cfg) / (f"ab_{nome}.jpg" if a.abertas else f"up_{nome}.jpg")
    if alvo.exists():
        os.replace(alvo, alvo.with_name("v_ant_" + alvo.name))
    im.save(alvo, quality=95)
    f["provedor"] = a.provedor; mudou = True
    print(f"card {n:2d} {os.path.basename(arq)} -> {alvo.name} ({como}{'' if corr is None else f', corr {corr:.2f}'})" +
          ("  · " + " · ".join(aviso) if aviso else ""))
falta = [nome for nome in fs if not (pasta_flow_out(cfg) / f"up_{nome}.jpg").exists()]
print("sem up_<nome>.jpg ainda:", falta or "nenhuma")
if mudou:
    salvar(cfg); marcar(cfg, "flow_importado", a.provedor)
print("Agora: conferir_upscale.py (se alinhadas), olhar contato e rostos, previa_recortes.py, mascara.py.")
