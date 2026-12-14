# -*- coding: utf-8 -*-
"""pontuar_potencial.py v1.0.0 — scorecard de FORÇA viral por Reel (gates do potencial-viral-1M.md).

Complementa o analisar_reels.py (que valida FORMA/estrutura): este script mede o
potencial estatístico do hook e do corte contra os índices derivados dos 71 cortes
reais (dataset SKILL BRAGA). Score 0-100:
  >=70 candidato a 1M | 40-69 portfólio (teto médio) | <40 reescrever hook/descartar.

Uso:
  python pontuar_potencial.py --candidates <candidates_input.json> [--transcription <transcription.json>] [--out <report.md>]

Aditivo e informativo: exit 0 sempre. Não bloqueia o loop do analisar_reels.
"""
from __future__ import annotations
import argparse, json, re, sys, unicodedata
from pathlib import Path

__version__ = "1.0.0"

# ---------------- léxicos (derivados do dataset dos 71 + hooks vencedores conhecidos) ----------------
FAMOSOS = [
    'mcdonald', 'coca', 'cariani', 'elon', 'musk', 'china', 'starbucks', 'nubank', 'ifood',
    'magalu', 'faria lima', 'hormozi', 'jordan', 'cristiano ronaldo', 'cr7', 'messi', 'neymar',
    'apple', 'google', 'facebook', 'meta ', 'amazon', 'tesla', 'porsche', 'ferrari', 'rolex',
    'mrbeast', 'mr beast', 'casimiro', 'flow', 'podpah', 'red bull', 'temu', 'shein', 'tiktok',
    'instagram', 'youtube', 'zuckerberg', 'mosseri', 'sam altman', 'chatgpt', 'openai', 'canva',
    'g4', 'fgv', 'endeavor', 'harvard', 'disney', 'netflix', 'globo', 'silvio santos', 'virginia',
    'whindersson', 'anitta', 'havan', 'luciano hang', 'xp ', 'btg', 'itau', 'bradesco',
    'americanas', 'estados unidos', 'eua', 'kim kardashian', 'gary vee', 'toguro', 'thiago nigro',
    'bilionario', 'bilionaria', 'trilionario', 'klarna', 'insider', 'reserva', 'cimed', 'heinz',
    'burger king', 'growth', 'v4 ', 'contabilizei', 'iguatemi', 'arezzo',
    'rappi', 'kanui', 'dafiti', 'netshoes', 'centauro', 'nintendo', 'zelda', 'pokemon',
    'uber', '99', 'coco bambu', 'paul graham', 'y combinator', 'unicamp', 'usp',
    'bank of america', 'airbnb', 'brian chesky', 'nubank', 'infomoney', 'exame', 'sebrae', # politica/eleicoes (RH365): nomes publicos de maior reconhecimento no pais
           ' lula', 'bolsonaro', 'flavio bolsonaro', ' flavio', 'tarcisio', 'alexandre de moraes', 'moraes', 'stf', 'zema', 'haddad',
           'pablo marcal', 'trump', 'casas bahia', 'assai', 'cnn', 'polymarket',
]
NUM_EXTENSO = [
    'mil', 'milhao', 'milhoes', 'bilhao', 'bilhoes', 'cem ', 'duzentos', 'trezentos', 'quinhentos',
    'noventa', 'oitenta', 'setenta', 'sessenta', 'cinquenta', 'quarenta', 'trinta', 'vinte',
    'por cento', 'reais', 'dolar', 'dolares', ' anos', 'x1', '6x1',
    # frações (RH362 Split V2, 2026-12-08: "o caixa das empresas vai sumir em um terço" zerava a âncora)
    'um terco', 'dois tercos', 'metade', 'um quarto', 'tres quartos',
    # frameworks numerados (marcadores do criterios: "tem três sinais", "cinco fases")
    'cinco fases', 'tres coisas', 'dois tipos', 'tres sinais', 'quatro perguntas',
    'cinco passos', 'tres passos', 'tres fases', 'quatro coisas', 'cinco coisas',
]
POLEMICA = [
    'burrice', 'burro', 'cagada', 'merda', 'bosta', 'mentira', 'golpe', 'fraude', 'morrer',
    'matar', 'matou', 'matando', 'destruiu', 'quebrou', 'quebrar', 'falencia', 'feio', 'gordo',
    'obeso', 'pobre', 'fracassado', 'demiti', 'demitir', 'proibido', 'nunca mais', 'acabou',
    'o fim d', 'fim do', 'fim da', 'inimigo', 'tiro no pe', 'armadilha', 'vaidade', 'amador',
    'preju', 'esquerdista', 'exausto', 'enfia no', 'caralho', 'tabu', 'ilegal', 'crime',
]
PREDICAO = [r'daqui (a )?\d+', r'daqui (a )?(dez|vinte|cinco|tres|quatro)', r'em \d+ anos', r'ate 20\d\d', r'nao vai (mais )?existir']
ABSTRATO_PAT = [
    r'^(eu acho que|a gente |as pessoas |todo mundo |tem uma |existe uma |o que acontece|quando (voce|a gente)|entao |tipo |na verdade|o problema e)',
    r'^(o|a) [a-z]+ (e|sao) (uma|um|o|a) ',   # "o X é uma coisa que..."
    r'^(nem todo|se voce acha)',
]
TEMA_UNIVERSAL = ['china', 'eua', 'estados unidos', 'geopolit', 'gordo', 'obeso', 'feio', 'bonit',
                  'aparencia', 'salario', 'quanto ganha', 'bilionario', 'escala 6x1', 'imposto',
                  'aposentad', 'presidente', 'guerra', 'copa do mundo', 'bariatrica']
TEMA_CHAO = ['mindset', 'proposito', 'autoconhecimento', 'gratidao', 'voce usa ia errado',
             'produtividade pessoal', 'gloria', 'jornada do heroi']

def norm(s: str) -> str:
    s = s.lower()
    s = unicodedata.normalize('NFD', s)
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')

def expand_hook(text_start: str, transcription_words, seconds: float = 6.0) -> str:
    """Se tiver transcrição word-level, expande o hook do text_start pros ~6s reais falados."""
    if not transcription_words or not text_start:
        return text_start or ''
    tgt = norm(text_start).split()[:6]
    n = len(tgt)
    words = transcription_words
    for i in range(len(words) - n + 1):
        win = [norm(words[j].get('text', '')) for j in range(i, i + n)]
        if sum(1 for a, b in zip(tgt, win) if a == b or a in b or b in a) >= max(2, n - 1):
            t0 = words[i].get('start', 0)
            out = []
            for w in words[i:]:
                if w.get('start', 0) - t0 > seconds:
                    break
                out.append(w.get('text', ''))
            return ' '.join(out)
    return text_start

def classify_hook(hook: str) -> dict:
    n = norm(hook)
    anchors = []
    if re.search(r'\d', hook):
        anchors.append(('numero', 35))
    if any(x in n for x in NUM_EXTENSO):
        anchors.append(('numero-extenso', 35))
    if any(f in n for f in FAMOSOS):
        anchors.append(('famoso', 40))
    if any(p in n for p in POLEMICA):
        anchors.append(('polemica', 30))
    if any(re.search(p, n) for p in PREDICAO):
        anchors.append(('predicao-prazo', 35))
    abstrato = any(re.match(p, n) for p in ABSTRATO_PAT)
    return {'anchors': anchors, 'abstrato': abstrato, 'pergunta': '?' in hook}

def classify_tema(cut_text: str, rationale: str) -> tuple[str, int]:
    n = norm(cut_text + ' ' + (rationale or ''))
    if any(t in n for t in TEMA_UNIVERSAL):
        return 'universal', 20
    if any(t in n for t in TEMA_CHAO):
        return 'chao', 0
    # heurística: cifra pessoal / case famoso = médio
    if re.search(r'\d', n) or any(f in n for f in FAMOSOS):
        return 'medio', 12
    return 'nicho', 5

def classify_arquetipo(rationale: str) -> tuple[str, int]:
    n = norm(rationale or '')
    if 'choque' in n:
        return 'choque', 15
    if 'utilidade' in n or 'aula' in n:
        return 'utilidade', 8
    if 'identidade' in n:
        return 'identidade', 8
    return 'nao-declarado', 0

def score_cut(cut: dict, words) -> dict:
    segs = cut.get('segments', [])
    text_start = segs[0].get('text_start', '') if segs else ''
    hook = expand_hook(text_start, words)
    hc = classify_hook(hook)
    anchor_pts = max((p for _, p in hc['anchors']), default=0)
    full_text = ' '.join((s.get('text_start', '') + ' ' + s.get('text_end', '')) for s in segs)
    tema, tema_pts = classify_tema(full_text, cut.get('rationale', ''))
    arq, arq_pts = classify_arquetipo(cut.get('rationale', ''))
    abre_pts = 0 if hc['abstrato'] else 10
    # densidade: >=2 âncoras no corte inteiro
    fc = classify_hook(full_text)
    dens_pts = 15 if len(fc['anchors']) >= 2 else (8 if len(fc['anchors']) == 1 else 0)
    total = anchor_pts + tema_pts + arq_pts + abre_pts + dens_pts
    verdict = 'CANDIDATO-1M' if total >= 70 else ('PORTFOLIO' if total >= 40 else 'REESCREVER-HOOK')
    return {
        'title': cut.get('title', '?'),
        'hook': hook[:140],
        'anchors': [a for a, _ in hc['anchors']],
        'abstrato': hc['abstrato'],
        'tema': tema, 'arquetipo': arq,
        'pts': {'ancora': anchor_pts, 'tema': tema_pts, 'arquetipo': arq_pts,
                'abertura': abre_pts, 'densidade': dens_pts},
        'score': total, 'verdict': verdict,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--candidates', required=True)
    ap.add_argument('--transcription', default=None)
    ap.add_argument('--out', default=None)
    args = ap.parse_args()

    data = json.load(open(args.candidates, encoding='utf-8'))
    cuts = data if isinstance(data, list) else data.get('cuts', [])
    reels = [c for c in cuts if c.get('format', 'reels') == 'reels']
    words = None
    if args.transcription:
        tr = json.load(open(args.transcription, encoding='utf-8'))
        words = [w for w in tr.get('words', []) if w.get('type', 'word') == 'word']

    results = [score_cut(c, words) for c in reels]
    results_sorted = sorted(results, key=lambda r: -r['score'])

    lines = [f"# Potencial viral — scorecard ({Path(args.candidates).name})", '',
             '| Score | Verdict | Corte | Âncoras | Tema | Arquétipo |', '|---|---|---|---|---|---|']
    for r in results_sorted:
        lines.append(f"| {r['score']} | {r['verdict']} | {r['title'][:45]} | "
                     f"{','.join(r['anchors']) or '—'} | {r['tema']} | {r['arquetipo']} |")
    lines.append('')
    for r in results_sorted:
        lines.append(f"## {r['title']}  —  {r['score']} ({r['verdict']})")
        lines.append(f"- Hook: \"{r['hook']}\"")
        lines.append(f"- Pontos: {r['pts']}")
        if r['verdict'] == 'REESCREVER-HOOK':
            tips = []
            if not r['anchors']:
                tips.append('procurar cifra/nome famoso/polêmica a ±60s do trecho e deslocar pro segmento 1 (C-A-B)')
            if r['abstrato']:
                tips.append('abertura abstrata (0% nos vencedores) — cortar o conceito, abrir na frase concreta')
            if r['arquetipo'] == 'nao-declarado':
                tips.append('declarar arquétipo (choque/utilidade/identidade) no rationale')
            lines.append(f"- ⚠ Ações: {'; '.join(tips)}")
        lines.append('')

    n1m = sum(1 for r in results if r['verdict'] == 'CANDIDATO-1M')
    nrew = sum(1 for r in results if r['verdict'] == 'REESCREVER-HOOK')
    summary = (f"{len(results)} reels | {n1m} candidato(s) a 1M | "
               f"{len(results)-n1m-nrew} portfólio | {nrew} reescrever hook")
    lines.insert(1, f"\n**{summary}**\n")
    report = '\n'.join(lines)

    if args.out:
        Path(args.out).write_text(report, encoding='utf-8')
        print(f"report: {args.out}")
    print(summary)
    for r in results_sorted:
        print(f"  {r['score']:>3} {r['verdict']:<15} {r['title'][:60]}")
    if n1m == 0:
        print("\n! Nenhum candidato a 1M neste episodio — garimpar 1-2 bombas universais (cifra pessoal, tabu, predicao com prazo) antes de fechar a curadoria.")
    sys.exit(0)

if __name__ == '__main__':
    main()
