"""Phone link: while Taura is open, it also serves a phone version of itself to other devices on the same Wi-Fi.

The phone version is a web page (assets/web) that talks to this little server. Progress stays in one place,
the PC's progress.json, so the phone and the PC share it. Nothing goes on the internet.
"""
from __future__ import annotations

import json
import random
import socket
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import __version__, adaptive, content, lessons
from .paths import asset
from .progress import Progress
from .speech import recording

PORTS = (8765, 8766, 8767, 8768, 8769)
TYPES = {".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png", ".wav": "audio/wav",
         ".ico": "image/x-icon", ".json": "application/json"}


def lan_address() -> str:
    """This PC's address on the local network (no data is sent anywhere to find it)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
    except OSError:
        ip = "127.0.0.1"
    finally:
        s.close()
    if ip.startswith("127."):
        try:
            ip = socket.gethostbyname(socket.gethostname())
        except OSError:
            pass
    return ip


class Api:
    """Everything the phone page can ask for. Each call works on one direction (sn2en or en2sn)."""

    def __init__(self, progress: Progress, images: dict[str, bytes] | None = None):
        self.p = progress
        self.images = images or {}
        self.lock = threading.RLock()

    @contextmanager
    def side(self, d: str):
        """Run progress calls for direction d without changing the PC's own direction."""
        if d not in content.DIRECTIONS:
            raise ValueError("unknown direction")
        with self.lock:
            old = self.p.data.get("direction")
            self.p.data["direction"] = d
            try:
                yield
            finally:
                self.p.data["direction"] = old
                self.p.save()

    # -- reading -----------------------------------------------------------------------------
    def boot(self, q):
        from .ui.art import ICONS
        return {"version": __version__, "direction": self.p.direction, "icons": ICONS,
                "directions": {d: {k: v for k, v in info.items() if isinstance(v, str)}
                               for d, info in content.DIRECTIONS.items()},
                "ask": content.PICK_ASK, "say": content.PICK_SAY}

    def state(self, q):
        d = q["d"]
        s = content.strings(d)
        with self.side(d):
            nu = adaptive.next_up(d, self.p)
            skill_name = s[nu["skill"]] if nu["skill"] else ""
            if nu["kind"] == "lesson":
                _lid, _sk, i, lesson = content.find_lesson(d, nu["lid"])
                kick = f"{s['next_up']}  ·  {skill_name}  ·  {s['level_of'].format(n=i + 1, t=len(content.SKILLS[d][nu['skill']]))}"
                title, mins = lesson["title"], lesson["mins"]
            else:
                kick, title, mins = s["next_up"], s["review_title" if nu["kind"] == "review" else "mixed"], 3
            skills = []
            for k in content.SKILL_KEYS:
                done, total = adaptive.skill_progress(d, self.p, k)
                skills.append({"key": k, "icon": content.SKILL_ICONS[k], "name": s[k], "sub": s[k + "_sub"],
                               "done": done, "total": total})
            return {"strings": s, "streak": self.p.streak(), "mistakes": len(self.p.side()["mistakes"]),
                    "next": {"kind": nu["kind"], "lid": nu["lid"], "kicker": kick, "title": title, "mins": mins,
                             "why": s[nu["why"]].format(skill=skill_name, n=nu["n"])},
                    "skills": skills}

    def skill(self, q):
        d, skill = q["d"], q["skill"]
        s = content.strings(d)
        with self.side(d):
            ls = content.SKILLS[d][skill]
            current = next((i for i in range(len(ls)) if not self.p.is_done(content.lesson_id(skill, i))), None)
            rows = []
            for i, lesson in enumerate(ls):
                lid = content.lesson_id(skill, i)
                state = "done" if self.p.is_done(lid) else ("current" if i == current else "todo")
                sub = s["level_of"].format(n=i + 1, t=len(ls)) + f"  ·  {lesson['mins']} {s['min']}"
                sc = self.p.score(lid)
                if sc:
                    sub += "  ·  " + s["score"].format(r=sc[0], t=sc[1])
                rows.append({"lid": lid, "title": lesson["title"], "sub": sub, "state": state})
            done, total = adaptive.skill_progress(d, self.p, skill)
            return {"key": skill, "icon": content.SKILL_ICONS[skill], "name": s[skill], "sub": s[skill + "_sub"],
                    "done": done, "total": total, "rows": rows}

    def lesson(self, q):
        d, lid = q["d"], q["id"]
        s = content.strings(d)
        _lid, skill, i, lesson = content.find_lesson(d, lid)
        kicker = f"{s[skill]}  ·  {s['level_of'].format(n=i + 1, t=len(content.SKILLS[d][skill]))}"
        return {"item_id": lid, "kicker": kicker, "title": lesson["title"], "next": "auto",
                "cards": lessons.cards_for(d, lesson, random.Random())}

    def next(self, q):
        d = q["d"]
        with self.side(d):
            nu = adaptive.next_up(d, self.p)
        if nu["kind"] == "lesson":
            return self.lesson({"d": d, "id": nu["lid"]})
        return self.practice({"d": d, "kind": "again" if nu["kind"] == "review" else "mixed"})

    def practice(self, q):
        d, kind = q["d"], q["kind"]
        s = content.strings(d)
        with self.side(d):
            cards = lessons.practice_cards(d, kind, self.p, random.Random())
        title = {"ear": s["ear"], "mixed": s["mixed"], "saved": s["saved"], "again": s["review_title"]}[kind]
        return {"item_id": f"practice:{kind}", "kicker": s["today"], "title": title, "next": "auto", "cards": cards}

    def check(self, q):
        d, skill = q["d"], q["skill"]
        s = content.strings(d)
        return {"item_id": f"check:{skill}", "kicker": s[skill], "title": s["check_title"], "next": None,
                "cards": lessons.check_cards(d, skill, random.Random())}

    def words(self, q):
        d = q["d"]
        with self.side(d):
            bank = lessons.full_bank(d, self.p)
            return {"words": bank, "saved": list(self.p.side()["saved"])}

    def flash(self, q):
        d = q["d"]
        s = content.strings(d)
        nice_date = lessons.nice_date
        cards = []
        counts = {"new": 0, "learning": 0, "known": 0}
        for c in sorted(self.p.flash_cards(), key=lambda c: c.get("added", ""), reverse=True):
            st = Progress.flash_status(c)
            counts[st] += 1
            w = lessons.flash_word(d, c)
            cards.append({"id": c["id"], "sn": c["sn"], "en": c["en"], "note": c.get("note", ""),
                          "bank": bool(c.get("bank")), "word": w["word"], "meaning": w["meaning"], "status": st,
                          "next": s["next_on"].format(d=nice_date(c.get("due") if c.get("seen") else None, s))})
        return {"cards": cards, "counts": counts, "due": len(self.p.flash_due())}

    def flash_study(self, q):
        d = q["d"]
        s = content.strings(d)
        cards = lessons.flash_study_cards(d, self.p)
        for c in cards:
            fc = self.p.flash(c["id"]) or {}
            gaps = {g: Progress.next_gap(fc, g) for g in ("again", "hard", "got")}
            c["when"] = {"again": s["in_10"],
                         "hard": s["in_tomorrow"],
                         "got": s["in_tomorrow"] if gaps["got"].days == 1 else s["in_days"].format(n=gaps["got"].days)}
        return {"item_id": "flash:study", "kicker": s["flash"], "title": s["study_title"].format(n=len(cards)),
                "next": None, "cards": cards}

    def flash_quiz(self, q):
        d = q["d"]
        s = content.strings(d)
        return {"item_id": "flash:quiz", "kicker": s["flash"], "title": s["quiz_title"], "next": None,
                "cards": lessons.flash_quiz_cards(d, self.p, random.Random())}

    # -- changing ----------------------------------------------------------------------------
    def finish(self, q):
        """A lesson, practice or check ended. For a check, checked_ok lists the right ones in order."""
        d, item = q["d"], q["item_id"]
        s = content.strings(d)
        note = None
        with self.side(d):
            if item.startswith(("practice", "flash")):
                self.p.practised_today()
            elif item.startswith("check:"):
                skipped = 0
                for lid in q.get("checked_ok", []):
                    if not self.p.is_done(lid):
                        self.p.mark_tested(lid)
                        skipped += 1
                self.p.practised_today()
                note = s["check_done"].format(n=skipped)
            else:
                self.p.mark_done(item, int(q.get("right", 0)), int(q.get("total", 0)))
        return {"ok": True, "note": note}

    def mistake(self, q):
        with self.side(q["d"]):
            if q.get("ok"):
                if q.get("item_id") == "practice:again":
                    self.p.clear_mistake(q["word"])
            else:
                self.p.add_mistake(q["word"])
        return {"ok": True}

    def save_word(self, q):
        with self.side(q["d"]):
            on = self.p.toggle_saved(q["word"])
            return {"saved": on}

    def direction(self, q):
        if q["d"] in content.DIRECTIONS and not self.p.direction:
            self.p.set_direction(q["d"])
        return {"ok": True}

    def flash_add(self, q):
        if not q.get("sn", "").strip() or not q.get("en", "").strip():
            return {"ok": False}
        with self.lock:
            c = self.p.add_flash(q["sn"], q["en"], q.get("note", ""), bool(q.get("bank", True)))
        return {"ok": True, "id": c["id"]}

    def flash_edit(self, q):
        with self.lock:
            self.p.edit_flash(q["id"], sn=q["sn"], en=q["en"], note=q.get("note", ""), bank=bool(q.get("bank", True)))
        return {"ok": True}

    def flash_delete(self, q):
        with self.lock:
            self.p.delete_flash(q["id"])
        return {"ok": True}

    def flash_grade(self, q):
        with self.lock:
            self.p.grade_flash(q["id"], q["grade"])
        return {"ok": True}


GETS = {"/api/boot": "boot", "/api/state": "state", "/api/skill": "skill", "/api/lesson": "lesson",
        "/api/next": "next", "/api/practice": "practice", "/api/check": "check", "/api/words": "words",
        "/api/flash": "flash", "/api/flash/study": "flash_study", "/api/flash/quiz": "flash_quiz"}
POSTS = {"/api/finish": "finish", "/api/mistake": "mistake", "/api/save": "save_word", "/api/direction": "direction",
         "/api/flash/add": "flash_add", "/api/flash/edit": "flash_edit", "/api/flash/delete": "flash_delete",
         "/api/flash/grade": "flash_grade"}


def _handler(api: Api, web: Path):
    class Handler(BaseHTTPRequestHandler):
        server_version = f"Taura/{__version__}"

        def log_message(self, *_a):     # keep quiet
            pass

        def _send(self, code: int, body: bytes, ctype: str, cache: bool = False):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "max-age=86400" if cache else "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200):
            self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), TYPES[".json"])

        def do_GET(self):  # noqa: N802
            u = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            try:
                if u.path in GETS:
                    return self._json(getattr(api, GETS[u.path])(q))
                if u.path == "/voice":
                    f = recording(q.get("lang", ""), q.get("text", ""))
                    if f is None:
                        return self._send(404, b"", "text/plain")
                    return self._send(200, f.read_bytes(), TYPES[".wav"], cache=True)
                if u.path.startswith("/img/"):
                    data = api.images.get(u.path[5:])
                    if data is None:
                        return self._send(404, b"", "text/plain")
                    return self._send(200, data, TYPES[".svg" if u.path.endswith(".svg") else ".png"], cache=True)
                name = "index.html" if u.path in ("/", "/index.html") else u.path.lstrip("/")
                f = (web / name).resolve()
                if web.resolve() not in f.parents or not f.is_file():
                    return self._send(404, b"Not found", "text/plain")
                return self._send(200, f.read_bytes(), TYPES.get(f.suffix, "application/octet-stream"))
            except (KeyError, ValueError) as e:
                return self._json({"error": str(e)}, 400)

        def do_POST(self):  # noqa: N802
            u = urlparse(self.path)
            if u.path not in POSTS:
                return self._send(404, b"", "text/plain")
            try:
                n = min(int(self.headers.get("Content-Length", 0)), 64 * 1024)
                q = json.loads(self.rfile.read(n) or b"{}")
                return self._json(getattr(api, POSTS[u.path])(q))
            except (KeyError, ValueError, TypeError) as e:
                return self._json({"error": str(e)}, 400)
    return Handler


class PhoneServer:
    """Starts and stops the phone link. url is what the QR code holds."""

    def __init__(self, progress: Progress, images: dict[str, bytes] | None = None):
        self.api = Api(progress, images)
        self.httpd = None
        self.thread = None
        self.port = None
        self.error = None

    def start(self, host: str = "0.0.0.0") -> bool:
        if self.httpd:
            return True
        for port in PORTS:
            try:
                self.httpd = ThreadingHTTPServer((host, port), _handler(self.api, asset("web")))
                self.httpd.daemon_threads = True
                self.port = port
                break
            except OSError as e:
                self.error = str(e)
        if not self.httpd:
            return False
        self.thread = threading.Thread(target=self.httpd.serve_forever, name="taura-phone-link", daemon=True)
        self.thread.start()
        return True

    def stop(self):
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.httpd = None

    @property
    def running(self) -> bool:
        return self.httpd is not None

    @property
    def url(self) -> str:
        return f"http://{lan_address()}:{self.port}/" if self.port else ""
