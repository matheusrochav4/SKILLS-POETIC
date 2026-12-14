# -*- coding: utf-8 -*-
"""POETIC destinos · roda o JS de montagem de uma skill POETIC no destino escolhido pela pessoa: pen.dev, Figma
ou Artlab. É o MESMO arquivo nas três skills (cópia de _SKILL YT/_POETIC_DESTINOS); lê o config da skill pelo
configurar.py dela (chaves destino, artlab_doc, figma_plugin). Ver destinos/DESTINOS.md.

Uso:
  py -3 -I destinos/destino.py rodar <arquivo.js> [--estado <nome>] [--asset nome=arquivo ...] [--destino pen|figma|artlab] [--mcp]
      pen    → diz o eval(ReadAsset(...)) pro execute do pen.dev (o .js tem que estar na pasta do .pen ou abaixo)
      figma  → grava o plugin local (figma_plugin/code.js) e diz como rodar no Figma desktop; --mcp grava também o
               código do use_figma (só pra assento pago do Figma: no Starter o MCP tem poucas chamadas por mês)
      artlab → renderiza no documento do Artlab (artlab_doc) e guarda o estado em <pasta do .pen>/_artlab/<nome>.json
               (--estado: o mesmo nome em todos os passos do mesmo board; padrão = nome do .js até o 1º ".")
  py -3 -I destinos/destino.py exportar --ids a,b,c --pasta <dir> [--estado <nome>] [--escala 1] [--destino ...]
      artlab → grava <dir>/<id>.png de cada nó (ids do estado: s5, s20...)
      figma  → plugin que renomeia cada nó pro id (":" vira "-") e seleciona; a pessoa exporta a seleção em PNG 1x
               (painel Export, à direita) pra <dir>
      pen    → diz o Export(...) pro execute do pen.dev
      --pdf-de-pngs (figma/artlab, depois dos PNGs na pasta): junta os PNGs num export.pdf (1 página por card)
  py -3 -I destinos/destino.py verificar     o que o destino configurado precisa neste computador"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
AQUI = Path(__file__).resolve().parent
SK = AQUI.parent
sys.path.insert(0, str(SK / "scripts"))
import configurar as CF  # noqa: E402  (o configurar.py da skill)

DESTINOS = ("pen", "figma", "artlab")


def cfg():
    c = CF.ler() or {}
    P = CF.pastas(c)
    pen = Path(P.get("pen_arquivo") or P.get("pen_pasta") / "Post YT V4.pen")
    trab = Path(P.get("trabalho") or pen.parent.parent)
    return c, {"destino": c.get("destino", "pen"), "pen_arquivo": pen, "pen_pasta": pen.parent,
               "artlab_doc": c.get("artlab_doc", ""), "plugin": Path(c.get("figma_plugin") or (trab / "figma_plugin"))}


def node(*a):
    exe = shutil.which("node")
    if not exe:
        sys.exit("Falta o Node.js (nodejs.org): o destino figma/artlab roda pelo destinos/montar.mjs")
    r = subprocess.run([exe, str(AQUI / "montar.mjs"), *map(str, a)], text=True, encoding="utf-8", capture_output=True)
    print(r.stdout.rstrip());
    if r.returncode:
        print(r.stderr.rstrip()[-1500:]); sys.exit(r.returncode)
    return r.stdout


def destino_atual():
    return cfg()[1]["destino"]


def rodar_arquivo(js, estado=None, assets=(), destino=None, mcp=False, marca=False):
    """Pra usar de dentro dos scripts da skill. Devolve a saída do montar (com a linha IDS no Artlab)."""
    class A: pass
    a = A(); a.js, a.estado, a.asset, a.destino, a.mcp, a.marca = str(js), estado, list(assets), destino, mcp, marca
    return rodar(a)


def exportar_ids(ids, pasta, estado=None, escala="1", destino=None, pdf_de_pngs=False):
    class A: pass
    a = A(); a.ids, a.pasta, a.estado, a.escala, a.destino, a.pdf_de_pngs = ",".join(ids), str(pasta), estado, str(escala), destino, pdf_de_pngs
    return exportar(a)


def prints_do_resultado(txt):
    """Linhas Print(...) de um resultado: saída do Artlab (linha IDS {...prints}) ou o JSON da janela do plugin do Figma."""
    txt = str(txt).strip()
    for ln in reversed(txt.splitlines()):
        if ln.startswith("IDS {"):
            try: return json.loads(ln[4:]).get("prints", [])
            except ValueError: pass
    try:
        j = json.loads(txt); return j.get("prints", []) if isinstance(j, dict) else []
    except ValueError:
        return []


def rodar(a):
    c, D = cfg(); dest = a.destino or D["destino"]; js = Path(a.js).resolve()
    assets = sum((["--asset", x] for x in a.asset), [])
    if dest == "pen":
        try:
            rel = js.relative_to(D["pen_pasta"]).as_posix()
            print(f'pen.dev: no execute (uri do {D["pen_arquivo"].name}):\n  eval(ReadAsset("{rel}"))')
        except ValueError:
            print(f"pen.dev: o .js precisa estar na pasta do .pen ({D['pen_pasta']}) pra ReadAsset; ou cole o conteúdo no execute.")
        return "" 
    if dest == "figma":
        out = node("figma-plugin", js, "--plugin", D["plugin"], "--base", D["pen_pasta"], *assets)
        print("Figma: abrir o arquivo no Figma desktop → Plugins → Development → POETIC montar.\n"
              f"  1ª vez neste computador: Plugins → Development → Import plugin from manifest → {D['plugin'] / 'manifest.json'}\n"
              "  A janela do plugin mostra o resultado (ids, medidas): copiar e colar aqui.")
        if a.mcp:
            node("figma", js, "--saida", js.with_suffix(".figma.js"), *assets)
        return out
    if dest == "artlab":
        if not D["artlab_doc"]:
            sys.exit("Falta o documento do Artlab: configurar.py --pasta artlab_doc=<início do nome do documento aberto no Artlab>")
        est = D["pen_pasta"] / "_artlab" / f"{a.estado or js.name.split('.')[0]}.json"; est.parent.mkdir(parents=True, exist_ok=True)
        return node("artlab", js, "--doc", D["artlab_doc"], "--estado", est, "--base", D["pen_pasta"], *(["--marca"] if a.marca else []), *assets)
    sys.exit("destino desconhecido: " + dest)


def exportar(a):
    c, D = cfg(); dest = a.destino or D["destino"]; ids = [x for x in a.ids.split(",") if x]
    pasta = Path(a.pasta); pasta.mkdir(parents=True, exist_ok=True)
    if dest == "pen":
        print(f'pen.dev: no execute:\n  Export({json.dumps(ids)},"png","{pasta.as_posix()}",{{scale:{a.escala}}})'); return
    if dest == "artlab":
        est = D["pen_pasta"] / "_artlab" / f"{a.estado}.json"
        if not a.estado or not est.exists():
            sys.exit(f"--estado <nome> do board (o mesmo do rodar); não achei {est}")
        node("artlab-exportar", "--estado", est, "--ids", ",".join(ids), "--pasta", pasta, "--escala", a.escala)
        if a.pdf_de_pngs: pdf(ids, pasta)
        return
    if dest == "figma":
        if a.pdf_de_pngs:  # 2ª chamada, depois que a pessoa exportou os PNGs pelo painel Export
            return pdf(ids, pasta)
        js = D["plugin"] / "_exportar.js"; D["plugin"].mkdir(parents=True, exist_ok=True)
        js.write_text("Selecionar(" + json.dumps(ids) + ", true);\n", encoding="utf-8")
        node("figma-plugin", js, "--plugin", D["plugin"], "--base", D["pen_pasta"])
        print(f"Figma: rodar POETIC montar (renomeia cada card pro id e seleciona). Depois, no painel Export (à direita):\n"
              f"  PNG, 1x → Export {len(ids)} layers → salvar em {pasta}\n  (os arquivos saem <id com - no lugar de :>.png)")


def pdf(ids, pasta):
    """PDF de 1 página por card a partir dos PNGs exportados (no Figma/Artlab não há o Export pdf do pen.dev)."""
    from PIL import Image
    ims = [Image.open(pasta / f"{i.replace(':', '-')}.png").convert("RGB") for i in ids]
    ims[0].save(pasta / "export.pdf", save_all=True, append_images=ims[1:], resolution=72)
    print("pdf:", pasta / "export.pdf", f"({len(ims)} páginas)")


def verificar(a):
    c, D = cfg(); dest = a.destino or D["destino"]; ok = True
    def linha(nome, bom, como=""):
        nonlocal ok; ok &= bool(bom); print(("  OK    " if bom else "  FALTA ") + nome + ("" if bom else f"  → {como}"))
    print(f"Destino das artes: {dest}  (trocar: configurar.py --pasta destino=pen|figma|artlab)")
    linha(f"destino válido", dest in DESTINOS, "pen, figma ou artlab")
    for f in ("montar.mjs", "pen_sim.mjs", "pen2jsx.mjs", "pen_figma.js", "mcp_artlab.mjs"):
        linha(f"destinos/{f}", (AQUI / f).exists(), "cópia da skill incompleta")
    if dest == "pen":
        print("  INFO   pen.dev: app Pen aberto com o .pen e o MCP pencil conectado (get_app_state)")
    if dest in ("figma", "artlab"):
        linha("Node.js", bool(shutil.which("node")), "instalar o Node.js LTS (nodejs.org)")
    if dest == "figma":
        print(f"  INFO   Figma desktop (qualquer plano). Plugin local em {D['plugin']} (importar o manifest.json uma vez).")
    if dest == "artlab":
        ponte = Path(os.environ.get("LOCALAPPDATA", "")) / "ArtlabBridge"
        linha(f"ponte do Artlab ({ponte})", ponte.exists(), "instalar o Artlab (app interno da V4) e a ponte do MCP")
        linha("artlab_doc no config", bool(D["artlab_doc"]), "configurar.py --pasta artlab_doc=<início do nome do documento>")
    print("RESULTADO DESTINO:", "PRONTO" if ok else "FALTA ALGO")
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("rodar"); r.add_argument("js"); r.add_argument("--estado"); r.add_argument("--asset", action="append", default=[])
    r.add_argument("--destino", choices=DESTINOS); r.add_argument("--mcp", action="store_true"); r.add_argument("--marca", action="store_true")
    e = sp.add_parser("exportar"); e.add_argument("--ids", required=True); e.add_argument("--pasta", required=True)
    e.add_argument("--estado"); e.add_argument("--escala", default="1"); e.add_argument("--destino", choices=DESTINOS)
    e.add_argument("--pdf-de-pngs", dest="pdf_de_pngs", action="store_true", help="depois de exportar os PNGs: junta num export.pdf")
    v = sp.add_parser("verificar"); v.add_argument("--destino", choices=DESTINOS)
    a = ap.parse_args()
    if a.cmd == "rodar": rodar(a)
    elif a.cmd == "exportar": exportar(a)
    else: sys.exit(0 if verificar(a) else 1)
