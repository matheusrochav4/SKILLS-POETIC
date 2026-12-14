# -*- coding: utf-8 -*-
"""Configuração da skill POETIC POST FRASE POR COMPUTADOR. A skill é copiada pra outras pessoas: ela não
supõe que nenhuma pasta existe. Tudo o que é da máquina fica num arquivo fora da skill:
  %USERPROFILE%\\.config\\poetic_post_frase\\config.json   (ou o caminho em POETIC_FRASE_CONFIG)

Uso:
  py -3 -I configurar.py --verificar            diagnóstico (exit 1 se faltar algo); rodar no começo de toda execução
  py -3 -I configurar.py --instalar [--trabalho "<pasta>"]
        cria a pasta de trabalho (padrão Documentos\\POETIC Post Frase) com blocos\\, entrega\\ e pen\\
        (Post Frases.pen vazio + images\\perfis), instala requests/Pillow/numpy. Pode rodar de novo sem estragar nada.
  py -3 -I configurar.py --pasta chave=caminho ...
        chaves: trabalho, blocos, entrega, pen_arquivo, erros_md (arquivo de erros a conferir antes de entregar),
        registrar_erro (script que registra erro), elevenlabs_env (arquivo .env com ELEVENLABS_API_KEY=)
  py -3 -I configurar.py --pasta destino=pen|figma|artlab [artlab_doc="<início do nome do documento>"] [figma_plugin=<pasta>]
        onde as artes são montadas (padrão pen). Ver destinos/DESTINOS.md.
  py -3 -I configurar.py --mostrar"""
import argparse, datetime, json, os, shutil, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

SK = Path(__file__).resolve().parent.parent
ARQ = Path(os.environ.get("POETIC_FRASE_CONFIG") or (Path.home() / ".config" / "poetic_post_frase" / "config.json"))
PEN_VAZIO = '{"version":"2.6","children":[]}'


def ler():
    return json.loads(ARQ.read_text(encoding="utf-8")) if ARQ.exists() else None


def gravar(c):
    c["atualizado"] = datetime.datetime.now().isoformat(timespec="seconds")
    ARQ.parent.mkdir(parents=True, exist_ok=True)
    ARQ.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")


def documentos():
    for p in (Path.home() / "Documents", Path.home() / "Documentos"):
        if p.exists():
            return p
    return Path.home()


def pastas(c):
    c = c or {}
    w = Path(c.get("trabalho") or (documentos() / "POETIC Post Frase"))
    pen = Path(c.get("pen_arquivo") or (w / "pen" / "Post Frases.pen"))
    return {"trabalho": w, "blocos": Path(c.get("blocos") or (w / "blocos")),
            "entrega": Path(c.get("entrega") or (w / "entrega")), "pen_arquivo": pen,
            "perfis": pen.parent / "images" / "perfis"}


def ffmpeg():
    p = shutil.which("ffmpeg")
    if p:
        return p
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    for f in sorted(base.glob("Gyan.FFmpeg*/*/bin/ffmpeg.exe"), reverse=True) if base.exists() else []:
        return str(f)
    return None


def chave_elevenlabs(c=None):
    c = c or ler() or {}
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"].strip()
    for env in [c.get("elevenlabs_env")] + [str(Path.home() / ".env")]:
        if env and Path(env).exists():
            for linha in Path(env).read_text(encoding="utf-8", errors="ignore").splitlines():
                if linha.strip().startswith("ELEVENLABS_API_KEY="):
                    return linha.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def instalar(c, trabalho=None):
    if trabalho:
        c["trabalho"] = str(Path(trabalho))
    P = pastas(c)
    for k in ("trabalho", "blocos", "entrega", "perfis"):
        P[k].mkdir(parents=True, exist_ok=True)
    if not P["pen_arquivo"].exists():
        P["pen_arquivo"].write_text(PEN_VAZIO, encoding="utf-8")
        print("criado:", P["pen_arquivo"])
    (P["pen_arquivo"].parent / "poetic_frase").mkdir(exist_ok=True)
    c.setdefault("trabalho", str(P["trabalho"]))
    gravar(c)
    faltam = []
    for mod, pip in (("requests", "requests"), ("PIL", "pillow"), ("numpy", "numpy")):
        try:
            __import__(mod)
        except ImportError:
            faltam.append(pip)
    if faltam:
        print("pip:", " ".join(faltam))
        subprocess.run([sys.executable, "-m", "pip", "install", *faltam], timeout=600)
    else:
        print("pip: requests, Pillow e numpy já instalados")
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
    for k in ("blocos", "entrega", "perfis"):
        linha(f"pasta {k}: {P[k]}", P[k].exists(), "configurar.py --instalar (cria)")
    linha(f"arquivo do pen.dev: {P['pen_arquivo']}", P["pen_arquivo"].exists(), "configurar.py --instalar (cria vazio)")
    for mod in ("requests", "PIL", "numpy"):
        try:
            __import__(mod); linha(f"Python: {mod}", True)
        except ImportError:
            linha(f"Python: {mod}", False, "configurar.py --instalar")
    linha(f"ffmpeg ({ffmpeg() or '?'})", bool(ffmpeg()), "instalar o ffmpeg (winget install Gyan.FFmpeg); só precisa pra transcrever")
    k = chave_elevenlabs(c)
    linha("chave do ElevenLabs (transcrição)", bool(k),
          "ELEVENLABS_API_KEY na variável de ambiente ou num .env (--pasta elevenlabs_env=...); sem ela, usar transcrição pronta")
    for kk in ("erros_md", "registrar_erro"):
        if (c or {}).get(kk):
            linha(f"opcional {kk}: {c[kk]}", Path(c[kk]).exists(), "corrigir com --pasta")
    for f in ("assets/fontes/Inter-Regular.ttf", "assets/fontes/Inter-Bold.ttf", "scripts/frase.py"):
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
