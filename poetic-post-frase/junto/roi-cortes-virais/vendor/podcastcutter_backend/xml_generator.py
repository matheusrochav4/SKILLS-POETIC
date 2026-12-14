"""
Gerador de XML FCP7 para cortes de podcast.

Copia a estrutura multicam do XML original e recorta as janelas de frames.
Suporta modo vertical (9:16) com crop centralizado para Reels.
"""

import copy
import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import List
from pathlib import Path

from segment_matcher import MatchedSegment
from silence_remover import SubClip


def _add_motion_effect(clipitem: ET.Element, scale: float, seq_width: int, seq_height: int):
    """
    Adiciona efeito Motion a um clipitem de vídeo no formato Premiere Pro.

    scale: porcentagem (ex: 177.78)
    seq_width/seq_height: dimensões da sequência (para calcular center em pixels)
    """
    fltr = ET.SubElement(clipitem, 'filter')
    effect = ET.SubElement(fltr, 'effect')
    ET.SubElement(effect, 'name').text = 'motion'
    ET.SubElement(effect, 'effectid').text = 'motion'
    ET.SubElement(effect, 'effectcategory').text = 'motion'
    ET.SubElement(effect, 'effecttype').text = 'motion'
    ET.SubElement(effect, 'mediatype').text = 'video'
    ET.SubElement(effect, 'pproBypass').text = 'false'

    # Scale
    p_scale = ET.SubElement(effect, 'parameter', authoringApp='PremierePro')
    ET.SubElement(p_scale, 'parameterid').text = 'scale'
    ET.SubElement(p_scale, 'name').text = 'Scale'
    ET.SubElement(p_scale, 'valuemin').text = '0'
    ET.SubElement(p_scale, 'valuemax').text = '600'
    ET.SubElement(p_scale, 'value').text = f'{scale:.2f}'

    # Center — coordenadas em pixels, centro da sequência
    p_center = ET.SubElement(effect, 'parameter', authoringApp='PremierePro')
    ET.SubElement(p_center, 'parameterid').text = 'center'
    ET.SubElement(p_center, 'name').text = 'Center'
    val = ET.SubElement(p_center, 'value')
    ET.SubElement(val, 'horiz').text = str(seq_width / 2)
    ET.SubElement(val, 'vert').text = str(seq_height / 2)


def generate_cut_xml(
    original_xml_path: str,
    segments: List[MatchedSegment],
    subclips_per_segment: List[List[SubClip]],
    output_path: str,
    output_name: str = "Podcast Cortes",
    vertical: bool = False
) -> str:
    """
    Gera XML FCP7 recortando trechos do XML original.

    vertical=True: gera sequência 1080x1920 (9:16) com crop centralizado.
    Os clips são escalados para preencher a altura e cropados nas laterais.
    """
    tree = ET.parse(original_xml_path)
    root = tree.getroot()
    orig_seq = root.find('.//sequence')

    rate_elem = orig_seq.find('rate')
    timebase = int(rate_elem.findtext('timebase', '30'))
    ntsc = rate_elem.findtext('ntsc', 'FALSE').upper() == 'TRUE'

    # Dimensões da fonte (para calcular scale no modo vertical)
    orig_vfmt = orig_seq.find('.//media/video/format')
    orig_sc = orig_vfmt.find('samplecharacteristics') if orig_vfmt is not None else None
    src_width = int(orig_sc.findtext('width', '3840')) if orig_sc is not None else 3840
    src_height = int(orig_sc.findtext('height', '2160')) if orig_sc is not None else 2160

    # Dimensões de saída
    if vertical:
        # Mantém a resolução proporcional à fonte (4K → 2160x3840, HD → 1080x1920)
        out_width = src_height   # 2160 para 4K, 1080 para HD
        out_height = src_width   # 3840 para 4K, 1920 para HD
        # Scale para preencher a altura do frame vertical
        fill_scale = max(out_width / src_width, out_height / src_height) * 100
    else:
        out_width = src_width
        out_height = src_height
        fill_scale = 100.0

    orig_video = orig_seq.find('.//media/video')
    orig_audio = orig_seq.find('.//media/audio')
    orig_video_tracks = orig_video.findall('track') if orig_video is not None else []
    orig_audio_tracks = orig_audio.findall('track') if orig_audio is not None else []

    # Coleta definições completas de <file>
    # IMPORTANTE: atualiza pathurl para refletir paths recuperados
    # (XMLs do Premiere podem ter paths obsoletos quando pastas foram renomeadas)
    import os
    from urllib.parse import unquote, quote
    file_defs = {}
    for file_elem in root.findall('.//file'):
        fid = file_elem.get('id')
        pathurl = file_elem.findtext('pathurl', '')
        if not fid or not pathurl:
            continue

        # Decodifica pathurl para caminho local
        local = pathurl
        for prefix in ['file:///localhost/', 'file://localhost/', 'file:///', 'file://']:
            if local.startswith(prefix):
                local = local[len(prefix):]
                break
        local = unquote(local)
        if len(local) >= 2 and local[1] == '/' and local[0].isalpha():
            local = local[0] + ':' + local[1:]

        # Se path não existe, tenta recuperar (busca arquivo pelo nome)
        if not os.path.exists(local):
            recovered = _recover_file_path(local)
            if recovered:
                # Atualiza o pathurl no file_elem para o path recuperado
                new_pathurl = _local_to_pathurl_premiere(recovered)
                pathurl_elem = file_elem.find('pathurl')
                if pathurl_elem is not None:
                    pathurl_elem.text = new_pathurl

        file_defs[fid] = file_elem

    # Janelas de corte
    cut_windows = []
    for seg, subclips in zip(segments, subclips_per_segment):
        for sc in subclips:
            if sc.end_frame > sc.start_frame:
                cut_windows.append((sc.start_frame, sc.end_frame))

    if not cut_windows:
        raise ValueError("Nenhuma janela de corte válida.")

    total_frames = sum(end - start for start, end in cut_windows)

    # ── Novo XML ─────────────────────────────────────────────────────────────
    xmeml = ET.Element('xmeml', version='5')
    new_seq = ET.SubElement(xmeml, 'sequence')
    ET.SubElement(new_seq, 'name').text = output_name

    new_rate = ET.SubElement(new_seq, 'rate')
    ET.SubElement(new_rate, 'timebase').text = str(timebase)
    ET.SubElement(new_rate, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'

    ET.SubElement(new_seq, 'duration').text = str(total_frames)

    tc = ET.SubElement(new_seq, 'timecode')
    tc_rate = ET.SubElement(tc, 'rate')
    ET.SubElement(tc_rate, 'timebase').text = str(timebase)
    ET.SubElement(tc_rate, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'
    ET.SubElement(tc, 'string').text = '00:00:00:00'
    ET.SubElement(tc, 'frame').text = '0'
    ET.SubElement(tc, 'displayformat').text = 'NDF'

    new_media = ET.SubElement(new_seq, 'media')

    # ── Vídeo ────────────────────────────────────────────────────────────────
    new_video = ET.SubElement(new_media, 'video')

    # Format com dimensões corretas
    fmt = ET.SubElement(new_video, 'format')
    sc_elem = ET.SubElement(fmt, 'samplecharacteristics')
    fmt_rate = ET.SubElement(sc_elem, 'rate')
    ET.SubElement(fmt_rate, 'timebase').text = str(timebase)
    ET.SubElement(fmt_rate, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'
    ET.SubElement(sc_elem, 'width').text = str(out_width)
    ET.SubElement(sc_elem, 'height').text = str(out_height)

    file_ids_used = set()

    for track_idx, orig_track in enumerate(orig_video_tracks):
        new_track = ET.SubElement(new_video, 'track')
        timeline_pos = 0

        for win_idx, (win_start, win_end) in enumerate(cut_windows):
            for orig_clip in orig_track.findall('clipitem'):
                clip_start = int(orig_clip.findtext('start', '-1'))
                clip_end = int(orig_clip.findtext('end', '-1'))
                if clip_start == -1 or clip_end == -1:
                    continue

                inter_start = max(clip_start, win_start)
                inter_end = min(clip_end, win_end)
                if inter_start >= inter_end:
                    continue

                orig_in = int(orig_clip.findtext('in', '0'))
                offset = inter_start - clip_start
                new_in = orig_in + offset
                new_out = new_in + (inter_end - inter_start)
                new_start = timeline_pos + (inter_start - win_start)
                new_end = timeline_pos + (inter_end - win_start)

                clip_id = f"clip-v{track_idx}-w{win_idx}-{new_start}"
                new_clip = ET.SubElement(new_track, 'clipitem', id=clip_id)
                ET.SubElement(new_clip, 'name').text = orig_clip.findtext('name', '')
                ET.SubElement(new_clip, 'enabled').text = orig_clip.findtext('enabled', 'TRUE')

                cr = ET.SubElement(new_clip, 'rate')
                ET.SubElement(cr, 'timebase').text = str(timebase)
                ET.SubElement(cr, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'

                ET.SubElement(new_clip, 'start').text = str(new_start)
                ET.SubElement(new_clip, 'end').text = str(new_end)
                ET.SubElement(new_clip, 'in').text = str(new_in)
                ET.SubElement(new_clip, 'out').text = str(new_out)

                # File reference
                orig_file = orig_clip.find('file')
                if orig_file is not None:
                    fid = orig_file.get('id', '')
                    if fid and fid not in file_ids_used and fid in file_defs:
                        new_clip.append(copy.deepcopy(file_defs[fid]))
                        file_ids_used.add(fid)
                    else:
                        ET.SubElement(new_clip, 'file', id=fid)

                # Nota: reframe vertical é aplicado via ExtendScript após importação
                # (mais confiável que motion filter no XML)

            timeline_pos += (win_end - win_start)

    # ── Áudio ────────────────────────────────────────────────────────────────
    new_audio = ET.SubElement(new_media, 'audio')

    orig_afmt = orig_audio.find('format') if orig_audio is not None else None
    if orig_afmt is not None:
        new_audio.append(copy.deepcopy(orig_afmt))

    for track_idx, orig_track in enumerate(orig_audio_tracks):
        new_track = ET.SubElement(new_audio, 'track')
        timeline_pos = 0

        for win_idx, (win_start, win_end) in enumerate(cut_windows):
            for orig_clip in orig_track.findall('clipitem'):
                clip_start = int(orig_clip.findtext('start', '-1'))
                clip_end = int(orig_clip.findtext('end', '-1'))
                if clip_start == -1 or clip_end == -1:
                    continue

                inter_start = max(clip_start, win_start)
                inter_end = min(clip_end, win_end)
                if inter_start >= inter_end:
                    continue

                orig_in = int(orig_clip.findtext('in', '0'))
                offset = inter_start - clip_start
                new_in = orig_in + offset
                new_out = new_in + (inter_end - inter_start)
                new_start = timeline_pos + (inter_start - win_start)
                new_end = timeline_pos + (inter_end - win_start)

                clip_id = f"clip-a{track_idx}-w{win_idx}-{new_start}"
                new_clip = ET.SubElement(new_track, 'clipitem', id=clip_id)
                ET.SubElement(new_clip, 'name').text = orig_clip.findtext('name', '')
                ET.SubElement(new_clip, 'enabled').text = orig_clip.findtext('enabled', 'TRUE')

                cr = ET.SubElement(new_clip, 'rate')
                ET.SubElement(cr, 'timebase').text = str(timebase)
                ET.SubElement(cr, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'

                ET.SubElement(new_clip, 'start').text = str(new_start)
                ET.SubElement(new_clip, 'end').text = str(new_end)
                ET.SubElement(new_clip, 'in').text = str(new_in)
                ET.SubElement(new_clip, 'out').text = str(new_out)

                orig_file = orig_clip.find('file')
                if orig_file is not None:
                    fid = orig_file.get('id', '')
                    if fid and fid not in file_ids_used and fid in file_defs:
                        new_clip.append(copy.deepcopy(file_defs[fid]))
                        file_ids_used.add(fid)
                    else:
                        ET.SubElement(new_clip, 'file', id=fid)

            timeline_pos += (win_end - win_start)

    # Serializa
    xml_str = minidom.parseString(ET.tostring(xmeml, encoding='unicode')).toprettyxml(indent='  ')
    xml_str = '\n'.join(line for line in xml_str.split('\n') if line.strip())

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(xml_str)

    return output_path


# ─── Path Recovery ────────────────────────────────────────────────────────────

_RECOVER_CACHE = {}

def _recover_file_path(broken_path: str) -> str:
    """Busca arquivo pelo nome em pastas pai se o path original quebrou."""
    import os
    if broken_path in _RECOVER_CACHE:
        return _RECOVER_CACHE[broken_path]

    filename = os.path.basename(broken_path)
    if not filename:
        return ''

    parts = broken_path.replace('\\', '/').split('/')
    for i in range(len(parts) - 1, 0, -1):
        parent = '/'.join(parts[:i])
        if not parent or not os.path.exists(parent):
            continue
        try:
            for root_dir, dirs, files in os.walk(parent):
                depth = root_dir[len(parent):].count(os.sep)
                if depth > 3:
                    dirs[:] = []
                    continue
                if filename in files:
                    found = os.path.join(root_dir, filename).replace('\\', '/')
                    _RECOVER_CACHE[broken_path] = found
                    return found
        except Exception:
            continue
        break

    _RECOVER_CACHE[broken_path] = ''
    return ''


def _local_to_pathurl_premiere(local_path: str) -> str:
    """Converte path local para formato de pathurl do Premiere (file://localhost/)."""
    path = local_path.replace('\\', '/')
    path = path.replace('#', '%23')
    if not path.startswith('/'):
        path = '/' + path
    return 'file://localhost' + path


# ─── Geração XML a partir de vídeo único (sem XML original) ─────────────────

def generate_cut_xml_from_video(
    video_path: str,
    sequence,
    segments,
    subclips_per_segment,
    output_path: str,
    output_name: str = "Podcast Cortes",
    vertical: bool = False
) -> str:
    """
    Gera XML FCP7 a partir de um único arquivo de vídeo (modo MP4 input).
    Cria 1 track de vídeo e 1 de áudio referenciando o mesmo arquivo.
    """
    timebase = sequence.timebase
    ntsc = sequence.ntsc
    src_width = getattr(sequence, '_video_width', 1920)
    src_height = getattr(sequence, '_video_height', 1080)

    # Dimensões de saída (vertical ou horizontal)
    if vertical:
        out_width = src_height
        out_height = src_width
        fill_scale = max(out_width / src_width, out_height / src_height) * 100
    else:
        out_width = src_width
        out_height = src_height
        fill_scale = 100.0

    # Janelas de corte
    cut_windows = []
    for seg, subclips in zip(segments, subclips_per_segment):
        for sc in subclips:
            if sc.end_frame > sc.start_frame:
                cut_windows.append((sc.start_frame, sc.end_frame))

    if not cut_windows:
        raise ValueError("Nenhuma janela de corte válida.")

    total_frames = sum(end - start for start, end in cut_windows)

    # Cria XML
    xmeml = ET.Element('xmeml', version='5')
    new_seq = ET.SubElement(xmeml, 'sequence')
    ET.SubElement(new_seq, 'name').text = output_name

    new_rate = ET.SubElement(new_seq, 'rate')
    ET.SubElement(new_rate, 'timebase').text = str(timebase)
    ET.SubElement(new_rate, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'
    ET.SubElement(new_seq, 'duration').text = str(total_frames)

    tc = ET.SubElement(new_seq, 'timecode')
    tc_rate = ET.SubElement(tc, 'rate')
    ET.SubElement(tc_rate, 'timebase').text = str(timebase)
    ET.SubElement(tc_rate, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'
    ET.SubElement(tc, 'string').text = '00:00:00:00'
    ET.SubElement(tc, 'frame').text = '0'
    ET.SubElement(tc, 'displayformat').text = 'NDF'

    new_media = ET.SubElement(new_seq, 'media')

    # Vídeo
    new_video = ET.SubElement(new_media, 'video')
    fmt = ET.SubElement(new_video, 'format')
    sc_elem = ET.SubElement(fmt, 'samplecharacteristics')
    fmt_rate = ET.SubElement(sc_elem, 'rate')
    ET.SubElement(fmt_rate, 'timebase').text = str(timebase)
    ET.SubElement(fmt_rate, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'
    ET.SubElement(sc_elem, 'width').text = str(out_width)
    ET.SubElement(sc_elem, 'height').text = str(out_height)

    video_track = ET.SubElement(new_video, 'track')

    # Áudio
    new_audio = ET.SubElement(new_media, 'audio')
    audio_track = ET.SubElement(new_audio, 'track')

    # Cria file element (uma vez só)
    file_id = 'file-1'
    file_pathurl = _local_to_pathurl_premiere(video_path)
    file_name = Path(video_path).stem

    def make_file_elem():
        fe = ET.Element('file', id=file_id)
        ET.SubElement(fe, 'name').text = file_name
        ET.SubElement(fe, 'pathurl').text = file_pathurl
        fr = ET.SubElement(fe, 'rate')
        ET.SubElement(fr, 'timebase').text = str(timebase)
        ET.SubElement(fr, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'
        fmedia = ET.SubElement(fe, 'media')
        fv = ET.SubElement(fmedia, 'video')
        fvsc = ET.SubElement(fv, 'samplecharacteristics')
        fvrate = ET.SubElement(fvsc, 'rate')
        ET.SubElement(fvrate, 'timebase').text = str(timebase)
        ET.SubElement(fvrate, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'
        ET.SubElement(fvsc, 'width').text = str(src_width)
        ET.SubElement(fvsc, 'height').text = str(src_height)
        fa = ET.SubElement(fmedia, 'audio')
        fasc = ET.SubElement(fa, 'samplecharacteristics')
        ET.SubElement(fasc, 'depth').text = '16'
        ET.SubElement(fasc, 'samplerate').text = '48000'
        return fe

    # Para cada janela, cria clipitem de vídeo e áudio
    timeline_pos = 0
    file_inserted = False

    for win_idx, (win_start, win_end) in enumerate(cut_windows):
        win_dur = win_end - win_start

        # Clipitem de vídeo
        v_clip = ET.SubElement(video_track, 'clipitem', id=f'clip-v-{win_idx}')
        ET.SubElement(v_clip, 'name').text = file_name
        ET.SubElement(v_clip, 'enabled').text = 'TRUE'
        cr = ET.SubElement(v_clip, 'rate')
        ET.SubElement(cr, 'timebase').text = str(timebase)
        ET.SubElement(cr, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'
        ET.SubElement(v_clip, 'start').text = str(timeline_pos)
        ET.SubElement(v_clip, 'end').text = str(timeline_pos + win_dur)
        ET.SubElement(v_clip, 'in').text = str(win_start)
        ET.SubElement(v_clip, 'out').text = str(win_end)

        if not file_inserted:
            v_clip.append(make_file_elem())
            file_inserted = True
        else:
            ET.SubElement(v_clip, 'file', id=file_id)

        # Clipitem de áudio (mesmo arquivo)
        a_clip = ET.SubElement(audio_track, 'clipitem', id=f'clip-a-{win_idx}')
        ET.SubElement(a_clip, 'name').text = file_name
        ET.SubElement(a_clip, 'enabled').text = 'TRUE'
        ar = ET.SubElement(a_clip, 'rate')
        ET.SubElement(ar, 'timebase').text = str(timebase)
        ET.SubElement(ar, 'ntsc').text = 'TRUE' if ntsc else 'FALSE'
        ET.SubElement(a_clip, 'start').text = str(timeline_pos)
        ET.SubElement(a_clip, 'end').text = str(timeline_pos + win_dur)
        ET.SubElement(a_clip, 'in').text = str(win_start)
        ET.SubElement(a_clip, 'out').text = str(win_end)
        ET.SubElement(a_clip, 'file', id=file_id)

        timeline_pos += win_dur

    # Serializa
    xml_str = minidom.parseString(ET.tostring(xmeml, encoding='unicode')).toprettyxml(indent='  ')
    xml_str = '\n'.join(line for line in xml_str.split('\n') if line.strip())

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(xml_str)

    return output_path
