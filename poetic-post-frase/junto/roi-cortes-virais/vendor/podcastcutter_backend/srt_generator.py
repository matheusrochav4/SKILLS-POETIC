"""
Gera arquivo SRT com a transcricao dos trechos cortados.

Os timestamps sao ajustados para a nova timeline (cortes em sequencia)
e o agrupamento de palavras em legendas usa a logica gramatical do
projeto 02 (EditPro): respeita pontuacao, linkers/starters do portugues,
limita 2-3 palavras por bloco com extensao a 5 quando termina em conector.
"""

from typing import List, Dict, Tuple
import re

from segment_matcher import MatchedSegment
from silence_remover import SubClip


# ---------------------------------------------------------------------------
# Vocabulario gramatical (portado de 02_EDITPRO/.../transcribe/transcriber.py)
# ---------------------------------------------------------------------------

# Linkers: artigos, preposicoes, contracoes, pronomes relativos, conjuncoes
# subordinativas, verbos curtos de ligacao. Nao devem terminar um caption.
_PT_LINKERS = frozenset([
    'o', 'a', 'os', 'as', 'um', 'uma', 'uns', 'umas',
    'de', 'em', 'com', 'por', 'para', 'pra', 'pro', 'sobre', 'sob',
    'até', 'ate', 'entre', 'contra', 'desde', 'durante', 'mediante', 'perante',
    'sem', 'segundo',
    'do', 'da', 'dos', 'das', 'no', 'na', 'nos', 'nas',
    'ao', 'aos', 'num', 'numa', 'nuns', 'numas',
    'dum', 'duma', 'duns', 'dumas',
    'pelo', 'pela', 'pelos', 'pelas',
    'desse', 'dessa', 'desses', 'dessas', 'desta', 'deste', 'destas', 'destes',
    'daquele', 'daquela', 'daqueles', 'daquelas',
    'disso', 'disto', 'daquilo',
    'que', 'qual', 'quais', 'quem', 'cujo', 'cuja', 'cujos', 'cujas', 'onde',
    'como',
    'porque', 'porquê', 'pois', 'quando', 'enquanto', 'conforme', 'embora', 'caso',
    'me', 'te', 'se', 'lhe', 'lhes', 'vos',
    'é', 'são', 'foi', 'era', 'eram', 'foram',
    'está', 'esta', 'estão', 'estao', 'estava', 'estavam',
    'tem', 'têm', 'tinha', 'tinham',
    'há', 'havia', 'haviam',
    'vai', 'vão', 'vao', 'ia', 'iam',
    'pode', 'podem', 'podia', 'podiam',
    'deve', 'devem', 'devia', 'deviam',
])

# Starters: boas iniciadoras de caption. Quando aparecem com bloco atual ja
# completo (>= target_words) e ultimo nao-linker, fecham o bloco.
# IMPORTANTE: preservar acentos pra nao confundir "e" (conj) com "é" (verbo).
_PT_STARTERS = frozenset([
    'e', 'ou', 'mas', 'porém', 'porem',
    'todavia', 'contudo', 'entretanto',
    'então', 'entao', 'logo', 'portanto', 'pois',
    'porque', 'porquê', 'quando', 'enquanto', 'embora', 'se', 'caso',
    'como', 'conforme',
    'que',
    'realmente', 'certamente', 'claramente', 'obviamente',
    'geralmente', 'naturalmente', 'evidentemente', 'aparentemente',
    'tipicamente', 'frequentemente', 'normalmente',
    'tudo', 'todo', 'toda', 'todos', 'todas',
    'isso', 'isto', 'aquilo',
    'nada', 'algo', 'alguem', 'alguém', 'ninguem', 'ninguém',
])

# Solo starters: alem de fechar o anterior, ficam em caption proprio.
_PT_SOLO_STARTERS = frozenset([
    'inclusive', 'absolutamente', 'especificamente',
    'principalmente', 'basicamente', 'especialmente',
])

# Preposicoes simples (formam unidade com nome proprio que segue).
_PT_SIMPLE_PREPS = frozenset([
    'de', 'da', 'do', 'das', 'dos',
    'em', 'na', 'no', 'nas', 'nos',
    'a', 'ao', 'à', 'aos', 'às',
    'pra', 'pro', 'para',
    'com', 'sem', 'por',
])


def _normalize_word(text: str) -> str:
    """Lowercase + sem pontuacao periferica. PRESERVA acentos."""
    s = text.lower().strip()
    return s.strip(',.!?;:—…"\'“”()[]{}«»')


def _is_linker(text: str) -> bool:
    return _normalize_word(text) in _PT_LINKERS


def _is_starter(text: str) -> bool:
    return _normalize_word(text) in _PT_STARTERS


def _is_solo_starter(text: str) -> bool:
    return _normalize_word(text) in _PT_SOLO_STARTERS


def _is_simple_prep(text: str) -> bool:
    return _normalize_word(text) in _PT_SIMPLE_PREPS


def _is_proper_noun(text: str) -> bool:
    """Heuristica: comeca com letra maiuscula apos strip de pontuacao."""
    if not text:
        return False
    s = text.strip(',.!?;:—…"\'“”()[]{}«»')
    if not s:
        return False
    return s[0].isalpha() and s[0].isupper()


def _clean_speech_artifacts(text: str) -> str:
    """Normaliza ce/ces/vc/vcs -> voce/voces preservando capitalizacao."""
    def _expand(match, expansion: str) -> str:
        word = match.group(0)
        if word.isupper():
            return expansion.upper()
        if word[0].isupper():
            return expansion.capitalize()
        return expansion

    text = re.sub(r'\bc[êe]s\b', lambda m: _expand(m, 'vocês'), text, flags=re.IGNORECASE)
    # (?!-): "CE-CET" (gaguejo antes de sigla) virava "VOCÊ-CET"
    text = re.sub(r'\bc[êe]\b(?!-)', lambda m: _expand(m, 'você'), text, flags=re.IGNORECASE)
    text = re.sub(r'\bvcs\b', lambda m: _expand(m, 'vocês'), text, flags=re.IGNORECASE)
    text = re.sub(r'\bvc\b', lambda m: _expand(m, 'você'), text, flags=re.IGNORECASE)
    return text


def _convert_numbers(text: str) -> str:
    """Converte numeros por extenso para digitos (acima de 10)."""
    replacements = {
        'onze': '11', 'doze': '12', 'treze': '13', 'quatorze': '14', 'catorze': '14',
        'quinze': '15', 'dezesseis': '16', 'dezessete': '17', 'dezoito': '18',
        'dezenove': '19', 'vinte': '20', 'trinta': '30', 'quarenta': '40',
        'cinquenta': '50', 'sessenta': '60', 'setenta': '70', 'oitenta': '80',
        'noventa': '90', 'cem': '100', 'cento': '100', 'duzentos': '200',
        'trezentos': '300', 'quatrocentos': '400', 'quinhentos': '500',
        'seiscentos': '600', 'setecentos': '700', 'oitocentos': '800',
        'novecentos': '900',
        # mil/milhão/milhões ficam por extenso: "dois milhões" virava "dois 1.000.000"
        # e "120 milhões" virava "120 1.000.000" (convenção ROI: "R$100 mil", "120 milhões")
    }
    result = text
    for word, num in replacements.items():
        result = re.sub(r'\b' + word + r'\b', num, result, flags=re.IGNORECASE)
    return result


# ---------------------------------------------------------------------------
# Agrupamento gramatical (portado de 02)
# ---------------------------------------------------------------------------

def group_words_smart(
    words: List[Dict],
    target_words: int = 2,
    max_words: int = 3,
    hard_max_words: int = 5,
    extend_max_chars: int = 22,
    max_chars_per_caption: int = 24,
    respect_grammar: bool = True,
) -> List[List[Dict]]:
    """
    Agrupa palavras em blocos respeitando pontuacao e gramatica do portugues.
    Retorna lista de groups; cada group eh lista de word dicts.
    """
    real_words = [w for w in words if w.get('type') == 'word' and w.get('start') is not None]
    if not real_words:
        return []

    BREAK_PUNCT = set(',.!?;:—…')

    def joined_chars(group: List[Dict]) -> int:
        if not group:
            return 0
        return sum(len(w.get('text', '').strip()) for w in group) + max(0, len(group) - 1)

    groups: List[List[Dict]] = []
    current: List[Dict] = []
    just_added_solo_starter = False

    for w in real_words:
        text = w.get('text', '').strip()
        if not text:
            continue

        is_solo_st = respect_grammar and _is_solo_starter(text)
        is_starter_word = respect_grammar and _is_starter(text)

        # PRE-CHECK 0: anterior solo_starter de 1 palavra + atual nao solo -> fecha solo
        if just_added_solo_starter and not is_solo_st and len(current) == 1:
            groups.append(current)
            current = []
            just_added_solo_starter = False

        # PRE-CHECK A: solo_starter fecha caption anterior mesmo se termina em linker
        if respect_grammar and current and is_solo_st:
            groups.append(current)
            current = []

        # PRE-CHECK B: starter regular fecha se completo e nao termina em linker
        elif respect_grammar and current and len(current) >= target_words and is_starter_word:
            last_text_in_current = current[-1].get('text', '').strip()
            if not _is_linker(last_text_in_current):
                groups.append(current)
                current = []

        # PRE-CHECK C: estourar max_chars_per_caption fecha antes
        if current and len(current) >= 2:
            cand_chars = joined_chars(current) + 1 + len(text)
            if cand_chars > max_chars_per_caption:
                last_text_in_current = current[-1].get('text', '').strip()
                if not _is_linker(last_text_in_current):
                    groups.append(current)
                    current = []

        # PRE-CHECK D: nome proprio apos preposicao simples — move a prep
        if (respect_grammar and current and len(current) >= 2
                and _is_proper_noun(text) and not _is_proper_noun(current[-1].get('text', ''))):
            last_text_in_current = current[-1].get('text', '').strip()
            if _is_simple_prep(last_text_in_current):
                prep_word = current.pop()
                if current:
                    groups.append(current)
                current = [prep_word]

        # PRE-CHECK E: depois de nome proprio, fecha antes de palavra nao-proprio
        if (respect_grammar and current and len(current) >= 2
                and _is_proper_noun(current[-1].get('text', ''))
                and not _is_proper_noun(text)):
            groups.append(current)
            current = []

        # PRE-CHECK F: starter + starter consecutivos — primeiro fica sozinho
        if (respect_grammar and len(current) == 1 and is_starter_word
                and _is_starter(current[0].get('text', ''))):
            groups.append(current)
            current = []

        current.append(w)
        last_char = text[-1]
        n = len(current)

        just_added_solo_starter = (is_solo_st and n == 1)

        if last_char in BREAK_PUNCT:
            groups.append(current); current = []
            just_added_solo_starter = False
            continue

        last_is_linker = respect_grammar and _is_linker(text)

        if n >= hard_max_words:
            groups.append(current); current = []; continue

        if n >= max_words:
            if not last_is_linker:
                groups.append(current); current = []
            continue

        if n >= target_words:
            if not last_is_linker:
                if joined_chars(current) > extend_max_chars:
                    groups.append(current); current = []
                    continue

    if current:
        groups.append(current)

    return groups


def caption_text_from_group(group: List[Dict]) -> str:
    """Texto final limpo de um grupo: junta + normaliza ce/voce + numeros + 1 linha."""
    raw_text = ' '.join(w.get('text', '').strip() for w in group)
    text = _clean_speech_artifacts(raw_text)
    text = _convert_numbers(text)
    text = text.replace('\n', ' ').replace('\r', '').replace('\t', ' ')
    return re.sub(r'\s+', ' ', text).strip()


# ---------------------------------------------------------------------------
# API publica
# ---------------------------------------------------------------------------

def generate_srt(
    transcription: Dict,
    segments: List[MatchedSegment],
    subclips_per_segment: List[List[SubClip]],
    output_path: str,
    target_words: int = 2,
    max_words: int = 3,
    hard_max_words: int = 5,
    extend_max_chars: int = 22,
    max_chars_per_caption: int = 24,
    respect_grammar: bool = True,
) -> str:
    """
    Gera arquivo SRT com a transcricao recortada e retimada.

    Para cada janela de corte (subclip), encontra as palavras da transcricao
    original que caem naquela janela e ajusta os timestamps para a nova
    posicao na timeline de saida. Em seguida agrupa as palavras em blocos
    de legenda usando a logica gramatical do portugues (linkers/starters).
    """
    words = [w for w in transcription.get('words', []) if w.get('type') == 'word']

    # Janelas de corte com offset na nova timeline
    cut_windows: List[Tuple[float, float, float]] = []
    new_pos = 0.0
    for seg, subclips in zip(segments, subclips_per_segment):
        for sc in subclips:
            duration = sc.end_seconds - sc.start_seconds
            if duration > 0:
                cut_windows.append((sc.start_seconds, sc.end_seconds, new_pos))
                new_pos += duration

    timeline_duration = new_pos

    # Coleta palavras em cada janela com timestamps remapeados
    retimed: List[Dict] = []
    for orig_start, orig_end, offset in cut_windows:
        for w in words:
            w_start = w['start']
            w_end = w['end']
            if w_start >= orig_start - 0.05 and w_end <= orig_end + 0.05:
                retimed.append({
                    'type': 'word',
                    'text': w.get('text', ''),
                    'start': offset + (w_start - orig_start),
                    'end': offset + (w_end - orig_start),
                })

    if not retimed:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('')
        return output_path

    groups = group_words_smart(
        retimed,
        target_words=target_words,
        max_words=max_words,
        hard_max_words=hard_max_words,
        extend_max_chars=extend_max_chars,
        max_chars_per_caption=max_chars_per_caption,
        respect_grammar=respect_grammar,
    )

    if not groups:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('')
        return output_path

    max_timeline = timeline_duration if timeline_duration > 0 else retimed[-1]['end']

    lines: List[str] = []
    idx = 0
    for i, group in enumerate(groups):
        text = caption_text_from_group(group)
        if not text:
            continue

        start = group[0]['start']
        # End = inicio do proximo grupo (sem gaps) — leitura mais fluida
        if i < len(groups) - 1:
            end = groups[i + 1][0]['start']
        else:
            end = group[-1]['end'] + 0.3

        if end > max_timeline + 0.5:
            end = max_timeline + 0.3

        if end - start < 0.20:
            end = start + 0.20

        idx += 1
        lines.append(str(idx))
        lines.append(f"{_fmt_srt_time(start)} --> {_fmt_srt_time(end)}")
        lines.append(text)
        lines.append('')

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    return output_path


def _fmt_srt_time(seconds: float) -> str:
    """Formata segundos como HH:MM:SS,mmm (formato SRT)."""
    if seconds < 0:
        seconds = 0
    h = int(seconds) // 3600
    m = (int(seconds) % 3600) // 60
    s = int(seconds) % 60
    ms = int(round((seconds - int(seconds)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
