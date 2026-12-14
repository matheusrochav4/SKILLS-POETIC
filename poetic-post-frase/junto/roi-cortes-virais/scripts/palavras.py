# -*- coding: utf-8 -*-
"""Inspecao do transcript (tempos de FONTE).

  python palavras.py --ep ep.json frases 1400-1425 2190-2215   frases com tempo de inicio
  python palavras.py --ep ep.json palavras 1731-1743           palavra@inicio-fim (achar o vao pro corte)
  python palavras.py --ep ep.json buscar "nunca comprou"        onde a frase aparece (fonte + timeline)
  python palavras.py --ep ep.json tl 23:25                      converte tempo da timeline (txt do ep) -> fonte

Regra de corte: comecar/terminar no VAO entre palavras (fim da anterior .. inicio da proxima).
Vao < 0,05 s ou palavras de duracao 0 empilhadas = suspeita de fala atravessada -> conferir com mics.py."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from eplib import load_ep, words, s2tl, tl2s, norm, mmss

ep = load_ep()
args = [a for a in sys.argv[1:] if a != '--ep' and not a.endswith('ep.json')]
mode, rest = args[0], args[1:]
WS = words(ep)

if mode == 'frases':
    for r in rest:
        a, b = map(float, r.split('-'))
        line, t0 = [], None
        for w in WS:
            if not (a <= w['start'] <= b): continue
            if t0 is None: t0 = w['start']
            line.append(w['text'])
            if re.search(r'[.?!]$', w['text']) or len(line) > 24:
                print(f"{t0:8.2f}  {' '.join(line)}"); line, t0 = [], None
        if line: print(f"{t0:8.2f}  {' '.join(line)}")
        print('-' * 40)
elif mode == 'palavras':
    for r in rest:
        a, b = map(float, r.split('-'))
        print('  ' + ' '.join(f"{w['text']}@{w['start']:.2f}-{w['end']:.2f}" for w in WS if a <= w['start'] <= b))
        print('-' * 40)
elif mode == 'buscar':
    p = norm(' '.join(rest)).split(); n = len(p)
    NW = [norm(w['text']) for w in WS]
    for i in range(len(WS) - n + 1):
        if sum(1 for x, y in zip(p, NW[i:i + n]) if x == y or x in y) / n >= 0.8:
            tl = s2tl(ep, WS[i]['start'])
            ctx = ' '.join(w['text'] for w in WS[max(0, i - 4):i + n + 8])
            print(f"src {WS[i]['start']:8.2f} ({mmss(WS[i]['start'])})  tl {mmss(tl) if tl is not None else '--'}  | {ctx}")
elif mode == 'tl':
    for r in rest:
        parts = [float(x) for x in r.split(':')]
        sec = parts[-1] + 60 * parts[-2] + (3600 * parts[-3] if len(parts) > 2 else 0)
        print(f"tl {r} -> src {tl2s(ep, sec):.2f}")
