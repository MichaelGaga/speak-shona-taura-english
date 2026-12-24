"""How a voice recording is named. Shared by the app and tools/make_voices.py (no Qt needed)."""
import hashlib


def voice_key(language: str, text: str) -> str:
    """File name (without .wav) of the recording of text in language ("en" or "sn")."""
    return hashlib.sha1(f"{language}\n{text.strip()}".encode("utf-8")).hexdigest()[:16]
