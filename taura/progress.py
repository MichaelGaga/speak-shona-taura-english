"""What the learner has done, kept in progress.json. Each direction keeps its own progress."""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

from .paths import data_dir


def _blank_side() -> dict:
    return {"done": [], "scores": {}, "saved": [], "mistakes": []}


class Progress:
    def __init__(self, path: Path | None = None):
        self.path = path or (data_dir() / "progress.json")
        self.data = {"direction": None, "guide_seen": [], "days": [], "sides": {}}
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                self.data.update(loaded)
        except (OSError, ValueError):
            pass

    # -- saving -------------------------------------------------------------------------------
    def save(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=1, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)

    # -- direction ----------------------------------------------------------------------------
    @property
    def direction(self) -> str | None:
        return self.data.get("direction")

    def set_direction(self, d: str) -> None:
        self.data["direction"] = d
        self.save()

    def side(self, d: str | None = None) -> dict:
        d = d or self.direction
        sides = self.data.setdefault("sides", {})
        if d not in sides:
            sides[d] = _blank_side()
        for k, v in _blank_side().items():
            sides[d].setdefault(k, v)
        return sides[d]

    # -- lessons ------------------------------------------------------------------------------
    def is_done(self, item_id: str) -> bool:
        return item_id in self.side()["done"]

    def mark_done(self, item_id: str, right: int, total: int) -> None:
        s = self.side()
        if item_id not in s["done"]:
            s["done"].append(item_id)
        s["scores"][item_id] = [right, total]
        s["last"] = item_id
        self.practised_today()

    def mark_tested(self, item_id: str) -> None:
        """Skipped by the quick check: counts as done, with no score."""
        s = self.side()
        if item_id not in s["done"]:
            s["done"].append(item_id)
        s.setdefault("tested", [])
        if item_id not in s["tested"]:
            s["tested"].append(item_id)
        self.save()

    def score(self, item_id: str):
        return self.side()["scores"].get(item_id)

    def done_count(self) -> int:
        return len(self.side()["done"])

    # -- streak -------------------------------------------------------------------------------
    def practised_today(self, today: date | None = None) -> None:
        t = (today or date.today()).isoformat()
        if t not in self.data["days"]:
            self.data["days"].append(t)
        self.save()

    def streak(self, today: date | None = None) -> int:
        days = set(self.data.get("days", []))
        d = today or date.today()
        if d.isoformat() not in days:
            d -= timedelta(days=1)
        n = 0
        while d.isoformat() in days:
            n += 1
            d -= timedelta(days=1)
        return n

    def week(self, today: date | None = None) -> list[tuple[str, bool, bool]]:
        """Mon..Sun of this week: (day letter key, practised, is today)."""
        t = today or date.today()
        mon = t - timedelta(days=t.weekday())
        days = set(self.data.get("days", []))
        out = []
        for i in range(7):
            d = mon + timedelta(days=i)
            out.append((d.strftime("%a"), d.isoformat() in days, d == t))
        return out

    # -- saved words and mistakes -------------------------------------------------------------
    def is_saved(self, word: str) -> bool:
        return word in self.side()["saved"]

    def toggle_saved(self, word: str) -> bool:
        s = self.side()["saved"]
        if word in s:
            s.remove(word)
        else:
            s.append(word)
        self.save()
        return word in s

    def add_mistake(self, word: str) -> None:
        m = self.side()["mistakes"]
        if word not in m:
            m.append(word)
            self.save()

    def clear_mistake(self, word: str) -> None:
        m = self.side()["mistakes"]
        if word in m:
            m.remove(word)
            self.save()

    # -- guide --------------------------------------------------------------------------------
    def guide_seen(self, key: str) -> bool:
        return key in self.data.get("guide_seen", [])

    def set_guide_seen(self, key: str) -> None:
        g = self.data.setdefault("guide_seen", [])
        if key not in g:
            g.append(key)
            self.save()
