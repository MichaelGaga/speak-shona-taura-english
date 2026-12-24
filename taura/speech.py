"""Voices and the Record yourself button's recorder.

Every word, phrase and conversation line in the course is read out from a recording that ships with the app
(assets/voices, made when the app is built by tools/make_voices.py: a natural British English voice and a
Shona voice). Anything without a recording falls back to Windows' own voice, with Shona respelt as a rough guide.
"""
from __future__ import annotations

import re
import tempfile
from pathlib import Path

from PySide6.QtCore import QObject, QTimer, QUrl, Signal

from .voicekey import voice_key

try:
    from PySide6.QtTextToSpeech import QTextToSpeech
except Exception:  # noqa: BLE001 - missing plugin on some PCs
    QTextToSpeech = None

try:
    from PySide6.QtMultimedia import (QAudioInput, QAudioOutput, QMediaCaptureSession, QMediaDevices,
                                      QMediaFormat, QMediaPlayer, QMediaRecorder)
except Exception:  # noqa: BLE001
    QMediaRecorder = None

_SHONA_VOWELS = {"a": "ah", "e": "eh", "i": "ee", "o": "aw", "u": "oo"}


def shona_for_voice(text: str) -> str:
    """Respell a short Shona sound so an English voice says it roughly right (a -> ah, ma -> mah)."""
    t = text.strip().lower()
    if len(t) <= 3 and t and t[-1] in _SHONA_VOWELS:
        return t[:-1] + _SHONA_VOWELS[t[-1]]
    if t in ("sv", "zv"):
        return {"sv": "sssss", "zv": "zzzzz"}[t]
    return re.sub(r"\s*·\s*", " ", text)


def voices_dir() -> Path:
    from .paths import asset
    return asset("voices")


def recording(language: str, text: str) -> Path | None:
    f = voices_dir() / language / f"{voice_key(language, text)}.wav"
    return f if f.exists() else None


class Voice(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.player = None
        self.queue: list[tuple[str, str]] = []
        if QMediaRecorder is not None:
            self.player = QMediaPlayer(self)
            self.out = QAudioOutput(self)
            self.player.setAudioOutput(self.out)
            self.player.mediaStatusChanged.connect(self._next_in_queue)
        self.tts = None
        if QTextToSpeech is not None:
            try:
                self.tts = QTextToSpeech(self)
                self._pick_english()
            except Exception:  # noqa: BLE001
                self.tts = None

    def _pick_english(self) -> None:
        for loc in self.tts.availableLocales():
            if loc.name().startswith("en"):
                self.tts.setLocale(loc)
                if loc.name() in ("en_AU", "en_GB"):
                    break

    def available(self) -> bool:
        return self.tts is not None and bool(self.tts.availableVoices())

    def say_all(self, lines: list[tuple[str, str]]) -> bool:
        """Read several (language, text) lines one after another, e.g. a question in Shona then English."""
        if not lines:
            return False
        self.queue = list(lines[1:])
        lang, text = lines[0]
        return self.say(text, lang, keep_queue=True)

    def _next_in_queue(self, status) -> None:
        if status == QMediaPlayer.MediaStatus.EndOfMedia and self.queue:
            lang, text = self.queue.pop(0)
            self.say(text, lang, keep_queue=True)

    def say(self, text: str, language: str, keep_queue: bool = False) -> bool:
        """Speak text. language is "en" or "sn". Returns False when there's no voice on this PC."""
        if not keep_queue:
            self.queue = []
        rec = recording(language, text)
        if rec is not None and self.player is not None:
            if self.tts is not None:
                self.tts.stop()
            self.player.stop()
            self.player.setSource(QUrl.fromLocalFile(str(rec)))
            self.player.play()
            return True
        if not self.available():
            return False
        self.tts.stop()
        if language == "sn":
            self.tts.setRate(-0.35)
            self.tts.say(shona_for_voice(text))
        else:
            self.tts.setRate(-0.1)
            self.tts.say(text)
        return True


class Recorder(QObject):
    """Records up to 12 seconds from the default microphone, then plays it back."""
    state_changed = Signal(str)  # "recording", "ready", "playing", "error"
    MAX_MS = 12000

    def __init__(self, parent=None):
        super().__init__(parent)
        self.file = Path(tempfile.gettempdir()) / "taura-mine.wav"
        self.has_take = False
        self._timer = QTimer(self, singleShot=True, interval=self.MAX_MS, timeout=self.stop)
        self.session = self.recorder = self.player = None
        if QMediaRecorder is None:
            return
        self.player = QMediaPlayer(self)
        self.out = QAudioOutput(self)
        self.player.setAudioOutput(self.out)
        self.player.playbackStateChanged.connect(
            lambda s: self.state_changed.emit("ready") if s == QMediaPlayer.PlaybackState.StoppedState and self.has_take else None)

    def mic_present(self) -> bool:
        return QMediaRecorder is not None and not QMediaDevices.defaultAudioInput().isNull()

    def start(self) -> bool:
        if not self.mic_present():
            self.state_changed.emit("error")
            return False
        self.player.stop()
        self.session = QMediaCaptureSession(self)
        self.audio_in = QAudioInput(QMediaDevices.defaultAudioInput(), self)
        self.session.setAudioInput(self.audio_in)
        self.recorder = QMediaRecorder(self)
        fmt = QMediaFormat(QMediaFormat.FileFormat.Wave)
        fmt.setAudioCodec(QMediaFormat.AudioCodec.Wave)
        self.recorder.setMediaFormat(fmt)
        self.recorder.setOutputLocation(QUrl.fromLocalFile(str(self.file)))
        self.session.setRecorder(self.recorder)
        self.recorder.errorOccurred.connect(lambda *_: self.state_changed.emit("error"))
        self.recorder.recorderStateChanged.connect(self._on_state)
        self.recorder.record()
        self._timer.start()
        self.state_changed.emit("recording")
        return True

    def _on_state(self, state) -> None:
        if state == QMediaRecorder.RecorderState.StoppedState:
            loc = self.recorder.actualLocation()
            if not loc.isEmpty():
                self.file = Path(loc.toLocalFile())
            self.has_take = self.file.exists()
            self.state_changed.emit("ready" if self.has_take else "error")

    def stop(self) -> None:
        self._timer.stop()
        if self.recorder is not None and self.recorder.recorderState() == QMediaRecorder.RecorderState.RecordingState:
            self.recorder.stop()

    def is_recording(self) -> bool:
        return self.recorder is not None and self.recorder.recorderState() == QMediaRecorder.RecorderState.RecordingState

    def play(self) -> None:
        if self.player is None or not self.has_take:
            return
        self.player.setSource(QUrl())
        self.player.setSource(QUrl.fromLocalFile(str(self.file)))
        self.player.play()
        self.state_changed.emit("playing")

    def reset(self) -> None:
        self.stop()
        if self.player is not None:
            self.player.stop()
        self.has_take = False
