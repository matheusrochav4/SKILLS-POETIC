# -*- coding: utf-8 -*-
"""Configuração da skill POETIC - POST DIAGRAMA POR COMPUTADOR. A skill é copiada pra outras pessoas: ela
não supõe que nenhuma pasta existe. Tudo o que é da máquina fica num arquivo fora da skill:
  %USERPROFILE%\\.config\\poetic_post_diagrama\\config.json   (ou o caminho em POETIC_DIAGRAMA_CONFIG)

Uso:
  py -3 -I configurar.py --verificar            diagnóstico (exit 1 se faltar algo); rodar no começo de toda execução
  py -3 -I configurar.py --instalar [--trabalho "<pasta>"]
        cria a pasta de trabalho (padrão Documentos\\POETIC Post Diagrama) com pen\\ (Post YT V4.pen vazio,
        images\\materiais com as capas dos materiais e poetic_diagrama\\ com o construtor), estudos\\ e
        aprovacao\\, e instala pymupdf/Pillow/numpy. Pode rodar de novo sem estragar nada.
  py -3 -I configurar.py --pasta chave=caminho ...
        chaves: trabalho, pen_arquivo (o .pen onde os cards são montados), estudos (onde fica o estudo de
        cada fonte), aprovacao (onde nasce a pasta de aprovação), artlab (pasta dos documentos do Artlab),
        erros_md (arquivo de erros a conferir antes de entregar), registrar_erro (script que registra erro)
  py -3 -I configurar.py --pasta destino=pen|figma|artlab [artlab_doc="<início do nome do documento>"] [figma_plugin=<pasta>]
      onde as artes são montadas (padrão pen). Ver destinos/DESTINOS.md.
  py -3 -I configurar.py --mostrar"""
import argparse, datetime, json, os, shutil, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

SK = Path(__file__).resolve().parent.parent
ARQ = Path(os.environ.get("POETIC_DIAGRAMA_CONFIG") or (Path.home() / ".config" / "poetic_post_diagrama" / "config.json"))
PEN_VAZIO = '{"version":"2.6","children":[]}'
BUILDER = ("builder_1080.js", "materiais.json", "estudo_folhas.js")


def ler():
    return json.loads(ARQ.read_text(encoding="utf-8")) if ARQ.exists() else None


def gravar(c):
    c["atualizado"] = datetime.datetime.now().isoformat(timespec="seconds")
    ARQ.parent.mkdir(parents=True, exist_ok=True)
    ARQ.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")


def _primeira(*ps):
    return next((p for p in ps if p.exists()), ps[0])


def pastas(c=None):
    """Todas as pastas da skill neste computador (config, senão o padrão dentro da pasta de trabalho)."""
    c = c if c is not None else (ler() or {})
    w = Path(c.get("trabalho") or (_primeira(Path.home() / "Documents", Path.home() / "Documentos") / "POETIC Post Diagrama"))
    pen = Path(c.get("pen_arquivo") or (w / "pen" / "Post YT V4.pen"))
    return {"trabalho": w, "pen_arquivo": pen, "pen_pasta": pen.parent,
            "specs": pen.parent / "poetic_diagrama",          # o pen.dev só lê arquivo ao lado do .pen (ReadAsset)
            "materiais": pen.parent / "images" / "materiais",  # capas dos materiais (o materiais.json usa ./images/materiais)
            "estudos": Path(c.get("estudos") or (w / "estudos")),
            "aprovacao": Path(c.get("aprovacao") or (w / "aprovacao")),
            "artlab": Path(c.get("artlab") or (_primeira(Path.home() / "Documents", Path.home() / "Documentos") / "Artlab"))}


def sync(c=None, destino=None):
    """Copia construtor, folhas de estudo, materiais.json, exemplos de folha e capas dos materiais pra pasta do .pen."""
    P = pastas(c)
    dest = Path(destino) / "poetic_diagrama" if destino else P["specs"]
    dest.mkdir(parents=True, exist_ok=True)
    for f in BUILDER:
        shutil.copyfile(SK / "builder" / f, dest / f)
    ex = dest / "estudo" / "exemplo"
    ex.mkdir(parents=True, exist_ok=True)
    for f in sorted((SK / "templates").glob("estudo_exemplo_*.json")):
        shutil.copyfile(f, ex / f.name)
    mat = (dest.parent / "images" / "materiais")
    mat.mkdir(parents=True, exist_ok=True)
    for f in sorted((SK / "assets" / "materiais").glob("*.png")):
        if not (mat / f.name).exists():
            shutil.copyfile(f, mat / f.name)
    return dest


def instalar(c, trabalho=None):
    if trabalho:
        c["trabalho"] = str(Path(trabalho))
    P = pastas(c)
    for k in ("trabalho", "pen_pasta", "estudos", "aprovacao"):
        P[k].mkdir(parents=True, exist_ok=True)
    if not P["pen_arquivo"].exists():
        P["pen_arquivo"].write_text(PEN_VAZIO, encoding="utf-8")
        print("criado:", P["pen_arquivo"])
    print("construtor copiado pra:", sync(c))
    c.setdefault("trabalho", str(P["trabalho"]))
    gravar(c)
    faltam = []
    for mod, pip in (("fitz", "pymupdf"), ("PIL", "pillow"), ("numpy", "numpy")):
        try:
            __import__(mod)
        except ImportError:
            faltam.append(pip)
    if faltam:
        print("pip:", " ".join(faltam))
        subprocess.run([sys.executable, "-m", "pip", "install", *faltam], timeout=600)
    else:
        print("pip: pymupdf, Pillow e numpy já instalados")
    print("config:", ARQ)


def verificar(c):
    ok = True

    def linha(nome, bom, como=""):
        nonlocal ok
        ok &= bool(bom)
        print(("  OK    " if bom else "  FALTA ") + nome + ("" if bom else f"  → {como}"))
    print("Configuração:", ARQ)
    linha("config.json existe", c is not None, "configurar.py --instalar")
    P = pastas(c)
    linha(f"arquivo do pen.dev: {P['pen_arquivo']}", P["pen_arquivo"].exists(), "configurar.py --instalar (cria vazio)")
    for k in ("estudos", "aprovacao"):
        linha(f"pasta {k}: {P[k]}", P[k].exists(), "configurar.py --instalar (cria)")
    iguais = all((P["specs"] / f).exists() and (P["specs"] / f).read_bytes() == (SK / "builder" / f).read_bytes() for f in BUILDER)
    linha(f"construtor ao lado do .pen: {P['specs']}", iguais, "py -3 scripts/sync_builder.py")
    falta_mat = [f.name for f in (SK / "assets" / "materiais").glob("*.png") if not (P["materiais"] / f.name).exists()]
    linha(f"capas dos materiais: {P['materiais']}", not falta_mat, "py -3 scripts/sync_builder.py")
    for mod in ("fitz", "PIL", "numpy"):
        try:
            __import__(mod); linha(f"Python: {mod}", True)
        except ImportError:
            linha(f"Python: {mod}", False, "configurar.py --instalar")
    linha("Node.js (checar_skill e Artlab)", bool(shutil.which("node")), "instalar o Node.js LTS (nodejs.org)")
    for kk in ("erros_md", "registrar_erro"):
        if (c or {}).get(kk):
            linha(f"opcional {kk}: {c[kk]}", Path(c[kk]).exists(), "corrigir com --pasta")
    for f in ("builder/builder_1080.js", "builder/materiais.json", "builder/estudo_folhas.js", "scripts/validar_post.py"):
        linha(f"skill: {f}", (SK / f).exists(), "a cópia da skill está incompleta")
    try:  # onde as artes são montadas: pen.dev, Figma ou Artlab (destinos/DESTINOS.md)
        sys.path.insert(0, str(SK / "destinos")); import destino as _DS
        class _A: destino = None
        ok &= bool(_DS.verificar(_A()))
    except ImportError as e:
        linha("pasta destinos/ da skill", False, f"cópia incompleta ({e})")
    print("RESULTADO:", "PRONTO" if ok else "FALTA ALGO (resolver acima)")
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mostrar", action="store_true"); ap.add_argument("--verificar", action="store_true")
    ap.add_argument("--instalar", action="store_true"); ap.add_argument("--trabalho")
    ap.add_argument("--pasta", nargs="*", default=[])
    a = ap.parse_args()
    c = ler()
    if a.instalar:
        instalar(c or {}, a.trabalho); c = ler()
    if a.pasta:
        c = c or {}
        for kv in a.pasta:
            k, v = kv.split("=", 1); c[k.strip()] = v.strip()
        gravar(c); print("gravado:", ", ".join(x.split("=")[0] for x in a.pasta))
    if a.mostrar:
        print(json.dumps({"arquivo": str(ARQ), "config": c, "pastas": {k: str(v) for k, v in pastas(c).items()}},
                         ensure_ascii=False, indent=1))
    if a.verificar:
        sys.exit(0 if verificar(c) else 1)
    if not (a.instalar or a.pasta or a.mostrar):
        ap.print_help()
