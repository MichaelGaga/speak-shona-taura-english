"""What the learner has done, kept in progress.json. Each direction keeps its own progress."""
from __future__ import annotations

import json
import threading
import uuid
from datetime import date, datetime, timedelta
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
    _save_lock = threading.Lock()       # the phone link saves from its own thread

    def save(self) -> None:
        with self._save_lock:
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

    # -- flashcards (shared by both directions: each card has a Shona and an English side) -----
    STEPS = (4, 10, 25, 60, 120)        # days until the next look after each "Got it"

    def flash_cards(self) -> list[dict]:
        return self.data.setdefault("flash", [])

    def add_flash(self, sn: str, en: str, note: str = "", bank: bool = True) -> dict:
        c = {"id": uuid.uuid4().hex[:10], "sn": sn.strip(), "en": en.strip(), "note": note.strip(), "bank": bank,
             "box": 0, "seen": False, "due": None, "added": date.today().isoformat()}
        self.flash_cards().append(c)
        self.save()
        return c

    def flash(self, cid: str) -> dict | None:
        return next((c for c in self.flash_cards() if c["id"] == cid), None)

    def edit_flash(self, cid: str, **changes) -> None:
        c = self.flash(cid)
        if c:
            c.update({k: (v.strip() if isinstance(v, str) else v) for k, v in changes.items()})
            self.save()

    def delete_flash(self, cid: str) -> None:
        self.data["flash"] = [c for c in self.flash_cards() if c["id"] != cid]
        self.save()

    @staticmethod
    def flash_status(c: dict) -> str:
        if not c.get("seen"):
            return "new"
        return "known" if c.get("box", 0) >= 2 else "learning"

    def flash_due(self, now: datetime | None = None) -> list[dict]:
        """New cards and cards whose next look has come, oldest first."""
        now = now or datetime.now()
        due = [c for c in self.flash_cards()
               if not c.get("seen") or not c.get("due") or datetime.fromisoformat(c["due"]) <= now]
        return sorted(due, key=lambda c: (c.get("due") or "", c.get("added", "")))

    @classmethod
    def next_gap(cls, c: dict, grade: str) -> timedelta:
        if grade == "again":
            return timedelta(minutes=10)
        if grade == "hard":
            return timedelta(days=1)
        return timedelta(days=cls.STEPS[min(c.get("box", 0), len(cls.STEPS) - 1)])

    def grade_flash(self, cid: str, grade: str, now: datetime | None = None) -> None:
        """grade is again, hard or got."""
        c = self.flash(cid)
        if not c:
            return
        now = now or datetime.now()
        gap = self.next_gap(c, grade)
        if grade == "again":
            c["box"] = 0
        elif grade == "got":
            c["box"] = c.get("box", 0) + 1
        c["seen"] = True
        c["due"] = (now + gap).isoformat(timespec="minutes")
        self.practised_today()
