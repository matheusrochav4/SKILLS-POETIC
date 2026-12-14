"""
Localiza trechos na transcrição com alta precisão.

Regra principal:
- Se tem texto ("Fala:") → TEXTO é o localizador principal (busca na transcrição inteira)
- Se só tem timecode → usa TC direto
- TC serve como hint para desempate quando tem texto + TC
"""

import re
import unicodedata
from typing import List, Dict
from dataclasses import dataclass, field
from difflib import SequenceMatcher


@dataclass
class RequestedSegment:
    tc_start: str
    tc_end: str
    text_start: str
    text_end: str
    original_text: str


@dataclass
class CutGroup:
    name: str
    slug: str
    segments: List[RequestedSegment] = field(default_factory=list)


@dataclass
class MatchedSegment:
    tc_start: str
    tc_end: str
    start_seconds: float
    end_seconds: float
    start_frame: int
    end_frame: int
    matched_text: str
    confidence: float
    mode: str
    user_start_text: str = ''
    found_start_text: str = ''
    user_end_text: str = ''
    found_end_text: str = ''


# ─── NORMALIZAÇÃO ────────────────────────────────────────────────────────────

def _normalize(text: str) -> str:
    """Lowercase, remove acentos, pontuação, hífens. Mantém só letras/números/espaços."""
    text = text.lower()
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# ─── PARSER ──────────────────────────────────────────────────────────────────

def parse_cuts_input(text: str) -> List[CutGroup]:
    text = text.strip()
    corte_pattern = r'(?:^|\n)\s*CORTE\s+\d+\s*[-–:]\s*(.+?)(?:\n|$)'
    corte_matches = list(re.finditer(corte_pattern, text, re.IGNORECASE))

    if not corte_matches:
        segments = _parse_segments_block(text)
        if segments:
            return [CutGroup(name="Podcast Cortes", slug="Podcast_Cortes", segments=segments)]
        return []

    cuts = []
    for i, match in enumerate(corte_matches):
        name = match.group(1).strip()
        slug = _slugify(name)
        start_pos = match.end()
        end_pos = corte_matches[i + 1].start() if i + 1 < len(corte_matches) else len(text)
        block = text[start_pos:end_pos].strip()
        segments = _parse_segments_block(block)
        if segments:
            cuts.append(CutGroup(name=name, slug=slug, segments=segments))
    return cuts


def _parse_segments_block(text: str) -> List[RequestedSegment]:
    # Normaliza separadores
    text = re.sub(r'\n\s*_{2,}\s*\n', '\n---\n', text)       # __
    text = re.sub(r'\n\s*-{3,}\s*\n', '\n---\n', text)       # ---
    text = re.sub(r'\n\s*\n\s*\n', '\n---\n', text)          # 2+ linhas em branco
    text = re.sub(r'\n\s*\n(?=\s*\d{2}:\d{2}:\d{2})', '\n---\n', text)  # blank + timecode

    raw_blocks = text.split('\n---\n')
    segments = []

    for raw in raw_blocks:
        raw = raw.strip()
        if not raw:
            continue
        raw = re.sub(r'^TRECHO\s+\d+\s*:\s*', '', raw, flags=re.IGNORECASE).strip()

        # Timecodes (opcional)
        tc_match = re.search(
            r'(\d{2}:\d{2}:\d{2}[;:]\d{2})\s*[-–]\s*(\d{2}:\d{2}:\d{2}[;:]\d{2})', raw
        )
        tc_start = tc_match.group(1).replace(';', ':') if tc_match else ''
        tc_end = tc_match.group(2).replace(';', ':') if tc_match else ''

        # Texto
        text_start = ''
        text_end = ''

        # Fala: pega tudo ate proxima keyword (Inicio/Fim/Trecho/Corte) ou fim do bloco.
        # Suporta o padrao multi-linha (paragrafo entre TCs do social media estrategico).
        fala_match = re.search(
            r'(?:Fala)\s*:\s*(.+?)'
            r'(?=\n\s*(?:In[ií]cio\s+da\s+fala|Fim\s+da\s+fala|Start|End|In[ií]cio|Fim|TRECHO|CORTE)\s*[:\-]|$)',
            raw, re.IGNORECASE | re.DOTALL
        )
        if fala_match:
            # Mantem quebras de linha como espaco, normaliza whitespace
            text_start = re.sub(r'\s+', ' ', fala_match.group(1).strip())

        start_match = re.search(
            r'(?:In[ií]cio\s+da\s+fala|Start|In[ií]cio)\s*:\s*(.+?)(?:\n|$)', raw, re.IGNORECASE
        )
        if start_match:
            text_start = start_match.group(1).strip()

        end_match = re.search(
            r'(?:Fim\s+da\s+fala|End|Fim)\s*:\s*(.+?)(?:\n|$)', raw, re.IGNORECASE
        )
        if end_match:
            text_end = end_match.group(1).strip()

        if not tc_start and not text_start:
            continue

        segments.append(RequestedSegment(
            tc_start=tc_start, tc_end=tc_end,
            text_start=text_start[:2000], text_end=text_end[:2000],
            original_text=raw
        ))
    return segments


def parse_segment_input(text: str) -> List[RequestedSegment]:
    cuts = parse_cuts_input(text)
    return [seg for cut in cuts for seg in cut.segments]


# ─── MATCHING ────────────────────────────────────────────────────────────────

LONG_BLOCK_WORD_THRESHOLD = 25  # bloco "Fala:" com mais palavras que isso = trecho longo


def match_segments(
    requested: List[RequestedSegment],
    transcription: Dict,
    sequence
) -> List[MatchedSegment]:
    words = [w for w in transcription.get('words', []) if w.get('type') == 'word']
    matched = []

    for seg in requested:
        has_tc = bool(seg.tc_start and seg.tc_end)
        has_text = bool(seg.text_start)
        has_text_end = bool(seg.text_end)
        word_count = len(seg.text_start.split()) if has_text else 0
        # Bloco longo: Fala: com muitas palavras + TC range explícito + sem "Fim da fala:"
        # Padrão típico do social media estratégico (parágrafo entre TCs).
        is_long_block = has_text and has_tc and not has_text_end and word_count > LONG_BLOCK_WORD_THRESHOLD

        if is_long_block:
            # TC vira o localizador principal; texto vira validação (overlap)
            result = _match_by_tc_block(seg, words, sequence)
        elif has_text:
            # TEXTO é o localizador principal (com auto-snap se cair fora do TC range)
            result = _match_by_text(seg, words, sequence, use_tc_hint=has_tc)
        elif has_tc:
            result = _match_by_timecode(seg, words, sequence)
        else:
            continue

        matched.append(result)
    return matched


def _match_by_tc_block(seg, words, sequence):
    """Bloco Fala: longo + TC range.

    Estrategia: localiza a primeira frase do bloco na transcricao inteira (com hint do TC).
      - Se a ancora cai DENTRO do TC range (tolerancia 5s) -> TC tava certo, usa range pedido.
      - Senao -> TC desalinhado. Realinha pela ancora, mantem DURACAO do TC original.

    Validacao por overlap de tokens nao basta: ranges grandes inflam overlap mesmo
    em regioes erradas (palavras-chave repetidas). Prefixo-anchor e mais rigoroso.
    """
    tc_start_frame = sequence.timecode_to_frames(seg.tc_start)
    tc_end_frame = sequence.timecode_to_frames(seg.tc_end)
    tc_start_sec = sequence.frames_to_seconds(tc_start_frame)
    tc_end_sec = sequence.frames_to_seconds(tc_end_frame)
    tc_duration = tc_end_sec - tc_start_sec

    # Localiza prefixo do bloco (primeiras 8 palavras) na transcricao inteira
    first_words = ' '.join(seg.text_start.split()[:8])
    anchor = _find_phrase(first_words, words, hint_sec=tc_start_sec)
    if not anchor:
        first_words = ' '.join(seg.text_start.split()[:5])
        anchor = _find_phrase(first_words, words, hint_sec=tc_start_sec)

    range_words = [
        w for w in words
        if w['start'] >= tc_start_sec - 0.05 and w['end'] <= tc_end_sec + 0.05
    ]
    range_text = ' '.join(w['text'] for w in range_words)

    if not anchor:
        # Nem prefixo bate em lugar nenhum. Fallback pro TC com flag de baixa confianca.
        return MatchedSegment(
            tc_start=seg.tc_start, tc_end=seg.tc_end,
            start_seconds=tc_start_sec, end_seconds=tc_end_sec,
            start_frame=tc_start_frame, end_frame=tc_end_frame,
            matched_text=range_text[:400] or '[range vazio]',
            confidence=0.3,
            mode='block-by-tc-low-confidence',
            user_start_text=seg.text_start[:200],
            found_start_text='[prefixo nao encontrado]',
        )

    anchor_idx, anchor_score = anchor
    anchor_sec = words[anchor_idx]['start']
    # Anchor deve cair nos PRIMEIROS 30% do range (ou primeiros 30s, o que for menor)
    # com 5s de tolerancia. Caso contrario, range comeca antes da fala -> realinha.
    anchor_offset = anchor_sec - tc_start_sec
    max_anchor_offset = max(5.0, min(0.30 * tc_duration, 30.0))
    anchor_at_start = -5.0 <= anchor_offset <= max_anchor_offset

    if anchor_at_start:
        # TC tava certo. Usa range pedido.
        return MatchedSegment(
            tc_start=seg.tc_start, tc_end=seg.tc_end,
            start_seconds=tc_start_sec, end_seconds=tc_end_sec,
            start_frame=tc_start_frame, end_frame=tc_end_frame,
            matched_text=range_text[:400] if range_text else '[range vazio]',
            confidence=round(anchor_score, 2),
            mode='block-by-tc',
            user_start_text=seg.text_start[:200],
            found_start_text=range_text[:200],
        )

    # TC desalinhado. Realinha pelo prefixo, e tenta ancorar fim pelas ultimas palavras do bloco.
    new_start_sec = max(0, anchor_sec - 0.15)

    # Ancora de FIM: ultimas 8 palavras do bloco. Mais preciso que duracao do TC (que pode estar errada).
    block_tokens = seg.text_start.split()
    new_end_sec = None
    end_anchor_score = 0.0
    if len(block_tokens) >= 16:  # bloco grande o suficiente pra ter "fim" distinto do "inicio"
        last_words = ' '.join(block_tokens[-8:])
        # Hint de fim: anchor + tc_duration (estimativa). Busca depois do anchor_idx.
        end_hint_sec = anchor_sec + tc_duration
        end_anchor = _find_phrase(last_words, words, start_from=anchor_idx, hint_sec=end_hint_sec)
        if end_anchor:
            end_idx, end_anchor_score = end_anchor
            # Estende ate cobrir toda a frase final
            last_idx = _extend_to_phrase_end(last_words, words, end_idx)
            candidate_end_sec = words[last_idx]['end'] + 0.05
            # Sanity: end deve ficar depois do start. Se nao, fallback pra duracao TC.
            if candidate_end_sec > new_start_sec + 1.0:
                new_end_sec = candidate_end_sec

    if new_end_sec is None:
        new_end_sec = new_start_sec + tc_duration

    new_start_frame = sequence.seconds_to_frames(new_start_sec)
    new_end_frame = sequence.seconds_to_frames(new_end_sec)
    new_range_words = [
        w for w in words
        if w['start'] >= new_start_sec - 0.05 and w['end'] <= new_end_sec + 0.05
    ]
    new_range_text = ' '.join(w['text'] for w in new_range_words)

    final_score = (anchor_score + end_anchor_score) / 2 if end_anchor_score else anchor_score
    return MatchedSegment(
        tc_start=sequence.frames_to_timecode(new_start_frame),
        tc_end=sequence.frames_to_timecode(new_end_frame),
        start_seconds=new_start_sec, end_seconds=new_end_sec,
        start_frame=new_start_frame, end_frame=new_end_frame,
        matched_text=new_range_text[:400] or '[range vazio]',
        confidence=round(final_score, 2),
        mode='block-realigned',
        user_start_text=seg.text_start[:200],
        found_start_text=new_range_text[:200],
    )


def _token_overlap(expected, actual):
    """Fracao de tokens unicos do esperado que aparecem no actual."""
    e_tokens = set(_normalize(expected).split())
    a_tokens = set(_normalize(actual).split())
    if not e_tokens:
        return 1.0
    return len(e_tokens & a_tokens) / len(e_tokens)


def _match_by_timecode(seg, words, sequence):
    """Só timecode, sem texto."""
    start_frame = sequence.timecode_to_frames(seg.tc_start)
    end_frame = sequence.timecode_to_frames(seg.tc_end)
    start_sec = sequence.frames_to_seconds(start_frame)
    end_sec = sequence.frames_to_seconds(end_frame)

    matched_text = ' '.join(
        w['text'] for w in words
        if w['start'] >= start_sec - 0.05 and w['end'] <= end_sec + 0.05
    )

    return MatchedSegment(
        tc_start=seg.tc_start, tc_end=seg.tc_end,
        start_seconds=start_sec, end_seconds=end_sec,
        start_frame=start_frame, end_frame=end_frame,
        matched_text=matched_text[:400] if matched_text else '[timecode direto]',
        confidence=0.95, mode='timecode'
    )


def _match_by_text(seg, words, sequence, use_tc_hint=False):
    """Busca texto na transcrição inteira. TC é hint para desempate."""
    hint_sec = None
    if use_tc_hint and seg.tc_start:
        try:
            hint_sec = sequence.frames_to_seconds(sequence.timecode_to_frames(seg.tc_start))
        except Exception:
            pass

    # Busca início da fala
    start_result = _find_phrase(seg.text_start, words, hint_sec=hint_sec)

    if not start_result:
        # Retry com primeiras 5 palavras
        short = ' '.join(seg.text_start.split()[:5])
        start_result = _find_phrase(short, words, hint_sec=hint_sec)

    if not start_result:
        # Fallback para TC
        if use_tc_hint:
            result = _match_by_timecode(
                RequestedSegment(seg.tc_start, seg.tc_end, '', '', seg.original_text),
                words, sequence
            )
            result.mode = 'fallback-tc'
            result.confidence = 0.5
            result.user_start_text = seg.text_start
            result.found_start_text = '[TEXTO NAO ENCONTRADO — usando TC]'
            return result
        return MatchedSegment(
            tc_start='00:00:00:00', tc_end='00:00:00:00',
            start_seconds=0, end_seconds=0, start_frame=0, end_frame=0,
            matched_text=f'[nao encontrado: {seg.text_start[:80]}]',
            confidence=0.0, mode='text-not-found'
        )

    start_idx, start_score = start_result
    actual_start_sec = max(0, words[start_idx]['start'] - 0.15)

    # Texto encontrado no início
    found_start_text = ' '.join(w['text'] for w in words[start_idx:start_idx+10])
    found_end_text = ''

    # Busca fim da fala
    end_score = start_score
    if seg.text_end:
        end_result = _find_phrase(seg.text_end, words, start_from=start_idx)
        if not end_result:
            short_end = ' '.join(seg.text_end.split()[-5:])
            end_result = _find_phrase(short_end, words, start_from=start_idx)

        if end_result:
            end_idx, end_score = end_result
            last_idx = _extend_to_phrase_end(seg.text_end, words, end_idx)
            actual_end_sec = words[last_idx]['end'] + 0.05
            end_start = max(0, last_idx - 9)
            found_end_text = ' '.join(w['text'] for w in words[end_start:last_idx+1])
        else:
            if use_tc_hint and seg.tc_end:
                actual_end_sec = sequence.frames_to_seconds(sequence.timecode_to_frames(seg.tc_end))
            else:
                actual_end_sec = actual_start_sec + 30.0
    else:
        # Sem texto de fim explicito: ancora pelas ultimas palavras do text_start.
        # Evita vazamento de fim do range pegando fala de continuacao.
        actual_end_sec = None
        text_tokens = seg.text_start.split()
        if len(text_tokens) >= 6:
            last_words = ' '.join(text_tokens[-6:])
            end_search = _find_phrase(last_words, words, start_from=start_idx)
            if end_search:
                end_idx_ph, _ = end_search
                last_idx = _extend_to_phrase_end(last_words, words, end_idx_ph)
                actual_end_sec = words[last_idx]['end'] + 0.05
        if actual_end_sec is None:
            if use_tc_hint and seg.tc_end:
                actual_end_sec = sequence.frames_to_seconds(sequence.timecode_to_frames(seg.tc_end))
            else:
                phrase_len = min(len(text_tokens), 20)
                last_idx = min(start_idx + phrase_len - 1, len(words) - 1)
                actual_end_sec = words[last_idx]['end'] + 0.05

    if actual_end_sec <= actual_start_sec:
        actual_end_sec = actual_start_sec + 10.0

    # Auto-snap: se o match caiu fora do TC range E com score raw mediocre (<0.85),
    # provavelmente o texto foi achado num lugar similar mas errado -> snap pro TC.
    # Se score raw e alto (>=0.85), o texto bate exatamente -> confia no match,
    # nao snapa (TC do usuario pode estar desalinhado, padrao do social media).
    snapped = False
    if use_tc_hint and seg.tc_start and seg.tc_end and start_score < 0.85:
        try:
            tc_start_sec = sequence.frames_to_seconds(sequence.timecode_to_frames(seg.tc_start))
            tc_end_sec = sequence.frames_to_seconds(sequence.timecode_to_frames(seg.tc_end))
            outside = (actual_start_sec > tc_end_sec + 5) or (actual_end_sec < tc_start_sec - 5)
            if outside:
                actual_start_sec = tc_start_sec
                actual_end_sec = tc_end_sec
                snapped = True
        except Exception:
            pass

    actual_start_frame = sequence.seconds_to_frames(actual_start_sec)
    actual_end_frame = sequence.seconds_to_frames(actual_end_sec)

    matched_text = ' '.join(
        w['text'] for w in words
        if w['start'] >= actual_start_sec - 0.1 and w['end'] <= actual_end_sec + 0.1
    )

    confidence = (start_score + end_score) / 2 if seg.text_end else start_score
    if snapped:
        confidence = 0.6

    if snapped:
        mode = 'snapped-to-tc'
    elif use_tc_hint:
        mode = 'timecode+text'
    else:
        mode = 'text'

    return MatchedSegment(
        tc_start=sequence.frames_to_timecode(actual_start_frame),
        tc_end=sequence.frames_to_timecode(actual_end_frame),
        start_seconds=actual_start_sec, end_seconds=actual_end_sec,
        start_frame=actual_start_frame, end_frame=actual_end_frame,
        matched_text=matched_text[:400] if matched_text else '[match por texto]',
        confidence=round(confidence, 2),
        mode=mode,
        user_start_text=seg.text_start,
        found_start_text=found_start_text,
        user_end_text=seg.text_end,
        found_end_text=found_end_text
    )


# ─── BUSCA DE FRASE ──────────────────────────────────────────────────────────

def _find_phrase(phrase, words, start_from=0, hint_sec=None):
    """Busca frase na lista de palavras com sliding window."""
    phrase_norm = _normalize(phrase)
    phrase_tokens = phrase_norm.split()
    if not phrase_tokens:
        return None

    n = min(len(phrase_tokens), 20)
    phrase_text = ' '.join(phrase_tokens[:n])
    candidates = []
    search_words = words[start_from:]

    for i in range(len(search_words) - min(n, len(search_words)) + 1):
        window = search_words[i:i + n]
        window_text = ' '.join(_normalize(w['text']) for w in window)
        score = SequenceMatcher(None, phrase_text, window_text).ratio()
        if score < 0.55:
            continue
        dist_penalty = 0
        if hint_sec is not None:
            dist = abs(window[0]['start'] - hint_sec)
            dist_penalty = max(0, (dist - 10) * 0.005)
            # Match exato/quase-exato (>=0.9): distancia importa muito menos.
            # Evita perder a frase certa por causa de TC desalinhado.
            if score >= 0.9:
                dist_penalty *= 0.1
            elif score >= 0.75:
                dist_penalty *= 0.4
        candidates.append((start_from + i, score - dist_penalty, score))

    if not candidates:
        return None
    best = max(candidates, key=lambda x: x[1])
    return (best[0], best[2])


def _extend_to_phrase_end(phrase, words, start_idx):
    """Estende match até cobrir toda a frase do usuário."""
    phrase_tokens = _normalize(phrase).split()
    best_end = min(start_idx + len(phrase_tokens) - 1, len(words) - 1)
    phrase_norm = _normalize(phrase)
    best_score = 0

    for end in range(start_idx, min(start_idx + len(phrase_tokens) + 10, len(words))):
        window_text = _normalize(' '.join(w['text'] for w in words[start_idx:end + 1]))
        score = SequenceMatcher(None, phrase_norm, window_text).ratio()
        # Strict (>): nao estende se score nao MELHORA. Evita ir alem da frase real.
        if score > best_score:
            best_score = score
            best_end = end
    return best_end


# ─── UTILS ───────────────────────────────────────────────────────────────────

def _slugify(name):
    slug = name.strip()
    slug = re.sub(r'[<>:"/\\|?*]', '', slug)
    slug = re.sub(r'\s+', '_', slug)
    return slug[:80]
