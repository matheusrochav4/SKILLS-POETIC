# -*- coding: utf-8 -*-
"""Passo 1b. Baixa os slides (e os vídeos de card) do JSON que o ig_coletar.js devolveu.

Uso: py -3 -I baixar_slides.py <_playwright_mcp_out/ig_<codigo>.json>
Grava em carrosseis/ref_<codigo>/: slides/NN.jpg, video/NN.mp4 (card de vídeo), meta.json.
Card de vídeo: o slide NN.jpg é só a capa; olhar o vídeo antes de decidir a foto do card (M37)."""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import CARROSSEIS
from pathlib import Path

src = Path(sys.argv[1])
cod = re.search(r"ig_([A-Za-z0-9_-]+)\.json$", src.name).group(1)
d = json.loads(src.read_text(encoding="utf-8").strip())
if isinstance(d, str):
    d = json.loads(d)
if not d.get("out"):
    sys.exit("JSON sem cards: a página do post estava aberta e logada?")
ref = CARROSSEIS / f"ref_{cod}"
(ref / "slides").mkdir(parents=True, exist_ok=True)
H = {"User-Agent": "Mozilla/5.0"}


def baixar(u, alvo):
    alvo.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=120).read())


for i, o in enumerate(d["out"], 1):
    baixar(o["url"], ref / "slides" / f"{i:02d}.jpg")
    extra = ""
    if o.get("video"):
        (ref / "video").mkdir(exist_ok=True)
        baixar(o["video"], ref / "video" / f"{i:02d}.mp4")
        extra = f" + vídeo {o.get('dur') or '?'} s"
    try:
        from PIL import Image
        wh = "%dx%d" % Image.open(ref / "slides" / f"{i:02d}.jpg").size
    except Exception:
        wh = f"{o.get('w')}x{o.get('h')}"  # o JSON do IG às vezes vem sem width/height (dez/2026)
    print(f"{i:02d} {wh} tipo {o.get('type')}{extra}  {(o.get('alt') or '')[:80]}")
json.dump(d["meta"], open(ref / "meta.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
m = d["meta"]
print(f"\n@{m.get('user')} · {m.get('likes')} curtidas · {m.get('comments')} comentários · {m.get('n')} cards")
print("legenda:", (m.get("caption") or "")[:300])
