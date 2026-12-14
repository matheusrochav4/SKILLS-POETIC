# -*- coding: utf-8 -*-
"""verificar_montagem.py v1.0.0 — valida a NARRATIVA MONTADA de cada corte (Fase D.8).

Ataca as 3 falhas históricas relatadas nas entregas:
  1. hook que não faz sentido isolado (dêitico órfão: "esse cara", "isso aí" sem antecedente NO corte)
  2. desenvolvimento sem contexto (junção hook→seg2 nunca auditada; seg abre pressupondo algo de fora)
  3. corte que é RECORTE (1 bloco contíguo) e não MONTAGEM (costura multi-timecode)

Diferente do analisar_reels.py (metadados) e do pontuar_potencial.py (força do hook),
este script olha o TEXTO REAL da transcrição dentro de cada segmento e IMPRIME as
junções para revisão obrigatória — o curador tem que LER o que o viewer vai ouvir.

Uso:
  python verificar_montagem.py --cuts <candidates.json|cuts.json> --transcription <transcription.json> [--out <report.md>]

Exit: 1 se houver FATAL (dêitico órfão no hook / segmento vazio), 0 caso contrário.
"""
from __future__ import annotations
import argparse, json, re, sys, unicodedata
from pathlib import Path

__version__ = "1.0.0"
FPS = 30000.0 / 1001.0

DEITICOS = {'esse', 'essa', 'isso', 'esses', 'essas', 'disso', 'nisso', 'daí', 'dai',
            'ele', 'ela', 'eles', 'elas', 'dele', 'dela', 'nisso', 'nesse', 'nessa', 'aí', 'ai'}
CONECTORES_ABERTURA = {'e', 'então', 'entao', 'mas', 'porque', 'aí', 'ai', 'ou', 'tipo', 'só', 'so', 'agora'}
CONTIG_GAP_S = 5.0  # segmentos com gap menor que isso são considerados contíguos

def norm(s: str) -> str:
    s = s.lower()
    s = unicodedata.normalize('NFD', s)
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')

def tc_to_sec(tc: str) -> float | None:
    if not tc:
        return None
    p = tc.replace(';', ':').split(':')
    try:
        if len(p) == 4:
            h, m, s, f = (int(x) for x in p)
            return (h * 3600 + m * 60 + s) + f / FPS
        if len(p) == 3:
            h, m, s = (int(x) for x in p)
            return h * 3600 + m * 60 + s
    except ValueError:
        return None
    return None

def seg_bounds(seg: dict):
    a = seg.get('tc_start_sec')
    b = seg.get('tc_end_sec')
    if a is None:
        a = tc_to_sec(seg.get('tc_start', ''))
    if b is None:
        b = tc_to_sec(seg.get('tc_end', ''))
    return a, b

def inner_text(words, a: float, b: float) -> list[str]:
    return [w['text'] for w in words
            if w.get('start') is not None and a - 0.05 <= w['start'] and w.get('end', 0) <= b + 0.05]

def has_antecedent(tokens_before: list[str]) -> bool:
    """Heurística: existe nome próprio/entidade nos tokens anteriores do corte?"""
    joined = ' '.join(tokens_before)
    # palavra capitalizada fora de início de frase, ou dígito (cifra), aproximam antecedente
    if re.search(r'(?<![.!?]\s)(?<!^)\b[A-ZÀ-Ü][a-zà-ü]{2,}', joined):
        return True
    if re.search(r'\d', joined):
        return True
    return False

def analyze_cut(cut: dict, words) -> dict:
    issues = []       # (level, code, msg)
    junctions = []    # (i, tail_text, head_text, flag)
    segs = cut.get('segments', [])
    inners = []
    prev_tokens: list[str] = []

    for i, seg in enumerate(segs):
        a, b = seg_bounds(seg)
        if a is None or b is None:
            issues.append(('WARN', 'SEM_TC', f'seg {i+1} sem timecode resolvido — rodar find_timestamps antes'))
            inners.append([])
            continue
        toks = inner_text(words, a, b)
        inners.append(toks)
        if not toks:
            issues.append(('FATAL', 'SEG_VAZIO', f'seg {i+1}: nenhum texto no intervalo {a:.1f}-{b:.1f}s (TC errado?)'))
            continue

        head8 = [norm(t).strip('.,!?";:()') for t in toks[:8]]
        # 1) dêitico órfão
        deit = [t for t in head8[:5] if t in DEITICOS]
        if deit and not has_antecedent(prev_tokens):
            level = 'FATAL' if i == 0 else 'WARN'
            alvo = 'HOOK' if i == 0 else f'seg {i+1}'
            issues.append((level, 'DEITICO_ORFAO',
                           f'{alvo} abre com "{deit[0]}" sem antecedente no corte — o viewer não sabe do que se trata. '
                           f'Incluir o TC onde o sujeito é nomeado, ou abrir em outra frase.'))
        # 2) conector de continuação abrindo segmento não-hook
        if i > 0 and head8 and head8[0] in CONECTORES_ABERTURA:
            issues.append(('WARN', 'CONECTOR_ABERTURA',
                           f'seg {i+1} abre com conector ("{toks[0]}") — junção pressupõe fala anterior; LER a junção abaixo.'))
        prev_tokens.extend(toks)

    # 3) montagem vs recorte
    n = len([x for x in inners if x])
    bounds = [seg_bounds(s) for s in segs]
    bounds = [x for x in bounds if x[0] is not None]
    contiguous = True
    ordered = sorted(bounds)
    for (a1, b1), (a2, b2) in zip(ordered, ordered[1:]):
        if a2 - b1 > CONTIG_GAP_S:
            contiguous = False
            break
    if n <= 1:
        issues.append(('INFO', 'MONO_BLOCO', 'corte de 1 segmento = recorte, não montagem — cabe setup/prova de outro TC?'))
    elif contiguous:
        issues.append(('INFO', 'TUDO_CONTIGUO', f'{n} segmentos todos contíguos (<{CONTIG_GAP_S:.0f}s de gap) — sem costura deliberada; procurar prova temporal distante ou punchline deslocada.'))

    # 4) junções para revisão obrigatória
    for i in range(len(inners) - 1):
        if not inners[i] or not inners[i + 1]:
            continue
        tail = ' '.join(inners[i][-8:])
        head = ' '.join(inners[i + 1][:8])
        flag = ''
        h0 = norm(inners[i + 1][0]).strip('.,!?";:')
        if h0 in CONECTORES_ABERTURA or h0 in DEITICOS:
            flag = ' ⚠'
        junctions.append((i + 1, tail, head, flag))

    return {'title': cut.get('title', '?'), 'issues': issues, 'junctions': junctions, 'n_segs': len(segs)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cuts', required=True)
    ap.add_argument('--transcription', required=True)
    ap.add_argument('--out', default=None)
    ap.add_argument('--formats', default='reels', help='csv de formats a analisar (default: reels)')
    args = ap.parse_args()

    data = json.load(open(args.cuts, encoding='utf-8'))
    cuts = data if isinstance(data, list) else data.get('cuts', [])
    fmts = set(args.formats.split(','))
    cuts = [c for c in cuts if c.get('format', 'reels') in fmts]
    tr = json.load(open(args.transcription, encoding='utf-8'))
    words = [w for w in tr.get('words', []) if w.get('type', 'word') == 'word']

    results = [analyze_cut(c, words) for c in cuts]
    n_fatal = sum(1 for r in results for lv, *_ in r['issues'] if lv == 'FATAL')
    n_warn = sum(1 for r in results for lv, *_ in r['issues'] if lv == 'WARN')

    lines = [f"# Verificação de montagem — {Path(args.cuts).name}", '',
             f"**{len(results)} cortes | {n_fatal} FATAL | {n_warn} WARN** — junções marcadas com ⚠ exigem leitura em voz alta.", '']
    for r in results:
        lines.append(f"## {r['title']}  ({r['n_segs']} segs)")
        for lv, code, msg in r['issues']:
            lines.append(f"- **{lv}** `{code}`: {msg}")
        if not r['issues']:
            lines.append('- limpo')
        if r['junctions']:
            lines.append('')
            lines.append('**Junções (ouvir na cabeça — o viewer escuta isso emendado):**')
            for i, tail, head, flag in r['junctions']:
                lines.append(f'- seg{i}→seg{i+1}{flag}:  “…{tail}”  ➜  “{head}…”')
        lines.append('')
    report = '\n'.join(lines)

    if args.out:
        Path(args.out).write_text(report, encoding='utf-8')
        print(f'report: {args.out}')
    print(f"{len(results)} cortes | FATAL={n_fatal} WARN={n_warn}")
    for r in results:
        worst = 'FATAL' if any(l == 'FATAL' for l, *_ in r['issues']) else ('WARN' if any(l == 'WARN' for l, *_ in r['issues']) else 'ok')
        print(f"  [{worst:5s}] {r['title'][:60]}")
    sys.exit(1 if n_fatal else 0)

if __name__ == '__main__':
    main()
