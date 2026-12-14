# -*- coding: utf-8 -*-
"""Caminhos e funções que todos os scripts da skill POETIC usam.
O carrossel inteiro é descrito por UM arquivo: <carrosseis>/v4_<slug>_tweet/carrossel.json
(modelo em templates/carrossel_exemplo.json)."""
import json, os, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# v2.10: NENHUM caminho fixo. As pastas vêm do config do computador (configurar.py); sem config, o padrão
# é Documentos\POETIC Carrossel YT V4 (o configurar.py --instalar cria tudo).
SK = Path(__file__).resolve().parent.parent
ASSETS = SK / "assets"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from configurar import ler as _ler_config, pastas as _pastas
CONFIG = _ler_config() or {}
_P = _pastas(CONFIG)
TRABALHO = _P["trabalho"]
CARROSSEIS = _P["carrosseis"]        # slides (ref_<codigo>), projetos (v4_<slug>_tweet), fontes e READMEs
CASCATA = _P["pen_pasta"]            # pasta do Post YT V4.pen (as imagens do board ficam em images/, relativas ao .pen)
PEN_ARQ = _P["pen_arquivo"]
PEN_URI = PEN_ARQ.resolve().as_uri() if PEN_ARQ.exists() else ""
IMAGENS = CASCATA / "images"
PLAYWRIGHT_OUT = _P["entradas"]      # entradas do Flow/provedor (in<n>_<nome>.jpg) e coletas do Instagram (ig_<codigo>.json)

# grid do card (px no 1080 × 1440)
CARD_W, CARD_H = 1080, 1440
MARGEM = 80             # margem do card nos 4 lados (v2.3, pedido do dono da skill 07/12/2026; antes 64/62/72/62)
FOTO_W = 1080 - 2 * MARGEM   # 920: largura da foto no card 1080×1080
FOTO_EXPORT_W = 2 * FOTO_W  # recorte final no dobro da largura da foto (nitidez no export 2x)
FLOW_W, FLOW_H = 1920, 1080  # canvas de entrada do Flow (16:9)


def carregar(cfg_path):
    cfg_path = Path(cfg_path)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    cfg["_path"] = cfg_path
    cfg["_dir"] = cfg_path.parent
    return cfg


def salvar(cfg):
    limpo = {k: v for k, v in cfg.items() if not k.startswith("_")}
    cfg["_path"].write_text(json.dumps(limpo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def fotos(cfg, cheio=True):
    """[(numero_do_card, card, foto)] dos cards com foto (sem as marcadas sem_foto). cheio=False tira o
    card cheio (CTA da V4 em tela inteira), que não tem altura a medir."""
    return [(i + 1, c, c["foto"]) for i, c in enumerate(cfg["cards"])
            if c.get("foto") and not c["foto"].get("sem_foto") and (cheio or not c["foto"].get("cheio"))]


def pasta_imagens(cfg):
    p = IMAGENS / cfg["slug"]
    p.mkdir(parents=True, exist_ok=True)
    return p


def pasta_flow_in(cfg):
    p = PLAYWRIGHT_OUT / ("flow_" + cfg["slug"])
    p.mkdir(parents=True, exist_ok=True)
    return p


def pasta_flow_out(cfg):
    p = cfg["_dir"] / "flow_2k"
    p.mkdir(parents=True, exist_ok=True)
    return p


def nome_in(n, foto):
    return f"in{n}_{foto['nome']}.jpg"


def nome_final(n, foto):
    return f"f{n}_{foto['nome']}.jpg"


def fonte(foto):
    """Caminho da imagem de origem: relativo à pasta carrosseis/."""
    return CARROSSEIS / foto["src"]


# ---------------------------------------------------------------------------------------------
# Controle de etapas (v2.9, 13/12/2026, L048). Cada script grava no fim, em <projeto>/etapas.json,
# que rodou e quando. O etapas.py lê isso e trava a ordem: o dono da skill pediu "seguir sempre todos os
# passos" depois do Neymar x Santos, em que a máscara rodou antes do Flow e a revisão foi pulada.
def marcar(cfg, etapa, info=""):
    import datetime, time
    p = Path(cfg["_dir"]) / "etapas.json"
    d = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    d[etapa] = {"quando": datetime.datetime.now().isoformat(timespec="seconds"), "t": time.time(), "info": str(info)[:300]}
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def marcas(cfg):
    p = Path(cfg["_dir"]) / "etapas.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def enquadrar(cfg, n, f, h):
    """Base e recorte de uma foto no card (o mesmo cálculo da máscara e da prévia).
    Base: flow_2k/up_<nome>.jpg (área original da foto, ou a imagem inteira com flow_outpaint/flow_box);
    sem saída do Flow, a fonte com o box. cx/cy (ou flow_cx/flow_cy) = CENTRO do recorte, 0 a 1.
    Devolve (base, x0, y0, cw, ch, de_flow)."""
    from PIL import Image
    up = pasta_flow_out(cfg) / f"up_{f['nome']}.jpg"
    if up.exists():
        base = Image.open(up).convert("RGB")
        if f.get("flow_box"):
            rx0, ry0, rx1, ry1 = f["flow_box"]
        elif f.get("flow_area") and not f.get("flow_outpaint"):
            sx, sy = base.width / FLOW_W, base.height / FLOW_H
            x0, y0, x1, y1 = f["flow_area"]
            rx0, ry0, rx1, ry1 = round(x0 * sx), round(y0 * sy), round(x1 * sx), round(y1 * sy)
        else:
            rx0, ry0, rx1, ry1 = 0, 0, base.width, base.height
        cx, cy = f.get("flow_cx", f.get("cx", 0.5)), f.get("flow_cy", f.get("cy", 0.5))
        de_flow = True
    else:
        im = Image.open(fonte(f)).convert("RGB")
        b = f.get("box") or [0, 0, im.width, im.height]
        base = im.crop(tuple(b))
        rx0, ry0, rx1, ry1 = 0, 0, base.width, base.height
        cx, cy = f.get("cx", 0.5), f.get("cy", 0.5)
        de_flow = False
    W, H = rx1 - rx0, ry1 - ry0
    asp = FOTO_W / h
    if W / H > asp:
        ch = H; cw = round(H * asp)
    else:
        cw = W; ch = round(W / asp)
    x0 = rx0 + min(max(0, round(cx * W - cw / 2)), W - cw)
    y0 = ry0 + min(max(0, round(cy * H - ch / 2)), H - ch)
    return base, x0, y0, cw, ch, de_flow
