# -*- coding: utf-8 -*-
"""Passo 7 — gera XML FCP7 9:16 (2160x3840, crop multicam) + SRT de cada corte do resolved_*.json no _XML CORTES.

  python gerar_xml.py --ep ep.json resolved_cortes.json [--out <pasta>]

Usa o base.xml de trabalho (pathurl com %23). Nome da sequencia: "CORTE <code> - <nome>"."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from eplib import load_ep, BACKEND, FPS

ep = load_ep()
W = ep['_work']
args = [a for a in sys.argv[1:] if a not in ('--ep', '--out') and not a.endswith('ep.json')]
out_dir = Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else Path(ep['out_dir'])
if '--out' in sys.argv:
    args = [a for a in args if Path(a).resolve() != out_dir.resolve()]
res_path = Path(args[0]) if Path(args[0]).is_absolute() else W / args[0]

sys.path.insert(0, str(BACKEND))
from segment_matcher import MatchedSegment
from silence_remover import SubClip
from xml_generator import generate_cut_xml
from srt_generator import generate_srt

TR = json.load(open(W / 'transcription.json', encoding='utf-8'))
# aglomerado de >=3 palavras com duracao 0 no mesmo instante = colapso do Scribe: fora do SRT
ws = TR['words']; drop = set(); by = {}
for i, w in enumerate(ws):
    if w.get('type') == 'word' and w['end'] - w['start'] < 1e-6:
        by.setdefault(round(w['start'], 3), []).append(i)
for idx in by.values():
    if len(idx) >= 3: drop.update(idx)
TR = dict(TR, words=[w for i, w in enumerate(ws) if i not in drop])

for cut in json.load(open(res_path, encoding='utf-8')):
    name = f"CORTE {ep['code']} - {cut['meta']['nome']}"
    dummies, xml_subs, srt_subs = [], [], []
    for b in cut['blocks']:
        tls, tle, ss, se = b['tl_start'], b['tl_end'], b['src_start'], b['src_end']
        sf, ef = round(tls * FPS), round(tle * FPS)
        xml_subs.append([SubClip(start_seconds=tls, end_seconds=tle, start_frame=sf, end_frame=ef)])
        srt_subs.append([SubClip(start_seconds=ss, end_seconds=se, start_frame=round(ss * FPS), end_frame=round(se * FPS))])
        dummies.append(MatchedSegment(tc_start="", tc_end="", start_seconds=tls, end_seconds=tle, start_frame=sf, end_frame=ef,
                                      matched_text=b['text'][:60], confidence=1.0, mode="hookfirst"))
    ox, os_ = out_dir / f"{cut['slug']}.xml", out_dir / f"{cut['slug']}.srt"
    generate_cut_xml(str(W / 'base.xml'), dummies, xml_subs, str(ox), output_name=name, vertical=True)
    generate_srt(TR, dummies, srt_subs, str(os_))
    print(f"  {ox.name} ({ox.stat().st_size // 1024}KB) + SRT | {name}")
print(f"-> {out_dir}")
