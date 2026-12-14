# -*- coding: utf-8 -*-
"""Passo 2 — transcreve o Stereo Mix (ElevenLabs Scribe) e gera transcript_labeled.txt por falante.

  EL_KEY=sk_... python transcrever.py --ep <trabalho>/ep.json        (transcreve + rotula)
  python transcrever.py --ep <trabalho>/ep.json --so-rotular          (reusa transcription.json)

Chave: EL_KEY (inline no comando) ou ELEVENLABS_API_KEY. Tem que comecar com 'sk_' (hex de 64 = ID, nao serve).
Nunca gravar a chave em arquivo."""
import json, os, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from eplib import load_ep, BACKEND, mmss

ep = load_ep()
W = ep['_work']

if '--so-rotular' not in sys.argv and not (W / 'transcription.json').exists():
    key = os.environ.get('EL_KEY') or os.environ.get('ELEVENLABS_API_KEY', '')
    if not key.startswith('sk_'):
        raise SystemExit("Chave ElevenLabs ausente ou no formato errado (precisa comecar com sk_). "
                         "Use a sua chave do ElevenLabs: rode com EL_KEY=sk_... inline (ou defina ELEVENLABS_API_KEY).")
    import truststore; truststore.inject_into_ssl()   # proxy corporativo inspeciona TLS
    sys.path.insert(0, str(BACKEND))
    from transcriber import transcribe_with_elevenlabs
    tr = transcribe_with_elevenlabs(str(W / 'stereo_mix_16k.wav'), key, language='pt')
    json.dump(tr, open(W / 'transcription.json', 'w', encoding='utf-8'), ensure_ascii=False)
    ws = [w for w in tr['words'] if w.get('type', 'word') == 'word']
    print(f"transcricao OK: {len(ws)} palavras, {ws[-1]['end']/60:.1f} min")

# ---- transcript rotulado por falante (diarizacao do XML base, dominio de fonte)
tr = json.load(open(W / 'transcription.json', encoding='utf-8'))
tk = tr['words']
segs = json.load(open(W / 'offset_map.json', encoding='utf-8'))
dsegs = []
if ep.get('diarization'):
    d = json.load(open(ep['diarization'], encoding='utf-8'))
    dsegs = d.get('segments', d) if isinstance(d, dict) else d
LAB = ep.get('labels', {})


def s2tl(src):
    for s in segs:
        if s['srcIn'] - 0.05 <= src <= s['srcOut'] + 0.05:
            return src - s['srcIn'] + s['tlStart']
    return None


def spk_at(src):
    for d in dsegs:
        a = d.get('start_master', d.get('start', 0)); b = d.get('end_master', d.get('end', 0))
        if a <= src < b:
            return LAB.get(d.get('camera_label', '?'), '?')
    return '?'


lines, cur = [], None
for w in tk:
    if w.get('type', 'word') == 'word':
        spk = spk_at((w['start'] + w['end']) / 2)
        if s2tl(w['start']) is None:
            spk = 'FORA-DA-BASE'
    else:
        spk = cur['spk'] if cur else '?'
    if cur and cur['spk'] == spk:
        cur['raw'] += w['text']; cur['end'] = w['end']
    else:
        if cur: lines.append(cur)
        cur = {'spk': spk, 'start': w['start'], 'end': w['end'], 'raw': w['text']}
if cur: lines.append(cur)

out = []
for ln in lines:
    txt = re.sub(r'\s+', ' ', ln['raw']).strip()
    if not txt: continue
    tl = s2tl(ln['start'])
    out.append(f"[src {mmss(ln['start'])}-{mmss(ln['end'])}{' tl ' + mmss(tl) if tl is not None else ''} | {ln['spk']}] {txt}")
p = W / 'transcript_labeled.txt'
p.write_text('\n\n'.join(out), encoding='utf-8')
wc = Counter()
for ln in lines: wc[ln['spk']] += len(ln['raw'].split())
blobs = [(w['start'], w['end']) for w in tk if w.get('type') == 'audio_event' and w['end'] - w['start'] > 3]
print(f"palavras por falante: {dict(wc)}")
print(f"blobs audio_event >3s (risada engole fala): {len(blobs)}")
print(f"{len(out)} turnos -> {p} ({p.stat().st_size // 1024}KB)")
