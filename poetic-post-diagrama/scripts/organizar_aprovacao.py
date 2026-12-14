# -*- coding: utf-8 -*-
"""Depois do EXPORT no pen.dev: organiza a pasta de aprovação (uma pasta por post).

Uso: py -3 -I organizar_aprovacao.py <pasta_raw_exportada> <pasta_destino> <pasta_dos_specs>
  ex.: py -3 -I organizar_aprovacao.py "<aprovacao>/Posts X/_raw" "<aprovacao>/Posts X" "<pasta do .pen>/poetic_diagrama/<serie>"
  (as pastas deste computador: py -3 -I configurar.py --mostrar)
Lê <pasta do .pen>/poetic_diagrama/export_map.json (gravado pelo EXPORT) e os specs (titulo, checagem, descrição).
Gera por post: cards/<COD>_NN - rotulo.png, '<COD> - descricao do post.txt', '<COD> - checagem dos cards.txt',
'<COD> - visao geral.jpg', e na raiz '00 - LEIA PARA APROVAR.md'. Confere 1080×1080 em todos.
Apaga a pasta raw no fim só se tudo bateu."""
import json, os, re, shutil, sys, unicodedata
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding="utf-8")
raw, dest, specs = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
MAP = json.loads((specs.parent / "export_map.json").read_text(encoding="utf-8"))
SP = {}
for f in specs.glob("*.json"):
    s = json.loads(f.read_text(encoding="utf-8"))
    SP[s["codigo"]] = s
limpa = lambda s: re.sub(r'[<>:"/\\|?*]', "", unicodedata.normalize("NFC", s)).strip()
try:
    FONT = ImageFont.truetype(str(Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "segoeui.ttf"), 22)
except Exception:
    FONT = ImageFont.load_default()
por = {}
for sid, (cod, nome) in MAP.items():
    por.setdefault(cod, []).append((nome, sid))
geral, problemas = [], []
for cod in sorted(por):
    sp = SP.get(cod)
    if not sp:
        problemas.append(f"{cod}: sem spec em {specs}"); continue
    pasta = dest / limpa(f"{cod} - {sp['titulo']}")
    (pasta / "cards").mkdir(parents=True, exist_ok=True)
    arqs = []
    for nome, sid in por[cod]:
        m = re.match(r"Lamina (\d+)( V2)? · (.+)", nome)
        n, v2, rot = int(m.group(1)), bool(m.group(2)), m.group(3)
        fn = f"{cod}_{n:02d}{'_V2' if v2 else ''} - {limpa(rot)}.png"
        src = raw / f"{sid}.png"
        if not src.exists():
            src = raw / f"{sid.replace(':', '-')}.png"  # Figma: id com ":" vira "-" no arquivo
        tam = Image.open(src).size
        if tam != (1080, 1080):
            problemas.append(f"{cod} {fn}: {tam}")
        shutil.copyfile(src, pasta / "cards" / fn)
        arqs.append((fn, tam))
    arqs.sort()
    (pasta / f"{cod} - descricao do post.txt").write_text(sp.get("descricao", "") + "\n", encoding="utf-8")
    L = [f"{cod} · {sp['titulo']}", sp.get("sub", ""), "", "CARDS (1080×1080):"] + [f"  {a}  {w}×{h}" for a, (w, h) in arqs]
    L += ["", "CHECAGEM CONTRA A FONTE:"] + ["  " + s for s in sp.get("checagem", [])]
    L += ["", "NOTA DA DESCRIÇÃO:", "  " + sp.get("nota_descricao", "")]
    (pasta / f"{cod} - checagem dos cards.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    T, cols = 300, 6
    ims = sorted((pasta / "cards").glob("*.png"))
    S = Image.new("RGB", (cols * (T + 16) + 16, ((len(ims) + cols - 1) // cols) * (T + 46) + 16), "white")
    d = ImageDraw.Draw(S)
    for i, p in enumerate(ims):
        x, y = 16 + (i % cols) * (T + 16), 16 + (i // cols) * (T + 46)
        S.paste(Image.open(p).convert("RGB").resize((T, T), Image.LANCZOS), (x, y))
        d.rectangle([x - 1, y - 1, x + T, y + T], outline="#999999")
        d.text((x, y + T + 6), p.stem.replace(cod + "_", ""), fill="black", font=FONT)
    S.save(pasta / f"{cod} - visao geral.jpg", quality=88)
    geral.append((cod, sp["titulo"], len(arqs), sum("_V2" in a for a, _ in arqs), pasta.name))
    print(cod, len(arqs), pasta.name)
R = ["# Posts para aprovação", "", f"{len(geral)} posts, cards em 1080 × 1080.", "",
     "## Como está organizado", "Cada pasta de post tem:",
     "- `cards/`: os cards em PNG 1080 × 1080, na ordem de publicação.",
     "- `... - descricao do post.txt`: a legenda pronta pra colar no post.",
     "- `... - checagem dos cards.txt`: cada dado conferido contra a fonte (OK, CORRIGIDO, NOTA).",
     "- `... - visao geral.jpg`: todos os cards numa imagem só.", "",
     "## Escolha pendente: o card final", "Cada post tem duas versões do último card. Publicar só uma:",
     "- **NN - material rico**: chamada em texto com o nome do material em destaque.",
     "- **NN_V2 - material rico visual**: com a miniatura do material, como no site da V4.", "",
     "## Posts", "| post | título | cards | pasta |", "|---|---|---|---|"]
R += [f"| {c} | {t} | {n - v} + {v} versão do final | `{p}` |" for c, t, n, v, p in geral]
R += ["", "## Para aprovar", "Marcar em cada post: aprovado, ou o número do card e o ajuste."]
(dest / "00 - LEIA PARA APROVAR.md").write_text("\n".join(R) + "\n", encoding="utf-8")
if problemas:
    print("PROBLEMAS:"); [print("  ", p) for p in problemas]; sys.exit(1)
shutil.rmtree(raw)
print("ok, pasta raw removida")
