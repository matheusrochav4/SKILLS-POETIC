# -*- coding: utf-8 -*-
"""Passo 1 — prepara a pasta de trabalho de um episodio ROI e grava o ep.json.

  python setup_ep.py "G:\\...\\ROI #NNN - NOME" [--base <xml>] [--code RH367] [--host FERNANDO]

Faz: acha brutos/XML base/diarizacao, deriva codigo e rotulos dos mics, cria base.xml de trabalho
('#' cru no pathurl -> %23), offset map do Stereo Mix, WAV 16k mono e localiza a intro gravada do host
(trecho do inicio da timeline que vem do fim da gravacao). Nao sobrescreve transcricao existente."""
import json, re, subprocess, sys, xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from eplib import FPS, WORK_ROOT


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


ep_dir = Path(sys.argv[1])
assert ep_dir.is_dir(), f"pasta do episodio nao existe: {ep_dir}"
bruto = next(p for p in ep_dir.iterdir() if p.is_dir() and p.name.upper().startswith('01_BRUTO'))
apoio = next(p for p in ep_dir.iterdir() if p.is_dir() and p.name.upper().startswith('06_APOIO'))
xml_base_dir = next(p for p in apoio.iterdir() if p.is_dir() and p.name.upper().startswith('_XML BASE'))
cortes_dir = next((p for p in apoio.iterdir() if p.is_dir() and p.name.upper().startswith('_XML CORTES')), None)
if cortes_dir is None:
    cortes_dir = apoio / '_XML CORTES'
    cortes_dir.mkdir()

code = arg('--code') or re.search(r'RH\s*(\d{3,4})', bruto.name, re.I).group(0).replace(' ', '').upper()
host = arg('--host', 'FERNANDO')

if arg('--base'):
    base = Path(arg('--base'))
else:
    cands = [p for p in xml_base_dir.glob('*.xml')]
    assert cands, f"nenhum XML em {xml_base_dir}"
    v2 = [p for p in cands if re.search(r'_V\d+\.xml$', p.name, re.I)]
    base = max(v2 or cands, key=lambda p: p.stat().st_mtime)
diar = next(iter(sorted(xml_base_dir.glob('*diarization*.json'))), None)

stereo = next(p for p in bruto.glob('*.wav') if 'stereo mix' in p.name.lower())
mics = sorted(p.name for p in bruto.glob('AUDIO *.wav'))
labels = {}
if diar:
    d = json.load(open(diar, encoding='utf-8'))
    for s in (d.get('segments', d) if isinstance(d, dict) else d):
        lab = s.get('camera_label', '?')
        labels[lab] = lab.replace('AUDIO ', '').strip() if lab.startswith('AUDIO ') else lab

work = WORK_ROOT / code.lower()
work.mkdir(exist_ok=True)

# base.xml de trabalho: '#' cru no pathurl vira fragmento de URL e o Premiere le o caminho so ate ali
x = base.read_text(encoding='utf-8')
n_fix = 0
def _fix(m):
    global n_fix
    if '#' in m.group(1):
        n_fix += 1
    return '<pathurl>' + m.group(1).replace('#', '%23') + '</pathurl>'
x = re.sub(r'<pathurl>([^<]+)</pathurl>', _fix, x)
(work / 'base.xml').write_text(x, encoding='utf-8')

# offset map do Stereo Mix (tl = src - srcIn + tlStart)
root = ET.fromstring(x)
seq = root.find('.//sequence')
fp = {fe.get('id'): fe.find('pathurl').text for fe in root.iter('file')
      if fe.get('id') and fe.find('pathurl') is not None and fe.find('pathurl').text}
by = defaultdict(list)
for audio in root.iter('audio'):
    for ci in audio.iter('clipitem'):
        def gi(t):
            e = ci.find(t)
            return int(e.text) if (e is not None and e.text and e.text.lstrip('-').isdigit()) else None
        st, en, i, o = gi('start'), gi('end'), gi('in'), gi('out')
        fe = ci.find('file'); pu = None
        if fe is not None:
            p = fe.find('pathurl'); pu = p.text if (p is not None and p.text) else fp.get(fe.get('id'))
        if None in (st, en, i, o) or st < 0:
            continue
        by[(pu or '?').split('/')[-1].lower().replace('%20', ' ')].append((st, en, i, o))
key = [k for k in by if 'stereo mix' in k]
assert key, "Stereo Mix nao achado no XML base"
segs = []
for st, en, i, o in sorted(by[key[0]]):
    tlS, tlE, sS, sE = st / FPS, en / FPS, i / FPS, o / FPS
    if segs and abs(tlS - segs[-1]['tlEnd']) < 0.05 and abs((sS - tlS) - (segs[-1]['srcIn'] - segs[-1]['tlStart'])) < 0.05:
        segs[-1]['tlEnd'] = tlE; segs[-1]['srcOut'] = sE; continue
    segs.append({'tlStart': tlS, 'tlEnd': tlE, 'srcIn': sS, 'srcOut': sE})
json.dump(segs, open(work / 'offset_map.json', 'w'), indent=1)

# intro do host = 1o segmento da timeline que vem do fim da gravacao (gravada depois e colocada no inicio)
intro = None
if len(segs) > 1 and segs[0]['tlStart'] < 1 and segs[0]['srcIn'] > max(s['srcIn'] for s in segs[1:]):
    intro = [round(segs[0]['srcIn'], 3), round(segs[0]['srcOut'], 3)]

wav = work / 'stereo_mix_16k.wav'
if not wav.exists():
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(stereo), '-ac', '1', '-ar', '16000', str(wav)], check=True)

ep = {
    'code': code, 'host': host, 'ep_dir': str(ep_dir), 'bruto_dir': str(bruto), 'base_xml_original': str(base),
    'diarization': str(diar) if diar else None, 'out_dir': str(cortes_dir), 'stereo_mix': str(stereo),
    'mics': mics, 'labels': labels, 'intro_src': intro, 'sequence_base': seq.find('name').text,
}
json.dump(ep, open(work / 'ep.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print(f"episodio  : {code}  ({ep_dir.name})")
print(f"XML base  : {base.name}   ('#'->%23 em {n_fix} pathurls)")
print(f"diarizacao: {diar.name if diar else 'NAO ACHADA'}  rotulos={labels}")
print(f"mics      : {mics}")
print(f"offsets   : " + " | ".join(f"tl {s['tlStart']:.1f}-{s['tlEnd']:.1f} <- src {s['srcIn']:.1f} (off {s['srcIn']-s['tlStart']:+.1f})" for s in segs[:4]))
print(f"intro host: {'src %.2f-%.2f (%.1fs)' % (intro[0], intro[1], intro[1]-intro[0]) if intro else 'nao detectada (ver XML base)'}")
print(f"saida XML : {cortes_dir}")
print(f"trabalho  : {work}  -> ep.json")
print("transcricao:", "JA EXISTE (reuso)" if (work / 'transcription.json').exists() else "falta -> rodar transcrever.py")
