import xml.etree.ElementTree as ET
from urllib.parse import unquote, quote
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional
import re


@dataclass
class ClipItem:
    id: str
    name: str
    start_frame: int      # posição de início na timeline (em frames)
    end_frame: int        # posição de fim na timeline (em frames)
    in_frame: int         # ponto de entrada no clipe fonte
    out_frame: int        # ponto de saída no clipe fonte
    file_path: Optional[str]
    timebase: int         # ex: 30 para 29.97, 25 para 25fps
    ntsc: bool            # True = 29.97fps, False = timebase exato

    @property
    def fps(self) -> float:
        """FPS real do clipe."""
        if self.ntsc:
            return self.timebase * 1000.0 / 1001.0
        return float(self.timebase)

    @property
    def duration_frames(self) -> int:
        return self.end_frame - self.start_frame

    @property
    def duration_seconds(self) -> float:
        return self.duration_frames / self.fps

    @property
    def start_seconds(self) -> float:
        return self.start_frame / self.fps

    @property
    def in_seconds(self) -> float:
        return self.in_frame / self.fps

    @property
    def out_seconds(self) -> float:
        return self.out_frame / self.fps


@dataclass
class Sequence:
    name: str
    timebase: int
    ntsc: bool
    duration_frames: int
    audio_clips: List[ClipItem] = field(default_factory=list)
    video_clips: List[ClipItem] = field(default_factory=list)

    @property
    def fps(self) -> float:
        if self.ntsc:
            return self.timebase * 1000.0 / 1001.0
        return float(self.timebase)

    @property
    def duration_seconds(self) -> float:
        return self.duration_frames / self.fps

    def frames_to_seconds(self, frames: int) -> float:
        return frames / self.fps

    def seconds_to_frames(self, seconds: float) -> int:
        return round(seconds * self.fps)

    def timecode_to_frames(self, tc: str) -> int:
        """Converte HH:MM:SS:FF → frames."""
        # Aceita HH:MM:SS:FF e HH:MM:SS;FF (drop frame)
        tc = tc.replace(';', ':')
        parts = tc.split(':')
        if len(parts) != 4:
            raise ValueError(f"Timecode inválido: {tc}")
        h, m, s, f = int(parts[0]), int(parts[1]), int(parts[2]), int(parts[3])
        return (h * 3600 + m * 60 + s) * self.timebase + f

    def frames_to_timecode(self, frames: int) -> str:
        """Converte frames → HH:MM:SS:FF."""
        tb = self.timebase
        h = frames // (tb * 3600)
        frames %= tb * 3600
        m = frames // (tb * 60)
        frames %= tb * 60
        s = frames // tb
        f = frames % tb
        return f"{h:02d}:{m:02d}:{s:02d}:{f:02d}"

    def seconds_to_timecode(self, seconds: float) -> str:
        return self.frames_to_timecode(self.seconds_to_frames(seconds))


class PremiereXMLParser:
    """
    Faz o parse de XML exportado pelo Premiere Pro (formato FCP7/xmeml).
    Export path: File → Export → Final Cut Pro XML
    """

    def __init__(self, xml_path: str):
        self.xml_path = xml_path
        self.tree = ET.parse(xml_path)
        self.root = self.tree.getroot()

    def parse(self) -> Sequence:
        # Elemento <sequence> pode estar direto ou dentro de <xmeml>
        seq_elem = self.root.find('.//sequence')
        if seq_elem is None:
            raise ValueError("Nenhuma <sequence> encontrada no XML.")

        name = seq_elem.findtext('name', 'Untitled')
        rate_elem = seq_elem.find('rate')
        timebase = int(rate_elem.findtext('timebase', '30')) if rate_elem else 30
        ntsc = (rate_elem.findtext('ntsc', 'FALSE').upper() == 'TRUE') if rate_elem else False
        duration = int(seq_elem.findtext('duration', '0'))

        sequence = Sequence(name=name, timebase=timebase, ntsc=ntsc, duration_frames=duration)

        # Registra arquivos definidos no nível do projeto (referências reutilizadas)
        file_registry = self._build_file_registry()

        # Parseia trilhas de áudio
        audio_elem = seq_elem.find('.//media/audio')
        if audio_elem:
            for track in audio_elem.findall('track'):
                for clipitem in track.findall('clipitem'):
                    clip = self._parse_clipitem(clipitem, file_registry, timebase, ntsc)
                    if clip:
                        sequence.audio_clips.append(clip)

        # Parseia trilhas de vídeo (para multicam, cada clipitem de vídeo referencia um arquivo)
        video_elem = seq_elem.find('.//media/video')
        if video_elem:
            for track in video_elem.findall('track'):
                for clipitem in track.findall('clipitem'):
                    clip = self._parse_clipitem(clipitem, file_registry, timebase, ntsc)
                    if clip:
                        sequence.video_clips.append(clip)

        return sequence

    def _build_file_registry(self) -> dict:
        """Mapeia id → caminho para arquivos referenciados no XML."""
        registry = {}
        for file_elem in self.root.findall('.//file'):
            fid = file_elem.get('id')
            pathurl = file_elem.findtext('pathurl', '')
            if fid and pathurl:
                path = self._pathurl_to_local(pathurl)
                registry[fid] = path
        return registry

    def _pathurl_to_local(self, pathurl: str) -> str:
        """Converte file:///C:/path/to/file.mp4 → C:/path/to/file.mp4
        Se path não existe, tenta buscar o arquivo pelo nome em pastas próximas
        (XMLs podem ter paths obsoletos se as pastas foram renomeadas)."""
        path = pathurl
        for prefix in ['file:///localhost/', 'file://localhost/', 'file:///', 'file://']:
            if path.startswith(prefix):
                path = path[len(prefix):]
                break
        path = unquote(path)
        if len(path) >= 2 and path[1] == '/' and path[0].isalpha():
            path = path[0] + ':' + path[1:]

        # Se path existe, retorna direto
        import os
        if os.path.exists(path):
            return path

        # Path quebrado: tenta recuperar buscando o arquivo pelo nome
        # em pastas pais (até 5 níveis acima)
        recovered = self._try_recover_path(path)
        return recovered if recovered else path

    def _try_recover_path(self, broken_path: str) -> Optional[str]:
        """Busca arquivo pelo nome em pastas próximas se o path quebrou."""
        import os
        from pathlib import Path as PPath

        filename = os.path.basename(broken_path)
        if not filename:
            return None

        # Cache de buscas já feitas (evita re-escanear mesmas pastas)
        if not hasattr(self, '_path_cache'):
            self._path_cache = {}
        if broken_path in self._path_cache:
            return self._path_cache[broken_path]

        # Tenta subir pastas e buscar o arquivo
        parts = broken_path.replace('\\', '/').split('/')
        for i in range(len(parts) - 1, 0, -1):
            parent = '/'.join(parts[:i])
            if not parent or not os.path.exists(parent):
                continue
            # Busca recursiva na pasta pai (max 3 níveis de profundidade)
            try:
                for root, dirs, files in os.walk(parent):
                    # Limita profundidade
                    depth = root[len(parent):].count(os.sep)
                    if depth > 3:
                        dirs[:] = []
                        continue
                    if filename in files:
                        found = os.path.join(root, filename).replace('\\', '/')
                        self._path_cache[broken_path] = found
                        return found
            except Exception:
                continue
            break  # só busca no primeiro pai válido

        self._path_cache[broken_path] = None
        return None

    def _parse_clipitem(self, clipitem: ET.Element, file_registry: dict,
                        timebase: int, ntsc: bool) -> Optional[ClipItem]:
        # Ignora clips desabilitados
        if clipitem.findtext('enabled', 'TRUE').upper() == 'FALSE':
            return None

        start_str = clipitem.findtext('start', '-1')
        end_str = clipitem.findtext('end', '-1')
        in_str = clipitem.findtext('in', '-1')
        out_str = clipitem.findtext('out', '-1')

        # -1 indica posição indefinida (transition, gerador, etc.) — pula
        if '-1' in [start_str, end_str, in_str, out_str]:
            return None

        file_path = None
        file_elem = clipitem.find('file')
        if file_elem is not None:
            fid = file_elem.get('id', '')
            pathurl = file_elem.findtext('pathurl', '')
            if pathurl:
                file_path = self._pathurl_to_local(pathurl)
            elif fid in file_registry:
                file_path = file_registry[fid]

        return ClipItem(
            id=clipitem.get('id', ''),
            name=clipitem.findtext('name', ''),
            start_frame=int(start_str),
            end_frame=int(end_str),
            in_frame=int(in_str),
            out_frame=int(out_str),
            file_path=file_path,
            timebase=timebase,
            ntsc=ntsc
        )
