"""
Detecção e remoção de silêncios/respiros para cortes de podcast.

Parâmetros otimizados para podcast (falas com microfone lapela):
- Threshold: -35dB (pega respiros e pausas com ruído de fundo)
- Silêncio mínimo: 0.25s (corta pausas curtas entre frases)
- Padding: 0.04s (mínimo para não cortar ataque de consoantes)
- Merge: junta subclips separados por menos de 0.15s
"""

import subprocess
import re
from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class SubClip:
    start_seconds: float
    end_seconds: float
    start_frame: int
    end_frame: int


def detect_silences_ffmpeg(
    audio_path: str,
    noise_threshold_db: float = -35.0,
    min_silence_duration: float = 0.25
) -> List[Tuple[float, float]]:
    """
    Detecta silêncios no áudio via FFmpeg silencedetect.

    Parâmetros agressivos para podcast:
    - -35dB: pega respiros e pausas com ruído ambiente
    - 0.25s: detecta pausas curtas entre frases
    """
    cmd = [
        'ffmpeg', '-i', audio_path,
        '-af', f'silencedetect=n={noise_threshold_db}dB:d={min_silence_duration}',
        '-f', 'null', '-'
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)

    silences = []
    current_start = None

    for line in result.stderr.split('\n'):
        if 'silence_start' in line:
            match = re.search(r'silence_start: ([\d.]+)', line)
            if match:
                current_start = float(match.group(1))
        elif 'silence_end' in line and current_start is not None:
            match = re.search(r'silence_end: ([\d.]+)', line)
            if match:
                silences.append((current_start, float(match.group(1))))
                current_start = None

    return silences


def remove_silences_from_segment(
    start_sec: float,
    end_sec: float,
    all_silences: List[Tuple[float, float]],
    sequence,
    padding_sec: float = 0.04,
    min_subclip_sec: float = 0.2,
    merge_gap_sec: float = 0.15
) -> List[SubClip]:
    """
    Remove silêncios de um segmento. Retorna lista de SubClips com fala.

    Pipeline:
    1. Filtra silêncios dentro do segmento
    2. Inverte → regiões de fala
    3. Adiciona padding mínimo (0.04s) para não cortar consoantes
    4. Remove subclips muito curtos (<0.2s)
    5. Merge subclips próximos (<0.15s de gap) → menos cortes na timeline

    Parâmetros:
        padding_sec: respiro antes/depois de cada fala (0.04s = mínimo natural)
        min_subclip_sec: ignora subclips menores que isso
        merge_gap_sec: junta subclips separados por menos que isso
    """
    # 1. Filtra silêncios dentro do segmento
    segment_silences = [
        (max(s, start_sec), min(e, end_sec))
        for s, e in all_silences
        if s < end_sec and e > start_sec
    ]
    segment_silences.sort(key=lambda x: x[0])

    if not segment_silences:
        # Sem silêncios: retorna segmento inteiro
        return [SubClip(
            start_seconds=start_sec, end_seconds=end_sec,
            start_frame=sequence.seconds_to_frames(start_sec),
            end_frame=sequence.seconds_to_frames(end_sec)
        )]

    # 2. Inverte silêncios → regiões de fala
    speech_regions = []
    current = start_sec

    for sil_start, sil_end in segment_silences:
        # Região de fala: do ponto atual até o início do silêncio
        speech_end = sil_start + padding_sec
        speech_start = current

        if speech_end > speech_start:
            speech_regions.append((speech_start, speech_end))

        # Avança para depois do silêncio (com padding)
        current = sil_end - padding_sec

    # Última região até o fim do segmento
    if end_sec > current:
        speech_regions.append((current, end_sec))

    # 3. Remove regiões muito curtas
    speech_regions = [
        (s, e) for s, e in speech_regions
        if (e - s) >= min_subclip_sec
    ]

    # 4. Merge regiões próximas (reduz número de cortes na timeline)
    if speech_regions:
        merged = [speech_regions[0]]
        for s, e in speech_regions[1:]:
            prev_s, prev_e = merged[-1]
            gap = s - prev_e
            if gap <= merge_gap_sec:
                # Gap pequeno: junta com o anterior
                merged[-1] = (prev_s, e)
            else:
                merged.append((s, e))
        speech_regions = merged

    # 5. Converte para SubClips
    subclips = []
    for r_start, r_end in speech_regions:
        subclips.append(SubClip(
            start_seconds=r_start,
            end_seconds=r_end,
            start_frame=sequence.seconds_to_frames(r_start),
            end_frame=sequence.seconds_to_frames(r_end)
        ))

    # Fallback: se tudo foi cortado, retorna segmento inteiro
    return subclips if subclips else [SubClip(
        start_seconds=start_sec, end_seconds=end_sec,
        start_frame=sequence.seconds_to_frames(start_sec),
        end_frame=sequence.seconds_to_frames(end_sec)
    )]
