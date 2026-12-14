import requests
import json
from pathlib import Path
from typing import List, Dict, Any, Optional


def transcribe_with_elevenlabs(
    audio_path: str,
    api_key: str,
    language: str = "pt",
    progress_callback=None
) -> Dict[str, Any]:
    """
    Envia o áudio para o ElevenLabs Scribe e retorna transcrição
    com timestamps por palavra.

    Retorno:
    {
      "text": "transcrição completa...",
      "words": [
        {"text": "palavra", "start": 0.0, "end": 0.5, "type": "word"},
        {"text": " ", "start": 0.5, "end": 0.5, "type": "spacing"},
        ...
      ]
    }

    Importante: os timestamps 'start' e 'end' estão em SEGUNDOS a partir do
    início do arquivo de áudio — que corresponde ao início da timeline.
    """
    if progress_callback:
        progress_callback(62, "Enviando áudio para ElevenLabs...")

    url = "https://api.elevenlabs.io/v1/speech-to-text"

    file_size_mb = Path(audio_path).stat().st_size / (1024 * 1024)
    if file_size_mb > 500:
        raise ValueError(f"Arquivo muito grande: {file_size_mb:.1f}MB. Máximo: 500MB.")

    with open(audio_path, 'rb') as audio_file:
        response = requests.post(
            url,
            headers={"xi-api-key": api_key},
            files={"file": (Path(audio_path).name, audio_file, "audio/wav")},
            data={
                "model_id": "scribe_v1",
                "timestamps_granularity": "word",
                "language_code": language,
                "diarize": "false"   # não precisamos de diarização aqui
            },
            timeout=600   # arquivos longos podem demorar
        )

    if response.status_code != 200:
        raise RuntimeError(
            f"ElevenLabs erro {response.status_code}: {response.text[:500]}"
        )

    if progress_callback:
        progress_callback(90, "Transcrição recebida. Processando...")

    return response.json()


def words_to_sentences(words: List[Dict]) -> List[Dict]:
    """
    Agrupa palavras em sentenças com timestamps de início e fim.
    Útil para exibir a transcrição no painel.
    """
    sentences = []
    current_words = []
    current_start = None

    for word in words:
        if word.get('type') != 'word':
            continue

        if current_start is None:
            current_start = word['start']
        current_words.append(word['text'])

        # Quebra em sentença a cada ponto final ou pausa > 1.5s
        is_end_of_sentence = word['text'].strip().endswith(('.', '?', '!', ','))
        next_word_idx = words.index(word) + 1
        has_long_pause = (
            next_word_idx < len(words) and
            words[next_word_idx].get('start', 0) - word['end'] > 1.5
        )

        if is_end_of_sentence or has_long_pause:
            sentences.append({
                'text': ' '.join(current_words),
                'start': current_start,
                'end': word['end']
            })
            current_words = []
            current_start = None

    if current_words:
        sentences.append({
            'text': ' '.join(current_words),
            'start': current_start,
            'end': words[-1]['end'] if words else 0
        })

    return sentences


def save_transcription(transcription: Dict, output_path: str):
    """Salva a transcrição em JSON para reutilização (evita re-transcrever)."""
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(transcription, f, ensure_ascii=False, indent=2)


def load_transcription(path: str) -> Dict:
    """Carrega transcrição salva anteriormente."""
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)
