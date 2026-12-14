# -*- coding: utf-8 -*-
"""Passo 6/8 — gates obrigatorios dos cortes. So entrega com TODOS OK.

  python gates.py --ep ep.json resolved_cortes.json            (antes do XML: forca + montagem)
  python gates.py --ep ep.json resolved_cortes.json --final    (depois do XML: + verbatim do SRT)
  EL_KEY=sk_... python gates.py ... --final --render            (opcional: render re-transcrito, caca palavra cortada)

1. pontuar_potencial (projeto 12): cada corte >= 70 (CANDIDATO-1M). Conferir a linha "Hook:" — o localizador e
   fuzzy e pode achar o hook no lugar errado quando o bloco comeca com palavra curta (o, e, a).
2. verificar_montagem (projeto 12, reels): 0 FATAL. DEITICO_ORFAO no hook e FATAL. WARN de conector: ler a juncao.
3. verbatim (--final): SRT = blocos por palavra, hook e fim presentes, midia existe, 60-90 s.
4. render (--render, opcional): mesmo gate dos teasers; exigir em corte com fala atravessada na borda."""
import difflib, json, os, re, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import unquote
sys.path.insert(0, str(Path(__file__).parent))
from eplib import load_ep, CURADORIA

ep = load_ep()
W = ep['_work']
args = [a for a in sys.argv[1:] if not a.startswith('--') and not a.endswith('ep.json')]
res_path = Path(args[0]) if Path(args[0]).is_absolute() else W / args[0]
tag = res_path.stem.replace('resolved_', '')
cand = W / f'candidates_{tag}.json'
resolved = json.load(open(res_path, encoding='utf-8'))
out_dir = Path(ep['out_dir'])
env = dict(os.environ, PYTHONIOENCODING='utf-8')
ok_all = True
tr = str(W / 'transcription.json')

# 1. forca
r = subprocess.run([sys.executable, 'pontuar_potencial.py', '--candidates', str(cand), '--transcription', tr,
                    '--out', str(W / f'forca_{tag}.md')], cwd=CURADORIA, capture_output=True, text=True, env=env)
print("[1] forca (>=70):")
md = open(W / f'forca_{tag}.md', encoding='utf-8').read()
for sec in md.split('\n## ')[1:]:
    head = sec.split('\n')[0]
    m = re.search(r'—\s*(\d+)\s*\(([^)]+)\)', head)
    hook = re.search(r'- Hook: (.*)', sec); pts = re.search(r'- Pontos: (.*)', sec)
    score = int(m.group(1)) if m else -1
    ok = score >= 70; ok_all &= ok
    print(f"     {'OK  ' if ok else 'FAIL'} {score:3d} {head.split('—')[0].strip()[:60]}")
    print(f"          hook lido: {hook.group(1)[:110] if hook else '?'}")
    if not ok and pts: print(f"          pontos: {pts.group(1)}")

# 2. montagem
r = subprocess.run([sys.executable, 'verificar_montagem.py', '--cuts', str(cand), '--transcription', tr,
                    '--out', str(W / f'montagem_{tag}.md')], cwd=CURADORIA, capture_output=True, text=True, env=env)
m = re.search(r'FATAL=(\d+) WARN=(\d+)', r.stdout)
print(f"[2] montagem: FATAL={m.group(1) if m else '?'} WARN={m.group(2) if m else '?'}")
for ln in open(W / f'montagem_{tag}.md', encoding='utf-8'):
    if '**FATAL**' in ln or '**WARN**' in ln: print('     ' + ln.strip()[:170])
ok_all &= bool(m) and m.group(1) == '0'

# 3. verbatim
if '--final' in sys.argv:
    EQ = {'cê': 'você', 'cês': 'vocês'}
    tok = lambda s: [EQ.get(t, t) for t in re.sub(r"[^\w\s%$]", " ", s.lower()).split()]
    print("[3] verbatim:")
    for c in resolved:
        srt = (out_dir / f"{c['slug']}.srt").read_text(encoding='utf-8')
        a = tok(" ".join(l for l in srt.splitlines() if l.strip() and not l.strip().isdigit() and '-->' not in l))
        b = tok(re.sub(r"\[[^\]]*\]", " ", " ".join(x['text'] for x in c['blocks'])))
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        xml = (out_dir / f"{c['slug']}.xml").read_text(encoding='utf-8')
        miss = [p for p in set(re.findall(r'<pathurl>([^<]+)</pathurl>', xml)) if not os.path.exists(unquote(p).replace('file://localhost/', ''))]
        dur = int(re.search(r'<sequence[^>]*>.*?<duration>(\d+)</duration>', xml, re.S).group(1)) * 1001 / 30000
        ok = sm.ratio() > 0.97 and a[:5] == b[:5] and a[-5:] == b[-5:] and not miss and 60 <= dur <= 90
        ok_all &= ok
        print(f"     {'OK  ' if ok else 'FAIL'} {c['meta']['n']} sim={sm.ratio():.3f} midia_faltando={len(miss)} seq={dur:.1f}s")
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != 'equal': print(f"          {op}: srt='{' '.join(a[i1:i2])}' blocos='{' '.join(b[j1:j2])}'")

# 4. render (opcional)
if '--render' in sys.argv:
    key = os.environ.get('EL_KEY') or os.environ.get('ELEVENLABS_API_KEY', '')
    if not key.startswith('sk_'): raise SystemExit("--render precisa de EL_KEY=sk_...")
    chk = W / f'_check_{tag}'; shutil.rmtree(chk, ignore_errors=True); chk.mkdir()
    for c in resolved: shutil.copy2(out_dir / f"{c['slug']}.xml", chk)
    code = ("import truststore; truststore.inject_into_ssl()\nimport sys, runpy\n"
            f"sys.argv=['verificar_xml_renderizado.py','--xml-dir',r'{chk}','--workdir',r'{W}','--out-md',r'{W / f'render_{tag}.md'}',"
            f"'--out-json',r'{W / f'render_{tag}.json'}','--api-key',sys.argv[1]]\nrunpy.run_path('verificar_xml_renderizado.py', run_name='__main__')")
    r = subprocess.run([sys.executable, '-c', code, key], cwd=CURADORIA, capture_output=True, text=True, env=env)
    m = re.search(r'Resumo: (\d+) FATAL.*?\+ (\d+) REVIEW', r.stdout)
    print(f"[4] render: FATAL={m.group(1) if m else '?'} REVIEW={m.group(2) if m else '?'}")
    for ln in open(W / f'render_{tag}.md', encoding='utf-8'):
        if 'FATAL**' in ln or 'REVIEW**' in ln or ln.startswith('## '): print('     ' + ln.strip()[:160])
    ok_all &= bool(m) and m.group(1) == '0'
    shutil.rmtree(chk, ignore_errors=True)

print("\nRESULTADO:", "TODOS OS GATES OK" if ok_all else "HA PENDENCIAS — corrigir e rodar de novo")
sys.exit(0 if ok_all else 1)
