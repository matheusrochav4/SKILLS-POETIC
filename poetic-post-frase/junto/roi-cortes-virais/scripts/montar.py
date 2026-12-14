# -*- coding: utf-8 -*-
"""Passo 5 — monta os cortes 9:16 a partir de um cortes.json (blocos verbatim, tempo de FONTE).

  python montar.py --ep ep.json cortes.json [01 03]        (opcional: so alguns cortes)

cortes.json:
{"cortes": [
  {"n": "01", "nome": "So o caixa da Havan da 1 bilhao por ano",
   "arquetipo": "1 Choque + 2 Utilidade", "teto": "universal (Havan, Magalu)",
   "gancho": "marca de massa + numero",
   "rationale": "choque com utilidade. ABRE ... A PROVA ... FECHO ...",   # declarar choque/utilidade/identidade; nao usar 'proposito'
   "headlines": ["SÓ O CAIXA DA HAVAN DÁ 1 BILHÃO POR ANO", "...5 no total"],
   "blocos": [ {"ancora": "a Havan Brilhando, abrindo", "fim": "abrindo a 200 lojas", "hint": [3628, 3636], "papel": "HOOK"},
               {"src": [3658.90, 3665.50], "papel": "HOOK"},          # corte no vao exato
               ... ]}
]}
Saida: resolved_<arquivo>.json, candidates_<arquivo>.json e briefings/*.md/.txt no _XML CORTES."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from eplib import load_ep, cut, resolve_block, slug, mmss, tc_ndf, toks

ep = load_ep()
args = [a for a in sys.argv[1:] if a != '--ep' and not a.endswith('ep.json')]
spec_path = Path(args[0]).resolve(); only = set(args[1:])
spec = json.load(open(spec_path, encoding='utf-8'))
tag = spec_path.stem
out_dir = Path(ep['out_dir']); bf = out_dir / 'briefings'; bf.mkdir(parents=True, exist_ok=True)

zero = {}
for w in toks(ep):
    if w.get('type') == 'word' and w['end'] - w['start'] < 1e-6:
        zero.setdefault(round(w['start'], 2), []).append(w)
DEITICO = re.compile(r"^(e|mas|porque|entao|então|dai|daí|ai|aí|isso|esse|essa|ele|ela|eles|elas|tipo|só|so)\b", re.I)


def briefing(c, blocks, dur):
    soma = " + ".join(f"b{i+1} {b['dur']:.0f}s" for i, b in enumerate(blocks))
    L = [f"# CORTE {c['n']} — {c['nome']}", "", f"Arquétipo: {c.get('arquetipo','')}  ·  Teto: {c.get('teto','')}",
         f"Tipo de gancho: {c.get('gancho','')}", f"Duração real (soma dos blocos): {mmss(dur)}  [{soma}]",
         f"Montagem: {c.get('rationale','')}", "", "---", "", "## CONTEÚDO (blocos verbatim, ordem de montagem)", ""]
    for i, b in enumerate(blocks):
        L += [f"Bloco {i+1}{' — ' + b['papel'] if b.get('papel') else ''}:", "", f"{tc_ndf(b['tl_start'])} - {tc_ndf(b['tl_end'])}",
              "", f"Fala: {b['text']}", ""]
        if i < len(blocks) - 1: L += ["___", ""]
    L += ["---", "", "## 5 SUGESTÕES DE HEADLINE FIXA", ""] + [f"{k}. {h}" for k, h in enumerate(c.get('headlines', []), 1)]
    return "\n".join(L)


resolved, cands = [], []
for c in spec['cortes']:
    if only and c['n'] not in only: continue
    blocks = []
    try:
        for b in c['blocos']:
            blk = cut(ep, *b['src']) if 'src' in b else resolve_block(ep, b['ancora'], b['fim'], *b['hint'])
            blk['papel'] = b.get('papel', '')
            blocks.append(blk)
    except Exception as ex:
        print(f"\n{c['n']} ERRO: {ex}"); continue
    dur = sum(b['dur'] for b in blocks)
    sl = f"corte-{c['n']}-{slug(c['nome'])}"
    body = briefing(c, blocks, dur)
    (bf / f"{sl}.md").write_text(body, encoding='utf-8'); (bf / f"{sl}.txt").write_text(body, encoding='utf-8')
    st = 'OK' if 60 <= dur <= 90 else ('CURTO' if dur < 60 else 'LONGO')
    print(f"\nCORTE {c['n']} — {c['nome']}  {mmss(dur)} ({dur:.1f}s) {st}  {len(blocks)} blocos")
    for i, b in enumerate(blocks, 1):
        warn = []
        if re.search(r'\w(--|-)(\s|$)', b['text']): warn.append('palavra truncada')
        if i == 1 and DEITICO.match(b['text'].strip('"\'')): warn.append('HOOK abre com deitico/conector (gate de montagem da FATAL)')
        if any(b['src_start'] - 0.3 <= k <= b['src_end'] + 0.3 and len(v) >= 2 for k, v in zero.items()): warn.append('palavras duracao 0 perto da borda')
        print(f"  {i:2d}. {b['papel']:<8s} [{b['dur']:4.1f}s src {b['src_start']:.2f}] {b['text']}" + (f"   !! {'; '.join(warn)}" if warn else ''))
    if any(h.find('—') >= 0 for h in c.get('headlines', [])): print("  !! headline com travessao (proibido em texto publicado)")
    if not re.search(r'choque|utilidade|identidade', c.get('rationale', ''), re.I): print("  !! rationale sem arquetipo declarado (choque/utilidade/identidade)")
    if 'proposito' in c.get('rationale', '').lower() or 'propósito' in c.get('rationale', '').lower(): print("  !! 'proposito' no rationale derruba o tema no scorer")
    meta = {k: v for k, v in c.items() if k != 'blocos'}
    resolved.append(dict(meta=meta, kind='reels', slug=sl,
                         blocks=[{k: b[k] for k in ('src_start', 'src_end', 'tl_start', 'tl_end', 'dur', 'text')} for b in blocks], dur=dur))
    cands.append({'id': c['n'], 'title': c['nome'], 'format': 'reels', 'headline': (c.get('headlines') or [''])[0],
                  'rationale': 'ARQUETIPO: ' + c.get('rationale', ''),
                  'segments': [{'text_start': b['text'][:90], 'text_end': b['text'][-70:], 'tc_start_sec': b['src_start'], 'tc_end_sec': b['src_end'],
                                'role': 'hook' if i == 0 else ('fim' if i == len(blocks) - 1 else 'prova')} for i, b in enumerate(blocks)]})

W = ep['_work']
json.dump(resolved, open(W / f'resolved_{tag}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'cuts': cands}, open(W / f'candidates_{tag}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"\n-> {W / f'resolved_{tag}.json'}  (briefings em {bf})")
