# -*- coding: utf-8 -*-
"""Cria o esqueleto (spec JSON) de um post novo, já com o arco de 8 a 10 cards.

Uso: py -3 novo_post.py <serie> <codigo> "<titulo da capa>" <material>
  ex.: py -3 novo_post.py cientista C11 "Seu funil tem vazamento" plano-de-roi
Grava em <pasta do .pen>/poetic_diagrama/<serie>/<codigo>.json. Depois: preencher card por card
(references/03_FORMATOS.md), checagem e descrição, e validar com py -3 validar_post.py <arquivo>."""
import json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
if len(sys.argv) != 5:
    sys.exit(__doc__)
serie, cod, tit, mat = sys.argv[1:]
SK = Path(__file__).resolve().parent.parent
mats = json.loads((SK / "builder" / "materiais.json").read_text(encoding="utf-8"))
if mat not in mats:
    sys.exit(f"material desconhecido: {mat} (conhecidos: {', '.join(mats)}). Novo material: somar em builder/materiais.json com os textos do site.")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from configurar import pastas
dest = pastas()["specs"] / serie
dest.mkdir(parents=True, exist_ok=True)
p = dest / f"{cod}.json"
if p.exists():
    sys.exit(f"já existe: {p}")
palavras = tit.split()
capa = [[" ".join(palavras[:-1])], [{"t": palavras[-1], "tag": True}]] if len(palavras) > 1 else [[{"t": tit, "tag": True}]]
card = lambda tipo, rot, **k: dict(tipo=tipo, rotulo=rot, **k)
spec = {
    "codigo": cod, "titulo": tit, "sub": "formato do miolo: ... (um por post, diferente do vizinho)",
    "cards": [
        card("capa", "capa", title=capa, w=760, h=560, desenho="/* diagrama da capa: H.rect, H.dot, H.path, H.lbl */", rodape=[["legenda do diagrama"]]),
        card("frase", "ideia", linhas=[["A ideia central"], ["em", {"t": "uma frase."}]], sub=[["complemento em cinza"]]),
        card("frase", "desdobramento", linhas=[["..."]]),
        card("frase", "exemplo", linhas=[["..."]]),
        card("frase", "curiosidade", dark=True, linhas=[["..."]]),
        card("frase", "virada", dark=True, linhas=[["..."]]),
        card("frase", "aplicação", linhas=[["..."]]),
        card("frase", "síntese", linhas=[["Frase que fica"], ["com", {"t": "a etiqueta.", "tag": True}]]),
        card("cta", "material rico", pergunta=[["Pergunta que leva"], ["pro material?"]], material=mat),
        dict(card("cta_v2", "material rico visual", pergunta=[["Pergunta que leva"], ["pro material?"]], material=mat), alt=True),
    ],
    "checagem": ["OK · <dado do card> · <página/trecho da fonte> · <conta refeita>"],
    "nota_descricao": "Só as primeiras ~280 letras aparecem antes do Ler mais. Link do material no fim e fixado no 1º comentário.",
    "descricao": "",
}
p.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("criado:", p)
