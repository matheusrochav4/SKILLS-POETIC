# -*- coding: utf-8 -*-
"""Passo 9 — export cru 720x1280 de cada corte, so pra validar o conteudo (sem legenda/headline/CTA).

  python exportar_validacao.py --ep ep.json --quadros                    folha com 1 quadro de cada camera (acertar crop)
  python exportar_validacao.py --ep ep.json resolved_cortes.json          exporta os MP4

Video: proxy da camera de quem fala (diarizacao), recorte 9:16 centrado no rosto (ep.json "crop_x": {"NOME": 0.64}, default
0.5; GERAL = centro). Trecho de outra pessoa < 1,2 s nao troca o plano. Audio: Stereo Mix. Tempo da camera vem dos
clipitems do XML base (cobre episodio com intro/remontagem). Saida: <06_APOIO>/_VALIDACAO 720p - <code>/ e copia local."""
import json, shutil, subprocess, sys, xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from eplib import load_ep, FPS, s2tl

ep = load_ep()
W = ep['_work']
bruto = Path(ep['bruto_dir'])
proxy_dir = next((p for p in bruto.iterdir() if p.is_dir() and 'proxy' in p.name.lower()), None)
crop_x = ep.get('crop_x', {})

# arquivos de camera e segmentos (tl -> src) por camera, lidos do base.xml
root = ET.parse(W / 'base.xml').getroot()
fp = {fe.get('id'): fe.find('pathurl').text for fe in root.iter('file') if fe.get('id') and fe.find('pathurl') is not None and fe.find('pathurl').text}
segs = defaultdict(list)
for vid in root.iter('video'):
    for ci in vid.iter('clipitem'):
        g = lambda t: (int(ci.find(t).text) if ci.find(t) is not None and ci.find(t).text and ci.find(t).text.lstrip('-').isdigit() else None)
        st, en, i = g('start'), g('end'), g('in')
        fe = ci.find('file'); pu = None
        if fe is not None:
            p = fe.find('pathurl'); pu = p.text if (p is not None and p.text) else fp.get(fe.get('id'))
        if None in (st, en, i) or st < 0 or not pu: continue
        name = pu.split('/')[-1].replace('%20', ' ')
        if name.upper().startswith('CAM '):
            segs[name.upper()].append((st / FPS, en / FPS, i / FPS))
CAMS = {}
for name in segs:
    who = name[4:].split(' - ')[0].strip()           # "CAM NARDON - RH367.MP4" -> NARDON
    real = next((p for p in bruto.glob('*') if p.name.upper() == name), None)
    prox = next((p for p in proxy_dir.glob('*') if p.name.upper() == ('PROXY_' + name)), None) if proxy_dir else None
    CAMS[who] = {'file': prox or real, 'segs': sorted(set(segs[name]))}


def cam_time(who, src):
    tl = s2tl(ep, src)
    for a, b, i in CAMS[who]['segs']:
        if a - 0.05 <= tl <= b + 0.05: return tl - a + i
    raise ValueError(f"tempo {src:.2f} fora da camera {who}")


if '--quadros' in sys.argv:
    from PIL import Image
    tl_mid = sum(s['tlEnd'] - s['tlStart'] for s in json.load(open(W / 'offset_map.json'))) / 2
    ims = []
    for who, c in sorted(CAMS.items()):
        a, b, i = max(c['segs'], key=lambda s: s[1] - s[0])
        t = (a + b) / 2 - a + i
        out = W / f'_quadro_{who}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', str(c['file']), '-frames:v', '1', '-vf', 'scale=640:-1', str(out)], check=True)
        ims.append((who, Image.open(out)))
    sheet = Image.new('RGB', (640, sum(im.height for _, im in ims)), 'black'); y = 0
    for who, im in ims: sheet.paste(im, (0, y)); y += im.height
    sheet.save(W / '_quadros_cameras.jpg', quality=85)
    print("folha:", W / '_quadros_cameras.jpg', " ordem:", [w for w, _ in ims])
    print('medir o centro do rosto (fracao da largura) e gravar em ep.json -> "crop_x": {"NOME": 0.64, ...}')
    sys.exit(0)

d = json.load(open(ep['diarization'], encoding='utf-8'))
DSEG = d.get('segments', d) if isinstance(d, dict) else d
LAB = ep.get('labels', {})


def spk(t):
    for s in DSEG:
        if s.get('start_master', s.get('start', 0)) <= t < s.get('end_master', s.get('end', 0)):
            who = LAB.get(s.get('camera_label', ''), 'GERAL').upper()
            return who if who in CAMS else 'GERAL'
    return 'GERAL'


def planos(a, b, step=0.25, min_len=1.2):
    pts, cur, t0, t = [], spk(a), a, a + step
    while t < b:
        s = spk(t)
        if s != cur: pts.append([t0, t, cur]); t0, cur = t, s
        t += step
    pts.append([t0, b, cur])
    out = []
    for p in pts:
        if out and (p[1] - p[0] < min_len or out[-1][2] == p[2]): out[-1][1] = p[1]
        else: out.append(p)
    if len(out) > 1 and out[0][1] - out[0][0] < min_len: out[1][0] = out[0][0]; out.pop(0)
    return out


args = [a for a in sys.argv[1:] if not a.startswith('--') and not a.endswith('ep.json')]
res_path = Path(args[0]) if Path(args[0]).is_absolute() else W / args[0]
loc = W / '_validacao'; loc.mkdir(exist_ok=True)
drive = Path(ep['out_dir']).parent / f"_VALIDACAO 720p - {ep['code']}"
for cut in json.load(open(res_path, encoding='utf-8')):
    tmp = loc / f"_tmp_{cut['meta']['n']}"; shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    parts = []
    for b in cut['blocks']:
        for a, z, who in planos(b['src_start'], b['src_end']):
            cx = crop_x.get(who, 0.5)
            p = tmp / f"{len(parts):03d}_{who}.mp4"
            vf = f"crop=ih*9/16:ih:max(0\\,min(iw-ih*9/16\\,iw*{cx}-ih*9/32)):0,scale=720:1280,fps=30000/1001,setsar=1"
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{cam_time(who, a):.3f}", '-t', f"{z - a:.3f}", '-i', str(CAMS[who]['file']),
                            '-ss', f"{a:.3f}", '-t', f"{z - a:.3f}", '-i', ep['stereo_mix'], '-map', '0:v:0', '-map', '1:a:0', '-vf', vf,
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
                            '-ar', '48000', '-ac', '2', str(p)], check=True)
            parts.append(p)
    (tmp / 'lista.txt').write_text(''.join(f"file '{p.as_posix()}'\n" for p in parts), encoding='utf-8')
    final = loc / f"{cut['slug']}_720p.mp4"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(tmp / 'lista.txt'), '-c', 'copy',
                    '-movflags', '+faststart', str(final)], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    drive.mkdir(exist_ok=True)       # so cria na hora de gravar (Drive descarta pasta vazia)
    shutil.copy2(final, drive / final.name)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(final)],
                               capture_output=True, text=True).stdout)
    print(f"  {final.name}  {dur:.1f}s (corte {cut['dur']:.1f}s)  {len(parts)} planos")
print(f"-> {drive}")
