"""Makes Taura's voice recordings: every word, phrase and conversation line, in English and Shona.

Run when the app is built (GitHub does it, see .github/workflows/build.yml):
    python tools/make_voices.py assets/voices

English: Piper, a natural offline voice, British English (code GPL, only used here at build time).
Shona: Meta's MMS text-to-speech model for Shona (facebook/mms-tts-sna, CC BY-NC 4.0: free, not for selling).
Files are named by taura/voicekey.py, so the app finds them. Existing files are kept, so only new lines are made.
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
import urllib.request
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from taura import content  # noqa: E402
from taura.voicekey import voice_key  # noqa: E402

PIPER_VOICES = [("cori", "high"), ("cori", "medium"), ("alba", "medium")]   # British English, first that downloads
PIPER_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_GB/{n}/{q}/en_GB-{n}-{q}.onnx"
MMS_MODEL = "facebook/mms-tts-sna"


def spoken(text: str) -> str:
    """What the voice actually reads: no dots between syllables, no brackets."""
    t = text.replace("·", " ").replace("→", " ")
    t = re.sub(r"[()]", "", t)
    return re.sub(r"\s+", " ", t).strip()


def lines() -> dict[str, list[str]]:
    out = {"en": [], "sn": []}
    for d in content.DIRECTIONS:
        for lang, text in content.voice_lines(d):
            if text not in out[lang]:
                out[lang].append(text)
    return out


def english(texts: list[str], folder: Path, work: Path) -> dict:
    from piper import PiperVoice
    model = None
    for n, q in PIPER_VOICES:
        try:
            m = work / f"en_GB-{n}-{q}.onnx"
            if not m.exists():
                urllib.request.urlretrieve(PIPER_URL.format(n=n, q=q), m)
                urllib.request.urlretrieve(PIPER_URL.format(n=n, q=q) + ".json", str(m) + ".json")
            model, name = m, f"en_GB-{n}-{q}"
            break
        except Exception as e:  # noqa: BLE001
            print("could not get", n, q, e)
    voice = PiperVoice.load(str(model))
    syn_cfg = None
    try:
        from piper import SynthesisConfig
        syn_cfg = SynthesisConfig(length_scale=1.15)
    except ImportError:
        pass
    made = 0
    for t in texts:
        f = folder / f"{voice_key('en', t)}.wav"
        if f.exists():
            continue
        with wave.open(str(f), "wb") as wf:
            if hasattr(voice, "synthesize_wav"):
                voice.synthesize_wav(spoken(t), wf, syn_config=syn_cfg) if syn_cfg else voice.synthesize_wav(spoken(t), wf)
            else:
                voice.synthesize(spoken(t), wf, length_scale=1.15)
        made += 1
    return {"voice": name, "made": made}


def shona(texts: list[str], folder: Path) -> dict:
    import numpy as np
    import torch
    from transformers import AutoTokenizer, VitsModel
    tok = AutoTokenizer.from_pretrained(MMS_MODEL)
    model = VitsModel.from_pretrained(MMS_MODEL)
    model.speaking_rate = 0.85          # a little slower, for learners
    rate = model.config.sampling_rate
    made = 0
    for t in texts:
        f = folder / f"{voice_key('sn', t)}.wav"
        if f.exists():
            continue
        torch.manual_seed(7)            # same recording every build
        inputs = tok(spoken(t).lower(), return_tensors="pt")
        if inputs["input_ids"].shape[-1] == 0:
            continue
        with torch.no_grad():
            wavf = model(**inputs).waveform[0].numpy()
        pcm = (np.clip(wavf, -1, 1) * 32767).astype("<i2")
        silence = np.zeros(int(rate * 0.12), dtype="<i2")
        pcm = np.concatenate([silence, pcm, silence])
        with wave.open(str(f), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(rate)
            wf.writeframes(pcm.tobytes())
        made += 1
    return {"voice": MMS_MODEL, "made": made}


def main(out: str) -> int:
    root = Path(out)
    work = Path(tempfile.gettempdir()) / "taura_voice_models"
    work.mkdir(parents=True, exist_ok=True)
    todo = lines()
    report = {}
    for lang, fn in (("en", lambda tx, d: english(tx, d, work)), ("sn", shona)):
        d = root / lang
        d.mkdir(parents=True, exist_ok=True)
        report[lang] = fn(todo[lang], d)
        have = sum((d / f"{voice_key(lang, t)}.wav").exists() for t in todo[lang])
        report[lang].update({"lines": len(todo[lang]), "have": have})
        keep = {f"{voice_key(lang, t)}.wav" for t in todo[lang]}
        for f in d.glob("*.wav"):        # drop recordings of lines no longer in the course
            if f.name not in keep:
                f.unlink()
    (root / "voices.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps(report, indent=1))
    return 0 if all(r["have"] == r["lines"] for r in report.values()) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "assets/voices"))
