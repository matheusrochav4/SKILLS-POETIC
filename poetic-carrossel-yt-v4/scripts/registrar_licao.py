# -*- coding: utf-8 -*-
"""SISTEMA DE UPDATES da skill POETIC - Carrossel YT V4.
Registra uma lição nova (ajuste que o dono da skill pediu ou erro corrigido), numera (L001...), opcionalmente
põe uma linha no DoD, sobe a versão e escreve no CHANGELOG.

Uso:
  py -3 registrar_licao.py --titulo "Foto mole no card" \
      --sintoma "recorte do card da V4 ampliado 2x ficou borrado" \
      --causa "slide do IG tem 1080 px e o recorte usa só um pedaço" \
      --correcao "upscale idêntico no Flow antes do recorte" \
      --carrossel china_nordeste --area imagens [--dod "D3|Nenhuma foto ampliada mais de 1,0x no card"] [--nivel patch|minor|major]

Áreas: coleta, texto, imagens, flow, pen, entrega, processo, outra.
Além disto, todo ajuste do dono da skill vai também pro arquivo de erros (erros_md) (registrar_erro.py).
Depois de registrar: py -3 checar_skill.py"""
import argparse, datetime, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ERR = os.path.join(BASE, "references", "08_LICOES.md")
DOD = os.path.join(BASE, "references", "09_DOD.md")
VER = os.path.join(BASE, "VERSION")
LOG = os.path.join(BASE, "CHANGELOG.md")

ap = argparse.ArgumentParser()
for k in ("titulo", "sintoma", "causa", "correcao", "carrossel", "area"):
    ap.add_argument("--" + k, required=True)
ap.add_argument("--dod", default="")
ap.add_argument("--nivel", default="patch", choices=["patch", "minor", "major"])
a = ap.parse_args()
for campo in ("titulo", "sintoma", "causa", "correcao", "dod"):
    if "—" in getattr(a, campo) or "–" in getattr(a, campo):
        sys.exit("sem travessão no texto da lição")

txt = open(ERR, encoding="utf-8").read()
nums = [int(x) for x in re.findall(r"\bL(\d{3})\b", txt)]
nid = "L%03d" % (max(nums) + 1 if nums else 1)
hoje = datetime.date.today().isoformat()
open(ERR, "a", encoding="utf-8").write(
    f"\n### {nid} · {a.titulo}\n"
    f"- **área:** {a.area} · **origem:** {a.carrossel} · **data:** {hoje}\n"
    f"- **sintoma:** {a.sintoma}\n- **causa:** {a.causa}\n- **correção:** {a.correcao}\n")

if a.dod:
    gate, linha = a.dod.split("|", 1) if "|" in a.dod else ("D9", a.dod)
    d = open(DOD, encoding="utf-8").read()
    m = re.search(r"(## %s ·[^\n]*\n(?:- \[ \][^\n]*\n)*)" % re.escape(gate.strip()), d)
    if m:
        d = d.replace(m.group(1), m.group(1) + f"- [ ] {linha.strip()} ({nid})\n", 1)
        open(DOD, "w", encoding="utf-8").write(d)
    else:
        print("gate do DoD não achado:", gate, "(linha não adicionada)")

M, m_, p = map(int, open(VER).read().strip().split("."))
if a.nivel == "major": M, m_, p = M + 1, 0, 0
elif a.nivel == "minor": m_, p = m_ + 1, 0
else: p += 1
nova = f"{M}.{m_}.{p}"
open(VER, "w").write(nova + "\n")
log = open(LOG, encoding="utf-8").read()
cab = log.split("\n## ", 1)
entrada = f"## v{nova} · {hoje} · {a.nivel}\n- {nid} {a.titulo} ({a.carrossel}, área {a.area})" + (f"; DoD: {a.dod}" if a.dod else "") + "\n\n"
open(LOG, "w", encoding="utf-8").write(cab[0] + "\n" + entrada + ("## " + cab[1] if len(cab) > 1 else ""))
print(f"{nid} registrada · versão {nova}")
