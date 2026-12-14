"""
transcrever.py (skill roi-transcrever; copia portatil que vai junto na POETIC POST FRASE) — Transcricao com timestamp e identificacao de falante, de QUALQUER
video ou audio (palestra, aula, reuniao, podcast, gravacao de conteudo).

    python transcrever.py <arquivo ou pasta> [opcoes]

Como decide o falante (nessa ordem):
  1. --mic "LABEL=NOME (papel)" ...  -> mics isolados: o dono de cada palavra e o mic
     mais alto naquela janela, normalizado pelo p95 de cada um. E o metodo preciso,
     acerta "uhum", interrupcao curta e fala sobreposta. So da pra usar quando cada
     pessoa tem canal proprio (set de podcast).
  2. --falantes N  -> sem mics isolados: liga o diarize do Scribe e rotula
     SPEAKER 1..N. Renomear depois com --nomes.
  3. nada disso    -> texto corrido com timestamp, sem rotulo (palestra de 1 pessoa).

Opcoes:
  --out=<pasta>        destino (default: ao lado do arquivo de origem)
  --titulo="..."       nome que vai no cabecalho e no arquivo (default: nome do arquivo)
  --mic "LABEL=NOME (papel)"   repetir por mic; LABEL e o nome do arquivo .wav sem extensao
  --mics-dir=<pasta>   onde estao os .wav dos mics (default: pasta do arquivo de origem)
  --falantes=N         numero de vozes, liga o diarize do Scribe
  --nomes="A,B"        troca SPEAKER 1,2... por esses nomes, na ordem em que aparecem
  --idioma=pt          default pt
  --srt                gera tambem .srt (legenda)
  --force              ignora o cache e transcreve de novo

Saida: "Transcricao - <titulo>.txt" (UTF-8 com BOM)
  cabecalho (arquivo, duracao, n de palavras) · FALANTES com tempo de fala ·
  COMO LER · regua · [hh:mm:ss] NOME: fala · "— fim (hh:mm:ss) —"

Requer ELEVENLABS_API_KEY (chave sk_) na env ou num .env conhecido. O retorno do
Scribe fica cacheado por hash do arquivo: re-rodar nao gasta credito.
"""
import os, sys, re, json, glob, hashlib, datetime, subprocess, shutil

try:
    import truststore  # rede com proxy TLS corporativo (inspecao de SSL)
    truststore.inject_into_ssl()
except Exception:
    pass

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.environ.get('POETIC_TRANSCRICAO_CACHE') or os.path.join(os.path.expanduser('~'), '.cache', 'poetic_transcricao')  # disco local, fora da skill
VIDEO_EXT = {'.mp4', '.mov', '.mkv', '.avi', '.m4v', '.webm', '.mxf'}
AUDIO_EXT = {'.wav', '.mp3', '.m4a', '.aac', '.flac', '.ogg', '.wma'}

SR = 22050
WIN = 0.3
MARGIN_DB = 1.5
PAD = 0.05
SOFT_LINE, HARD_LINE, MAX_GAP = 150, 560, 1.2
SCRIBE_LIMIT_MB = 480


# ---------------------------------------------------------------- utilidades
def ff(bin_name):
    p = shutil.which(bin_name)
    if p:
        return p
    pk = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'WinGet', 'Packages')
    for g in sorted(glob.glob(os.path.join(pk, 'Gyan.FFmpeg*', '*', 'bin', bin_name + '.exe')), reverse=True):
        return g
    raise SystemExit(f'{bin_name} nao encontrado no PATH nem no WinGet')


def dur_de(path):
    r = subprocess.run([ff('ffprobe'), '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', path], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def tc(s):
    s = max(0, int(s))
    return f'{s//3600:02d}:{(s%3600)//60:02d}:{s%60:02d}'


def srt_tc(s):
    ms = int((s - int(s)) * 1000)
    s = int(s)
    return f'{s//3600:02d}:{(s%3600)//60:02d}:{s%60:02d},{ms:03d}'


def load_api_key():
    """Primeira chave que realmente e chave (sk_). A env var da maquina costuma
    guardar o ID hex de 64 chars, que a API rejeita com 400 — por isso o filtro."""
    cands = [('env var', os.environ.get('ELEVENLABS_API_KEY', ''))]
    try:  # chave apontada no config da POETIC POST FRASE (configurar.py --pasta elevenlabs_env=...)
        cfg = os.environ.get('POETIC_FRASE_CONFIG') or os.path.join(os.path.expanduser('~'), '.config', 'poetic_post_frase', 'config.json')
        envp = json.load(open(cfg, encoding='utf-8')).get('elevenlabs_env') if os.path.exists(cfg) else None
        if envp and os.path.exists(envp):
            for line in open(envp, encoding='utf-8').read().splitlines():
                if line.startswith('ELEVENLABS_API_KEY='):
                    cands.append((envp, line.split('=', 1)[1].strip().strip('"')))
                    break
    except Exception:
        pass
    home = os.path.expanduser('~')
    base = os.environ.get('CLAUDE_WORKSPACE', os.path.join(home, 'Documents', 'CLAUDE'))
    for p in [os.path.join(HERE, '.env'),          # ao lado deste script (o jeito recomendado)
              os.path.join(home, '.env'),
              os.path.join(base, '18_PREMIERE MCP', '_outputs', '_shared', '.env'),
              os.path.join(base, '18_PREMIERE MCP', '.env'),
              os.path.join(base, '08_PROJETO VOZ', '.env')]:
        try:
            if os.path.exists(p):
                for line in open(p, encoding='utf-8').read().splitlines():
                    if line.startswith('ELEVENLABS_API_KEY='):
                        cands.append((p, line.split('=', 1)[1]))
                        break
        except Exception:
            pass
    for origem, v in cands:
        if v.strip().startswith('sk_'):
            print(f'[key] {origem}')
            return v.strip()
    raise SystemExit('nenhuma chave sk_ encontrada (hex de 64 chars e o ID, nao a chave). '
                     'Defina ELEVENLABS_API_KEY ou coloque num .env conhecido.')


def extrair_audio(src, dst, sr=None):
    """Extrai/converte pra um arquivo que o Scribe aceite (mono 128k mp3)."""
    cmd = [ff('ffmpeg'), '-v', 'error', '-y', '-i', src, '-vn', '-ac', '1', '-b:a', '128k']
    if sr:
        cmd += ['-ar', str(sr)]
    cmd.append(dst)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f'ffmpeg falhou: {r.stderr[:400]}')
    return dst


def pcm(path, sr=SR):
    """Le um audio como float32 mono no sr pedido."""
    out = subprocess.run([ff('ffmpeg'), '-v', 'error', '-i', path, '-vn', '-ac', '1',
                          '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True)
    return np.frombuffer(out.stdout, dtype=np.float32)


# ---------------------------------------------------------------- Scribe
def scribe(path, idioma, diarize_n=None, force=False):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        h.update(f.read(2 * 1024 * 1024))
    h.update(str(os.path.getsize(path)).encode())
    h.update(f'{idioma}|{diarize_n}'.encode())
    fp = h.hexdigest()[:12]
    os.makedirs(CACHE_DIR, exist_ok=True)
    cache = os.path.join(CACHE_DIR, f'{re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(path))}.{fp}.json')
    if os.path.exists(cache) and not force:
        print(f'[cache] {os.path.basename(cache)}')
        return json.load(open(cache, encoding='utf-8'))

    import requests
    key = load_api_key()
    envio, tmp = path, None
    if os.path.splitext(path)[1].lower() in VIDEO_EXT or os.path.getsize(path) / 1024 / 1024 > SCRIBE_LIMIT_MB:
        tmp = os.path.join(CACHE_DIR, f'_envio_{fp}.mp3')
        if not os.path.exists(tmp):
            print(f'[ffmpeg] preparando audio ({os.path.getsize(path)/1024/1024:.0f} MB -> mp3 mono)...')
            extrair_audio(path, tmp, 44100)
        envio = tmp

    data = {'model_id': 'scribe_v1', 'timestamps_granularity': 'word', 'language_code': idioma}
    data['diarize'] = 'true' if diarize_n else 'false'
    if diarize_n:
        data['num_speakers'] = str(diarize_n)
    print(f'[scribe] enviando {os.path.getsize(envio)/1024/1024:.1f} MB'
          + (f' (diarize {diarize_n} vozes)' if diarize_n else '') + '...')
    with open(envio, 'rb') as f:
        r = requests.post('https://api.elevenlabs.io/v1/speech-to-text',
                          headers={'xi-api-key': key},
                          files={'file': (os.path.basename(envio), f, 'audio/mpeg')},
                          data=data, timeout=3600)
    if r.status_code != 200:
        raise SystemExit(f'Scribe {r.status_code}: {r.text[:400]}')
    out = r.json()
    json.dump(out, open(cache, 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'[cache] salvo: {os.path.basename(cache)}')
    return out


# ---------------------------------------------------------------- falantes
def donos_por_mic(words, mics):
    """mics: [(label, caminho)]. Dono = mic mais alto na janela da palavra,
    normalizado pelo p95 de cada mic (RMS global infla quem fala pouco)."""
    aud = [pcm(p) for _, p in mics]
    n = min(len(a) for a in aud)
    ws = int(WIN * SR)
    nw = max(n // ws, 1)
    p95 = []
    for a in aud:
        e = np.sqrt(np.mean(a[:nw * ws].reshape(nw, ws) ** 2, axis=1))
        p95.append(max(float(np.percentile(e, 95)), 1e-9))
    print('[mics] ' + ' · '.join(f'{mics[i][0]} p95={p95[i]:.5f}' for i in range(len(mics))))
    mx, mn = max(p95), min(p95)
    if mn > 0 and 20 * np.log10(mx / mn) > 15:
        print(f'[aviso] mics desbalanceados em {20*np.log10(mx/mn):.0f} dB. O canal mais baixo '
              'tende a virar vazamento amplificado; confira a ficha de falantes no fim.')

    def en(mi, t0, t1):
        s, e = max(0, int((t0 - PAD) * SR)), min(n, int((t1 + PAD) * SR))
        return (float(np.sqrt(np.mean(aud[mi][s:e] ** 2))) / p95[mi]) if e > s else 0.0

    donos, last = [], 0
    for w in words:
        es = [en(i, float(w['start']), float(w['end'])) for i in range(len(mics))]
        o = np.argsort(es)[::-1]
        db = 20 * np.log10(max(es[o[0]], 1e-9) / max(es[o[1]] if len(es) > 1 else 1e-9, 1e-9))
        last = int(o[0]) if db >= MARGIN_DB else last
        donos.append(last)
    for i in range(1, len(donos) - 1):          # absorve 1-2 palavras soltas
        if donos[i] != donos[i - 1]:
            j = i
            while j + 1 < len(donos) and donos[j + 1] == donos[i]:
                j += 1
            if (j - i + 1) <= 2 and j + 1 < len(donos) and donos[j + 1] == donos[i - 1]:
                for k in range(i, j + 1):
                    donos[k] = donos[i - 1]
    return donos


def donos_por_scribe(words, nomes):
    """Usa o speaker_id que o Scribe devolve quando diarize=true."""
    ordem, donos = [], []
    for w in words:
        sid = w.get('speaker_id', 'speaker_0')
        if sid not in ordem:
            ordem.append(sid)
        donos.append(ordem.index(sid))
    labels = [nomes[i] if i < len(nomes) else f'SPEAKER {i+1}' for i in range(len(ordem))]
    return donos, labels


# ---------------------------------------------------------------- montagem
def montar_linhas(words, donos, eventos):
    linhas, cur = [], []
    start = float(words[0]['start'])
    dono = donos[0] if donos else 0
    for i, w in enumerate(words):
        cur.append(w['text'])
        nxt = words[i + 1] if i + 1 < len(words) else None
        gap = (float(nxt['start']) - float(w['end'])) if nxt else 99
        troca = nxt is not None and donos and donos[i + 1] != dono
        tam = len(' '.join(cur))
        fecha = w['text'].rstrip().endswith(('.', '!', '?', '…', ':'))
        if nxt is None or troca or gap > MAX_GAP or (tam > SOFT_LINE and fecha) or tam > HARD_LINE:
            linhas.append([start, dono, ' '.join(cur), float(w['end'])])
            cur = []
            if nxt:
                start = float(nxt['start'])
                dono = donos[i + 1] if donos else 0
    for ev in eventos:
        t = float(ev['start'])
        alvo = linhas[0]
        for ln in linhas:
            if ln[0] <= t:
                alvo = ln
            else:
                break
        alvo[2] += f' ({ev["text"]})'
    return linhas


def escrever(out_dir, titulo, src, linhas, labels, fala, words, metodo, gerar_srt):
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f'Transcrição - {titulo}.txt')
    dur = float(words[-1]['end'])
    npal = f'{len(words):,}'.replace(',', '.')
    com_falante = bool(labels)
    with open(out, 'w', encoding='utf-8-sig') as f:
        f.write(f'TRANSCRIÇÃO — {titulo}\n')
        f.write(f'Arquivo: {src}\n')
        f.write(f'Duração {tc(dur)}  ·  {npal} palavras  ·  gerado em '
                f'{datetime.datetime.now():%d/%m/%Y}  ·  ElevenLabs Scribe\n\n')
        if com_falante:
            f.write('FALANTES (tempo de fala aproximado)\n')
            for i in sorted(range(len(labels)), key=lambda i: -fala.get(i, 0)):
                f.write(f'  {labels[i]}: {fala.get(i,0)/60:.0f} min\n')
            f.write('\n')
        f.write('COMO LER\n')
        f.write('  - [hh:mm:ss] é o tempo no arquivo original: dá pra ir direto no ponto.\n')
        if metodo == 'mics':
            f.write('  - Falantes identificados pelos microfones isolados de cada um (quem está mais\n')
            f.write('    alto no próprio mic naquele instante), não pelo reconhecimento de voz.\n')
        elif metodo == 'scribe':
            f.write('  - Falantes separados por reconhecimento de voz. Fala curta sobreposta\n')
            f.write('    ("uhum", "tá") pode cair no nome do vizinho.\n')
        f.write('  - (risos), (aplausos) etc. são eventos de áudio: bom indício de momento de corte.\n\n')
        f.write('=' * 78 + '\n\n')
        for s, d, txt, _ in linhas:
            f.write(f'[{tc(s)}] ' + (f'{labels[d].split(" (")[0]}: ' if com_falante else '') + txt + '\n')
        f.write(f'\n— fim ({tc(dur)}) —\n')

    if gerar_srt:
        srt = os.path.join(out_dir, f'Transcrição - {titulo}.srt')
        with open(srt, 'w', encoding='utf-8') as f:
            for i, (s, d, txt, e) in enumerate(linhas, 1):
                nome = f'{labels[d].split(" (")[0]}: ' if com_falante else ''
                f.write(f'{i}\n{srt_tc(s)} --> {srt_tc(e)}\n{nome}{txt}\n\n')
        print(f'SRT : {srt}')
    return out


# ---------------------------------------------------------------- main
def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    src = args[0].replace('\\', '/').rstrip('/')
    opts = {'idioma': 'pt'}
    mics_cli, nomes = [], []
    gerar_srt = force = False
    for a in args[1:]:
        if a.startswith('--mic'):
            v = a.split('=', 1)[1] if '=' in a else None
            if v:
                mics_cli.append(v)
        elif a.startswith('--out='):
            opts['out'] = a[6:].replace('\\', '/').rstrip('/')
        elif a.startswith('--titulo='):
            opts['titulo'] = a.split('=', 1)[1]
        elif a.startswith('--mics-dir='):
            opts['mics_dir'] = a.split('=', 1)[1].replace('\\', '/').rstrip('/')
        elif a.startswith('--falantes='):
            opts['falantes'] = int(a.split('=', 1)[1])
        elif a.startswith('--nomes='):
            nomes = [x.strip() for x in a.split('=', 1)[1].split(',') if x.strip()]
        elif a.startswith('--idioma='):
            opts['idioma'] = a.split('=', 1)[1]
        elif a == '--srt':
            gerar_srt = True
        elif a == '--force':
            force = True
        elif not a.startswith('--'):
            mics_cli.append(a)          # permite "--mic" "LABEL=NOME" separado

    if os.path.isdir(src):
        cands = [p for p in glob.glob(src + '/*') if os.path.splitext(p)[1].lower() in VIDEO_EXT | AUDIO_EXT]
        if not cands:
            raise SystemExit(f'nenhum video/audio em {src}')
        src = max(cands, key=os.path.getsize).replace('\\', '/')
        print(f'[in] maior arquivo da pasta: {os.path.basename(src)}')
    if not os.path.exists(src):
        raise SystemExit(f'nao encontrei: {src}')

    titulo = opts.get('titulo') or os.path.splitext(os.path.basename(src))[0]
    out_dir = opts.get('out') or os.path.dirname(src)
    print(f'[in ] {src}\n[out] {out_dir}/Transcrição - {titulo}.txt')

    # resolve os mics (label=nome, caminho procurado na pasta dos mics)
    mics_dir = opts.get('mics_dir') or os.path.dirname(src)
    mics, labels_mic = [], []
    for spec in mics_cli:
        label, nome = spec.split('=', 1) if '=' in spec else (spec, spec)
        label, nome = label.strip(), nome.strip()
        achou = None
        for ext in ('.wav', '.mp3', '.m4a', '.flac'):
            p = os.path.join(mics_dir, label + ext)
            if os.path.exists(p):
                achou = p
                break
        if not achou:
            g = glob.glob(os.path.join(mics_dir, f'*{label}*'))
            g = [x for x in g if os.path.splitext(x)[1].lower() in AUDIO_EXT]
            achou = g[0] if g else None
        if not achou:
            raise SystemExit(f'mic "{label}" nao encontrado em {mics_dir}')
        mics.append((label, achou))
        labels_mic.append(nome)

    diar = opts.get('falantes') if not mics else None
    data = scribe(src, opts['idioma'], diarize_n=diar, force=force)
    items = data.get('words', [])
    words = [w for w in items if w.get('type') == 'word']
    eventos = [w for w in items if w.get('type') == 'audio_event']
    if not words:
        raise SystemExit('o Scribe nao devolveu palavras (audio mudo ou idioma errado?)')
    print(f'[in] {len(words)} palavras, {len(eventos)} eventos de audio')

    if mics:
        donos = donos_por_mic(words, mics)
        labels, metodo = labels_mic, 'mics'
    elif diar:
        donos, labels = donos_por_scribe(words, nomes)
        metodo = 'scribe'
    else:
        donos, labels, metodo = [0] * len(words), [], 'nenhum'

    fala = {}
    for i, w in enumerate(words):
        if donos:
            fala[donos[i]] = fala.get(donos[i], 0) + float(w['end']) - float(w['start'])

    linhas = montar_linhas(words, donos, eventos)
    out = escrever(out_dir, titulo, src.replace('/', os.sep), linhas, labels, fala, words, metodo, gerar_srt)

    # sanidade: buraco grande costuma ser trecho que o Scribe engoliu
    gaps = [(tc(linhas[i][0]), tc(linhas[i + 1][0])) for i in range(len(linhas) - 1)
            if linhas[i + 1][0] - linhas[i][0] > 180]
    print(f'TXT : {out} ({os.path.getsize(out)/1024:.0f} KB, {len(linhas)} linhas)')
    if labels:
        print('      ' + ' · '.join(f'{labels[i].split(" (")[0]} {fala.get(i,0)/60:.0f}min'
                                    for i in range(len(labels))))
    print('gaps >3min:', gaps if gaps else 'nenhum')


if __name__ == '__main__':
    main()
