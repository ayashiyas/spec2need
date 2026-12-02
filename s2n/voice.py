"""Voice mode: speech -> text (faster-whisper) and text -> speech (gTTS)."""
import io
import os
import tempfile

_model = None


def transcribe(audio_bytes: bytes, language=None) -> str:
    """language=None auto-detects (English, Arabic, ...). Needs: pip install faster-whisper"""
    global _model
    from faster_whisper import WhisperModel
    if _model is None:
        _model = WhisperModel(os.getenv("S2N_WHISPER", "base"), device="cpu", compute_type="int8")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(audio_bytes)
        path = f.name
    try:
        segs, _ = _model.transcribe(path, language=language, vad_filter=True)
        return " ".join(s.text.strip() for s in segs).strip()
    finally:
        os.remove(path)


def speak(text: str, lang="en"):
    """Returns mp3 bytes or None. gTTS needs an internet connection."""
    try:
        from gtts import gTTS
        buf = io.BytesIO()
        gTTS(text=text, lang=lang).write_to_fp(buf)
        return buf.getvalue()
    except Exception:
        return None
