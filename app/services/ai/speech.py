"""Speech transcription service."""

from __future__ import annotations

try:  # pragma: no cover - optional dependency
    import whisper  # type: ignore
except Exception:  # pragma: no cover
    whisper = None


class WhisperTranscriber:
    """Transcribe speech from video or audio inputs."""

    def __init__(self, model_name: str) -> None:
        self._model_name = model_name
        self._model = whisper.load_model(model_name) if whisper is not None else None

    def transcribe(self, audio_path: str) -> str:
        """Return a transcript string."""
        if self._model is None:
            return ""
        return self._model.transcribe(audio_path).get("text", "")
