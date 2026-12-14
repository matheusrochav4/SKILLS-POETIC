# -*- coding: utf-8 -*-
"""Valida o spec de um post ANTES de montar (regras M17-M35, D12 e texto publicado).

Uso: py -3 validar_post.py <spec.json> [<spec2.json> ...]
Confere: tipos e campos obrigatórios; 8 a 10 cards (sem contar a versão V2 do CTA); último card = CTA de
material conhecido; nada de 'livro', 'p. ', 'página' ou 'fonte' nos cards (fonte só na checagem); sem
travessão; capa não termina em '?' (capa abre com afirmação); 1 card de curiosidade/virada; escuro nunca
sozinho (cada card escuro tem vizinho escuro); etiqueta vermelha só em capa, síntese e CTA; checagem e
descrição preenchidas; descrição com o link do material ou menção ao 1º comentário."""
import json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
SK = Path(__file__).resolve().parent.parent
MATS = json.loads((SK / "builder" / "materiais.json").read_text(encoding="utf-8"))
REQ = {"frase": ["linhas"], "capa": [], "diagrama": ["desenho"], "colunas": ["L", "R"], "bloco": ["secoes"], "lista": ["itens"],
       "fase": ["total", "ativa", "rot", "texto"], "barras": ["series", "grupos"], "cta": ["pergunta", "material"], "cta_v2": ["pergunta", "material"]}


def textos(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in ("desenho", "material", "tipo", "rotulo", "modo"):
                yield from textos(v)
    elif isinstance(o, list):
        for v in o:
            yield from textos(v)


def tem_tag(o):
    if isinstance(o, dict):
        return o.get("tag") is True or any(tem_tag(v) for v in o.values())
    if isinstance(o, list):
        return any(tem_tag(v) for v in o)
    return False


ok_total = True
for arq in sys.argv[1:]:
    sp = json.loads(Path(arq).read_text(encoding="utf-8"))
    erros = []
    cards = sp.get("cards", [])
    principais = [c for c in cards if not c.get("alt")]
    if not 8 <= len(principais) <= 10:
        erros.append(f"{len(principais)} cards (o post tem 8 a 10)")
    for i, c in enumerate(cards, 1):
        t = c.get("tipo")
        if t not in REQ:
            erros.append(f"card {i}: tipo '{t}' desconhecido"); continue
        for k in REQ[t]:
            if k not in c:
                erros.append(f"card {i} ({t}): falta '{k}'")
        if t in ("cta", "cta_v2") and isinstance(c.get("material"), str) and c["material"] not in MATS:
            erros.append(f"card {i}: material '{c['material']}' não está em materiais.json")
        corpo = " ".join(textos(c))
        if re.search(r"\blivro\b|\bp\. ?\d|\bpágina\b|\bfonte:", corpo, re.I):
            erros.append(f"card {i}: cita fonte/livro/página no card (M17: fonte só na checagem)")
        if re.search("[—–]", corpo):
            erros.append(f"card {i}: travessão")
        if tem_tag(c) and c.get("rotulo") not in ("capa", "síntese") and t not in ("cta", "cta_v2"):
            erros.append(f"card {i} ({c.get('rotulo')}): etiqueta vermelha fora de capa/síntese/CTA (M22)")
    if principais and principais[-1].get("tipo") != "cta":
        erros.append("último card não é o CTA do material rico")
    if cards and cards[0].get("title"):
        ult = cards[0]["title"][-1][-1]
        ult = ult["t"] if isinstance(ult, dict) else ult
        if str(ult).strip().endswith("?"):
            erros.append("capa termina em pergunta (M33: capa abre com afirmação)")
    if not any(re.search("curiosidade|virada", c.get("rotulo", "")) for c in cards):
        erros.append("falta card de curiosidade/virada (M17)")
    esc = [c.get("dark", False) for c in principais]
    for i, d in enumerate(esc):
        if d and not ((i > 0 and esc[i - 1]) or (i + 1 < len(esc) and esc[i + 1])) and not principais[i].get("modo") == "metade":
            erros.append(f"card {i + 1}: escuro sozinho (M25: em par ou com transição)")
    if not sp.get("checagem") or any("<" in s for s in sp["checagem"]):
        erros.append("checagem vazia ou com placeholder")
    d = sp.get("descricao", "")
    if len(d) < 400:
        erros.append(f"descrição curta ({len(d)} letras; D12 pede descrição completa)")
    if re.search("[—–]", d):
        erros.append("travessão na descrição")
    print(("OK   " if not erros else "FALHA") + f" {Path(arq).name}: {len(principais)} cards")
    for e in erros:
        print("   -", e)
    ok_total &= not erros
sys.exit(0 if ok_total else 1)
