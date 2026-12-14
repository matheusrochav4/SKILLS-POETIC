# -*- coding: utf-8 -*-
"""Gera o .zip da skill pra mandar pra outra pessoa (v2.10).

Uso: py -3 -I empacotar.py [<pasta de saída>]   (padrão: a Área de Trabalho)
Leva: SKILL.md, VERSION, CHANGELOG, INSTALAR.md, references/, templates/, assets/, scripts/.
Não leva: __pycache__, node_modules (o configurar.py --instalar baixa), arquivos de teste.
Antes de empacotar roda o checar_skill.py; com falha, não gera o zip."""
import subprocess, sys, zipfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

SK = Path(__file__).resolve().parent.parent
r = subprocess.run([sys.executable, str(SK / "scripts" / "checar_skill.py")], capture_output=True, text=True, encoding="utf-8")
if r.returncode:
    print(r.stdout[-1500:]); sys.exit("checar_skill.py com falha: corrigir antes de empacotar")
dest = Path(sys.argv[1]) if len(sys.argv) > 1 else next((p for p in (Path.home() / "Desktop", Path.home() / "Área de Trabalho") if p.exists()), Path.home())
ver = (SK / "VERSION").read_text().strip()
zp = dest / f"poetic-carrossel-yt-v4_v{ver}.zip"
FORA = {"__pycache__", "node_modules", ".git"}
n = 0
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(SK.rglob("*")):
        rel = p.relative_to(SK)
        if p.is_dir() or FORA & set(rel.parts) or p.suffix in (".pyc",) or p.name == "package-lock.json":
            continue
        z.write(p, Path("poetic-carrossel-yt-v4") / rel); n += 1
print(f"{zp}  ({n} arquivos, {zp.stat().st_size // 1024} KB)")
print("Quem recebe: descompactar em %USERPROFILE%\\.claude\\skills\\ e seguir o INSTALAR.md.")
