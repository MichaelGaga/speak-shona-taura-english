"""Where Taura keeps its progress and finds its pictures and fonts."""
import os
import sys
from pathlib import Path


def frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def app_dir() -> Path:
    if frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def bundle_dir() -> Path:
    return Path(getattr(sys, "_MEIPASS", app_dir()))


def asset(*parts: str) -> Path:
    return bundle_dir().joinpath("assets", *parts)


def data_dir() -> Path:
    override = os.environ.get("TAURA_DATA_DIR")
    if override:
        d = Path(override)
    else:
        base = os.environ.get("APPDATA") or str(Path.home() / ".config")
        d = Path(base) / "Taura"
    d.mkdir(parents=True, exist_ok=True)
    return d
