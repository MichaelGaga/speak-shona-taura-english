"""The four tabs (Learn, Practice, Word bank, Conversations) and the first-launch picker."""
from __future__ import annotations

import datetime

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget)

from .. import content, lessons
from . import art, theme
from .widgets import ClickFrame, StepDot, WeekDots, button, card, icon_tile, label, page, rule


# ---------------------------------------------------------------------------------------------
class PickerPage(QWidget):
    picked = Signal(str)

    def __init__(self, current: str | None = None):
        super().__init__()
        self.setObjectName("page")
        v = QVBoxLayout(self)
        v.setContentsMargins(40, 40, 40, 40)
        v.addStretch(1)
        brand = QHBoxLayout()
        brand.addStretch(1)
        logo = QLabel()
        logo.setPixmap(art.logo_pixmap(48))
        brand.addWidget(logo)
        brand.addWidget(label("Taura", "brand"))
        brand.addStretch(1)
        v.addLayout(brand)
        v.addSpacing(18)
        q = label(content.PICK_QUESTION, "h1", wrap=True)
        q.setAlignment(Qt.AlignCenter)
        v.addWidget(q)
        sub = label("Sarudza kwaunobva  ·  Pick where you're coming from. You can change it later.", "muted", wrap=True)
        sub.setAlignment(Qt.AlignCenter)
        v.addWidget(sub)
        v.addSpacing(24)
        row = QHBoxLayout()
        row.addStretch(1)
        self.cards = {}
        for d in ("sn2en", "en2sn"):
            info = content.DIRECTIONS[d]
            f = ClickFrame("pickCard")
            f.setFixedWidth(400)
            f.setMinimumHeight(220)
            if d == current:
                f.setStyleSheet(f"QFrame#pickCard {{ border-color: {theme.BLUE}; }}")
            lay = QVBoxLayout(f)
            lay.setContentsMargins(28, 26, 28, 26)
            lay.setSpacing(12)
            flags = QHBoxLayout()
            a = QLabel()
            a.setPixmap(art.flag_pixmap(info["ui"], 48, 32))
            arrow = label("→", "h2")
            b = QLabel()
            b.setPixmap(art.flag_pixmap(info["target"], 48, 32))
            flags.addWidget(a)
            flags.addWidget(arrow)
            flags.addWidget(b)
            flags.addStretch(1)
            lay.addLayout(flags)
            lay.addWidget(label(info["pick_title"], "h2"))
            lay.addWidget(label(info["pick_sub"], "muted", wrap=True))
            lay.addStretch(1)
            go = button("Tanga" if d == "sn2en" else "Start", "primary", cb=lambda _=False, d=d: self.picked.emit(d))
            lay.addWidget(go, 0, Qt.AlignLeft)
            f.clicked.connect(lambda d=d: self.picked.emit(d))
            self.cards[d] = f
            row.addWidget(f)
            row.addSpacing(10)
        row.addStretch(1)
        v.addLayout(row)
        v.addStretch(2)


# ---------------------------------------------------------------------------------------------
class LearnPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        col, v, sc = page()
        lay.addWidget(sc)
        s, d, prog = app.s, app.direction, app.progress
        items = path_items(d)
        nxt = next((it for it in items if not prog.is_done(it["id"])), items[0])

        # hero
        hero = QWidget()
        hero.setObjectName("heroCard")
        hero.setStyleSheet(f"QWidget#heroCard {{ background: #e3eefd; border: 1px solid {theme.BLUE_LINE}; border-radius: 22px; }}")
        hero.setAttribute(Qt.WA_StyledBackground, True)
        hl = QHBoxLayout(hero)
        hl.setContentsMargins(40, 30, 20, 20)
        tv = QVBoxLayout()
        tv.setSpacing(10)
        tv.addWidget(label(nxt["kicker"].upper(), "kicker"))
        t = label(nxt["title"], "hero", wrap=True)
        tv.addWidget(t)
        tv.addWidget(label(nxt["sub"], "muted", wrap=True))
        tv.addSpacing(8)
        br = QHBoxLayout()
        go = button(s["start_lesson"] if nxt["kind"] == "lesson" else s["start_talk"], "primary", icon="play",
                    color="white", cb=lambda: app.open_item(nxt["id"]))
        go.setMinimumWidth(180)
        self.start_btn = go
        br.addWidget(go)
        mins = QLabel()
        mins.setPixmap(art.icon_pixmap("clock", theme.MUTED, 18))
        br.addSpacing(12)
        br.addWidget(mins)
        br.addWidget(label(f"{nxt['mins']} {s['min']}", "muted"))
        br.addStretch(1)
        tv.addLayout(br)
        tv.addStretch(1)
        hl.addLayout(tv, 5)
        pic = QLabel()
        bubble = "a e i o u" if d == "en2sn" else "a b c"
        pm = art.hero_pixmap(520, 232, bubble)
        pic.setPixmap(pm)
        pic.setFixedSize(520, 232)
        pic.setStyleSheet("border-radius: 16px;")
        hl.addWidget(pic, 0, Qt.AlignRight | Qt.AlignVCenter)
        v.addWidget(hero)

        # path + side column
        cols = QHBoxLayout()
        cols.setSpacing(22)
        left = QVBoxLayout()
        left.setSpacing(12)
        ph = QHBoxLayout()
        ph.addWidget(label(s["learning_path"], "h2"))
        ph.addStretch(1)
        ph.addWidget(label(s["lessons_done"].format(done=sum(prog.is_done(i["id"]) for i in items),
                                                    total=len(items)), "muted"))
        left.addLayout(ph)
        units = {}
        for it in items:
            units.setdefault(it["unit_i"], []).append(it)
        for ui_, its in units.items():
            left.addWidget(self._unit(ui_, its, nxt["id"]))
        left.addStretch(1)
        cols.addLayout(left, 7)

        right = QVBoxLayout()
        right.setSpacing(16)
        wk, wl = card()
        hh = QHBoxLayout()
        hh.addWidget(label(s["this_week"], "h3"))
        hh.addStretch(1)
        week = prog.week()
        hh.addWidget(label(s["days"].format(n=sum(1 for _d, done, _t in week if done)), "muted"))
        wl.addLayout(hh)
        wl.addWidget(WeekDots(_week_names(week, app.ui_lang)))
        wl.addWidget(rule())
        wl.addWidget(label(s["streak_on"] if prog.streak() else s["streak_hint"], "muted", wrap=True))
        right.addWidget(wk)

        bank = content.word_bank(d)
        w = bank[datetime.date.today().toordinal() % len(bank)]
        wd, wdl = card()
        top = QHBoxLayout()
        sun = QLabel()
        sun.setPixmap(art.icon_pixmap("sun", "#e0a21a", 20))
        top.addWidget(sun)
        top.addWidget(label(s["word_of_day"].upper(), "kicker"))
        top.addStretch(1)
        sv = QPushButton()
        sv.setObjectName("plain")
        sv.setToolTip(s["save"])
        sv.setCursor(Qt.PointingHandCursor)

        def paint_save():
            on = prog.is_saved(w["word"])
            sv.setIcon(art.icon("bookmark", theme.BLUE if on else theme.MUTED, 20, fill=on))
        paint_save()
        sv.clicked.connect(lambda: (prog.toggle_saved(w["word"]), paint_save()))
        top.addWidget(sv)
        wdl.addLayout(top)
        wdl.addWidget(label(w["word"], "bigword", wrap=True))
        wdl.addWidget(label(w["meaning"], "meaning", wrap=True))
        wdl.addWidget(label(w["tip"], "tip", wrap=True))
        play = button(s["play"], icon="speaker",
                      cb=lambda: app.voice.say(w["word"], content.DIRECTIONS[d]["target"]))
        wdl.addWidget(play, 0, Qt.AlignLeft)
        right.addWidget(wd)
        right.addStretch(1)
        cols.addLayout(right, 4)
        v.addLayout(cols)

    def _unit(self, ui_: int, its: list[dict], current_id: str) -> QWidget:
        s, prog = self.app.s, self.app.progress
        f, lay = card()
        lay.setContentsMargins(0, 0, 0, 10)
        lay.setSpacing(0)
        head = QWidget()
        hl = QHBoxLayout(head)
        hl.setContentsMargins(24, 18, 24, 18)
        hl.addWidget(icon_tile(its[0]["unit_icon"]))
        tv = QVBoxLayout()
        tv.setSpacing(2)
        tv.addWidget(label(f"{s['unit'].upper()} {ui_ + 1}", "kicker"))
        tv.addWidget(label(its[0]["unit_title"], "h3"))
        if its[0]["unit_sub"]:
            tv.addWidget(label(its[0]["unit_sub"], "small"))
        hl.addLayout(tv, 1)
        hl.addWidget(label(f"{sum(prog.is_done(i['id']) for i in its)}/{len(its)}", "muted"))
        lay.addWidget(head)
        lay.addWidget(rule())
        body = QWidget()
        bl = QVBoxLayout(body)
        bl.setContentsMargins(12, 10, 12, 0)
        bl.setSpacing(4)
        for n, it in enumerate(its, 1):
            state = "done" if prog.is_done(it["id"]) else ("current" if it["id"] == current_id else "todo")
            row = QPushButton()
            row.setObjectName("lessonRow")
            row.setProperty("current", state == "current")
            row.setCursor(Qt.PointingHandCursor)
            row.clicked.connect(lambda _=False, i=it["id"]: self.app.open_item(i))
            rl = QHBoxLayout(row)
            rl.setContentsMargins(10, 0, 14, 0)
            rl.addWidget(StepDot(n, state))
            rl.addSpacing(8)
            tl = label(it["title"])
            tl.setStyleSheet(f"font-size: 16px; font-weight: {600 if state == 'current' else 500};"
                             f" color: {theme.BLUE_DARK if state == 'current' else theme.NAVY};")
            rl.addWidget(tl, 1)
            ml = label(f"{it['mins']} {s['min']}", "muted")
            rl.addWidget(ml)
            chev = QLabel()
            chev.setPixmap(art.icon_pixmap("right", theme.MUTED, 16))
            rl.addWidget(chev)
            row.setMinimumHeight(54)
            bl.addWidget(row)
        lay.addWidget(body)
        return f


def _week_names(week, lang):
    sn = {"Mon": "Muv", "Tue": "Chip", "Wed": "Chit", "Thu": "China", "Fri": "Chish", "Sat": "Mug", "Sun": "Svo"}
    return [((sn[d] if lang == "sn" else d), done, today) for d, done, today in week]


def path_items(direction: str) -> list[dict]:
    """The learning path: every lesson, then the conversations as the last unit."""
    s = content.strings(direction)
    out = []
    for lid, ui_, li, unit, lesson in content.all_lessons(direction):
        out.append({"id": lid, "kind": "lesson", "unit_i": ui_, "unit_title": unit["title"], "unit_sub": unit.get("sub", ""),
                    "unit_icon": unit["icon"], "title": lesson["title"], "mins": lesson["mins"],
                    "kicker": f"{s['unit']} {ui_ + 1}  ·  {s['lesson']} {li + 1}",
                    "sub": unit.get("sub", "") if direction == "sn2en" else unit["sub"], "lesson": lesson})
    talks = content.COURSES[direction]["talks"]
    u6 = len(content.COURSES[direction]["units"])
    t_title = "Hurukuro dzemazuva ese" if direction == "sn2en" else "Everyday conversations"
    t_sub = "Everyday conversations" if direction == "sn2en" else "Play one side of a conversation"
    for k, talk in enumerate(talks):
        out.append({"id": lessons.talk_id(k), "kind": "talk", "unit_i": u6, "unit_title": t_title, "unit_sub": t_sub,
                    "unit_icon": "chat", "title": talk["title"], "mins": 3,
                    "kicker": f"{s['unit']} {u6 + 1}  ·  {s['lesson']} {k + 1}", "sub": talk["sub"], "talk": talk})
    return out


# ---------------------------------------------------------------------------------------------
class PracticePage(QWidget):
    def __init__(self, app):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        col, v, sc = page()
        lay.addWidget(sc)
        s, prog = app.s, app.progress
        v.addWidget(label(s["practice"], "h1"))
        v.addWidget(label(s["practice_sub"], "muted"))
        g = QGridLayout()
        g.setSpacing(18)
        saved_n, miss_n = len(prog.side()["saved"]), len(prog.side()["mistakes"])
        rows = [
            ("ear", "sound", s["ear"], s["ear_sub"], s["ear_btn"], True),
            ("mixed", "practice", s["mixed"], s["mixed_sub"], s["mixed_btn"], True),
            ("saved", "bookmark", s["saved"], s["saved_sub"], s["saved_btn"] if saved_n else s["saved_none"], saved_n > 0),
            ("again", "target", s["again"], s["again_sub"], s["again_btn"] if miss_n else s["again_none"], miss_n > 0),
        ]
        tints = {"sound": ("#eaf0fe", "#2352e8"), "practice": ("#e4f6ef", "#13805c"),
                 "bookmark": ("#efe9fd", "#6b46d9"), "target": ("#fdeee2", "#c25a12")}
        self.buttons = {}
        for k, (kind, ic, title, sub, btn, ok) in enumerate(rows):
            f, fl = card()
            t = QLabel()
            bg, fg = tints[ic]
            t.setFixedSize(52, 52)
            t.setAlignment(Qt.AlignCenter)
            t.setStyleSheet(f"background: {bg}; border-radius: 14px;")
            t.setPixmap(art.icon_pixmap(ic, fg, 26))
            fl.addWidget(t)
            fl.addWidget(label(title, "h2"))
            fl.addWidget(label(sub, "muted", wrap=True))
            b = button(btn, cb=lambda _=False, kind=kind: app.open_practice(kind))
            b.setEnabled(ok)
            self.buttons[kind] = b
            fl.addWidget(b, 0, Qt.AlignLeft)
            g.addWidget(f, k // 2, k % 2)
        v.addLayout(g)
        v.addStretch(1)


# ---------------------------------------------------------------------------------------------
class WordsPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        col, v, sc = page()
        lay.addWidget(sc)
        s = app.s
        v.addWidget(label(s["words"], "h1"))
        v.addWidget(label(s["words_sub"], "muted"))
        top = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(s["search"])
        self.search.addAction(QAction(art.icon("search", theme.MUTED, 18), "", self.search), QLineEdit.LeadingPosition)
        self.search.setStyleSheet("padding-left: 8px;")
        self.search.textChanged.connect(self.refresh)
        top.addWidget(self.search, 1)
        self.all_btn = button(s["all_words"], "chip", cb=lambda: self.set_mode(False))
        self.saved_btn = button("", "chip", cb=lambda: self.set_mode(True))
        for b in (self.all_btn, self.saved_btn):
            b.setCheckable(True)
            top.addWidget(b)
        v.addLayout(top)
        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(16)
        v.addWidget(self.grid_host)
        self.empty = label(s["nothing_found"], "muted")
        v.addWidget(self.empty)
        v.addStretch(1)
        self.saved_only = False
        self.bank = content.word_bank(app.direction)
        self.cards = []
        for w in self.bank:
            self.cards.append((w, self._card(w)))
        self.set_mode(False)

    def _card(self, w):
        s, prog = self.app.s, self.app.progress
        f, fl = card()
        fl.setContentsMargins(22, 18, 18, 18)
        fl.setSpacing(6)
        top = QHBoxLayout()
        top.addWidget(label(w["word"], "wordtitle", wrap=True), 1)
        play = QPushButton()
        play.setObjectName("plain")
        play.setIcon(art.icon("speaker", theme.MUTED, 18))
        play.setToolTip(s["play"])
        play.setCursor(Qt.PointingHandCursor)
        play.clicked.connect(lambda: self.app.voice.say(w["word"], content.DIRECTIONS[self.app.direction]["target"]))
        top.addWidget(play)
        sv = QPushButton()
        sv.setObjectName("plain")
        sv.setCursor(Qt.PointingHandCursor)
        sv.setToolTip(s["save"])

        def paint():
            on = prog.is_saved(w["word"])
            sv.setIcon(art.icon("bookmark", theme.BLUE if on else theme.MUTED, 20, fill=on))

        def toggle():
            prog.toggle_saved(w["word"])
            paint()
            self._count()
            if self.saved_only:
                self.refresh()
        paint()
        sv.clicked.connect(toggle)
        top.addWidget(sv)
        fl.addLayout(top)
        fl.addWidget(label(w["meaning"], wrap=True))
        fl.addWidget(label(w["tip"], "small", wrap=True))
        fl.addStretch(1)
        return f

    def _count(self):
        self.saved_btn.setText(self.app.s["saved_n"].format(n=len(self.app.progress.side()["saved"])))

    def set_mode(self, saved_only: bool):
        self.saved_only = saved_only
        self.all_btn.setChecked(not saved_only)
        self.saved_btn.setChecked(saved_only)
        self._count()
        self.refresh()

    def refresh(self):
        q = self.search.text().strip().lower()
        for i in reversed(range(self.grid.count())):
            self.grid.itemAt(i).widget().setParent(None)
        n = 0
        for w, f in self.cards:
            if self.saved_only and not self.app.progress.is_saved(w["word"]):
                continue
            if q and q not in w["word"].lower() and q not in w["meaning"].lower():
                continue
            self.grid.addWidget(f, n // 3, n % 3)
            f.show()
            n += 1
        self.shown = n
        self.empty.setVisible(n == 0)


# ---------------------------------------------------------------------------------------------
class TalkPage(QWidget):
    def __init__(self, app):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        col, v, sc = page()
        lay.addWidget(sc)
        s = app.s
        v.addWidget(label(s["talk"], "h1"))
        v.addWidget(label(s["talk_sub"], "muted"))
        g = QGridLayout()
        g.setSpacing(18)
        for k, talk in enumerate(content.COURSES[app.direction]["talks"]):
            f, fl = card()
            fl.addWidget(icon_tile(talk["icon"]))
            top = QHBoxLayout()
            top.addWidget(label(talk["title"], "h2"), 1)
            if app.progress.is_done(lessons.talk_id(k)):
                done = QLabel()
                done.setPixmap(art.icon_pixmap("check", theme.GREEN, 22))
                top.addWidget(done)
            fl.addLayout(top)
            fl.addWidget(label(talk["sub"], "muted", wrap=True))
            fl.addWidget(button(s["start_talk"], cb=lambda _=False, k=k: app.open_item(lessons.talk_id(k))), 0, Qt.AlignLeft)
            g.addWidget(f, k // 2, k % 2)
        v.addLayout(g)
        v.addStretch(1)
