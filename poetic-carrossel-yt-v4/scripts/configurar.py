# -*- coding: utf-8 -*-
"""Configuração e instalação da skill POR COMPUTADOR (v2.10). A skill é copiada pra outras pessoas: ela
NÃO pode supor que nenhuma pasta existe. Tudo o que é da máquina fica num arquivo fora da skill:
  %USERPROFILE%\\.config\\poetic_carrossel_yt_v4\\config.json   (ou o caminho em POETIC_CONFIG)

Uso:
  py -3 -I configurar.py --verificar
      diagnóstico completo (config, pastas, Python, Node, Playwright, Chrome, pen.dev, arquivos da skill).
      Exit 1 se faltar algo. A skill roda isto no começo de toda execução.
  py -3 -I configurar.py --instalar [--trabalho "<pasta>"]
      cria a pasta de trabalho (padrão: Documentos\\POETIC Carrossel YT V4) com carrosseis\\, pen\\ (o
      Post YT V4.pen vazio + images\\ com o avatar), entradas_flow\\; instala Pillow/numpy e o
      playwright-core em ~/.config/poetic_carrossel_yt_v4/node (npm, fora da skill). Pode rodar de novo sem estragar nada.
  py -3 -I configurar.py --gerar <provedor> --upscale <provedor> [--credito sim|nao]
      onde gerar imagem nova e onde fazer upscale/limpeza (perguntar à pessoa na 1ª execução).
  py -3 -I configurar.py --pasta chave=caminho ...
      troca uma pasta (carrosseis, pen_pasta, entradas) ou liga arquivos opcionais do dono:
      erros_md=<arquivo de erros a conferir antes de entregar>, registrar_erro=<script que registra erro>.
  py -3 -I configurar.py --pasta destino=pen|figma|artlab [artlab_doc="<início do nome do documento>"] [figma_plugin=<pasta>]
      onde as artes são montadas (padrão pen). Ver destinos/DESTINOS.md.
  py -3 -I configurar.py --mostrar
Provedores: flow, higgsfield, gemini, firefly, magnific, manual (references/11_PROVEDORES_IMAGEM.md)."""
import argparse, datetime, json, os, shutil, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

SK = Path(__file__).resolve().parent.parent
ARQ = Path(os.environ.get("POETIC_CONFIG") or (Path.home() / ".config" / "poetic_carrossel_yt_v4" / "config.json"))
PROV = ["flow", "higgsfield", "gemini", "firefly", "magnific", "manual"]
PEN_VAZIO = '{"version":"2.6","children":[]}'
# playwright-core fica FORA da skill, em disco local: a pasta da skill pode estar no Google Drive/OneDrive,
# e npm dentro de pasta sincronizada trava e corrompe o node_modules (visto em 13/12/2026).
NODE = Path(os.environ.get("POETIC_NODE") or (Path.home() / ".config" / "poetic_carrossel_yt_v4" / "node"))


def ler():
    return json.loads(ARQ.read_text(encoding="utf-8")) if ARQ.exists() else None


def gravar(c):
    c["atualizado"] = datetime.datetime.now().isoformat(timespec="seconds")
    ARQ.parent.mkdir(parents=True, exist_ok=True)
    ARQ.write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")


def documentos():
    for p in (Path.home() / "Documents", Path.home() / "Documentos", Path.home()):
        if p.exists():
            return p
    return Path.home()


def pastas(c):
    """Pastas efetivas: o que está no config ou o padrão dentro da pasta de trabalho."""
    w = Path(c.get("trabalho") or (documentos() / "POETIC Carrossel YT V4"))
    pen = Path(c.get("pen_pasta") or (w / "pen"))
    return {"trabalho": w, "carrosseis": Path(c.get("carrosseis") or (w / "carrosseis")), "pen_pasta": pen,
            "pen_arquivo": Path(c.get("pen_arquivo") or (pen / "Post YT V4.pen")),
            "entradas": Path(c.get("entradas") or (w / "entradas_flow"))}


def chrome():
    for p in (os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
              os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
              os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if os.path.exists(p):
            return p
    return shutil.which("chrome") or shutil.which("google-chrome")


def pen_app():
    for p in (os.path.expandvars(r"%LOCALAPPDATA%\Programs\Pencil\Pen.exe"), os.path.expandvars(r"%ProgramFiles%\Pen\Pen.exe"),
              "/Applications/Pen.app"):
        if os.path.exists(p):
            return p
    return None


def instalar(c, trabalho=None):
    if trabalho:
        c["trabalho"] = str(Path(trabalho))
    P = pastas(c)
    for k in ("trabalho", "carrosseis", "pen_pasta", "entradas"):
        P[k].mkdir(parents=True, exist_ok=True)
    img = P["pen_pasta"] / "images"
    for sub in ("perfis", "_poetic"):
        for f in (SK / "assets" / "images" / sub).glob("*"):
            d = img / sub / f.name
            if not d.exists():
                d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, d)
    (P["pen_pasta"] / "poetic_carrossel").mkdir(exist_ok=True)
    if not P["pen_arquivo"].exists():
        P["pen_arquivo"].write_text(PEN_VAZIO, encoding="utf-8"); print("criado:", P["pen_arquivo"])
    c.setdefault("trabalho", str(P["trabalho"]))
    gravar(c)
    try:
        import PIL, numpy  # noqa: F401
        print("pip: Pillow e numpy já instalados")
    except ImportError:
        print("pip: instalando Pillow e numpy")
        subprocess.run([sys.executable, "-m", "pip", "install", "pillow", "numpy"], timeout=600)
    NODE.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SK / "scripts" / "flow_cdp" / "package.json", NODE / "package.json")
    npm = shutil.which("npm") or shutil.which("npm.cmd")
    if (NODE / "node_modules" / "playwright-core" / "package.json").exists():
        print("npm: playwright-core já instalado em", NODE)
    elif npm:
        print("npm: instalando playwright-core em", NODE, "(1 a 2 min)")
        try:
            subprocess.run([npm, "install", "--no-audit", "--no-fund"], cwd=NODE, shell=os.name == "nt", timeout=900)
        except subprocess.TimeoutExpired:
            print("npm passou de 15 min: rodar à mão `npm install` dentro de", NODE)
    else:
        print("FALTA Node.js (https://nodejs.org): sem ele não roda o Flow/Instagram pelo Chrome próprio")


def verificar(c):
    ok = True
    def linha(nome, bom, como=""):
        nonlocal ok
        ok &= bool(bom)
        print(("  OK    " if bom else "  FALTA ") + nome + ("" if bom else f"  → {como}"))
    print("Configuração:", ARQ)
    linha("config.json existe", c is not None, "rodar configurar.py --instalar")
    c = c or {}
    P = pastas(c)
    for k in ("carrosseis", "pen_pasta", "entradas"):
        linha(f"pasta {k}: {P[k]}", P[k].exists(), "configurar.py --instalar (cria)")
    linha(f"arquivo do pen.dev: {P['pen_arquivo']}", P["pen_arquivo"].exists(), "configurar.py --instalar (cria vazio)")
    linha("avatar do canal em pen\\images\\perfis", (P["pen_pasta"] / "images" / "perfis" / "yt_v4company.jpg").exists(), "configurar.py --instalar")
    linha("onde gerar / fazer upscale escolhido", bool(c.get("gerar") and c.get("upscale")),
          "PERGUNTAR à pessoa (AskUserQuestion) e gravar com --gerar/--upscale")
    for mod in ("PIL", "numpy"):
        try:
            __import__(mod); linha(f"Python: {mod}", True)
        except ImportError:
            linha(f"Python: {mod}", False, "configurar.py --instalar (pip)")
    linha("Node.js", bool(shutil.which("node")), "instalar o Node LTS (https://nodejs.org)")
    linha(f"playwright-core ({NODE})", (NODE / "node_modules" / "playwright-core" / "package.json").exists(),
          "configurar.py --instalar (npm)")
    linha(f"Google Chrome ({chrome() or '?'})", bool(chrome()), "instalar o Chrome")
    linha(f"app do pen.dev ({pen_app() or 'não achado no lugar padrão'})", True)  # pode estar em outro lugar; o MCP é o que conta
    for k in ("erros_md", "registrar_erro"):
        if c.get(k):
            linha(f"opcional {k}: {c[k]}", Path(c[k]).exists(), "corrigir o caminho com --pasta")
    for f in ("assets/cta_padrao.jpg", "assets/fontes/Inter-Regular.ttf", "assets/fontes/Inter-Bold.ttf", "scripts/flow_cdp/flow.mjs"):
        linha(f"skill: {f}", (SK / f).exists(), "a cópia da skill está incompleta")
    try:  # onde as artes são montadas: pen.dev, Figma ou Artlab (destinos/DESTINOS.md)
        sys.path.insert(0, str(SK / "destinos")); import destino as _DS
        class _A: destino = None
        ok &= bool(_DS.verificar(_A()))
    except ImportError as e:
        linha("pasta destinos/ da skill", False, f"cópia incompleta ({e})")
    print("RESULTADO:", "PRONTO" if ok else "FALTA ALGO (resolver acima antes do 1º carrossel)")
    return ok


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mostrar", action="store_true"); ap.add_argument("--verificar", action="store_true")
    ap.add_argument("--instalar", action="store_true"); ap.add_argument("--trabalho")
    ap.add_argument("--gerar", choices=PROV); ap.add_argument("--upscale", choices=PROV)
    ap.add_argument("--credito", choices=["sim", "nao"]); ap.add_argument("--obs")
    ap.add_argument("--pasta", nargs="+", metavar="CHAVE=CAMINHO")
    a = ap.parse_args()
    c = ler() or {}
    mudou = False
    if a.gerar: c["gerar"] = a.gerar; mudou = True
    if a.upscale: c["upscale"] = a.upscale; mudou = True
    if a.credito: c["credito_sem_perguntar"] = a.credito == "sim"; mudou = True
    if a.obs: c["obs"] = a.obs; mudou = True
    for kv in a.pasta or []:
        k, v = kv.split("=", 1); c[k.strip()] = v.strip(); mudou = True
    if a.instalar:
        instalar(c, a.trabalho); mudou = False
    elif mudou or a.trabalho:
        if a.trabalho: c["trabalho"] = a.trabalho
        gravar(c); print("gravado em", ARQ)
    if a.verificar:
        sys.exit(0 if verificar(ler()) else 1)
    c = ler()
    if not c or "gerar" not in c or "upscale" not in c:
        print("NÃO CONFIGURADO: rodar configurar.py --verificar / --instalar e perguntar à pessoa onde gerar e fazer upscale")
        sys.exit(1)
    P = pastas(c)
    print(f"gerar imagem nova: {c['gerar']} · upscale/limpeza/abrir: {c['upscale']} · crédito sem perguntar: "
          f"{'sim' if c.get('credito_sem_perguntar') else 'não'}" + (f" · obs: {c['obs']}" if c.get("obs") else ""))
    for k, v in P.items():
        print(f"  {k}: {v}")
    print("arquivo:", ARQ)
