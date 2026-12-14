# -*- coding: utf-8 -*-
"""Energia (dB RMS, janelas de 50 ms) de cada mic isolado num trecho — pra achar fala atravessada.

  python mics.py --ep ep.json 3917.4 3919.1            todos os mics
  python mics.py --ep ep.json 3917.4 3919.1 FERNANDO NARDON

Leitura: dono da fala ~60-70 dB; silencio/vazamento < ~45 dB. Dois mics > 55 dB ao mesmo tempo = os dois falando
(nao e vazamento) -> nao existe corte limpo ali; mover a borda pro vao em que um deles cai, ou trocar o trecho."""
import subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from eplib import load_ep

ep = load_ep()
args = [a for a in sys.argv[1:] if a != '--ep' and not a.endswith('ep.json')]
a, b = float(args[0]), float(args[1])
want = [x.upper() for x in args[2:]]
bruto = Path(ep['bruto_dir'])
mics = [m for m in ep['mics'] if not want or any(w in m.upper() for w in want)]


def env(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', str(path), '-ac', '1', '-ar', '16000',
                          '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(float); w = 800
    return [20 * np.log10(np.sqrt((x[i:i + w] ** 2).mean()) + 1e-9) for i in range(0, len(x) - w, w)]


E = {m: env(bruto / m) for m in mics}
names = [m.replace('AUDIO ', '').split(' - ')[0][:8] for m in mics]
print('   tempo  ' + '  '.join(f"{n:>8s}" for n in names))
for i in range(min(len(v) for v in E.values())):
    vals = [E[m][i] for m in mics]
    flag = '  <- 2+ falando' if sum(v > 55 for v in vals) >= 2 else ''
    print(f"{a + i * 0.05:8.2f}  " + '  '.join(f"{v:8.1f}" for v in vals) + flag)
