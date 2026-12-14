# -*- coding: utf-8 -*-
"""Biblioteca comum da skill roi-teaser. Tudo do episodio vem do ep.json da pasta de trabalho.

Uso nos scripts:  from eplib import EP, words, cut, ...
A pasta de trabalho e a do ep.json passado em --ep (ou a pasta atual)."""
import json, os, re, sys, unicodedata
from pathlib import Path

FPS = 30000.0 / 1001.0
SKILL = Path(__file__).resolve().parent.parent          # a pasta desta skill (portátil)
BACKEND = SKILL / "vendor" / "podcastcutter_backend"   # os módulos do PodcastCutter que a skill usa vão junto
CURADORIA = SKILL / "curadoria"                        # pontuar_potencial, verificar_montagem, verificar_xml_renderizado
WORK_ROOT = Path(os.environ.get("ROI_CORTES_WORK") or (Path.home() / "podcast_cutter_work"))


def ep_path(argv=None):
    argv = sys.argv if argv is None else argv
    if '--ep' in argv:
        return Path(argv[argv.index('--ep') + 1]).resolve()
    p = Path.cwd() / 'ep.json'
    if p.exists():
        return p
    raise SystemExit("ep.json nao encontrado: passe --ep <pasta_de_trabalho>/ep.json")


def load_ep(argv=None):
    p = ep_path(argv)
    ep = json.load(open(p, encoding='utf-8'))
    ep['_work'] = p.parent
    return ep


# ---------------------------------------------------------------- transcricao / offsets
_cache = {}


def _tr(ep):
    if 'tr' not in _cache:
        _cache['tr'] = json.load(open(ep['_work'] / 'transcription.json', encoding='utf-8'))
    return _cache['tr']


def toks(ep):
    return _tr(ep)['words']


def words(ep):
    return [w for w in toks(ep) if w.get('type') == 'word']


def segs(ep):
    if 'segs' not in _cache:
        _cache['segs'] = json.load(open(ep['_work'] / 'offset_map.json', encoding='utf-8'))
    return _cache['segs']


def s2tl(ep, src):
    """tempo da fonte (Stereo Mix) -> tempo da timeline do XML base."""
    for s in segs(ep):
        if s['srcIn'] - 0.05 <= src <= s['srcOut'] + 0.05:
            return src - s['srcIn'] + s['tlStart']
    return None


def tl2s(ep, tl):
    """tempo da timeline do XML base (ex.: transcricao .txt do episodio) -> tempo da fonte."""
    for s in segs(ep):
        if s['tlStart'] - 0.05 <= tl <= s['tlEnd'] + 0.05:
            return tl - s['tlStart'] + s['srcIn']
    return None


def cut(ep, st, en):
    """Bloco por tempo exato de FONTE (corte no vao medido entre palavras)."""
    tl0, tl1 = s2tl(ep, st), s2tl(ep, en)
    if tl0 is None or tl1 is None:
        raise ValueError(f"bloco {st:.2f}-{en:.2f} fora da timeline do XML base (regiao cortada)")
    tk = [t for t in toks(ep) if t['start'] >= st - 1e-6 and t['end'] <= en + 1e-6]
    text = re.sub(r'\s+', ' ', ''.join(t['text'] for t in tk)).strip()
    return {'src_start': st, 'src_end': en, 'tl_start': tl0, 'tl_end': tl1, 'dur': en - st, 'text': text}


# ---------------------------------------------------------------- formatacao
def mmss(s):
    s = max(0, s)
    return f"{int(s // 60):02d}:{int(s % 60):02d}"


def tc_ndf(tl_sec):
    f = round(tl_sec * FPS)
    return f"{f // 108000:02d}:{(f % 108000) // 1800:02d}:{(f % 1800) // 30:02d}:{f % 30:02d}"


def slug(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:60]


def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', ' ', s)).strip()


def briefing(t, blocks):
    dur = sum(b['dur'] for b in blocks)
    soma = " + ".join(f"b{i+1} {b['dur']:.0f}s" for i, b in enumerate(blocks))
    L = [f"# TEASER {t['n']} — {t['nome']}", "", "Formato: Teaser 16:9 (cold open + intro do host)",
         f"Duração real (soma dos blocos): {mmss(dur)}  [{soma}]", f"Montagem: {t.get('estrutura', '')}",
         "", "---", "", "## CONTEÚDO (blocos verbatim, ordem de montagem)", ""]
    for i, b in enumerate(blocks):
        papel = b.get('papel', '')
        L += [f"Bloco {i+1}{' — ' + papel if papel else ''}:", "",
              f"{tc_ndf(b['tl_start'])} - {tc_ndf(b['tl_end'])}", "", f"Fala: {b['text']}", ""]
        if i < len(blocks) - 1:
            L += ["___", ""]
    return "\n".join(L), dur


# ---------------------------------------------------------------- localizar bloco por ancora verbatim
def _find(ep, phrase, hint_src, win=90.0):
    WS = words(ep)
    if 'nw' not in _cache:
        _cache['nw'] = [norm(w['text']) for w in WS]
    NW = _cache['nw']
    p = norm(phrase).split(); n = len(p); cand = []
    for i, w in enumerate(WS):
        if hint_src is not None and abs(w['start'] - hint_src) > win: continue
        seg = NW[i:i + n]
        if len(seg) < n: continue
        score = sum(1 for a, b in zip(p, seg) if a == b or a in b or b in a) / n
        if score >= 0.6:
            cand.append((score, -abs(w['start'] - (hint_src or w['start'])), i))
    if not cand: return None
    cand.sort(reverse=True); return cand[0][2]


def resolve_block(ep, anchor, end_text, hint_src, hint_end=None):
    """Bloco do inicio da frase 'anchor' ate o fim de 'end_text' (fuzzy), perto de hint_src (tempo de FONTE).
    Para corte em vao exato, usar cut(ep, ini, fim)."""
    WS = words(ep); NW = _cache['nw'] if 'nw' in _cache else None
    i0 = _find(ep, anchor, hint_src)
    if i0 is None: raise ValueError(f"INICIO nao achado: {anchor!r} perto de {hint_src}")
    NW = _cache['nw']
    e = norm(end_text).split(); ne = len(e)
    he = hint_end if hint_end is not None else (hint_src + 80 if hint_src else None)
    best = None
    for j in range(i0, min(i0 + 4000, len(WS) - ne + 1)):
        if he is not None and WS[j]['start'] > he + 40: break
        score = sum(1 for a, b in zip(e, NW[j:j + ne]) if a == b or a in b or b in a) / ne
        if score >= 0.6 and (best is None or score > best[0]): best = (score, j + ne - 1)
    if best is None: raise ValueError(f"FIM nao achado: {end_text!r} depois de {anchor!r}")
    blk = cut(ep, WS[i0]['start'], WS[best[1]]['end'])
    tk = toks(ep)
    t0 = next(k for k, t in enumerate(tk) if t is WS[i0]); t1 = next(k for k, t in enumerate(tk) if t is WS[best[1]])
    if any(t.get('type') == 'audio_event' and t['end'] - t['start'] > 3 for t in tk[t0:t1 + 1]):
        raise ValueError(f"bloco cruza blob de audio_event (risada engole fala): {anchor!r}")
    return blk
