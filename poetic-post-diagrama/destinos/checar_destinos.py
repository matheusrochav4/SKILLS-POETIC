# -*- coding: utf-8 -*-
"""POETIC destinos · autoteste da pasta destinos/ de uma skill. O checar_skill.py de cada skill chama:
    import checar_destinos; checar_destinos.checar(item, js_exemplo, assets=[...], base=<pasta das imagens>)
Confere: arquivos presentes, cópia igual à mestra (_SKILL YT/_POETIC_DESTINOS, se existir neste computador),
sintaxe dos .mjs, o JS de exemplo no pen.dev simulado (Artlab) e no plugin do Figma rodado num Figma falso."""
import shutil, subprocess, sys, tempfile
from pathlib import Path
AQUI = Path(__file__).resolve().parent
ARQS = ["destino.py", "montar.mjs", "pen_sim.mjs", "pen2jsx.mjs", "pen_figma.js", "mcp_artlab.mjs", "teste_figma_mock.mjs", "DESTINOS.md", "checar_destinos.py"]


def checar(item, js, assets=(), base=None):
    _item = item
    item = lambda nome, ok, det="": _item(nome, ok, "" if ok else det)  # detalhe só quando falha
    for f in ARQS:
        item(f"destinos/{f}", (AQUI / f).exists(), "cópia incompleta")
    mestra = AQUI.parent.parent / "_POETIC_DESTINOS"
    if mestra.exists() and mestra != AQUI:
        dif = [f for f in ARQS if (mestra / f).exists() and (AQUI / f).exists() and (mestra / f).read_bytes() != (AQUI / f).read_bytes()]
        item("destinos/ igual à cópia mestra", not dif, "rodar _POETIC_DESTINOS/sincronizar.py (" + ", ".join(dif) + ")")
    node = shutil.which("node")
    if not node:
        item("Node.js (testes dos destinos)", False, "instalar o Node.js"); return
    for f in ("montar.mjs", "pen_sim.mjs", "pen2jsx.mjs", "mcp_artlab.mjs", "teste_figma_mock.mjs"):
        r = subprocess.run([node, "--check", str(AQUI / f)], capture_output=True, text=True)
        item(f"{f} é JS válido", r.returncode == 0, r.stderr[-200:])
    ass = sum((["--asset", a] for a in assets), [])
    r = subprocess.run([node, str(AQUI / "montar.mjs"), "arvore", str(js), *ass], capture_output=True, text=True, encoding="utf-8")
    item("Artlab: o JS de exemplo roda no pen.dev simulado", r.returncode == 0 and '"topos"' in r.stdout, (r.stderr or r.stdout)[-300:])
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([node, str(AQUI / "montar.mjs"), "figma-plugin", str(js), "--plugin", tmp, *ass, *(["--base", str(base)] if base else [])],
                           capture_output=True, text=True, encoding="utf-8")
        item("Figma: plugin gerado", r.returncode == 0 and (Path(tmp) / "code.js").exists(), (r.stderr or r.stdout)[-300:])
        r = subprocess.run([node, str(AQUI / "teste_figma_mock.mjs"), tmp], capture_output=True, text=True, encoding="utf-8")
        item("Figma: plugin roda sem erro na Plugin API (Figma falso)", r.returncode == 0 and "nós:" in r.stdout, (r.stdout + r.stderr)[-400:])
