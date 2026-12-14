"""
Verifica XMLs já renderizados (entrega 17 etc).

Diferente do verificar_teasers.py (que valida o INPUT teasers.json), este aqui
opera no OUTPUT: pega o XML do Premiere, extrai o audio da timeline (que reflete
todas as transformacoes aplicadas pelo gerar_outputs.py — snap_to_word_gap,
reroute_close_cam, force_speaker), re-transcreve, e diagnostica:

- n-gramas repetidos (frase de 5+ palavras que aparece 2x+ no audio final)
- termina em conjuncao
- mean_logprob baixo

Falha de qualquer um => XML nao tah redondo.

Uso:
  python verificar_xml_renderizado.py \
    --xml-dir "episodios/sobral_kiso_rh344/03_ENTREGAS/17__.../xmls/teaser" \
    --workdir "episodios/sobral_kiso_rh344" \
    --out-md "episodios/sobral_kiso_rh344/02_CURADORIA/verificacao_xml_renderizado.md"
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

APP_BACKEND = Path(__file__).resolve().parent.parent / "vendor" / "podcastcutter_backend"  # junto da skill
if not APP_BACKEND.exists():
    print(f"ERRO: vendor podcastcutter_backend nao encontrado em {APP_BACKEND}", file=sys.stderr)
    sys.exit(1)
sys.path.insert(0, str(APP_BACKEND))

from premiere_xml import PremiereXMLParser
from audio_extractor import setup_ffmpeg, extract_timeline_audio
from transcriber import transcribe_with_elevenlabs


def _resolve_api_key(arg_key: str = None) -> str:
    if arg_key:
        return arg_key
    env = os.environ.get("ELEVENLABS_API_KEY")
    if env:
        return env
    cur = Path(__file__).resolve().parent
    for _ in range(8):
        if (cur / "SKILL.md").exists():
            key_file = cur / ".api_keys" / "elevenlabs.txt"
            if key_file.exists():
                return key_file.read_text(encoding="utf-8").strip()
            break
        if cur.parent == cur:
            break
        cur = cur.parent
    return None


PUNCT_RE = re.compile(r"[^\w]+", re.UNICODE)

CONJUNCOES_PT = {
    "e", "que", "mas", "porque", "porem", "porém", "entao", "então",
    "com", "de", "do", "da", "dos", "das", "em", "no", "na", "nos", "nas",
    "pra", "para", "por", "se", "ou", "nem",
    "tipo", "ja", "já", "quando", "onde",
}


def _norm(s: str) -> str:
    return PUNCT_RE.sub("", s.lower()).strip()


def _fmt_seconds(s: float) -> str:
    s = max(0.0, float(s))
    return f"{int(s//3600):02d}:{int((s%3600)//60):02d}:{int(s%60):02d}"


def find_repeated_ngrams(words: list, n: int = 5,
                         min_gap_seconds: float = 5.0) -> list:
    """Detecta n-gramas (sequencias de N palavras consecutivas) que aparecem 2+
    vezes no audio. Filtra ocorrencias muito proximas no tempo (provavel stutter,
    nao repeticao cross-segment).

    Retorna lista de dicts:
      { ngram, first_at_word, first_at_sec, second_at_word, second_at_sec }
    """
    real_words = [w for w in words if w.get("type") == "word"]
    if len(real_words) < n:
        return []

    seen = {}
    repeated = []
    for i in range(len(real_words) - n + 1):
        ngram = tuple(_norm(w["text"]) for w in real_words[i:i + n])
        if not all(ngram):  # ignora ngrams com palavra vazia (pontuacao isolada)
            continue
        if ngram in seen:
            first_idx = seen[ngram]
            first_t = float(real_words[first_idx]["start"])
            curr_t = float(real_words[i]["start"])
            if curr_t - first_t >= min_gap_seconds:
                repeated.append({
                    "ngram_text": " ".join(w["text"] for w in real_words[i:i + n]),
                    "first_at_sec": round(first_t, 2),
                    "first_at_idx": first_idx,
                    "second_at_sec": round(curr_t, 2),
                    "second_at_idx": i,
                    "gap_sec": round(curr_t - first_t, 2),
                })
                # Nao deduplica seen — proximas ocorrencias da mesma ngrama
                # serao reportadas tambem (case 3+ ocorrencias)
        else:
            seen[ngram] = i

    return repeated


def find_repeated_phrases(words: list,
                          min_n: int = 5, max_n: int = 12,
                          min_gap_seconds: float = 5.0) -> list:
    """Tenta varios tamanhos de n-grama, pegando as MAIORES sequencias repetidas.

    Pra evitar reportar 5-grama, 6-grama, 7-grama da mesma frase, agrupa por
    posicao das ocorrencias (first_at_sec, second_at_sec).
    """
    all_hits = {}  # key=(first_sec, second_sec) -> hit com maior n
    for n in range(min_n, max_n + 1):
        hits = find_repeated_ngrams(words, n=n, min_gap_seconds=min_gap_seconds)
        for h in hits:
            key = (round(h["first_at_sec"], 1), round(h["second_at_sec"], 1))
            if key not in all_hits or len(h["ngram_text"]) > len(all_hits[key]["ngram_text"]):
                all_hits[key] = h
    return sorted(all_hits.values(), key=lambda x: x["first_at_sec"])


PARTIAL_WORD_RE = re.compile(r"--+|^-|-$|\.\.\.+$|^\.\.\.+|^[a-zà-ÿ]{1,2}-$", re.IGNORECASE)


def _is_partial_word(text: str) -> bool:
    """Detecta marcacao de palavra cortada: 'palav--', '...palavra', 'pa-', etc."""
    if not text:
        return False
    t = text.strip()
    if "--" in t:
        return True
    if t.endswith("...") and len(t) > 3:
        return True
    if t.startswith("...") and len(t) > 3:
        return True
    # Palavra termina com hifen seguido de espaco ou nada (ex: "primei-")
    if t.endswith("-") and not t.endswith("--"):
        return True
    return False


def diagnose_xml(xml_path: Path, transcription: dict,
                 logprob_threshold: float = -0.3) -> dict:
    """Diagnose um XML renderizado. Retorna dict com issues encontradas."""
    words = [w for w in transcription.get("words", []) if w.get("type") == "word"]
    text = transcription.get("text") or " ".join(w["text"] for w in words)
    duration = transcription.get("audio_duration_secs", 0)

    issues = []

    # 1. Repeticao (n-gramas)
    repeated = find_repeated_phrases(words)
    for h in repeated:
        issues.append({
            "type": "repeticao",
            "severity": "fatal",
            "msg": f'"{h["ngram_text"]}" aparece 2x — em {_fmt_seconds(h["first_at_sec"])} '
                   f'e {_fmt_seconds(h["second_at_sec"])} (gap {h["gap_sec"]}s)',
            "data": h,
        })

    # 2. Palavras parciais (corte mid-word)
    for w in words:
        if _is_partial_word(w["text"]):
            issues.append({
                "type": "palavra_parcial",
                "severity": "fatal",
                "msg": f"palavra cortada '{w['text']}' em {_fmt_seconds(w['start'])} — "
                       f"audio cortou no meio da palavra",
                "data": {"text": w["text"], "at_sec": round(float(w["start"]), 2)},
            })

    # 3. Primeira palavra do audio = conjuncao (corte no inicio)
    if words:
        first_norm = _norm(words[0]["text"])
        if first_norm in CONJUNCOES_PT:
            issues.append({
                "type": "inicio_em_conjuncao",
                "severity": "fatal",
                "msg": f"audio comeca com '{words[0]['text']}' (conjuncao) — "
                       f"frase comeca no meio do raciocinio",
            })

    # 4. Ultima palavra = conjuncao (corte no fim)
    if words:
        last_norm = _norm(words[-1]["text"])
        if last_norm in CONJUNCOES_PT:
            issues.append({
                "type": "truncamento_semantico",
                "severity": "fatal",
                "msg": f"audio termina em '{words[-1]['text']}' (conjuncao) — sem fechamento",
            })

    # 5. Confidence
    lps = [w.get("logprob") for w in words if w.get("logprob") is not None]
    if lps:
        mean_lp = sum(lps) / len(lps)
        if mean_lp < logprob_threshold:
            issues.append({
                "type": "confidence_baixa",
                "severity": "human",
                "msg": f"mean_logprob = {mean_lp:.3f} (< {logprob_threshold}) — transcricao incerta",
                "data": {"mean_logprob": round(mean_lp, 4)},
            })

    return {
        "xml": str(xml_path.name),
        "duration_sec": round(duration, 1),
        "n_words": len(words),
        "text_preview": text[:300] + ("..." if len(text) > 300 else ""),
        "full_text": text,
        "issues": issues,
        "n_repeated": sum(1 for i in issues if i["type"] == "repeticao"),
        "n_partial": sum(1 for i in issues if i["type"] == "palavra_parcial"),
        "n_inicio_conj": sum(1 for i in issues if i["type"] == "inicio_em_conjuncao"),
        "n_truncamento": sum(1 for i in issues if i["type"] == "truncamento_semantico"),
        "n_confidence": sum(1 for i in issues if i["type"] == "confidence_baixa"),
    }


def render_report(diagnoses: list) -> str:
    lines = ["# Verificacao de XMLs renderizados\n"]
    total_issues = sum(len(d["issues"]) for d in diagnoses)
    lines.append(f"_{len(diagnoses)} XMLs verificados — {total_issues} issues totais_\n\n")

    # Sumario
    lines.append("| xml | dur | repetic | truncam | confid | status |")
    lines.append("|---|---|---|---|---|---|")
    for d in diagnoses:
        status = "[OK]" if not d["issues"] else (
            "[FATAL]" if d["n_repeated"] > 0 else "[REVIEW]"
        )
        lines.append(f"| `{d['xml']}` | {d['duration_sec']:.1f}s | "
                     f"{d['n_repeated']} | {d['n_truncamento']} | "
                     f"{d['n_confidence']} | {status} |")
    lines.append("")

    # Detalhe por XML com issues
    for d in diagnoses:
        if not d["issues"]:
            continue
        lines.append(f"## {d['xml']}\n")
        lines.append(f"- duracao: {d['duration_sec']:.1f}s  ({d['n_words']} palavras)")
        lines.append(f"- preview: _{d['text_preview']}_\n")
        for i in d["issues"]:
            sev_tag = {"fatal": "⛔ FATAL", "human": "⚠ REVIEW",
                       "warn": "ℹ INFO"}.get(i["severity"], i["severity"])
            lines.append(f"- **{sev_tag}** [{i['type']}]: {i['msg']}")
        lines.append("")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--xml-dir", required=True,
                   help="Pasta com XMLs a verificar (ex: 03_ENTREGAS/17__.../xmls/teaser)")
    p.add_argument("--workdir", required=True,
                   help="Workdir do episodio (cria _audio_check_xml/ aqui)")
    p.add_argument("--out-md", default=None)
    p.add_argument("--out-json", default=None)
    p.add_argument("--api-key", default=None)
    p.add_argument("--language", default="pt")
    p.add_argument("--logprob-threshold", type=float, default=-0.3)
    args = p.parse_args()

    xml_dir = Path(args.xml_dir).resolve()
    workdir = Path(args.workdir).resolve()
    if not xml_dir.exists() or not xml_dir.is_dir():
        print(f"ERRO: xml-dir nao existe: {xml_dir}", file=sys.stderr)
        sys.exit(2)

    xml_files = sorted(xml_dir.glob("*.xml"))
    if not xml_files:
        print(f"ERRO: nenhum .xml em {xml_dir}", file=sys.stderr)
        sys.exit(2)

    api_key = _resolve_api_key(args.api_key)
    if not api_key:
        print("ERRO: ELEVENLABS_API_KEY nao encontrado", file=sys.stderr)
        sys.exit(2)

    if not setup_ffmpeg():
        print("ERRO: ffmpeg nao encontrado", file=sys.stderr)
        sys.exit(3)

    audio_dir = workdir / "_audio_check_xml"
    audio_dir.mkdir(parents=True, exist_ok=True)

    out_md = Path(args.out_md).resolve() if args.out_md else (
        workdir / "02_CURADORIA" / "verificacao_xml_renderizado.md"
    )
    out_json = Path(args.out_json).resolve() if args.out_json else None

    print(f"\n=== verificar_xml_renderizado ===")
    print(f"XML dir   : {xml_dir}")
    print(f"XMLs      : {len(xml_files)}")
    print(f"Audio temp: {audio_dir}")

    diagnoses = []
    for xml_file in xml_files:
        print(f"\n--- {xml_file.name} ---")
        try:
            seq = PremiereXMLParser(str(xml_file)).parse()
            print(f"  parse  : {seq.duration_seconds:.1f}s, "
                  f"{len(seq.video_clips)}v + {len(seq.audio_clips)}a clips")

            audio_out = audio_dir / f"{xml_file.stem}.wav"
            extract_timeline_audio(seq, str(audio_out))
            size_mb = audio_out.stat().st_size / (1024 * 1024)
            print(f"  audio  : {audio_out.name} ({size_mb:.1f}MB)")

            transcription = transcribe_with_elevenlabs(
                audio_path=str(audio_out),
                api_key=api_key,
                language=args.language,
            )
            n_words = sum(1 for w in transcription.get("words", [])
                          if w.get("type") == "word")
            print(f"  scribe : {n_words} palavras")

            diag = diagnose_xml(xml_file, transcription,
                                logprob_threshold=args.logprob_threshold)
            print(f"  issues : {len(diag['issues'])} ("
                  f"{diag['n_repeated']} repetic, "
                  f"{diag['n_truncamento']} truncam, "
                  f"{diag['n_confidence']} confid)")
            diagnoses.append(diag)
        except Exception as exc:
            print(f"  ERRO: {exc}")
            diagnoses.append({
                "xml": xml_file.name, "duration_sec": 0, "n_words": 0,
                "text_preview": "", "issues": [{"type": "erro_proc",
                                               "severity": "fatal",
                                               "msg": str(exc)}],
                "n_repeated": 0, "n_truncamento": 0, "n_confidence": 0,
            })

    # Outputs
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(render_report(diagnoses), encoding="utf-8")
    print(f"\nReport md: {out_md}")

    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps({"diagnoses": diagnoses},
                                       ensure_ascii=False, indent=2),
                            encoding="utf-8")
        print(f"Report js: {out_json}")

    # Exit code: 0 se zero issues, 1 se REVIEW, 2 se FATAL
    n_fatal = sum(d["n_repeated"] + d["n_partial"] + d["n_inicio_conj"]
                  + d["n_truncamento"] for d in diagnoses)
    n_human = sum(d["n_confidence"] for d in diagnoses)
    print(f"\nResumo: {n_fatal} FATAL (repeticao+parciais+truncamento) + {n_human} REVIEW")
    if n_fatal > 0:
        sys.exit(2)
    if n_human > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
