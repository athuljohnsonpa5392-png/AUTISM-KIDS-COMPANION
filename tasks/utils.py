import io
from functools import lru_cache
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit, urlunsplit

import librosa
import numpy as np
import whisper
import requests
from django.conf import settings


@lru_cache(maxsize=1)
def _load_whisper_model():
    model_name = getattr(settings, "WHISPER_MODEL", "tiny")
    model_dir = getattr(settings, "WHISPER_MODEL_DIR", None)
    load_kwargs = {"download_root": str(model_dir)} if model_dir else {}
    candidates = [model_name]
    if model_name != "tiny":
        candidates.append("tiny")

    last_error = None
    for candidate in candidates:
        try:
            return whisper.load_model(candidate, **load_kwargs)
        except (URLError, OSError, RuntimeError) as exc:
            last_error = exc
            continue

    if last_error:
        raise last_error
    raise RuntimeError("Unable to load Whisper model.")


def transcribe_audio(audio_path: str) -> str:
    path = Path(audio_path)
    if not path.exists() or path.stat().st_size == 0:
        return ""

    model = _load_whisper_model()
    language = getattr(settings, "WHISPER_LANGUAGE", None)
    if isinstance(language, str):
        language = language.strip().lower() or None
        if language == "auto":
            language = None

    # Speech-friendly preprocessing: mono 16kHz, silence trim, normalize.
    audio_for_whisper = str(path)
    try:
        y, _ = librosa.load(str(path), sr=16000, mono=True)
        if y.size == 0:
            return ""

        y_trimmed, _ = librosa.effects.trim(y, top_db=25)
        if y_trimmed.size > 0:
            y = y_trimmed

        peak = float(np.max(np.abs(y)))
        if peak > 0:
            y = y / peak

        audio_for_whisper = y.astype(np.float32)
    except Exception:
        # Fall back to direct file transcription if preprocessing fails.
        audio_for_whisper = str(path)

    options = {
        "language": language,
        "task": "transcribe",
        "fp16": False,
        "temperature": getattr(settings, "WHISPER_TEMPERATURE", (0.0, 0.2, 0.4)),
        "beam_size": getattr(settings, "WHISPER_BEAM_SIZE", 5),
        "best_of": getattr(settings, "WHISPER_BEST_OF", 5),
        "patience": getattr(settings, "WHISPER_PATIENCE", 1.0),
        "condition_on_previous_text": getattr(
            settings, "WHISPER_CONDITION_ON_PREVIOUS_TEXT", True
        ),
    }

    def _is_recoverable_decode_error(exc: RuntimeError) -> bool:
        message = str(exc).lower()
        return (
            "cannot reshape tensor of 0 elements" in message
            or "sizes of tensors must match except in dimension 1" in message
        )

    def _run_transcription(audio_input):
        try:
            return model.transcribe(audio_input, **options)
        except RuntimeError as exc:
            # Whisper can fail on short/silent clips or with decoder shape mismatches.
            if not _is_recoverable_decode_error(exc):
                raise

            safe_options = {
                **options,
                "temperature": 0.0,
                "beam_size": 1,
                "best_of": 1,
                "patience": 1.0,
                "condition_on_previous_text": False,
            }
            try:
                return model.transcribe(audio_input, **safe_options)
            except RuntimeError as retry_exc:
                if _is_recoverable_decode_error(retry_exc):
                    return {}
                raise

    # Run both preprocessed and raw audio, then keep the stronger transcript.
    # Some clips are improved by preprocessing, while others decode better raw.
    preprocessed_result = _run_transcription(audio_for_whisper)
    raw_result = _run_transcription(str(path))

    preprocessed_text = (preprocessed_result.get("text") or "").strip()
    raw_text = (raw_result.get("text") or "").strip()
    if not preprocessed_text:
        return raw_text
    if not raw_text:
        return preprocessed_text

    preprocessed_avg_logprob = _average_logprob(preprocessed_result)
    raw_avg_logprob = _average_logprob(raw_result)

    if _is_weak_transcript(preprocessed_text) and not _is_weak_transcript(raw_text):
        return raw_text
    if _is_weak_transcript(raw_text) and not _is_weak_transcript(preprocessed_text):
        return preprocessed_text
    return preprocessed_text if preprocessed_avg_logprob >= raw_avg_logprob else raw_text


def _average_logprob(result: dict) -> float:
    segments = result.get("segments") or []
    probs = [
        float(segment.get("avg_logprob"))
        for segment in segments
        if segment.get("avg_logprob") is not None
    ]
    return float(np.mean(probs)) if probs else float("-inf")


def _is_weak_transcript(text: str) -> bool:
    words = [w for w in text.lower().split() if w.isalpha()]
    if len(words) < 3:
        return True
    unique = len(set(words))
    return unique <= max(1, len(words) // 3)


def _detect_audio_subject(audio_path: str, transcript: str) -> str:
    source = f"{Path(audio_path).stem} {transcript}".lower().replace("-", " ").replace("_", " ")
    label_map = {
        "dog bark": "a dog barking",
        "dog barking": "a dog barking",
        "bark": "a dog barking",
        "bee buzzing": "a bee buzzing near flowers",
        "buzzing": "a bee buzzing near flowers",
        "humming bird": "a hummingbird hovering near flowers",
        "hummingbird": "a hummingbird hovering near flowers",
        "lion roar": "a lion roaring",
        "roar": "a lion roaring",
        "rain": "rainfall in an outdoor scene",
        "thunder": "a thunderstorm in the sky",
        "ocean": "ocean waves on a shoreline",
        "bird": "a bird in nature",
    }
    for key, value in label_map.items():
        if key in source:
            return value
    return ""


def _infer_instrument_description(audio_path: str) -> str:
    try:
        y, sr = librosa.load(audio_path, sr=22050, mono=True, duration=20)
    except Exception:
        return ""

    if y.size == 0:
        return ""

    rms = float(np.mean(librosa.feature.rms(y=y)))
    if rms < 0.002:
        return ""

    centroid = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)))
    zcr = float(np.mean(librosa.feature.zero_crossing_rate(y)))
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    tempo = float(librosa.feature.tempo(onset_envelope=onset_env, sr=sr)[0]) if onset_env.size else 0.0

    if tempo > 120 and zcr > 0.09:
        return "a fast percussion rhythm with drums"
    if centroid < 1400 and zcr < 0.07:
        return "a deep bass instrument performance"
    if 1400 <= centroid < 2200 and zcr < 0.09:
        return "a warm guitar or piano melody"
    if 2200 <= centroid < 3200:
        return "a violin or string instrument melody"
    if centroid >= 3200:
        return "a bright flute or high-pitched wind instrument melody"
    return ""


def transcript_to_prompt(transcript: str, audio_path: str = "") -> str:
    cleaned = " ".join((transcript or "").split()).strip()
    subject_hint = _detect_audio_subject(audio_path, cleaned)
    instrument_hint = _infer_instrument_description(audio_path) if audio_path else ""

    # Prefer the transcript whenever present, even if short (e.g. "lunch").
    # Falling back to acoustic instrument inference for short speech can produce
    # unrelated prompts.
    if cleaned:
        if subject_hint:
            return (
                f"Create an image that matches this audio description: {cleaned}. "
                f"Focus on {subject_hint}. Keep visuals literal and avoid unrelated subjects."
            )
        return (
            f"Create an image that matches this audio description: {cleaned}. "
            "Keep visuals literal and avoid unrelated subjects."
        )

    if subject_hint:
        return (
            f"Create an image of {subject_hint}. "
            "Keep visuals literal and avoid unrelated subjects."
        )

    if instrument_hint:
        return (
            f"Create an image of {instrument_hint}. "
            "Focus on the musician and instrument performance in a realistic setting."
        )

    return (
        "Create a realistic image inspired by an ambiguous audio scene, "
        "focused on a clear central subject with natural lighting."
    )


def generate_image(prompt: str):
    api_url = _normalize_image_api_url(settings.FLASK_API_URL)
    try:
        response = requests.post(
            api_url,
            json={"prompt": prompt},
            headers={
                "ngrok-skip-browser-warning": "true",
                "Accept": "image/*,application/octet-stream,application/json,text/plain",
            },
            timeout=300,
        )
    except requests.RequestException as exc:
        raise Exception(
            f"Image API is unreachable at {api_url}. Check FLASK_API_URL and whether the server is running."
        ) from exc

    if response.status_code != 200:
        content_type = (response.headers.get("Content-Type") or "").lower()
        if "text/html" in content_type or "ngrok" in response.text.lower():
            raise Exception(
                f"Image API endpoint is offline or invalid ({api_url}). Update FLASK_API_URL to an active endpoint."
            )

        error_text = (response.text or "").strip()
        if len(error_text) > 300:
            error_text = error_text[:300] + "..."
        raise Exception(f"API Error {response.status_code}: {error_text}")

    return io.BytesIO(response.content)


def _normalize_image_api_url(api_url: str) -> str:
    raw_url = (api_url or "").strip()
    if not raw_url:
        raise Exception("FLASK_API_URL is empty. Set it to your image API base URL or /generate endpoint.")

    parts = urlsplit(raw_url)
    path = (parts.path or "").rstrip("/")
    if not path:
        path = "/generate"
    elif not path.endswith("/generate"):
        path = f"{path}/generate"

    return urlunsplit((parts.scheme, parts.netloc, path, parts.query, parts.fragment))
