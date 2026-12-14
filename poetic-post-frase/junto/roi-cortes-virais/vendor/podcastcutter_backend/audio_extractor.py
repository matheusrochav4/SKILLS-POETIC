"""
Extrator de áudio inteligente.

Estratégia:
1. Se há um Stereo Mix / arquivo que cobre >= 80% da timeline → usa direto (rápido)
2. Caso contrário → mixa todos os clips via FFmpeg filter_complex (lento mas completo)
"""

import subprocess
import os
import glob
from pathlib import Path
from typing import Optional, Callable, List
from premiere_xml import Sequence, ClipItem


def setup_ffmpeg():
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, timeout=5)
        if result.returncode == 0:
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    patterns = [
        os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\WinGet\Packages\*FFmpeg*\*\bin'),
        r'C:\tools\ffmpeg*\bin',
        r'C:\ffmpeg\bin',
        os.path.expandvars(r'%ProgramFiles%\ffmpeg\bin'),
    ]
    for pat in patterns:
        for path in glob.glob(pat):
            ffmpeg_exe = os.path.join(path, 'ffmpeg.exe')
            if os.path.exists(ffmpeg_exe):
                os.environ['PATH'] = path + os.pathsep + os.environ.get('PATH', '')
                return True
    return False


def find_best_audio_clip(sequence: Sequence) -> Optional[ClipItem]:
    """Prioriza Stereo Mix > Mix > maior duração."""
    for clip in sequence.audio_clips:
        if clip.file_path:
            name = Path(clip.file_path).stem.lower()
            if 'stereo' in name and 'mix' in name:
                return clip

    for clip in sequence.audio_clips:
        if clip.file_path:
            name = Path(clip.file_path).stem.lower()
            if 'mix' in name and 'music' not in name:
                return clip

    best = None
    best_dur = 0
    for clip in sequence.audio_clips:
        if clip.file_path and clip.duration_frames > best_dur:
            best = clip
            best_dur = clip.duration_frames
    return best


def extract_timeline_audio(
    sequence: Sequence,
    output_path: str,
    progress_callback: Optional[Callable] = None
) -> str:
    """
    Estratégia inteligente:
    - Se melhor clip cobre >= 80% da timeline → usa direto (rápido)
    - Caso contrário → mixa todos via filter_complex (completo)
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    clips = [c for c in sequence.audio_clips if c.file_path]
    if not clips:
        raise ValueError("Nenhum clip de áudio encontrado.")

    total_dur = sequence.duration_seconds
    best = find_best_audio_clip(sequence)
    best_dur = best.duration_seconds if best else 0
    coverage = best_dur / total_dur if total_dur > 0 else 0

    if progress_callback:
        progress_callback(5, f"Analisando {len(clips)} clips de áudio...")

    if coverage >= 0.8 and best:
        # Fonte única cobre a timeline toda
        if progress_callback:
            progress_callback(10, f"Fonte única: {Path(best.file_path).name}")
        return _extract_single(best, sequence, output_path, progress_callback)
    else:
        # Precisa mixar todos os clips
        if progress_callback:
            progress_callback(10, f"Mixando {len(clips)} clips (fonte única cobre só {coverage*100:.0f}%)...")
        return _extract_mix(clips, sequence, output_path, progress_callback)


def _extract_single(clip: ClipItem, sequence: Sequence, output_path: str, progress_callback) -> str:
    """Extrai fonte única, respeitando in_point."""
    in_sec = clip.in_seconds
    duration_sec = sequence.duration_seconds

    # -ss DEPOIS de -i para arquivos em rede (Google Drive)
    cmd = [
        "ffmpeg", "-y",
        "-i", clip.file_path,
        "-ss", f"{in_sec:.3f}",
        "-t", f"{duration_sec:.3f}",
        "-ar", "16000",
        "-ac", "1",
        "-acodec", "pcm_s16le",
        "-progress", "pipe:1",
        output_path
    ]

    _run_ffmpeg(cmd, duration_sec, progress_callback)
    return output_path


def _extract_mix(clips: List[ClipItem], sequence: Sequence, output_path: str, progress_callback) -> str:
    """Mixa todos os clips de áudio via filter_complex."""
    clips = sorted([c for c in clips if c.start_frame >= 0 and c.in_frame >= 0],
                   key=lambda c: c.start_frame)

    # Deduplica fontes
    source_files = []
    source_idx = {}
    for c in clips:
        norm = str(Path(c.file_path).resolve())
        if norm not in source_idx:
            source_idx[norm] = len(source_files)
            source_files.append(c.file_path)

    if progress_callback:
        progress_callback(15, f"{len(source_files)} arquivo(s) de origem, montando filtro...")

    # Monta filtro
    filter_parts = []
    valid_labels = []
    for i, c in enumerate(clips):
        src = source_idx[str(Path(c.file_path).resolve())]
        in_sec = c.in_seconds
        dur = c.out_seconds - c.in_seconds
        delay_ms = int(c.start_seconds * 1000)
        if dur <= 0:
            continue
        label = f"a{i}"
        filter_parts.append(
            f"[{src}:a]atrim=start={in_sec:.6f}:duration={dur:.6f},"
            f"asetpts=PTS-STARTPTS,adelay={delay_ms}:all=1[{label}]"
        )
        valid_labels.append(label)

    if not valid_labels:
        raise ValueError("Nenhum clip válido para mixagem.")

    stream_refs = "".join(f"[{l}]" for l in valid_labels)
    filter_complex = ";".join(filter_parts)
    filter_complex += f";{stream_refs}amix=inputs={len(valid_labels)}:duration=longest:normalize=0[out]"

    # Com muitos clips, o filter_complex vira uma string gigante que excede o
    # limite de command line do Windows (~32k chars). Usar filter_complex_script
    # lendo o filtro de um arquivo resolve isso.
    script_path = str(Path(output_path).parent / f"_filter_script_{len(valid_labels)}.txt")
    with open(script_path, 'w', encoding='utf-8') as f:
        f.write(filter_complex)

    cmd = ["ffmpeg", "-y"]
    for f in source_files:
        cmd.extend(["-i", f])
    cmd.extend([
        "-filter_complex_script", script_path,
        "-map", "[out]",
        "-ar", "16000", "-ac", "1", "-acodec", "pcm_s16le",
        "-progress", "pipe:1",
        output_path
    ])

    if progress_callback:
        progress_callback(20, f"Mixando {len(valid_labels)} clips de {len(source_files)} arquivo(s)...")

    try:
        _run_ffmpeg(cmd, sequence.duration_seconds, progress_callback)
    finally:
        try:
            os.remove(script_path)
        except Exception:
            pass

    return output_path


def _run_ffmpeg(cmd, total_duration, progress_callback):
    """Executa FFmpeg com progresso em tempo real usando threads para evitar bloqueio de pipes."""
    import threading
    from queue import Queue

    output_path = cmd[-1]  # último arg é o output

    process = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, bufsize=1
    )

    stderr_output = []

    def drain_stderr():
        try:
            for line in process.stderr:
                stderr_output.append(line)
        except Exception:
            pass

    def drain_stdout():
        try:
            for line in process.stdout:
                line = line.strip()
                if line.startswith('out_time_ms='):
                    try:
                        time_us = int(line.split('=')[1])
                        current = time_us / 1_000_000
                        if total_duration > 0 and progress_callback:
                            pct = min(55, 20 + int(35 * current / total_duration))
                            progress_callback(pct, f"Processando: {_fmt_time(current)} / {_fmt_time(total_duration)}")
                    except (ValueError, IndexError):
                        pass
        except Exception:
            pass

    t_err = threading.Thread(target=drain_stderr, daemon=True)
    t_out = threading.Thread(target=drain_stdout, daemon=True)
    t_err.start()
    t_out.start()

    # Watchdog de STALL: o FFmpeg às vezes trava no FIM (audio já completo) lendo a
    # cauda da fonte 4K — o timeout antigo (total_duration+60 = até ~85min p/ ep 1-2h)
    # deixava pendurado eternamente. Agora: se o arquivo de saída parar de crescer por
    # STALL_LIMIT s, mata o processo (o fallback de 80% do tamanho abaixo aceita o WAV).
    import time
    STALL_LIMIT = 120          # s sem crescimento do output => travado, mata
    hard_timeout = max(300, total_duration + 60)
    start = time.time()
    last_size, last_growth = -1, time.time()
    while True:
        if process.poll() is not None:
            break
        now = time.time()
        sz = os.path.getsize(output_path) if os.path.exists(output_path) else 0
        if sz > last_size:
            last_size, last_growth = sz, now
        if (now - last_growth) > STALL_LIMIT or (now - start) > hard_timeout:
            process.kill(); process.wait()
            break
        time.sleep(2)

    t_err.join(timeout=2)
    t_out.join(timeout=2)

    # Verifica se o arquivo foi gerado com tamanho razoável
    # Para WAV 16kHz mono pcm_s16le: 32000 bytes/seg
    expected_size = total_duration * 32000 if total_duration > 0 else 0
    actual_size = os.path.getsize(output_path) if os.path.exists(output_path) else 0

    # Considera sucesso se:
    # - returncode == 0 (saída limpa)
    # - OU arquivo tem pelo menos 80% do tamanho esperado (FFmpeg travou no final)
    if process.returncode == 0:
        return
    if expected_size > 0 and actual_size >= expected_size * 0.8:
        if progress_callback:
            progress_callback(55, f"Arquivo extraido ({actual_size // (1024*1024)}MB) — FFmpeg finalizou forcadamente")
        return

    stderr = ''.join(stderr_output)
    raise RuntimeError(f"FFmpeg falhou (arquivo {actual_size} bytes, esperado {expected_size}):\n{stderr[-1500:]}")


def _fmt_time(seconds: float) -> str:
    m = int(seconds) // 60
    s = int(seconds) % 60
    return f"{m:02d}:{s:02d}"
