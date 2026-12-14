# -*- coding: utf-8 -*-
"""Gera o zip da POETIC POST FRASE pra mandar pra outra pessoa (com a roi-transcrever junto, em junto/).
Roda o checar_skill antes. Não leva: __pycache__, blocos, config, chaves.
  py -3 -I empacotar.py [--destino <pasta>]   (padrão: Área de Trabalho)"""
import argparse, subprocess, sys, zipfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
SK = Path(__file__).resolve().parent.parent
FORA = {"__pycache__", ".git", "_cache"}

ap = argparse.ArgumentParser(); ap.add_argument("--destino"); a = ap.parse_args()
r = subprocess.run([sys.executable, "-I", str(SK / "scripts" / "checar_skill.py")], capture_output=True, text=True, encoding="utf-8")
print(r.stdout.strip().splitlines()[-1] if r.stdout else r.stderr)
if r.returncode:
    sys.exit("checar_skill falhou: não empacotei")
dest = Path(a.destino) if a.destino else next((p for p in (Path.home() / "Desktop", Path.home() / "Área de Trabalho") if p.exists()), Path.home())
ver = (SK / "VERSION").read_text().strip()
zp = dest / f"poetic-post-frase_v{ver}.zip"
n = 0
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in SK.rglob("*"):
        if f.is_file() and not (FORA & set(f.relative_to(SK).parts)) and f.suffix != ".pyc" and f.name != ".env":
            z.write(f, Path("poetic-post-frase") / f.relative_to(SK)); n += 1
print(f"zip: {zp} ({n} arquivos, {zp.stat().st_size / 1e6:.1f} MB)")
